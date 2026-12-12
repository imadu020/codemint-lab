# CodeMint

Free in-browser coding platform: real Python (Pyodide), JavaScript (sandboxed),
HTML/CSS (live preview) and SQL (sql.js/SQLite) runners, interactive courses,
auto-graded challenges and guided projects. No sign-up; code runs on the
visitor's device.

## Build
`python3 build.py` regenerates all pages from `data/courses.json` and
`data/challenges.json`.

## Deploy (Cloudflare Pages)
Project name: `codemint-lab` → https://codemint-lab.pages.dev
Git import: preset None, build command empty, output directory `/`.
Or direct upload of this folder.

## Notes
- Ad slots are ad-ready placeholders (`data-ad-ready`) — wire Adsterra keys
  after registering the site.
- GA-ready: add gtag.js measurement ID in `build.py` head template.
- WebMint hub card snippet: `hub-card.html` (commit to toolverse only with
  owner's folder yes).
