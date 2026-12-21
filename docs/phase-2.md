# Phase 2: GitHub statistics

## Regenerate locally

Use Python 3. `scripts/refresh_stats.py` has no third-party dependencies.

```sh
GH_READ_TOKEN=... python3 scripts/refresh_stats.py --live
```

Keep the token in the environment, outside the repository. For this machine's existing `gh` login, use:

```sh
PROFILE_USE_GH_AUTH=1 python3 scripts/refresh_stats.py --live
```

The command reads official REST and GraphQL APIs, validates the complete result, and stages both SVGs before replacement. It does not log the token or full API responses. On failed requests, rate limits, missing credentials, malformed data, or invalid SVG, it exits nonzero and preserves existing generated assets. It never has a fixture publishing mode. Tests create synthetic data in memory only.

Run tests and open the local preview:

```sh
python3 -m unittest discover -s tests -v
python3 -m http.server 8000
# open http://localhost:8000/preview/
```

## Sources and definitions

- REST `GET /users/Siddharth-Balakrishnan`: public repository count and follower count at the successful synchronization time.
- REST `GET /users/Siddharth-Balakrishnan/repos?type=owner&per_page=100&page=N`: every public owned repository page. Owned stars are the sum of `stargazers_count` for entries with `fork=false`. The pipeline verifies that the page total equals the profile's `public_repos` value before publishing. No private repository information is requested or stored.
- GraphQL `user(login).contributionsCollection(from,to)`: `contributionCalendar.weeks.contributionDays` and `totalPullRequestContributions`. The query requests no repository names or contribution details. The pull request total counts opened PR contributions recognized by GitHub within the selected interval, including work on others' public repositories when GitHub counts it.

The selected activity period is **365 UTC dates, inclusive of the synchronization date and the 364 preceding dates**. The GraphQL `from` value is 00:00 UTC on the first date; `to` is the actual UTC synchronization time. Calendar padding days outside these dates are ignored, and missing or duplicate dates cause failure. Contribution totals are the sum of the 365 validated daily counts; active days have count greater than zero. A zero-contribution day breaks a streak. Current streak ends today if today is active, otherwise it may end yesterday because today is still in progress. Longest streak is the maximum run wholly inside the selected 365 dates. Both streaks follow GitHub's calendar dates as returned by the API; the query boundaries and labels use UTC. The published SVG includes the last published sync timestamp in UTC.

If an API field needed for a valid metric is unavailable or malformed, the refresh fails and retains the last successful SVG rather than presenting a fabricated value or zero. The renderer supports `N/A` for explicitly unavailable values, but the current official API fields are required and validated. A failed refresh leaves the last published timestamp visible, so freshness can be assessed.

The rack groups dates into Sunday–Saturday weeks. Each rack has a fixed seven-unit vertical frame, but only actual dates receive server units. Racks proceed left to right across four rows. LED colours encode: idle = 0, low = 1, moderate = 2–3, high = 4–6, very high = 7 or more. Each actual unit has an SVG `<title>` with its exact date and count; visible totals and the legend do not depend on hover. A small pulsing amber light in the title area is decorative and does not represent activity. The image has a static useful state and a reduced-motion CSS rule.

## Authentication and limits

REST public endpoints can be read without authentication, but this pipeline requires an API token because GitHub GraphQL requires authentication. The local run used the already configured `gh` login; no token was copied into files. For a new environment, provide a read-only token able to query the public user contribution calendar. No private repository access is needed by the queries. A future workflow must test whether its built-in `GITHUB_TOKEN` can read the target account's calendar before requesting any separate credential. A failure to query should leave current assets intact. The public calendar may reflect GitHub's own visibility settings for private contribution counts; the script never requests private names or details.

## Preview and GitHub rendering

`preview/index.html` uses the real generated SVGs. Local Chrome captures are in `preview/screenshots/`. GitHub's SVG image pipeline may suppress CSS animation; the rack's data remains readable without animation. The 610-unit-wide, four-row rack uses larger individual units than a single 53-rack row, allowing the full 365-day record to fit on mobile without hiding days. The local preview approximates GitHub Markdown and is not a published profile-page verification.
