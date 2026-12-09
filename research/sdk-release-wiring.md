# giskard-hub-python: release and CI wiring (ENG-2301)

Facts only, no recommendations. Snapshot of origin/main (0316491) on 2026-12-09. Sources: files in this repo, the GitHub REST API via `gh` (read-only), and `Giskard-AI/llm-hub` / `Giskard-AI/.github` files.

## 1. Workflows in this repo (`.github/workflows/`)

| File | Trigger | Hard-coded `main` |
|---|---|---|
| `ci.yml` (lint, build, test) | `push` to `main`; every `pull_request` (any base) | `branches: [main]` (line 5). `build` job runs only on push or fork PRs |
| `zizmor.yml` | `push` to `main`; every `pull_request` | `branches: [main]` (line 5) |
| `trigger-coding-agent.yml` | `push` to `main` touching `openapi.json`; `workflow_dispatch` | `branches: [main]` (l.6); `if [ "$GH_REF_NAME" = "main" ]` diff vs `HEAD~1`, else `git fetch origin main` and diff vs `origin/main` (l.38-44); Cursor payload `"source.ref": "main"` (l.115) |
| `create-release.yml` | `workflow_dispatch` only (inputs `version`, `latest`) | none literal; uses `github.ref_name` |

No workflow is triggered by tags or by GitHub Release events.

## 2. `create-release.yml` in detail

- Runs in GitHub environment `release`. Environment deployment-branch policy is custom, with one allowed ref: `main` (so a dispatch from any other ref is refused by the environment).
- Gate steps: version regex `^[0-9]+\.[0-9]+\.[0-9]+[A-Za-z0-9.+-]*$`; actor must be a `Giskard-AI` org member.
- Token: GitHub App token via `actions/create-github-app-token` using `vars.RELEASE_APP_ID` and secret `RELEASE_APP_PRIVATE_KEY` (permission `contents: write`).
- Version is set at release time, not stored by hand: `uv version "$VERSION"` rewrites `pyproject.toml` (+ `uv.lock`), then `uv build`.
- Then: `git commit -m "v$VERSION" --allow-empty` as `BotReleaser`, `git tag v$VERSION`, `git push origin "$REF_NAME"` and `git push origin v$VERSION` using the App token. So the release commit is pushed directly to the dispatched ref (`main`) with no PR.
- Then `gh release create v$VERSION` (dist files, generated notes, `--latest` or `--latest=false`), then `uv publish --trusted-publishing always` (PyPI OIDC, `id-token: write`).
- Order matters: push + GitHub Release happen before PyPI publish.
- Evidence: tag `v3.3.0` = `fc87ccd`, author `BotReleaser`, ancestor of `origin/main` (13 commits behind main tip). Latest releases: v3.3.0 (2026-11-06), v3.2.1, v3.2.0, v3.2.0b3, v3.2.0b2.
- `bin/publish-pypi` (token-based `uv publish`, `$PYPI_TOKEN`) exists but is not referenced by any workflow.
- `pyproject.toml` on main currently shows `version = "3.3.0"`.

## 3. Bots and automation touching branches

| Actor | Branch pattern | Base | Where defined |
|---|---|---|---|
| OpenAPI spec versioning bot (`giskard-hub-python-ci-automation[bot]`, `peter-evans/create-pull-request`) | `chore/openapi-spec-versioning` | `main` (`base: main`, checkout `ref: main`) | **Not in this repo**: private `Giskard-AI/llm-hub/.github/workflows/openapi-spec-versioning.yml` (triggered on push there) |
| Cursor agent launched by `trigger-coding-agent.yml` | `cursor/update-api-<UTC timestamp>` | `source.ref: main`, `autoCreatePr: true` (PR target base is not set explicitly in the payload) | This repo (workflow) + Cursor service; secret `CURSOR_API_KEY` in environment `codegen` |
| Renovate | `renovate/lock-file-maintenance`, `renovate/github-actions-deps`, etc. | default branch (no `baseBranches` set) | `renovate.json` extends `github>Giskard-AI/.github` (`default.json`, shared policy; also sets no `baseBranches`) |
| Dependabot (security/version updates for uv) | `dependabot/uv/...` | default branch | dynamic GitHub workflow; no `.github/dependabot.yml` in repo |
| `chore/lock-update-main` | stale (last commit 2026-08-17) | n/a | no current producer found |

- Of the last 30 PRs, all have base `main`.
- Repo-level PR settings: squash and rebase allowed, merge commits disallowed, auto-merge allowed, delete-branch-on-merge on.
- Org `Giskard-AI/.github` also holds `automerge.json` (not inspected for relevance).

## 4. Rulesets and protection (all org-sourced, enforcement active, no bypass actors listed)

- Classic branch protection on `main`: none (404). Protection comes from rulesets only.
- **Main basic protection** (target `~DEFAULT_BRANCH` and `refs/heads/main`): no deletion; no non-fast-forward; linear history; PR required (1 approval, code-owner review required, squash/rebase only); required status check `GitGuardian Security Checks` (non-strict, not enforced on create).
- **zizmor Gate** (target `~DEFAULT_BRANCH`): required workflow `.github/workflows/zizmor-scan.yml` at `refs/tags/v2.4.0` from repo id 1156965581 (not this repo's own `zizmor.yml`).
- **Release tags** (target `refs/tags/v*`): blocks tag update and deletion.
- `.github/CODEOWNERS`: `* @Giskard-AI/r-d`.
- Note the ruleset conditions mix `~DEFAULT_BRANCH` (follows whichever branch is default) and a literal `refs/heads/main`. Changing the default branch would move "Main basic protection" coverage onto both, and move the zizmor Gate onto the new default only.
- Required CI jobs (`lint`, `build`, `test`) are NOT listed as required status checks in any ruleset.

## 5. Secrets and variables (names only)

- Repo-level secrets and variables: none visible (empty lists).
- Environment `release`: secret `RELEASE_APP_PRIVATE_KEY`; deployment branch policy `main`. `vars.RELEASE_APP_ID` is referenced by the workflow but no repo variable is listed (it may be an environment or org variable; not verifiable with current token, org secrets API returned 403).
- Environment `codegen`: secret `CURSOR_API_KEY`; no protection rules or branch policy.
- PyPI uses trusted publishing (OIDC), configured on the PyPI side (not visible from GitHub; not checked).

## 6. Other hard-coded `main` references (non-workflow)

- `pyproject.toml:98`: readme link rewrite to `.../giskard-hub-python/tree/main/...` (PyPI long description links).
- `src/giskard_hub/_files.py:36`: error message URL `.../tree/main#file-uploads`.
- `README.md:359,361`: links to `stainless-sdks/giskard-hub-python/tree/main/...` (different repo).
- Python `main()` function names and pydantic links are unrelated.

## 7. Current open branches/PRs
Open: #158 renovate lock maintenance, #157 `t3/eng-1988-sdk-serve-agent`, #156 `chore/openapi-spec-versioning`, all based on `main`. Remote branches also include stale `cursor/update-api-20260410-094138`, `cursor/update-api-20260917-183357`, `poc/local-scan`, `feature/*`.

## 8. Surprises / open questions (unresolved, not decided here)

1. The release workflow pushes the release commit directly to `main`, even though the main ruleset requires PRs and lists no bypass actors. The v3.3.0 commit shows it works today; why it is allowed (App identity, ruleset exemption not exposed via API, or other) was not determined.
2. The release environment's branch policy is `main`-only. Changes to the release ref need this policy updated as well as the workflow.
3. The OpenAPI-versioning bot lives in the private `llm-hub` repo with `base: main` and `ref: main` hard-coded; it is outside this repo.
4. The Cursor agent PR base is not set in the payload; it presumably follows the repo default branch or `source.ref`; not verified.
5. `~DEFAULT_BRANCH` vs literal `main` in rulesets (section 4).
6. `release` runs `git push origin "$REF_NAME"` with no check that the ref is main or that CI passed on it.
