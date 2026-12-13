# 03_software — README

## Build progress (D73) — resume here
Phase 1 (MVP) done; **Phase 2 in progress** (checklist below Phase 1). Order and state:
- [x] **1. S-28** ripeness inference off `db._lock` and off the event loop (`main.py` `_ripeness`); tests `tests/test_device_contract.py` (golden byte-identical device responses incl. duplicate replay, recorded before the change; soil POST < 1 s during a 2 s inference)
- [x] **2. Azure readiness** (SW-P12, S-34): `deploy/DEPLOY_AZURE.md` rewritten (B1 Linux, SQLite on /home/data, models in zip, full app-settings table incl. `SAWIT_LLM_*` TO CONFIRM, F1-scale/delete-RG cost control, laptop = offline backup, phone hotspot, CA pin sentence, device E2E checklist); `make_package.sh` packs M1 + optional M3/M4; `.env.example`; `SAWIT_PRELOAD_MODELS`; ALTERNATIVES header
- [x] **3. NLP + model cards**: `src/app/nlp.py` (stdlib OpenAI-compatible client, overall deadline in a worker thread, own lock not `db._lock`, 30/min cap, SQLite `summaries` cache, numeric/action guard with negation + spelled-out numbers, review notes excluded, template fallback); `/summary/estate` before `/summary/{id}` (S-36); `/models` cards with SW-P10 labels, metrics hidden (S-27); review stores `summary_seen` source+sha256; `ganoderma_screening` override set (S-30); M6 `output.ml.path`; `/meta` `ph_typical_top` (S-31); `evidence.verify_cached` (S-32); 05 §3.1 + §5 (provider-neutral, S-37); `tests/test_nlp.py` (fake server: success/cache, timeout, HTTP error, guard reject, unset, 12 adversarial guard cases, stalled-LLM soil latency)
- [x] **4. Dashboard decision views** (`src/static/`): D3 timeline (SVG lanes, click to pin, "follow newest") + decision flow (reading → rules → M6 path → recommendation → summary with AI-PHRASED/TEMPLATE chip, template first then LLM swap → review buttons sending summary source+hash → prev→this hash); D2 four Chart.js charts with a custom bands plugin from `/meta` (S-31: pH <4.0 red, 4.0–4.2 amber, 4.2–6.5 green, 5.5–6.5 hatched, >6.5 amber; TDS baseline ± margin), action-change markers, hollow buffered points; D8 model cards from `/models` (labels only); header chain + NLP chips; polling per S-32 (`/latest` 2 s, charts/timeline only on `evidence_count` change, coverage/chain 30 s, models 60 s). No CDN. **Visual check in a browser not done here** (no browser on this machine): open the dashboard once with the simulator running
- [x] **5. Colab M1 notebook** (paths owned here: `training/colab/m1_build_notebook.py` → `training/colab/sawitsense_m1_colab.ipynb`, `training/RUN_ON_COLAB.md`). GPU check stops the notebook if there is no GPU (D74); Drive cache + checkpoints; `train_m1.py` gains `--ckpt-dir/--resume/--version/--require-gpu/--dry-run`; Kaggle notebook rebuilt with the same script. **Not run on Colab yet** (stakeholder step C1). Validated statically (cells compile, embedded script identical, dry run on D2) + a tiny CPU checkpoint/resume smoke run (D75, 6 images/class, 2 epochs, outputs discarded)
- [x] **6. 07 updated** (hosting deploy-ready not deployed, Colab M1 written not run, NLP built but Grafilab not connected, dashboard phase-1 views built vs phase-2 planned, Q&A made conditional, metrics row per S-27)

**Phase 1 complete.** M3/M4 notebook + `drone.py` written by the parallel instance (`training/colab/RUN_M34_ON_COLAB.md`, not run yet).

Phase 2:
- [x] **P2-1. Drone wiring** (`main.py`, per RUN_M34 wiring note 1–5): `GET /drone/tiles` (read rule S-08); `POST /infer/drone` (admin token, plain `def` in the thread pool, JSON `{"tile"}` validated against `drone.py`'s whitelist → 400 bad name / 404 not bundled, `image/jpeg` ≤ 5 MB → 400/413, other types 415; inference outside `db._lock`; `ganoderma_screening` evidence only when `available`, else **503** with the `not_yet_available` body); review overrides `confirm_suspect|dismiss` tested; `/models` M3/M4 cards from `drone.model_info()` (metrics only with `include_metrics` AND `serving_path_verified`, S-27); `/screening` adds `stage3_ground.basis` (stage 3 ranks the pre-computed `screening.json`) + `stage2_drone.latest_live` (S-36(3)); NLP template for drone records; latency test (soil POST < 1 s during a 2 s drone inference). Drone tests moved `03_software/tests/` → `src/tests/`, so the usual `pytest -q` collects them: **116 pass**
- [x] **P2-2. Dashboard panels** (`src/static/index.html`, `app.js`, `style.css`; vendored Chart.js only): one light high-contrast theme for projectors (17 px base, 21 px headings, 26–34 px KPIs; green = ok, amber = watch, red = act now, purple = SIMULATED/AI-phrased, blue = rule/knowledge-based, grey = not available). **D0** header model chips with status labels from `/models` + mode/connection/chain/NLP pills. **D1** SVG 3×3 block map, layers soil action / NDVI z / ripe + crew / drone suspects / MSPO (per-block coverage fetched only when that layer is chosen), click = filter evidence, MSPO, crew, ground list; pulse on a new non-ok decision. **D4** canvas image with CAM overlay crossfade (opacity slider; uses the two halves of the existing heat-map PNG, no backend change), class bars, M2 advice (RULE-BASED), last-8 capture strip (amber border = needs a grader), M1 label from `/models` (PROVISIONAL). **D5** z-score bar chart with dashed −1.5 cut line (SIMULATED label until GEE), NDVI series when `/satellite` has months, tile picker → `POST /infer/drone` → boxes drawn on canvas, two sliders (palm confidence = M4 count, Ganoderma threshold = M3 suspects) re-filter client-side, "NOT AVAILABLE"/"ILLUSTRATIVE" labels; stage 3 ranked list with priority bars and the S-36 basis sentence. **D6** horizontal stacked bars (assigned / still needed harvester-days, ⚠ bunches at risk), crew slider (debounced). **D7** last-12 chain links (green, red from the first broken record), Verify, evidence table filter by kind + block, MSPO coverage bars, audit-pack link. **D9** estate brief (template first, AI-phrased swap) + selected-decision summary mirrored from D3; D3 flow shows drone records. Calibration moved to a collapsed Setup card with the device list. Polling as S-32 (/latest 2 s; coverage, crew plan, estate brief 30 s; models 60 s; cascade/tiles once and after a detector run). Quick headless sanity screenshot (Playwright's chromium headless shell, simulator data): page renders, no layout breakage; drone stage shows "not yet available" because no M3/M4 model exists yet. 116 pytest pass, device golden test unchanged
- [x] **PASS_D70_P1 fixes (14 Dec):** M-1 guard (sentence-wide negation, `?`/bare "No", over-/under-ripe normalised, "not ripe", soil actions checked for ripeness, invented IDs rejected, estate block↔action pairs, synonyms dolomite/NPK/urea…, twice/dozen/quarter); M-2 review facts = decision/original/override/target only, block ID pattern-checked; M-3 `/models` test with notebook-shaped meta (already fixed by 21af38a); m-2 in-flight thread guard; m-3 follow-newest = template only; m-4 tmp cleanup; m-5 `--fail` + browser-download hints (D1/D2/D4 403) + D4 sha256; m-6 `test_n`. m-1 (real-uvicorn latency test) **deferred**. **148 pytest pass**
- [~] **P2-3 (partly done 14 Dec).** Done: smoke test extended to `/models`, `/summary/*`, `/drone/tiles`, `/infer/drone` (**32/32 PASS** with the real M1 + M3/M4 models, `src/tests/smoke_output.txt`); 05 API spec drone rows + `SAWIT_DRONE_*`. **Left:** 06 run guide (tests now in `src/tests/`, drone endpoints), DEPLOY_AZURE app-settings table `SAWIT_DRONE_*`, 07 rows (D0–D9 built, drone model trained), RUN_M34/RUN_ON_COLAB 403 notes. Original item: Extend `smoke_test.sh`/`tests/smoke_e2e.py` to `/models`, `/summary/*`, `/drone/tiles`, `/infer/drone` (503 path without a model); update 06 run guide (drone endpoints, tests moved to `src/tests/`), `deploy/` docs (`SAWIT_DRONE_MODEL`, `SAWIT_DRONE_THREADS`, M3/M4 files in the zip), 05 API spec (provider-neutral), 07 rows for what is now built (D0–D9 built; drone wired, model not trained)
- [ ] **P2-4.** Visual check: start the app with the simulator, take screenshots with the headless shell at `~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell --no-sandbox --window-size=1600,3600 --virtual-time-budget=8000 --screenshot=…`, check a 1280×720 projector width too, test a drone run with a synthetic model (see `src/tests/test_drone.py::make_model`), save ≤ 2 screenshots < 300 KB under `docs/screenshots/` (the full-page PNG is ~650 KB, so crop or use a smaller window)

Parallel instance (Lead, D73) owns only: `training/colab/m34_*`, `src/app/drone.py`, `src/tests/test_drone*.py`.

## Status (13 Dec 2026)
| Milestone | State |
|---|---|
| Plan (SW-P1…P8) | All accepted (D24–D29) |
| M1 milestone: backend + simulator + rules + dashboard | **Done.** INTERFACES **v0.2.6** implemented. 35/35 pytest pass (team run 23 Nov). Asserted smoke test passes (`src/tests/smoke_output.txt`) |
| HW verification pass 1 defects (D-04, D-12) | **Fixed** (b3cb4fe) with tests |
| SW verification pass 1 defects (S-01…S-15) | **Fixed** (9bd2e04), see table below |
| M2 milestone: M1 ripeness model | **Provisional model trained on CPU** (D2-only, see Training results). The full D1→D2 run is the stakeholder's Kaggle step (D31) |
| Design docs 01–05 | **Done** (D32 applied). M1 numbers filled in 03 §9 |
| Run guides (D31) | `training/RUN_ON_KAGGLE.md`, `deploy/DEPLOY_AZURE.md` + `deploy/ALTERNATIVES.md`, `gee/RUN_EARTH_ENGINE.md` |
| 06 implementation guide, 07 build-vs-target | Done |
| D69: 07 target ingestion | **Done.** `07_actual_build_vs_target.md` now maps the device rows to the D57 target (Event Grid MQTT broker, certificate-based client registration, no IoT Hub/DPS). Report-facing 01–05 were already D57-consistent; PLAN.md's original IoT Hub/DPS wording is annotated as superseded |
| D70: presentation build | SW-P9–P13 accepted (D72). **Phase 1 (MVP) code done** (D73, checklist above): 59 pytest pass (my suite; excludes the parallel instance's drone tests), smoke test passes. Not yet deployed or trained (stakeholder steps C1, C3, C5). Phase 2 not started |

## Inputs used
`00_lead/SPEC.md`, `PROJECT_PLAN.md`, `DECISIONS.md` (D1–D70), `INTERFACES.md` v0.2.6, assignment PDF pp.5–8, `01_research/00`–`08`, `sources.md`, `07_verification/hardware/PASS_1_REPORT.md`, `07_verification/software/PASS_1_REPORT.md`.

## Outputs
| Path | Content |
|---|---|
| `PLAN.md` | Approach, models M1–M7, tasks, ideas, conflicts, proposals (SW-P1–P8 ruled; SW-P9–P13 pending); §7 D70 build plan |
| `01_solution_overview.md` | Name (SawitSense), problems → functions, users, user stories — report-facing |
| `02_architecture.md` | Adapted Fig. 4 layers, components, data flow, demo sequence, deployment + PDPA residency, explainability per model — report-facing |
| `03_ai_models.md` | M1–M7 + NLP: inputs, algorithm vs alternatives, data, metrics, explainability, MLOps; measured results — report-facing |
| `04_cloud_design.md` | Why Azure, services per layer, residency, cost drivers (as risk), ERP integration, short/medium/long roadmap, prioritised risks — report-facing |
| `05_api_spec.md` | API v0.2.6 (devices, dashboard, evidence, config) |
| `06_implementation_guide_beginner.md` | Install, run, connect devices, calibrate, train, deploy, demo-day checklist |
| `07_actual_build_vs_target.md` | **Internal**: demo component → production Azure equivalent (D57 target; D70 planned rows marked); Q&A lines |
| `src/app/` | FastAPI backend: `main.py` (endpoints), `rules.py`, `recommender.py` (rules + M6), `evidence.py` (hash chain, audit pack), `compliance.py` (M7, MS 2530 clauses), `inference.py` (M1 ONNX + CAM, M2), `analytics.py` (allocation, cascade), `db.py`, `config.py` |
| `src/static/` | Dashboard (`index.html`, `app.js`, `style.css`, vendored Chart.js + licence), `harvester.html`, `precomputed/estate_blocks.json` (SIMULATED) |
| `src/simulator.py` | Soil-node simulator (stdlib), 7 scenarios + cycle, optional camera image |
| `src/smoke_test.sh` + `src/tests/smoke_e2e.py` | Asserted end-to-end smoke test (own server, temp DB, port 8791) |
| `src/tests/test_api.py` | 35 tests (rules, contract, auth, calibration, commands, evidence tamper, v0.2.2/0.2.3, defects) |
| `training/ripeness/train_m1.py` | M1 training (CPU or GPU; provisional D2-only mode), ONNX export + parity check |
| `training/ripeness/m1_metrics_provisional.json`, `m1_ripeness_provisional.json` | Metrics + metadata of the provisional model (weights are git-ignored) |
| `training/kaggle/` | `sawitsense_m1.ipynb` + `kernel-metadata.json` (built by `build_notebook.py`) |
| `training/fertiliser/train_m6.py`, `metrics_m6.json` | M6 SIMULATED dataset + tree → `src/app/assets/m6_tree.json` |
| `training/estate/make_demo_estate.py` | SIMULATED estate (productivity by palm age from AHMAD2020) |
| `gee/ndvi_estate.py`, `gee/ndvi_estate_codeeditor.js` | M5 Sentinel-2 NDVI anomaly pre-compute (stakeholder runs) |
| `deploy/make_package.sh` | Builds the App Service zip |
| `scripts/fetch_d2_github.py` | D2 download from the GitHub mirror (optional per-class cap) |

## How to run (local)
```bash
cd 03_software && python -m venv .venv && .venv/bin/pip install -r src/requirements.txt
cd src && ../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000     # dashboard: http://localhost:8000
../.venv/bin/python simulator.py --scenario cycle --interval 2              # second terminal
../.venv/bin/python -m pytest -q && PY=../.venv/bin/python ./smoke_test.sh
```
`pytest -q` (from `src/`) runs every suite, including the drone tests (`tests/test_drone*.py`, moved from `03_software/tests/` in Phase 2) and the frozen device contract (`tests/test_device_contract.py`).

**Device keys (S-02).** Each device has **one** key, which it uses for both the cloud and the laptop. Locally, the demo keys (`soilnode-01:demo-soil-key`, `cam-01:demo-cam-key`, `sim-01:demo-sim-key`) are active unless `SAWIT_DEVICE_KEYS` is set. If the firmware carries the real cloud keys, export the **same** `SAWIT_DEVICE_KEYS` before starting the laptop backend, or the LAN fallback answers 401. In cloud mode (`SAWIT_MODE=cloud`), the demo keys are disabled and `SAWIT_ADMIN_TOKEN` is required for dashboard reads and writes.

**One backend at a time (D39).** The laptop and the cloud keep separate databases and command queues.

## Smoke test result
Latest run (`src/tests/smoke_output.txt`): **all assertions pass.**
- Health.
- Calibration from the latest reading.
- dry → irrigate/MOIST_LOW/red, wet → drain/MOIST_HIGH/amber, acidic → lime/PH_LIME/red.
- low_nutrient → fertilise/TDS_LOW/amber (simulated), over_fertilised → skip_fertiliser/TDS_HIGH/amber (simulated).
- Null pH → `OK (partial)/no pH reading`.
- Idempotent repeat of (device_id, seq).
- Calibration GET as the device; command delivered once.
- Ripeness inference (or 503 when no model is loaded).
- Evidence chain verified; audit pack has the head hash and clauses.
- Harvest plan, cascade, and dashboard assets all return 200.

## Training results
- **M6 (SIMULATED data):** hold-out accuracy against noisy labels **0.88**. Per class: irrigate F1 0.94, drain 0.92, lime 0.88, skip 0.88, ok 0.87, fertilise 0.82, watch 0.58. See `training/fertiliser/metrics_m6.json`.
- **M1 provisional (CPU, D2-only), serving-path figure:** accuracy **0.91**, macro-F1 0.92 on the D2 test set (n = 81). Recall: unripe 0.78, ripe 1.00, overripe 1.00.
  - Measured through the exported ONNX and the API's own preprocessing (S-16). Training, evaluation and serving now share `src/app/preprocess.py`, so the training-path figure is the same.
  - 8 D2 test images that duplicate D2-train photos (dHash ≤ 6) were removed first (S-17). The list is in `training/ripeness/m1_metrics_provisional.json` (`d2_test_duplicates_removed`). The Kaggle notebook runs the same dedupe on the full D2.
  - Trained on a D2-train subset, because D1 downloads at a few KB/s from this machine. **No underripe class in D2.** The figure is a same-country sanity check.
  - The final model (D1 → D2 cross-country) comes from the stakeholder's Kaggle run.
  - Earlier figures are superseded: 0.93 included duplicates, and the old serving path gave 0.90.

## Verification defect log (Software-owned)
| ID | Fix |
|---|---|
| D-04 / D-16 | `/latest` = most recently captured non-buffered reading (v0.2.6); chart ordered by `captured_at` |
| D-12 | Demo keys disabled in cloud mode; admin token mandatory (fail closed) |
| S-01 | Dashboard `get()` sends `X-Admin-Token` |
| S-02 | Documented here, in 06 §4.3, DEPLOY_AZURE §7 and ALTERNATIVES |
| S-03 | `ts` validated as ISO-8601 with a timezone, normalised to UTC `…Z`; unparseable or > 24 h in the future → null (warning logged) |
| S-04 | `override_action` validated against the soil action vocabulary or the ripeness classes, depending on the record kind |
| S-05 | "One backend at a time" rule in 06, DEPLOY_AZURE, ALTERNATIVES |
| S-06 | Repeat `(device_id, seq)` with identical sensor values → original response, `duplicate: true`, no new evidence. **Deviation, flagged for the Lead:** if the same seq arrives with *different* values (device restarted and seq reset), it is stored as new rather than silenced, and a warning is logged. This is not a DB unique constraint |
| S-07 | Pending captures are coalesced; commands expire after 60 s |
| S-08 | In cloud mode all reads except `/health` need the admin token (header or `?token=`). The dashboard and harvester view pass it on. Image/heat-map paths stay unauthenticated (documented) |
| S-09 | Smoke test asserts every result; exits non-zero on failure |
| S-10 | Audit pack prints the chain head hash as an external anchor |
| S-11 | Footer: "Contains modified Copernicus Sentinel data (2024–2026), processed in Google Earth Engine" |
| S-13 | Cascade retries until loaded; harvester page handles offline; EC tile label depends on `ec_derived` |
| S-14 | Chart.js MIT banner restored + `vendor/LICENSE-chartjs.txt` |
| S-15 | Image-cache names use md5 (stable across runs) |
| S-16 | Shared preprocessing module (`src/app/preprocess.py`) used by training/eval and the API; `train_m1.py` also evaluates the exported ONNX through the serving path and reports `serving_path` metrics |
| S-17 | `train_m1.py` drops D2 test images with a dHash ≤ 6 twin in D2-train and logs them (8 found locally, including all 6 from the pass-2 list); same code in the Kaggle notebook |
| S-18 | Model ships inside the deploy zip; Blob optional; SAS note: user-delegation SAS ≤ 6 days |
| S-19 | `journal_mode=DELETE` in cloud mode (WAL locally); test added |
| S-20 | Startup command inline (`python -m uvicorn … --workers 1`); expected log line documented |
| S-21 | 05 §3 header ("read: open locally, admin token in cloud mode"); `SAWIT_MODEL_URL`/`_META_URL` documented |
| S-22 | 02 §4 demo sequence and 03 §9 results moved to 07 §5–6; "cheapest" replaced by a capability reason; 03 §9 is now an evaluation plan |
| S-23 | `simulator.py --image` downsizes to ≤ 1600 px; guides say to print only non-duplicate FFBtest images |
| S-24 | GEE grid is 3×3 with estate IDs (DEMO-A1 … C3); demo estate extended to 9 blocks |
| S-25 | Windows note in the Earth Engine guide |
| S-12 | Hardware-owned (firmware LOCAL rounding). No backend change needed |

## Interface changes requested
No device-facing change (firmware frozen at 0.2.6, D61). Proposed for D70: **dashboard-only** endpoints `/models`, `/summary/{id}`, `/summary/estate`, `/drone/tiles`, `/infer/drone` (SW-P9, pending). v0.2.6 implemented. Backend-only additions so far:
- `ALL_OK` rule ID.
- `received_at`, `captured_at` and `duplicate` in the POST response.
- `cal_id` in the calibration body.
- `coalesced` on command POST.

## Assumptions
- Harvest round default 10 days (AHMAD2020; MPOB-NEWS2020).
- Harvester productivity by palm age, derived from team figures (AHMAD2020).
- Crew of 30 and the 8-block demo estate are SIMULATED.
- Neighbour-spread scale of 36 m, about 4 rows (KHOO2023).

## Open issues for Lead
1. **D1 not downloadable here** (Mendeley S3 at a few KB/s). The provisional M1 is D2-only. The final M1 depends on the stakeholder's Kaggle run, which is ready to go.
3. M3/M4 (drone YOLO) not trained yet. D70 puts it in scope via Colab (PLAN §7.2); until then the cascade's stage 2 shows "not yet available".
6. **Rulings needed for D70:** SW-P9 (dashboard-only endpoints; does INTERFACES.md record them?), SW-P10 (status labels / which metrics may be shown), SW-P11 (NLP guard rails, LLM text outside the hash chain), SW-P12 (B1 + SQLite on `/home`, Azure primary, supersedes D39 laptop-primary in SW docs), SW-P13 (software-coach sequence: Colab, Grafilab, Azure primary — Lead edits `briefs/software_coach.md`).
7. **Grafilab base URL and model ID: TO CONFIRM** from the stakeholder's Grafilab console (the docs site could not be fetched). The key goes only into App Settings / local `.env`.
8. D4 Mendeley file URLs and the Ultralytics version to pin: TO CONFIRM on the first Colab run.
4. Satellite panel shows a labelled SIMULATED placeholder until the stakeholder runs `gee/ndvi_estate.py`.
5. Brief item 4 (student build and cost table in 04) conflicts with D23. Resolved by moving that content to 07 and `deploy/`, and keeping enterprise cost drivers as risk only in 04.

## Research requests
- R1: answered (wave 2).

## New sources used
None beyond `01_research/sources.md`. Keys used in 01–05 include AZ-*, MPC-S2, MPOCC-P31, MAYER-PDPA2025, AHMAD2020, MPOB-NEWS2020, COOPER2011, HASSAN2026, TTS-AZURE, ANZUM2022, MPOB-APPS2025.
