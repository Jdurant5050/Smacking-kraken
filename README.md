# Smacking Kraken

PAIR 'O DEEZ Studio. A chill one-tap game where you are the Kraken.

Current status, what is verified and what is pending: see `docs/STATUS.md`.

## What is where

| Path | What it is |
|---|---|
| `index.html` | **The production game.** Untouched export of the live Netlify site. |
| `src/game.html` | Game source for future releases: the same game with one settings object (`CFG`) and a lab insertion point. |
| `lab/lab.js`, `lab/lab.css` | Kraken Lab. Development controls. Not part of the public game. |
| `tools/build.py` | Stamps out `dist/public/index.html` (no lab) and `dist/lab/index.html` (game + lab). Fails if lab text leaks into the public version or if the lab wiring no longer matches the game source. |
| `tests/run.py` | Acceptance checks in headless Chrome. |
| `docs/` | Status, test results, screenshots. |

## Commands

```
python3 tools/build.py     # build both versions
python3 tests/run.py       # run every acceptance check (needs Playwright and Chrome)
```

## Rules

- Production is `index.html` on `main`. Lab work happens on `lab/*` branches.
- The lab build saves the game under `smackingKraken.lab.v2` and its settings under `skLab.v1`. The real save key `smackingKraken.v2` is never written by lab code.
- Nothing is merged, deployed or promoted to production without founder approval.
- Pushing to this repository does not deploy anything. The Netlify site is not connected to it.

## Experiment presets (SK-EXP-001)

- **A · Original Baseline · 1.00×**
- **B · Forgiving Variant · 1.25×**

## Recovery (rollback)

The recovery reference is the exact baseline commit. It does not depend on a tag.

- Baseline commit: `87edf4748930f1bcbc818802b3ef70cf08ee4e33`
- Production file SHA-256: `bd9b56f06ade39a35eafbd576550dc663b6c6d84c5c3645a6fab1b861efa84b7`

Restore the production file from the commit:

```
git checkout 87edf4748930f1bcbc818802b3ef70cf08ee4e33 -- index.html
sha256sum index.html      # must print the hash above
```

On Netlify, re-publish deploy `6b07ab51af27ebdbb46d67c0`.

A `baseline` tag is planned as a friendlier name for the same commit. Its current state is recorded in `docs/STATUS.md`. Until that file says the tag is on GitHub, use the commit id.
