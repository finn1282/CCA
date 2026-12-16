# 08_design: SawitSense console redesign (D104)

**Status (16 Dec):** design and working static prototype are done and ready for Software to integrate. Direction B, "operations console" (see `DESIGN.md` §1). The prototype was checked in headless Chromium at 1280×720 and 1920×1080 with no console errors. It was also run **against a real local app** (`?live=1&api=http://127.0.0.1:8765`, scratch DB): live poll, recommendation, brief, the drone detector run and the camera result all worked. Nothing in `03_software/` was changed.

## Contents

| Path | What |
|---|---|
| `DESIGN.md` | Direction, layout per view, tokens, type, components, interaction/state rules, honesty labels, accessibility, **old → new mapping**, **API proposals** |
| `prototype/index.html`, `styles.css`, `app.js`, `api.js`, `harvester.html` | The prototype. Plain HTML/CSS/JS, no build step, no CDN or web fonts |
| `prototype/vendor/` | Copy of the already-vendored Chart.js + licence (same file as `src/static/vendor/`) |
| `prototype/fixtures/{normal,camera,lime}/*.json`, `fixtures/assets/`, `fixtures/infer~drone.json` | Real API responses from a local app run (simulator feed, TDS calibration, one review, one drone run, one camera photo, acidic readings). No secrets, no LLM key (summaries = TEMPLATE) |
| `prototype/tools/capture_fixtures.py` | Re-captures fixtures from a **local** app (refuses non-localhost) |
| `screenshots/` | `NN-<state>-<WxH>.png` at 1280×720 and 1920×1080, plus `11-harvester-mobile-390x844.png` |

Screenshots: `01-normal-estate`, `02-lime-estate`, `03-lime-decisions`, `04-camera-harvest`, `05-screening-detector`, `06-evidence-verified`, `07-offline-laptop`, `08-light-lime-estate` (light theme), `09-block-hover-ndvi` (hover card).

## Run the prototype

```bash
cd 08_design/prototype && python3 -m http.server 8790 --bind 127.0.0.1
# http://127.0.0.1:8790/index.html                  fixtures, "normal" state, prototype switcher bottom-left
#   ?state=lime | camera | offline                  start in a recorded state (offline = last data, then the link drops)
#   ?clean=1                                        hide the prototype switcher (screenshots)
#   ?theme=light                                    light theme (or the header toggle)
#   #flow-card, #cam-card, #cascade-card, #ev-card  deep links, as used by the presentation frame
#   ?live=1&api=http://127.0.0.1:8000               the same page against a LOCAL running app (CORS is open)
```

In fixture mode: **Capture** in the `normal` state brings in the recorded camera result about 2 s later. Switching `normal → lime` shows the live-update motion (new dots, map pulse, recommendation change). **Run detector** has a recorded result for D4 tile 1 only. Reviews are kept in memory.

The fixture bunch photo is a D2 FFBtest image, and the model's grade on it is shown as returned (underripe 98 %). That is the D2 domain shift D85 describes. **The demo itself still uses D1 test-split photos (D85).**

## Integration notes for Software

1. **Files replace files:** `prototype/index.html` → `src/static/index.html`, `styles.css` → `src/static/style.css` (or keep the new name and update the link), `app.js` → `src/static/app.js`, `harvester.html` → `src/static/harvester.html`, plus the **new** `src/static/api.js`. Then:
   - change the relative paths to `/static/...` (`styles.css`, `vendor/chart.umd.min.js`, `api.js`, `app.js`), and
   - add `<script>window.SAWIT_CONFIG = { live: true };</script>` before `api.js` in both HTML files (or hard-set `LIVE = true` in `api.js`).
   - Do not copy `fixtures/` or `tools/`.
2. **Only `api.js` talks to the backend.** Live mode does exactly what the old code did: `/api/v1` + `X-Admin-Token` from `?token=`, `cache: no-store`, and the same error shapes (`e.status`, `e.body`). `A.asset()` returns API image URLs unchanged in live mode. `A.link()` adds `?token=` to the audit pack, raw record and `/harvester` links, as `withTok` did.
3. **Same calls, same budget:** every endpoint and query is the one in the old `app.js` (`/latest`, `/meta`, `/models`, `/readings`, `/evidence…`, `/summary…`, `/compliance/coverage`, `/harvest/plan`, `/screening`, `/satellite`, `/drone/tiles`, `/infer/drone`, `/devices/*/commands|calibration`, `/evidence/*/review`, `/evidence/verify`). Polling intervals are unchanged (S-32). **No API change is needed.** `DESIGN.md` §10 lists optional proposals only.
4. **IDs:** all old IDs are kept (mapping table in `DESIGN.md` §8). The presentation beats (`SAWIT.DEMO_BEATS` panels `mode`, `flow-card`, `rec-card`, `cam-card`, `harvest-card`, `cascade-card`, `ev-card`) open the matching view through the `hashchange` router, so `06_presentation` needs no change. Optionally, the frame zoom (now 130 %) can drop to 100 %, because the type scales with width. Check this at rehearsal.
5. **Tests to rerun:** pytest + `smoke_test.sh` (backend untouched). SW Verification pass 10 should check that the UI labels are visible: the PROVISIONAL M1 chip, SIMULATED labels, TEMPLATE/AI-PHRASED, CLOUD vs LAPTOP, and no metric numbers. Any test that greps the old HTML text "LOCAL" must now expect "LAPTOP".
6. **Keys:** the dashboard binds no single-letter keys (arrow keys work only inside the focused block map), so the presentation's `F/O/S/U/T/B` keys are unaffected.

## Risks

| Risk | Mitigation |
|---|---|
| Dark theme washes out on the room projector | Light theme with `?theme=light` or the toggle, contrast-checked (≥ 4.8:1). Decide at rehearsal |
| `color-mix()` needs Chrome/Edge ≥ 111 or Firefox ≥ 113 | The demo laptop browser is current. Older browsers lose only the tints, and the text stays readable |
| The presentation frame (~1000 CSS px at 130 %) shows the two-column layout and may scroll | Use 100 % zoom in the frame, or keep the current scroll cues |
| Fixture-mode code left on by mistake | Live mode is selected by `SAWIT_CONFIG.live`. The prototype switcher never shows in live mode |
| Late change before the D103 cut-off | The old `src/static/` files stay in git, so revert is one `git checkout`. If integration can't be verified ≥ 1 day before rehearsal, ship the last verified build |
