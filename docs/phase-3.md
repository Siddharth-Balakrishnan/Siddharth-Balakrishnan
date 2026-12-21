# Phase 3: scheduled profile refresh

## Workflow

`.github/workflows/refresh-profile.yml` is named **Refresh Developer Console**. It supports manual dispatch and runs at `17 */6 * * *` UTC on the default branch. A single Ubuntu-hosted job has a 15-minute timeout, `contents: write` as its only explicit repository permission, and a repository-wide concurrency group with in-progress runs left intact. It checks out the default branch, sets up Python 3.13, runs the tests, refreshes from live REST and GraphQL data, validates both generated SVGs, and stages only `assets/generated/stats.svg` and `assets/generated/contribution-rack.svg`.

`GITHUB_TOKEN` is the checkout and push credential. The read step first uses optional `PROFILE_READ_TOKEN` from repository Actions secrets, falling back to the built-in `github.token`. The read token is only present in the API step environment. The script logs no token or raw API body. No third-party Python package is required by the refresh job.

The public profile and owned repository endpoints are readable with a repository-scoped token. GitHub documentation permits GitHub App tokens for GraphQL, but it does not establish that this workflow's installation token can read this particular user's full contribution calendar. That must be tested by a first published manual run. If it fails with authorization or incomplete calendar data, create a **read-only**, fine-grained personal access token for the account with access only to public resources and place it in the repository Actions secret `PROFILE_READ_TOKEN`. Do not grant private repository access. Test that the token can query the exact public contribution collection before broadening any permission. The repository-writing `GITHUB_TOKEN` remains separate. No token or account setting was created or changed in Phase 3.

## Publishing behavior

A SHA-256 digest covers the validated metric values, every dated contribution count, and both date boundaries. The digest is stored in a comment in each SVG. If both current assets have the same digest as the new live result, the script makes no file changes. The displayed **Last published sync** time therefore describes the snapshot when it was last written, not every successful no-change API check. A new date window changes the digest even if all visible counts happen to match, so daily period rollover is publishable metadata.

The workflow validates both SVG roots, their matching digests, and all 365 dated rack units. `git add` names exactly the two generated files. A second check rejects any other staged path. The job commits only when that staged diff is nonempty and pushes normally to the default branch. If the remote branch has advanced, the push fails; it does not pull, rebase, or force an overwrite. API, test, validation, or staging failures stop before commit. The refresh script preserves the previous valid assets on data failures.

## Publication commands

These are **future owner actions**, not actions performed in Phase 3:

```sh
# Inspect the complete worktree, then commit and push only after approval.
git status --short
python3 -m unittest discover -s tests -v
python3 scripts/validate_generated.py
# After a reviewed commit is pushed to the default branch, use the Actions UI
# to run Refresh Developer Console once with workflow_dispatch.
```

No schedule or remote workflow exists until the workflow file is published on the default branch. Once published, the schedule can be delayed or skipped by GitHub under load; manual dispatch is available.

## Post-publication verification

1. Open the first manual workflow run. Confirm tests, live read, validation, and either a two-asset-only commit or a no-change result. If the built-in token cannot read the public calendar, configure `PROFILE_READ_TOKEN` as described above and rerun. Confirm no private repository details or token values appear in logs.
2. Open the actual GitHub profile in desktop and mobile browsers. Check the header art, CAI room art, stats, rack, project links, contact links, and image alt text in both light and dark GitHub themes.
3. Observe the header cursor and server LEDs for several seconds, then test reduced-motion mode. GitHub's SVG image processing may suppress the animation or embedded PNG data even though local Chrome renders them. If SVG motion is suppressed, evaluate the kept GIF alternatives (`assets/cursor.gif`, `assets/rack-leds.gif`) or the review-only full-scene GIFs. Do not replace approved assets without a separate visual review.
4. Verify that a no-change manual run creates no commit, that a data-changing run changes only the two generated SVGs, and that the displayed time is the last published snapshot time. Review the next six-hour scheduled run.

## Local verification

```sh
python3 -m unittest discover -s tests -v
python3 scripts/validate_generated.py
python3 -m http.server 8000
# Open http://localhost:8000/preview/
```

The local browser captures under `preview/screenshots/` and animation review GIFs under `preview/animations/` are ignored by Git. Keep the source `preview/index.html`. The static artwork, optimized source PNGs, GIF alternatives, generated live SVGs, generation scripts, tests, reference, and development notes are intended to be tracked.
