# CA-001: development privacy plan (for founder approval)

Nothing in this plan has been done. No visibility, permission, hosting or deployment setting was changed.

## What is public right now (evidence)

| Where | What anyone can see | Evidence |
|---|---|---|
| GitHub repo `Jdurant5050/Smacking-kraken` | Everything: production game file, game source, lab source, the built lab game, tests, docs, screenshots, commit ids, the Netlify site name and deploy id | GitHub API reports `"private": false, "visibility": "public"`. 0 forks, 0 stars at the time of checking. |
| Netlify site `smacking-kraken` | The production game only (`index.html`), plus older deploy links of the same game | Deploy source zip holds one file. Requests for `/dist/lab/index.html` and `/lab/lab.js` on the live deploy fail. |
| Claude artifact "Smacking Kraken (PRIVATE LAB BUILD)" | Nothing. Owner only. | Artifact reports `read: owner`. |

**What is not in the repo:** no passwords, keys, tokens or personal data. A text search for them found only game words such as "Secret craft station".

**How serious is it:** low. The exposed material is game code and a developer tool, not credentials or player data. It still breaks the studio rule that development is private, and the lab build can be downloaded and run by anyone.

## What must become private

- `lab/`, `dist/lab/`, `tests/`, `docs/`, `src/` and the `lab/*` branches.

## What must stay public

- The production game on Netlify. It does not depend on GitHub at all.

## Option A (recommended): make this repository private

- **How:** one setting in GitHub: Settings, General, Danger Zone, Change visibility, Make private.
- **Cost:** $0. GitHub Free includes unlimited private repositories.
- **Production:** unaffected. Netlify is not connected to this repository.
- **Claude Code:** keeps working. It already works on the studio's other private repositories through the same GitHub connection.
- **ChatGPT:** will lose anonymous access. ChatGPT's GitHub connection must be given access to this repository in GitHub's repository-access page. Some users report private-repository access through that connection being unreliable, so this must be tested straight after the switch. Fallback: Claude supplies a zip or a patch file for review.
- **Limitation:** anything already copied while public cannot be recalled. With 0 forks, exposure so far is small.
- **Admin load:** one repository, one place. Lowest.

## Option B: keep this repository public for production only, add a separate private development repository

- **How:** create `smacking-kraken-dev` (private), move the lab branch there, delete the lab branch here.
- **Cost:** $0.
- **Downside:** two repositories to keep in step. A public production repo adds nothing, because the game is already public on Netlify. The deleted branch's commits can linger on GitHub by commit id for a while.
- **When it makes sense:** only if the studio later wants public source code on purpose.

## Preventing accidental experimental deployments

- Today: pushing to GitHub cannot deploy, because Netlify is not linked to the repository. Keep it unlinked.
- A production release stays a deliberate, founder-approved upload of one file.
- If Netlify is ever linked to GitHub: production branch `main` only, branch deploys off, deploy previews off or behind Netlify login.

## Founder-accessible private playtesting

- Keep using the private Claude artifact. It is owner-only and costs nothing.
- Updating it with a new lab build is a deployment decision and needs founder approval each time.

## Migration steps for Option A (after approval)

1. Founder switches the repository to private (about five taps).
2. Founder opens ChatGPT's GitHub settings and adds this repository to the allowed list.
3. ChatGPT confirms it can still read branch `lab/sk-exp-001`.
4. Claude confirms it can still push.
5. Claude updates `docs/STATUS.md` to record the verified result.
