# SK-EXP-001 status

Updated with Corrective Action 001 (November 26, 2026). This file separates three kinds of statement:

- **Reported**: Claude did or measured it and says so. Not yet checked by anyone else.
- **Independently verified**: ChatGPT checked it, as stated in its Corrective Action 001 handoff.
- **Pending**: not done, blocked, or waiting for a founder decision.

## Fixed reference points

| Item | Value |
|---|---|
| Production branch | `main` |
| Baseline commit | `87edf4748930f1bcbc818802b3ef70cf08ee4e33` |
| Production file SHA-256 | `bd9b56f06ade39a35eafbd576550dc663b6c6d84c5c3645a6fab1b861efa84b7` |
| Experiment branch | `lab/sk-exp-001` |
| Live Netlify deploy | `6b07ab51af27ebdbb46d67c0` (site `smacking-kraken`) |

## Independently verified (by ChatGPT, per the CA-001 handoff)

- The experiment branch was two commits ahead of `main` at commit `c1bf78b`.
- Production `index.html` is identical on both branches.
- The generated public and lab builds matched their source files at `c1bf78b`.
- The public build differs from the original only by the hit-zone setting at its original value.
- The remote `baseline` tag was missing.
- The GitHub repository was publicly visible.

## Reported (by Claude, not yet independently checked)

- Automated checks: see `docs/test-results.json` for the run time, the commit it ran on, and every result. They run in headless Chrome at phone size. **They are not a real-phone test, and ChatGPT has not rerun them.**
- Corrective Action 001 code changes on this branch: standard preset names, repeatable test course, active-versus-waiting setting feedback.
- Pushing to this repository does not trigger a Netlify deploy. Evidence: two pushes on November 26 produced no new Netlify deploy, the repo has no GitHub Actions workflows, and the live deploy was made from an uploaded zip, not from Git.
- The Netlify site serves only the game's `index.html`. Evidence: the deploy's source zip holds one file, and requests for `/dist/lab/index.html` and `/lab/lab.js` on the live deploy fail with a not-found class error.

## Pending

| Item | State |
|---|---|
| Repository visibility | **PUBLIC.** Lab source, the lab build, tests and these docs are readable by anyone. A plan to make development private is submitted for founder approval. Nothing has been changed. |
| Private development environment | The only access-controlled copy of the lab is a private Claude artifact. The label "PRIVATE LAB BUILD" and the no-index tag inside the lab build are **not** access controls. While this repository is public, the lab build is public too. |
| Baseline tag | **TAG STATUS: NOT ON GITHUB.** Claude's session is not permitted to push tags. The tag exists only in Claude's workspace copy. Recovery uses the commit id above. |
| Private preview | Still holds the earlier lab build (`c1bf78b`). Updating it counts as a redeploy and needs founder approval. |
| Real-phone test | Not done. Touch feel, sound, vibration, speed and the Claude app's viewer are untested. |
| Screen-reader test | Not done. |
| Founder A/B playtest | Not done. No preset has been chosen. |
| Merge, deploy, release | None. Not authorized. |

## Earlier statements corrected

- An earlier handoff called the repository "private". That was never checked and was wrong. It is public.
- Earlier docs told readers to roll back with `git checkout baseline`. The tag is not on GitHub, so that command only works in Claude's workspace. The README now uses the commit id.
- Presets were labelled "Original baseline" and "Forgiving variant A". They are now "A · Original Baseline · 1.00×" and "B · Forgiving Variant · 1.25×". Presets saved or exported under the old names still load.
