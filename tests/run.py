#!/usr/bin/env python3
"""SK-EXP-001 acceptance checks. Run from the repository root: python3 tests/run.py

Serves the repo on localhost so the baseline, public and lab versions share one origin
(the strictest case for save isolation), then drives them in headless Chrome.
"""
import difflib, functools, hashlib, http.server, json, pathlib, subprocess, sys, threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screens"
BASE_SHA = "bd9b56f06ade39a35eafbd576550dc663b6c6d84c5c3645a6fab1b861efa84b7"
LAB_WORDS = ["@@LAB@@", "skLab", "__skLab", "KRAKEN LAB", "Kraken Lab", "PRIVATE LAB", "lab-bar", "lab-panel", "LAB_CSS", "smackingKraken.lab"]
SENTINEL = json.dumps({"level": 7, "score": 321, "cleaned": 9, "outfit": "plain", "slow": False, "sound": False, "waves": 1})
results = []

def check(group, name, ok, detail=""):
    results.append((group, name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + group + ": " + name + (" [" + detail + "]" if detail else ""))

def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

def near(a, b, tol=1e-6):
    return abs(a - b) <= tol

def main():
    srv = serve()
    base = "http://127.0.0.1:%d" % srv.server_address[1]
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        ctx = browser.new_context(viewport={"width": 390, "height": 760}, has_touch=True, device_scale_factor=2)
        errors, requests = [], []

        def page_for(path):
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errors.append(path + ": " + str(e)))
            pg.on("request", lambda r: requests.append(r.url))
            pg.goto(base + path)
            pg.wait_for_timeout(300)
            return pg

        def escape_cage(pg):
            pg.get_by_role("button", name="A key with seaweed on it").click()
            pg.wait_for_timeout(1300)

        probe = lambda pg: pg.evaluate("__skLab.probe()")

        # a real player's save, planted before anything else runs
        seed = page_for("/index.html")
        seed.evaluate("s => localStorage.setItem('smackingKraken.v2', s)", SENTINEL)
        seed.close()

        # ---------- Baseline ----------
        src_base = (ROOT / "index.html").read_text()
        src_pub = (ROOT / "dist/public/index.html").read_text()
        delta = [l for l in difflib.unified_diff(src_base.splitlines(), src_pub.splitlines(), lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
        expected = ["+/* tunable settings: the one place for numbers a designer may adjust. Defaults are the original values. */",
                    "+const CFG = {hitZone: 1};",
                    "-function setZone() { zone = 30 * u * (S.gear === 'pan' ? 1.3 : 1); }",
                    "+function setZone() { zone = 30 * u * (S.gear === 'pan' ? 1.3 : 1) * CFG.hitZone; }"]
        check("Baseline", "public version differs from the baseline only by the settings object (x1.00)", delta == expected, "%d changed lines" % len(delta))

        for path in ("/index.html", "/dist/public/index.html"):
            pg = page_for(path)
            pg.evaluate("localStorage.removeItem('smackingKraken.v2')")
            pg.reload(); pg.wait_for_timeout(300)
            escape_cage(pg)
            for _ in range(30):
                pg.mouse.click(195, 420); pg.wait_for_timeout(330)
            score = int(pg.inner_text("#count").split()[0].replace("points", "") or 0)
            check("Baseline", "30-tap playthrough scores points with no errors: " + path, score > 0 and not errors, "score %d" % score)
            pg.evaluate("s => localStorage.setItem('smackingKraken.v2', s)", SENTINEL)
            pg.close()

        # ---------- Lab build ----------
        lab = page_for("/dist/lab/index.html")
        check("Isolation", "lab build is clearly marked private", "PRIVATE LAB BUILD" in lab.inner_text("#lab-bar") and "PRIVATE LAB BUILD" in lab.title())
        pr = probe(lab)
        check("Persistence", "lab game uses its own save key", pr["saveKey"] == "smackingKraken.lab.v2" and pr["labKey"] == "skLab.v1", pr["saveKey"])
        check("Baseline", "lab build starts at 1.00 with the original ring size", near(lab.evaluate("__skLab.applied()"), 1.0) and near(pr["zone"], 30 * pr["u"]), "zone %.3f, 30u %.3f" % (pr["zone"], 30 * pr["u"]))
        check("Persistence", "lab does not read the real save (starts at level 1, not 7)", pr["level"] == 1)
        escape_cage(lab)

        # ---------- Forgiveness: eligibility follows the formula ----------
        lab.click("#lab-more")          # pauses the game so the Kraken holds still
        check("Input", "opening the lab pauses the game", probe(lab)["paused"] is True)
        widths = {"row": 80, "pirate": 116, "cruise": 156, "ufo": 100, "boss": 210, "nessie": 150}
        edges = {}
        for m in (1.0, 1.25, 1.5):
            lab.evaluate("m => __skLab.set(m)", m)
            pr = probe(lab)
            ok = near(pr["zone"], 30 * pr["u"] * m)
            for typ, w in widths.items():
                edge = pr["zone"] + w * pr["u"] * 0.3
                for side in (1, -1):   # measured outward from the right ring, then the left ring
                    ok = ok and lab.evaluate("([t,g,s]) => __skLab.test.eligible(t,g,s)", [typ, edge - 0.5, side]) and not lab.evaluate("([t,g,s]) => __skLab.test.eligible(t,g,s)", [typ, edge + 0.5, side])
            edges[m] = pr["zone"]
            check("Forgiveness" if m > 1 else "Baseline", "multiplier %.2f: ring is exactly %.2f x original and the hit edge sits where the formula says, for 6 target types" % (m, m), ok, "ring half-width %.2f px" % pr["zone"])
        check("Forgiveness", "ring grows in equal, predictable steps", near(edges[1.25] / edges[1.0], 1.25) and near(edges[1.5] / edges[1.0], 1.5))

        # gear modifier still stacks
        lab.evaluate("__skLab.test.setGear('pan')")
        pr = probe(lab)
        check("Progression", "frying-pan gear still widens the ring by 1.3 on top of the lab setting", near(pr["zone"], 30 * pr["u"] * 1.3 * 1.5))
        lab.evaluate("__skLab.test.setGear('none')")

        # ---------- Visual consistency: the drawn ring edge is where hit detection ends ----------
        px = """([x,y]) => { const c = document.getElementById('sea'), d = c.getContext('2d').getImageData(Math.round(x*2), Math.round(y*2), 1, 1).data; return [d[0], d[1], d[2]]; }"""
        dark = lambda c: c[0] < 90 and c[1] < 80 and c[2] < 100
        for m in (1.0, 1.5):
            lab.evaluate("m => { __skLab.set(m); __skLab.test.clear(); }", m)
            pr = probe(lab)
            lab.evaluate("x => __skLab.test.spawnAt('row', x)", pr["kx"] + pr["off"])   # something in the ring makes its outline solid
            lab.wait_for_timeout(120)
            pr = probe(lab)
            rx, ry, z, u = pr["kx"] + pr["off"], pr["ringY"][1], pr["zone"], pr["u"]
            on_edge = dark(lab.evaluate(px, [rx + z, ry])) and dark(lab.evaluate(px, [rx - z, ry]))
            outside = not dark(lab.evaluate(px, [rx + z + 7 * u, ry])) and not dark(lab.evaluate(px, [rx - z - 7 * u, ry]))
            inside = not dark(lab.evaluate(px, [rx + z - 9 * u, ry])) and not dark(lab.evaluate(px, [rx - z + 9 * u, ry]))
            check("Visual consistency", "multiplier %.2f: ring outline is drawn at the hit zone edge (pixel check)" % m, on_edge and outside and inside, "edge at +/-%.1f px" % z)
        lab.evaluate("__skLab.test.clear()")

        # ---------- Input: lab controls never smack ----------
        lab.evaluate("__skLab.set(1.25)")
        before = probe(lab)
        lab.focus("#lab-range"); lab.keyboard.press("Space"); lab.keyboard.press("Enter"); lab.keyboard.press("ArrowRight")
        lab.focus("#lab-name"); lab.keyboard.type("Feels fair"); lab.keyboard.press("Enter"); lab.keyboard.press("Space")
        lab.focus("#lab-json"); lab.keyboard.press("Space"); lab.keyboard.press("Enter")
        lab.touchscreen.tap(8, 8)                      # the dimmed backdrop, over the sea
        lab.touchscreen.tap(195, 300)
        lab.wait_for_timeout(100)
        after = probe(lab)
        check("Input", "keys and taps inside the open lab cause no smack", after["tentOn"] is False and after["score"] == before["score"] and after["paused"] is True)
        check("Input", "arrow key on the slider moves it one step", near(lab.evaluate("__skLab.wanted()"), 1.30))
        lab.keyboard.press("Escape"); lab.wait_for_timeout(50)
        check("Input", "Escape closes the lab, focus returns to the Lab button, game resumes",
              lab.is_hidden("#lab-panel") and lab.evaluate("document.activeElement.id") == "lab-more" and probe(lab)["paused"] is False)
        lab.keyboard.press("Tab"); lab.keyboard.press("Shift+Tab")
        lab.focus("#lab-b"); lab.keyboard.press("Space"); lab.wait_for_timeout(60)
        pr = probe(lab)
        check("Input", "Space on a lab bar button switches preset and does not smack", near(lab.evaluate("__skLab.wanted()"), 1.25) and pr["tentOn"] is False)
        lab.touchscreen.tap(60, 735); lab.wait_for_timeout(60)
        check("Input", "touch on bar button A switches to baseline and does not smack", near(lab.evaluate("__skLab.wanted()"), 1.0) and probe(lab)["tentOn"] is False)
        lab.focus("#sea"); lab.keyboard.press("Space"); lab.wait_for_timeout(40)
        check("Input", "Space on the sea still smacks (keyboard play intact)", probe(lab)["tentOn"] is True)
        lab.wait_for_timeout(600)
        lab.touchscreen.tap(195, 420); lab.wait_for_timeout(40)
        check("Input", "touch on the sea still smacks", probe(lab)["tentOn"] is True)
        lab.wait_for_timeout(600)

        # ---------- A change never lands mid-smack ----------
        lab.evaluate("__skLab.set(1.0)"); lab.wait_for_timeout(60)
        lab.evaluate("__skLab.test.tap()")
        mid = lab.evaluate("(() => { __skLab.set(1.5); const p = __skLab.probe(); return {tentOn: p.tentOn, applied: __skLab.applied(), wanted: __skLab.wanted(), zone: p.zone, u: p.u}; })()")
        lab.wait_for_timeout(700)
        check("Forgiveness", "a change made mid-smack waits until the smack ends",
              mid["tentOn"] and near(mid["applied"], 1.0) and near(mid["wanted"], 1.5) and near(mid["zone"], 30 * mid["u"]) and near(lab.evaluate("__skLab.applied()"), 1.5))

        # ---------- Progression and special enemies (at 1.25) ----------
        def smack(typ, again=False):
            if again: lab.evaluate("__skLab.test.calm(); __skLab.test.tap()")
            else: lab.evaluate("t => { __skLab.test.clear(); __skLab.test.calm(); const p = __skLab.probe(); __skLab.test.spawnAt(t, p.kx + p.off); __skLab.test.tap(); }", typ)
            lab.wait_for_timeout(650)
            return probe(lab)
        lab.evaluate("__skLab.set(1.25)"); lab.wait_for_timeout(600)
        s0 = probe(lab)["score"]
        s1 = smack("row")["score"]
        check("Progression", "rowboat is still worth 1 point", s1 - s0 == 1, "+%d" % (s1 - s0))
        s2 = smack("gunboat")["score"]
        s3 = smack("gunboat", again=True)["score"]
        d1 = smack("pirate")["score"] - s3
        check("Progression", "armored gunboat still dents on hit 1 and scores 4 on hit 2; pirate ship still worth 2", s2 == s1 and s3 - s2 == 4 and d1 == 2, "dent +%d, second hit +%d, pirate +%d" % (s2 - s1, s3 - s2, d1))
        lab.evaluate("__skLab.test.setGear('glove')")
        a = probe(lab)["score"]; b = smack("row")["score"]
        check("Progression", "boxing-glove gear still adds 1 point", b - a == 2, "+%d" % (b - a))
        lab.evaluate("__skLab.test.setGear('none')")
        saved = json.loads(lab.evaluate("localStorage.getItem('smackingKraken.lab.v2')"))
        check("Progression", "progress saves (score and crafting parts) under the lab key", saved["score"] == probe(lab)["score"] and saved["parts"]["wood"] >= 2)

        # ---------- Friendly characters ----------
        for m in (1.0, 1.25):
            lab.evaluate("m => __skLab.set(m)", m); lab.wait_for_timeout(600)
            sc = probe(lab)["score"]
            pr = smack("nessie")
            hero = [t for t in pr["targets"] if t["type"] == "nessie"]
            check("Friendly characters", "at %.2f a tap on a hero waves, does not smack, scores nothing" % m, bool(hero) and hero[0]["waved"] and not hero[0]["fly"] and pr["score"] == sc)
        lab.evaluate("__skLab.test.clear()")
        lab.wait_for_timeout(900)      # let the wave finish: settings never change mid-action

        # ---------- Presets, reset, validation ----------
        lab.click("#lab-more")
        lab.evaluate("__skLab.set(1.4)")
        lab.fill("#lab-name", "Feels fair"); lab.click("#lab-save")
        lab.click("#lab-copy"); lab.wait_for_timeout(80)
        exported = lab.input_value("#lab-json")
        check("Presets", "export is plain settings only", json.loads(exported) == {"schema": 1, "game": "smacking-kraken", "name": "Feels fair", "values": {"hitZone": 1.4}}, exported)
        lab.click("#lab-reset")
        pr = probe(lab)
        check("Reset", "Reset returns to 1.00, the baseline name and the original ring size", near(lab.evaluate("__skLab.applied()"), 1.0) and lab.evaluate("__skLab.name()") == "Original baseline" and near(pr["zone"], 30 * pr["u"]))
        lab.fill("#lab-json", exported); lab.click("#lab-import")
        check("Presets", "import reproduces the exported settings exactly", lab.evaluate("__skLab.exportText()") == exported and near(lab.evaluate("__skLab.applied()"), 1.4))
        lab.evaluate("document.querySelector('#lab-panel .card').scrollTop = 0"); lab.wait_for_timeout(60)
        lab.screenshot(path=str(SHOTS / "lab-panel-top.png"))
        lab.evaluate("document.querySelector('#lab-panel .card').scrollTop = 430"); lab.wait_for_timeout(60)
        lab.screenshot(path=str(SHOTS / "lab-panel-presets.png"))

        bad = {
            "not JSON": "hello", "empty object": "{}", "array": "[1,2]", "null": "null",
            "wrong lab version": json.dumps({"schema": 2, "game": "smacking-kraken", "name": "x", "values": {"hitZone": 1.2}}),
            "wrong game": json.dumps({"schema": 1, "game": "other", "name": "x", "values": {"hitZone": 1.2}}),
            "too high (1.51)": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": {"hitZone": 1.51}}),
            "too low (0.99)": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": {"hitZone": 0.99}}),
            "negative": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": {"hitZone": -1}}),
            "text instead of number": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": {"hitZone": "1.2"}}),
            "infinity": '{"schema":1,"game":"smacking-kraken","name":"x","values":{"hitZone":1e999}}',
            "unknown setting": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": {"hitZone": 1.2, "speed": 9}}),
            "extra top-level part": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": {"hitZone": 1.2}, "token": "abc"}),
            "no name": json.dumps({"schema": 1, "game": "smacking-kraken", "values": {"hitZone": 1.2}}),
            "name too long": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "n" * 41, "values": {"hitZone": 1.2}}),
            "oversized text": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": {"hitZone": 1.2}}) + " " * 3000,
            "values is a list": json.dumps({"schema": 1, "game": "smacking-kraken", "name": "x", "values": [1.2]}),
        }
        failed = []
        for label, text in bad.items():
            lab.fill("#lab-json", text); lab.click("#lab-import")
            if not (near(lab.evaluate("__skLab.applied()"), 1.4) and lab.evaluate("__skLab.name()") == "Feels fair" and "Nothing was changed" in lab.inner_text("#lab-msg")):
                failed.append(label)
        check("Validation", "%d kinds of bad preset are refused with a message and change nothing" % len(bad), not failed, ", ".join(failed))
        check("Validation", "a setting outside 1.00 to 1.50 cannot be applied directly", lab.evaluate("__skLab.set(1.6)") is False and lab.evaluate("__skLab.set(0.5)") is False and near(lab.evaluate("__skLab.applied()"), 1.4))
        lab.evaluate("localStorage.setItem('skLab.v1', '{\"v\":1,\"current\":{\"schema\":1,\"game\":\"smacking-kraken\",\"name\":\"evil\",\"values\":{\"hitZone\":99}},\"presets\":\"x\"}')")
        lab.reload(); lab.wait_for_timeout(300)
        check("Validation", "corrupted saved lab settings fall back to the baseline on load", near(lab.evaluate("__skLab.applied()"), 1.0) and lab.evaluate("__skLab.name()") == "Original baseline")

        # ---------- Persistence ----------
        lab.evaluate("__skLab.set(1.25)"); lab.reload(); lab.wait_for_timeout(300)
        check("Persistence", "the chosen lab setting survives a reload", near(lab.evaluate("__skLab.applied()"), 1.25) and lab.evaluate("__skLab.name()") == "Forgiving variant A")
        escape_cage(lab); lab.wait_for_timeout(1500)
        lab.screenshot(path=str(SHOTS / "lab-bar-portrait.png"))
        lab.click("#lab-more"); lab.evaluate("document.querySelector('#lab-panel .card').scrollTop = 9999")
        lab.click("#lab-fresh"); lab.click("#lab-fresh"); lab.wait_for_timeout(500)
        keys = lab.evaluate("Object.keys(localStorage).sort()")
        pr = probe(lab)
        check("Persistence", "restarting the lab game clears only the lab save, keeps the lab setting, and returns to the level 1 puzzle",
              pr["level"] == 1 and pr["score"] == 0 and pr["phase"] == "locked" and pr["paused"] is False and lab.is_visible("#puz") and lab.is_hidden("#lab-panel")
              and near(lab.evaluate("__skLab.applied()"), 1.25) and lab.evaluate("localStorage.getItem('smackingKraken.lab.v2')") is None, str(keys))
        escape_cage(lab)
        s0 = probe(lab)["score"]
        lab.evaluate("(() => { __skLab.test.clear(); __skLab.test.calm(); const p = __skLab.probe(); __skLab.test.spawnAt('row', p.kx + p.off); __skLab.test.tap(); })()"); lab.wait_for_timeout(650)
        check("Persistence", "the game plays normally after a lab restart", probe(lab)["score"] - s0 == 1)
        check("Persistence", "the real player save is byte-for-byte untouched after all lab activity", lab.evaluate("localStorage.getItem('smackingKraken.v2')") == SENTINEL)
        lab.click("#lab-hide"); lab.wait_for_timeout(150)
        check("Input", "Hide collapses the lab to one strip that still says private", lab.is_hidden("#lab-row") and "PRIVATE LAB BUILD" in lab.inner_text("#lab-show"))
        lab.screenshot(path=str(SHOTS / "lab-bar-collapsed.png"))
        lab.click("#lab-show")
        lab.set_viewport_size({"width": 760, "height": 390}); lab.wait_for_timeout(400)
        lab.screenshot(path=str(SHOTS / "lab-bar-landscape.png"))
        boxes = lab.evaluate("Array.from(document.querySelectorAll('#lab-row button')).map(b => { const r = b.getBoundingClientRect(); return [r.width, r.height]; })")
        lab.set_viewport_size({"width": 390, "height": 760}); lab.wait_for_timeout(300)
        boxes += lab.evaluate("Array.from(document.querySelectorAll('#lab-row button')).map(b => { const r = b.getBoundingClientRect(); return [r.width, r.height]; })")
        lab.click("#lab-more")
        boxes += lab.evaluate("Array.from(document.querySelectorAll('#lab-panel button, #lab-range, #lab-name, #lab-help summary')).map(b => { const r = b.getBoundingClientRect(); return [r.width, r.height]; })")
        small = [b for b in boxes if b[0] < 44 or b[1] < 44]
        check("Input", "every lab control is at least 44 by 44 px in portrait and landscape", not small, "%d controls measured" % len(boxes))
        unlabeled = lab.evaluate("Array.from(document.querySelectorAll('#lab-bar button, #lab-panel button, #lab-panel input, #lab-panel textarea')).filter(n => !n.hidden && !(n.textContent.trim() || n.getAttribute('aria-label') || (n.id && document.querySelector('label[for=' + n.id + ']')))).length")
        check("Input", "every lab control has a readable label", unlabeled == 0)
        lab.close()

        # ---------- Isolation ----------
        leaks = [w for w in LAB_WORDS if w in src_pub or w in src_base]
        check("Isolation", "no lab text in the production file or the public version", not leaks, ", ".join(leaks))
        pub = page_for("/dist/public/index.html")
        check("Isolation", "public version has no lab bar, panel or test handle when running", pub.evaluate("typeof window.__skLab === 'undefined' && !document.getElementById('lab-bar') && !document.getElementById('lab-panel')"))
        check("Persistence", "public version still reads the real save", "Lv 7" in pub.inner_text("#size"))
        pub.close()
        outside = sorted({u.split('/')[2] for u in requests if not u.startswith(base) and not u.startswith("data:")})
        check("Isolation", "no network requests other than the game's existing font links", all(h in ("fonts.googleapis.com", "fonts.gstatic.com") for h in outside), ", ".join(outside) or "none")
        check("Baseline", "no page errors in any version during the whole run", not errors, "; ".join(errors[:3]))
        browser.close()

    # ---------- Rollback ----------
    sha = hashlib.sha256((ROOT / "index.html").read_bytes()).hexdigest()
    tagged = subprocess.run(["git", "-C", str(ROOT), "show", "baseline:index.html"], capture_output=True).stdout
    check("Rollback", "production index.html on this branch is the untouched export", sha == BASE_SHA, sha[:12])
    check("Rollback", "the 'baseline' tag reproduces the export byte for byte", hashlib.sha256(tagged).hexdigest() == BASE_SHA)

    passed = sum(1 for r in results if r[2])
    print("\n%d of %d checks passed" % (passed, len(results)))
    (ROOT / "docs" / "test-results.json").write_text(json.dumps([{"group": g, "check": n, "pass": ok, "detail": d} for g, n, ok, d in results], indent=1))
    srv.shutdown()
    sys.exit(0 if passed == len(results) else 1)

if __name__ == "__main__":
    main()
