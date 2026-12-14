# 03_software — README

## Build progress (D73) — resume here
Phase 1 (MVP) done; **Phase 2 complete (14 Dec 2026)**, checklist below Phase 1. **SW-P14 ruled D85 (14 Dec):** D1 test-split photos for the camera demo (open issue 9). Phase 3 verification passes 3 and 4 done and fixed (D90, D94). Pass 5 done (D96) and its findings fixed (below). **425 pytest pass, 1 skipped (opt-in live test); smoke PASSED.** **Now: SW Verification pass 6 rechecks the P5 fixes; the Grafilab key stays out of Azure until pass 6 says yes (D96).** Azure deploy (C5) may go ahead now; Earth Engine M5 run (D93) is unblocked (run it before `make_package.sh`). Order and state:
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
- [x] **P2-3 (14 Dec).** Smoke test extended to `/models`, `/summary/*`, `/drone/tiles`, `/infer/drone` (with the real M1 + M3/M4 models; `src/tests/smoke_output.txt`); 05 API spec drone rows (`SAWIT_DRONE_META` row removed: it was never read, the drone JSON is always the model's name with `.json`; the dead `config.DRONE_META_PATH` was deleted). 06 run guide: tests in `src/tests/` (one `pytest -q`), the D70 dashboard endpoints table + curl checks (`/infer/drone` = admin action), where the Colab models go in `models/`, drone troubleshooting rows. `deploy/DEPLOY_AZURE.md`: `SAWIT_DRONE_THREADS`, `SAWIT_DRONE_MODEL`, `SAWIT_MODEL` rows + appsettings command; M3/M4 files in the zip (`make_package.sh` checked: zip 26 MB with both models + 5 drone tiles). `SAWIT_PRELOAD_MODELS=1` now also preloads M3/M4 (`main.py` lifespan). 07: D0–D9 built, M1 and M3/M4 trained on Colab T4 with internal metrics (§6, not on screen), drone endpoint wired, Grafilab not connected, deploy-ready not deployed, D4 data row, shipped-M1 D2 caveat. `training/RUN_ON_COLAB.md` + `training/colab/RUN_M34_ON_COLAB.md`: run status + 403 browser-download notes quoting what the notebooks print (`MyDrive/sawitsense/data/d1.zip` / `d4.zip`, D4 1,119,535,606 B, sha256 `650c5f62…3fbe11`)
- [x] **P2-4 (14 Dec). Visual check** with the Playwright chromium headless shell (`--screenshot`, 1600 px full page and 1280×720 projector width), simulator `cycle` + one D2 photo, **real** M3/M4 model (drone run on `d4-test-01`: 5 palms, 1 suspect, ~110 ms). The CLI shell cannot click, so the detector run was shown from a throw-away copy of `src/` in the scratchpad with one auto-click line appended to `app.js` (not committed). Found and fixed: (1) drone panel still said "model has not been trained yet (Colab run pending)" with a loaded model → now a "pick a tile" prompt, and a neutral "no model loaded" text otherwise; (2) suspect score labels on the boxes were ~8 px → scaled to the display (16 px); (3) ground-check list said "No palms above the threshold" although the tile has 2 survey-recorded cases → explains that (`/screening` `stage2_drone.survey_cases`); (4) evidence table clipped the MSPO column at 1280 px → kind/MSPO cells wrap; (5) plurals ("1 Ganoderma suspects", "1 records"); (6) z-score cut-line label overlapped the dashed line; (7) brief card stretched to the map height (empty white box) → `align-self: start`. No metric numbers on screen by default (S-27): only per-prediction confidences, latency, and the collapsed model-card details. Screenshots: `docs/screenshots/dashboard_1280x720.png` (53 KB), `docs/screenshots/drone_cascade_1280.png` (159 KB). **Finding for the Lead:** the shipped M1 grades a ripe D2 Malaysian photo *underripe 95 %* (see Open issue 9, SW-P14). All processes started for the check were stopped. **148 pytest pass; smoke test all assertions pass (31 checks)**
- [x] **PASS_D70_P3 fixes (D86, 14 Dec):** P3-M-2 `/meta`, `/screening`, `/drone/tiles` carry no metric numbers (recursive metric-key strip; screening drops `stage2_drone.metrics`; `/models` gate unchanged) + test over 11 read endpoints (90a1c9d). P3-M-1 conservative guard: negation/deferral/hedge token anywhere unless the template itself uses it, near-class ripeness ("almost/too/overly … ripe"), ripeness spoil words, drone "none/healthy/infected/fell", crew/chain/model-agreement reversals, a reading's value after its name, case-insensitive IDs incl. `ev_…`/`EV-…`/`MOIST_LOW2`/`DEMO-B`, "thirty-one" = 31; verifier's 65 cases in `test_nlp.py` (all expected rejects rejected; "Do not forget to irrigate" deliberately rejected) + own cases; all real templates pass their own guard; review template "a person overrode" (cd48abf). P3-m-1 estate facts drop non-pattern block IDs; P3-m-2 no record count in estate facts, guard-rejection cache, dashboard asks the LLM only when the brief's facts change (11a8f9f). P3-m-3 `tests/test_live_latency.py` real uvicorn, opt-in `SAWIT_LIVE_TESTS=1` (soil median 7 ms during 2 s inference + stalled LLM) (0fcd14e). P3-m-4 metrics gate tolerates a missing `test_n`, `models/README.md` notes the pre-m-6 shipped meta (4c053cc). P3-m-5 05/07/RUN_M34 drift (0b60dae). P3-m-7 pinned `requirements.txt` (f02b181). m-6 closed by D85. **253 pytest pass + 1 opt-in skip; smoke 31/31 PASS**
- [x] **D87/D88 Grafilab (14 Dec):** `nlp.py` defaults `SAWIT_LLM_BASE_URL=https://llm.grafilab.ai/v1`, `SAWIT_LLM_MODEL=gemini/gemini-3.6-flash`, enabled as soon as `SAWIT_LLM_API_KEY` is set (template-only without it); body `{model, messages, temperature 0.2, top_p 0.95, max_tokens 400, stream false}` (temperature/top_p via env; 400 tokens leaves room for Gemini reasoning); 401/403/404 → template with the error code; 429 = out of balance → no retry, 10-min back-off, chip "TEMPLATE (LLM credits)"; 500 → one retry inside the deadline unless `x-should-retry: false`; empty/`reasoning_content`-only replies → template; X-Request-Id logged, never the key; NLP card/chip show the model ID (38435fc). `src/tools/grafilab_check.py` (stdlib; lists model IDs, one tiny completion, status/X-Request-Id/latency; tested against a local fake only) (41fc25b). Docs: `.env.example`, DEPLOY_AZURE §4/§4a/§4b (key = the only step; portal path; hotspot; IP allowlist; currency), 05 §5, 06 §8, 07 NLP row (1cf6d89). **Not run against the real API (no key).**
- [x] **D89 (14 Dec):** M1 card/camera chip **PROVISIONAL** by default via `SAWIT_M1_LABEL` (code, not the git-ignored JSON) (3a42854); DEPLOY_AZURE §6a manual evidence-log reset (SSH/Kudu → move `/home/data/sawitsense.db*`, images, heatmaps → restart → verify; no reset endpoint) (04211db); decision-flow strip wraps, drone cascade 806 px tall at 1920×1080 (tile with boxes + ground-check list on one screen), 1280×720 unchanged in structure, no horizontal overflow (headless-shell check). **267 pytest pass + 1 opt-in skip; smoke PASSED**
- [x] **PASS_D70_P4 fixes (D92, 14 Dec):** P4-M-1 summary guard is now an **allowlist** on top of the earlier layers: NFKC + apostrophe/quote/dash folding, any non-ASCII letter → template; every content word must come from the template, the fact values or `nlp.SAFE_WORDS` (25 reviewed connective/presentational words) plus a few words derived from the facts (`<`/`>` in the reason → below/above…, irrigate → dry, drain → wet, `~` → about); "harvest" is the ripeness action (only when the M2 advice says Harvest, with the advice's own timing); drone quantifiers vs the suspect count; no estate "all blocks". Verifier's 24 P4 replies 24/24 rejected, 10/10 good phrasings pass, P1 16/16 + P3 42/42 expected rejects rejected; every app template passes (verifier sweep 214/214; own test over 600+ facts of every kind/action + API-built records) (78ffa60). P4-m-1 no redirects, https-only base (http only localhost), `User-Agent: SawitSense/0.2.6`, 403 without `billing_currency_unset` → `http_403`, same in `grafilab_check.py` (+ step-2 network error caught) (e184563). P4-m-2 empty env value = unset (`config.env`), `.env.example` device-keys line commented out (9f47d38). P4-m-3 `/meta` `ripeness_model.provisional`/`status` = effective M1 label, same helper as `/models` (7690c22). P4-m-4 DEPLOY_AZURE §4 order (f20e05d). **342 pytest pass + 1 opt-in skip; live 3/3; smoke PASSED.** Next: SW Verification pass 5 before the key
- [x] **PASS_D70_P5 fixes (D96, 14 Dec):** P5-B-1 `gee/ndvi_estate.py` NDVI mapper (`make_ndvi`) and the Code Editor script keep `system:time_start` (`copyProperties` + `ee.Image` cast), so the per-month `filterDate` finds images; unit test with a fake `ee` (models EE's property loss in band math; no EE install/login) `src/tests/test_gee_ndvi.py` (f0a4a47). P5-M-1 **slot/role binding** guard layer (`nlp._slot_checks`): every number is bound to the quantity/unit next to it (suspects, palms, crew, bunches, days, rounds, a reading's name before or after it, threshold/baseline, confidence, % / ppm) and must equal that quantity's value; the value sets come from the structured facts plus the same binder over the fact strings, so templates agree with themselves; ripeness/drone/estate numbers must be bound; unripe/underripe "ready" only after not/nearly, ripeness negation only on "ready", "shorter" only on the round; "no" only in "no action", ok/fine/within only on ok facts (or "would be OK if"); the model disagrees and a person checks; estate block IDs bound to the nearest role phrase (crew shortage / satellite flag / soil action). P5-m-1 direction words only next to a reading, number or threshold. P5-m-2 any Unicode Cf character → template. `than` added to SAFE_WORDS (the 13th good phrasing's over-reject). Verifier's 47 P5 replies 47/47 rejected, 13/13 good + 2/2 format pass, P4 24/24 + 10/10, P3 64/65 (D90 case), 214 + 615 templates pass; the 47 + 13 cases are in `test_nlp.py` (53cc6b6). P5-m-3 M5 card/z-chart: "z-score against the block's own NDVI history" (55e410b). P5-m-4 DEPLOY_AZURE §5 + RUN_EARTH_ENGINE §5: Earth Engine before `make_package.sh`, else rebuild + redeploy; restart the backend, reload is not enough (ff12a00). P5-m-5 mask moved to `BIOPAMA/GlobalOilPalm/v1_2` after checking the public catalogue page: same `classification` band at 10 m, 1 industrial / 2 smallholder as in v1, only "other" changed (3 → 0), so the mask is now classes 1–2 (`gte(1).And(lte(2))`, right under either coding) (ceea0bc). Verifier scripts: `p5_gee_static` 20/20, `p5_transport` 39/39, `p5_sat_cdp` REAL DATA. **425 pytest pass + 1 opt-in skip; smoke PASSED.** Next: SW Verification pass 6
Parallel instance (Lead, D73) owns only: `training/colab/m34_*`, `src/app/drone.py`, `src/tests/test_drone*.py`.

## Status (14 Dec 2026, after D96)
| Milestone | State |
|---|---|
| Plan (SW-P1…P8) | All accepted (D24–D29) |
| M1 milestone: backend + simulator + rules + dashboard | **Done.** INTERFACES **v0.2.6** implemented. 35/35 pytest pass (team run 23 Nov). Asserted smoke test passes (`src/tests/smoke_output.txt`) |
| HW verification pass 1 defects (D-04, D-12) | **Fixed** (b3cb4fe) with tests |
| SW verification pass 1 defects (S-01…S-15) | **Fixed** (9bd2e04), see table below |
| M2 milestone: M1 ripeness model | **Done on Colab T4** (`m1-effb0-0.2-colab`, D70); kept as shipped and labelled PROVISIONAL (D85/D89). The earlier CPU D2-only model is superseded |
| Design docs 01–05 | **Done** (D32 applied). M1 numbers filled in 03 §9 |
| Run guides (D31) | `training/RUN_ON_KAGGLE.md`, `deploy/DEPLOY_AZURE.md` + `deploy/ALTERNATIVES.md`, `gee/RUN_EARTH_ENGINE.md` |
| 06 implementation guide, 07 build-vs-target | Done |
| D69: 07 target ingestion | **Done.** `07_actual_build_vs_target.md` now maps the device rows to the D57 target (Event Grid MQTT broker, certificate-based client registration, no IoT Hub/DPS). Report-facing 01–05 were already D57-consistent; PLAN.md's original IoT Hub/DPS wording is annotated as superseded |
| D70: presentation build | SW-P9–P13 accepted (D72). **Phases 1 and 2 done** (D73, checklist above); PASS_D70_P1/P3/P4/P5 findings fixed (D86, D90, D94, D96). **425 pytest pass, 1 skipped** (after the P5 fixes); smoke test passes (real M1 + M3/M4). M1 and M3/M4 trained on Colab T4; M1 shown PROVISIONAL (D89), camera demo on D1 test-split photos (D85). Grafilab wired (`gemini/gemini-3.6-flash`), key not yet added (C3); allowlist guard (D92) + slot/role binding (D96). Azure B1 deploy-ready, not yet deployed (C5); laptop = offline backup. Earth Engine M5 in scope (D93), not yet run (P5-B-1 fixed). Next: SW Verification pass 6 |

## Inputs used
`00_lead/SPEC.md`, `PROJECT_PLAN.md`, `DECISIONS.md` (D1–D96), `INTERFACES.md` v0.2.6, assignment PDF pp.5–8, `01_research/00`–`08`, `sources.md`, `07_verification/hardware/PASS_1_REPORT.md`, `07_verification/software/PASS_1_REPORT.md`.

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
| `docs/screenshots/` | P2-4 visual check: projector view 1280×720 and the drone cascade panel |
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
- Crew of 30 and the 9-block demo estate are SIMULATED.
- Neighbour-spread scale of 36 m, about 4 rows (KHOO2023).

## Open issues for Lead
1. ~~D1 not downloadable here~~ Resolved: M1 trained on Colab (`m1-effb0-0.2-colab`).
3. ~~M3/M4 not trained~~ Resolved: `m34-yolov8n-0.1-colab` trained on Colab and wired (P2-1).
9. ~~SW-P14: shipped M1 grades Malaysian (D2) photos poorly~~ **Resolved by D85 (option b, stakeholder):** M1 `m1-effb0-0.2-colab` kept (no Colab re-run); the camera beat and the camera-offline fallback use D1 held-out test-split photos. New `training/ripeness/d1_test_photos.py` rebuilds train_m1's split (seed 42, 70/15/15) from d1.zip and lists/copies only test photos, checking the per-class counts against `m1_metrics_colab.json` (test `src/tests/test_d1_test_photos.py`); 06 §9, §3 step 6, RUN_ON_KAGGLE step 4 and 07 updated. D2 domain-shift caveat kept in 07 (D51).
10. PASS_D70_P1 m-1 (real-uvicorn latency test) still deferred; SW Verification may want it in Phase 3.
11. `deploy/sawitsense.zip` was rebuilt locally (git-ignored) for the zip check; rebuild it again right before deploying.
6. **Rulings needed for D70:** SW-P9 (dashboard-only endpoints; does INTERFACES.md record them?), SW-P10 (status labels / which metrics may be shown), SW-P11 (NLP guard rails, LLM text outside the hash chain), SW-P12 (B1 + SQLite on `/home`, Azure primary, supersedes D39 laptop-primary in SW docs), SW-P13 (software-coach sequence: Colab, Grafilab, Azure primary — Lead edits `briefs/software_coach.md`).
7. ~~Grafilab base URL and model ID~~ **resolved by D87/D88**: defaults in code (`https://llm.grafilab.ai/v1`, `gemini/gemini-3.6-flash`). Remaining stakeholder step: add `SAWIT_LLM_API_KEY` in App Settings after `src/tools/grafilab_check.py` passes on a hotspot. Not tested against the real API (no key here).
8. D4 Mendeley file URLs and the Ultralytics version to pin: TO CONFIRM on the first Colab run.
4. Satellite panel shows a labelled SIMULATED placeholder until the stakeholder runs `gee/ndvi_estate.py`.
12. `01_research/sources.md` [GEE-OILPALM] cites the v1 dataset (2019 map, deprecated in the EE catalogue). The scripts now use `BIOPAMA/GlobalOilPalm/v1_2` (D96, P5-m-5); the Lead may want the source entry updated to the v1.2 catalogue page. The dashboard footer credit (Descals et al., CC BY 4.0) is unchanged.
5. Brief item 4 (student build and cost table in 04) conflicts with D23. Resolved by moving that content to 07 and `deploy/`, and keeping enterprise cost drivers as risk only in 04.

## Research requests
- R1: answered (wave 2).

## New sources used
None beyond `01_research/sources.md`. Keys used in 01–05 include AZ-*, MPC-S2, MPOCC-P31, MAYER-PDPA2025, AHMAD2020, MPOB-NEWS2020, COOPER2011, HASSAN2026, TTS-AZURE, ANZUM2022, MPOB-APPS2025.
