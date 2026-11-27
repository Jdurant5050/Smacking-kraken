#!/usr/bin/env python3
"""Stamps out two versions of the game from one source.

  dist/public/index.html  the game with no lab code at all
  dist/lab/index.html     the game plus the private Kraken Lab

Usage: python3 tools/build.py   (run from the repository root)
"""
import hashlib, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = "/*@@LAB@@*/\n"
LAB_WORDS = ["@@LAB@@", "skLab", "__skLab", "KRAKEN LAB", "Kraken Lab", "PRIVATE LAB", "lab-bar", "lab-panel", "LAB_CSS", "smackingKraken.lab", "labHook"]

# Lab-only wiring. Each entry is (exact game text, lab replacement) and must match exactly once,
# so a change to the game source can never silently un-wire the lab: the build stops instead.
# Gameplay dice (what spawns, where, when) go through labHook.dice so a test course can repeat.
# Cosmetic and sound randomness (splashes, jokes, flight spin, noise) is deliberately left on Math.random.
D = "labHook.dice"
LAB_WIRING = [
    ("const dir = tutorial() ? 1 : (Math.random() < 0.5 ? 1 : -1);",
     f"const dir = tutorial() ? 1 : ({D}('dir.' + type) < 0.5 ? 1 : -1);"),
    ("ph: Math.random() * 6, v: Math.floor(Math.random() * CAPES.length)};",
     f"ph: {D}('ph.' + type) * 6, v: Math.floor({D}('v.' + type) * CAPES.length)}};"),
    ("  targets.push(t);\n  return t;\n}", "  targets.push(t); labHook.spawned(t);\n  return t;\n}"),
    ("const trashy = !tutorial() && Math.random() < (S.cleaned < 20 ? 0.3 : 0.12)",
     f"const trashy = !tutorial() && {D}('trash') < (S.cleaned < 20 ? 0.3 : 0.12)"),
    ("trashy ? 'trash' : pick(pool));", f"trashy ? 'trash' : pool[Math.floor({D}('pool') * pool.length)]);"),
    ("L < 4 ? rand(1.5, 2.6) : rand(1.0, 1.9);", f"L < 4 ? 1.5 + {D}('gap') * 1.1 : 1.0 + {D}('gap') * 0.9;"),
    ("{ spawn(pick(FRIENDS)); heroT = rand(18, 28) * (S.made.lamp ? 0.5 : 1); }",
     f"{{ spawn(FRIENDS[Math.floor({D}('hero') * FRIENDS.length)]); heroT = (18 + {D}('heroT') * 10) * (S.made.lamp ? 0.5 : 1); }}"),
    ("t.turned = true; if (Math.random() < 0.6) t.dir = -t.dir;", f"t.turned = true; if ({D}('ufo') < 0.6) t.dir = -t.dir;"),
    ("pts += 1 + Math.floor(Math.random() * 4);", f"pts += 1 + Math.floor({D}('loot') * 4);"),
    ("        const f = pick(FRIENDS);", f"        const f = FRIENDS[Math.floor({D}('power') * FRIENDS.length)];"),
    ("if (!pet || Math.random() > p) return;", f"if (!pet || {D}('rescue') > p) return;"),
    ("s.x = t.x + rand(-60, 60) * u;", f"s.x = t.x + (-60 + {D}('sailor') * 120) * u;"),
    ("lock.seq = [0, 1, 2].sort(() => Math.random() - 0.5);", f"lock.seq = [0, 1, 2].sort(() => {D}('puz') - 0.5);"),
    ("R.a.map((text, i) => ({text, i})).sort(() => Math.random() - 0.5)", f"R.a.map((text, i) => ({{text, i}})).sort(() => {D}('puz') - 0.5)"),
    # the two safe moments to apply a waiting setting: the instant a smack lands, and when an action ends
    ("{ tent.hit = true; slap(); }", "{ tent.hit = true; slap(); labHook.landed(); }"),
    ("if (tent.t >= 1) tent.on = false;", "if (tent.t >= 1) { tent.on = false; labHook.landed(); }"),
]

def once(text, old, new):
    if text.count(old) != 1:
        sys.exit(f"build: expected exactly one {old!r}, found {text.count(old)}")
    return text.replace(old, new)

src = (ROOT / "src/game.html").read_text()
lab_js = (ROOT / "lab/lab.js").read_text()
lab_css = (ROOT / "lab/lab.css").read_text()

public = once(src, MARK, "")
for w in LAB_WORDS:
    if w in public:
        sys.exit(f"build: lab text {w!r} leaked into the public version")

lab = src
for old, new in LAB_WIRING:
    lab = once(lab, old, new)
lab = once(lab, MARK, "const LAB_CSS = " + json.dumps(lab_css) + ";\n" + lab_js + "\n")
# the lab game saves under its own key, so it can never touch a real player's save
lab = once(lab, "const KEY = 'smackingKraken.v2';", "const KEY = 'smackingKraken.lab.v2';")
lab = once(lab, "<title>Smacking Kraken</title>", '<title>Smacking Kraken (PRIVATE LAB BUILD)</title>\n<meta name="robots" content="noindex,nofollow">')

for name, text in (("public", public), ("lab", lab)):
    out = ROOT / "dist" / name / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"{name:6} {len(text.encode()):7} bytes  sha256 {hashlib.sha256(text.encode()).hexdigest()}")
