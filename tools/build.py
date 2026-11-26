#!/usr/bin/env python3
"""Stamps out two versions of the game from one source.

  dist/public/index.html  the game with no lab code at all
  dist/lab/index.html     the game plus the private Kraken Lab

Usage: python3 tools/build.py   (run from the repository root)
"""
import hashlib, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = "/*@@LAB@@*/\n"
LAB_WORDS = ["@@LAB@@", "skLab", "__skLab", "KRAKEN LAB", "Kraken Lab", "PRIVATE LAB", "lab-bar", "lab-panel", "LAB_CSS", "smackingKraken.lab"]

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

lab = once(src, MARK, "const LAB_CSS = " + json.dumps(lab_css) + ";\n" + lab_js + "\n")
# the lab game saves under its own key, so it can never touch a real player's save
lab = once(lab, "const KEY = 'smackingKraken.v2';", "const KEY = 'smackingKraken.lab.v2';")
lab = once(lab, "<title>Smacking Kraken</title>", '<title>Smacking Kraken (PRIVATE LAB BUILD)</title>\n<meta name="robots" content="noindex,nofollow">')

for name, text in (("public", public), ("lab", lab)):
    out = ROOT / "dist" / name / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"{name:6} {len(text.encode()):7} bytes  sha256 {hashlib.sha256(text.encode()).hexdigest()}")
