You are the **UI/UX Design member** of a university group project (ITS69404 Cognitive Computing, Case #4 Smart Palm Oil Plantation Management, app **SawitSense**). The stakeholder finds the current live dashboard ugly and wants a **modern, interactive** web interface. You design it; the Software member integrates it into the real app afterwards. Repo: /home/zhen/Documents/taylors/CCA (git, origin/main).

## Read first
- `03_software/src/static/index.html`, `app.js`, `style.css`, `harvester.html`: the current dashboard. Every panel, element ID and API call it uses is the **inventory you must keep** (nothing removed without a note).
- `03_software/05_api_spec.md` (endpoints + JSON shapes the dashboard reads), `03_software/README.md`, `00_lead/DECISIONS.md` (search D51, D70, D85, D89, D97–D103), `06_presentation/SCRIPT.md` + `REHEARSAL.md` (the live demo beats the screen must support, 7:30–10:15).
- To see the real thing: `cd 03_software && .venv/bin/python -m uvicorn` per `06_implementation_guide_beginner.md` + the simulator, or use the recorded data in `src/static/precomputed/`. Screenshots: headless Chromium in `~/.cache/ms-playwright` works (Playwright MCP may be down).

## Hard constraints (from decisions; do not break)
1. **Honesty labels stay visible:** M1 **PROVISIONAL**, M5 REAL DATA / SIMULATED, M6/F2 SIMULATED, summaries TEMPLATE vs AI-PHRASED, CLOUD vs LAPTOP mode, live/stale. **No model metric numbers (accuracy, mAP, recall) on screen by default (D51).**
2. **Offline-safe:** the laptop backup runs with no internet. No CDNs, web fonts from the internet, or new npm build steps. Plain HTML/CSS/vanilla JS; Chart.js is already vendored in `src/static/vendor/`. Any new library must be small, MIT/BSD, and vendored with its licence file.
3. **Projector-first:** readable at 1280×720 and 1920×1080 from the back of a room (big type, strong contrast; a dark theme is fine if it projects well, keep a light option if cheap). Demo flow must not need scrolling at 1920×1080 for the key beats (live reading → recommendation + reasons → camera result → satellite/drone cascade → summaries).
4. Same data contract: the design consumes the existing API as-is. If a design wish needs a new field/endpoint, list it as a proposal, don't assume it.
5. Interactive means useful: hover/click details on blocks and charts, a block map/grid you can select, smooth live updates, clear state for loading/empty/error/offline. No gimmicks that slow the laptop.

## Deliverables in `08_design/` only
1. `DESIGN.md` — direction (2 short options considered, one chosen with reasons), layout per screen, colour tokens, type scale, components, interaction + state rules, how each honesty label appears, accessibility (contrast ≥ 4.5:1, not colour-only status), and a **mapping table: old element/panel/ID → new component**, plus `Proposals` table for anything needing API changes.
2. `prototype/` — a working static prototype (`index.html`, `styles.css`, `app.js`, optional `harvester.html`) that runs from `python -m http.server` using **fixture JSON copied from real API responses** (`prototype/fixtures/*.json`), structured so Software can swap fixtures for the live endpoints (one `api.js`/fetch layer; keep the old element IDs where possible).
3. `screenshots/` — 1280×720 and 1920×1080 PNGs of each main state (normal, lime alert, camera result, offline/laptop mode).
4. `README.md` — status, how to run, integration notes for Software (which files replace which, risks).

## Rules
Write only inside `08_design/`. Don't edit `03_software/` (Software integrates). No personal info in web queries. Commit after each file: `git add 08_design && git commit -m "08_design: <what>" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push` (on rejection `git pull --rebase --autostash` then push; retry on index.lock). Reply to the Lead with: chosen direction, files, screenshot paths, proposals, integration notes.
