# Smacking Kraken, build 4.3 (contests by feel)

Play: open `index.html` in a browser. One file. Save key unchanged (`smackingKraken.v2`). Saves from 4.2, 4.1, 4.0 and the baseline load as they are.

## Folder
- `index.html` : build 4.3.
- `previous-versions/` : builds 4.2, 4.1 and 4.0. The baseline is `index.html` on `main` (commit 87edf47).
- `source/` : the game is the baseline plus four blocks of new code, applied in order by small patch scripts.
  1. `patch_v4.py baseline.html v4_block.js a.html`      loot swim, land level, twists, medals
  2. `patch_v41.py a.html story_block.js b.html`         story: 14 chapters, finale, shore chatter
  3. `patch_v42.py b.html king_block.js c.html`          the King: decrees, notices, sidekicks, swan boss, buzz signatures
  4. `patch_v43.py c.html contest_block.js index.html`   five contests by feel, trophy shelf, buzz dial, tuning
- `tests/` : Python Playwright + Chrome.
  - `test_v43.py` 80 checks (includes every 4.2 check). Replaces `navigator.vibrate` with a recorder to verify buzz patterns.
  - `test_v41.py` 30 story checks: run with `SK_URL=file:///.../_test.html`.
  - `test_v4.py` 44 checks for 4.0 features: run with `SK_URL=...` and `SK_STORY_OFF=1`.
  - `regress.py` 4 checks on older features.
  - Tests run on a copy of the game with one line added before `start({})`: `window.__dbg = c => eval(c);`. The playable file has no such hook.

## Where to change things
- Story lines: `STORY` in `story_block.js`. King lines: `NOTICES`, `DECREES`, `CREDIT`, `GULL`, `CRAB` in `king_block.js`.
- Contest lines and rules: `CTEXT`, `SAFES`, `GAMES` in `contest_block.js`. Buzz patterns: `SIG` in `king_block.js`.
- Difficulty: `TUNE` at the top of `contest_block.js`. The comment there gives the old, easier values.
- Player switches in the Menu: `Slow`, `Sound`, `Story` (off removes scenes, the King, decrees, contests), `Buzz` (Full, Light, Off).
- Full undo: ship any file from `previous-versions/`.

## Not changed
Netlify, the live site, GitHub `main` and the Claude preview were not touched. Nothing was deployed.
