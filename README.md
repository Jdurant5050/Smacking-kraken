# Smacking Kraken

PAIR 'O DEEZ Studio. A chill one-tap game where you are the Kraken.

## What is where

| Path | What it is |
|---|---|
| `index.html` | **The production game.** Untouched export of the live Netlify site. Tag `baseline`. |
| `src/game.html` | Game source for future releases: the same game with one settings object (`CFG`) and a lab insertion point. |
| `lab/lab.js`, `lab/lab.css` | Kraken Lab. Private development controls. Never published. |
| `tools/build.py` | Stamps out `dist/public/index.html` (no lab) and `dist/lab/index.html` (game + lab). Fails if lab text leaks into the public version. |
| `tests/run.py` | Acceptance checks in headless Chrome. |
| `docs/` | Handoff notes, test results, screenshots. |

## Commands

```
python3 tools/build.py     # build both versions
python3 tests/run.py       # run every acceptance check (needs Playwright and Chrome)
```

## Rules

- Production is `index.html` on `main`. Lab work happens on `lab/*` branches.
- The lab build saves the game under `smackingKraken.lab.v2` and its settings under `skLab.v1`. The real save key `smackingKraken.v2` is never written by lab code.
- Nothing is promoted to production without founder approval.

## Rollback

`git checkout baseline -- index.html` restores the production file. On Netlify, re-publish deploy `6b07ab51af27ebdbb46d67c0`.
