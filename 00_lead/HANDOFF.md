# Handoff Plan — read this to take over the project

**Last updated:** 2026-12-17 (D104 round verified; redeploy + end-to-end test tonight)

## 1. What this project is
ITS69404 Cognitive Computing group assignment (30%), Case #4 Smart Palm Oil Plantation Management.
Deliverables: Markdown report (Parts 1–3 + progress report), interactive presentation + script (15 min, 5 speakers), small hardware demo (ESP32 soil node + ESP32-CAM on a potted plant), technical summary. Deadline **15 Dec 2026 00:00**.

## 2. Where everything is
| Path | What |
|---|---|
| `initial_plan.md` | Original stakeholder brief (unchanged) |
| `CCA Group Assignment.pdf` | Assignment brief and rubric (the target) |
| `components.md` | Hardware already owned |
| `00_lead/SPEC.md` | **Source of truth** — requirements, rubric, scope, confirmed facts |
| `00_lead/DECISIONS.md` | All stakeholder/lead decisions |
| `00_lead/INTERFACES.md` | HW↔SW data contract |
| `00_lead/PROJECT_PLAN.md` | Team, phases, gates, working rules |
| `00_lead/PROJECT_OVERVIEW.md` | Live status + rubric tracker + risks |
| `00_lead/briefs/` | Exact prompts for each team member (to relaunch subagents in a new session) |
| `0X_<team>/README.md` | Each team's status, inputs, outputs, open issues |

## 3. How to continue
1. Read `PROJECT_OVERVIEW.md` to see the current phase and anything blocked.
2. Read `SPEC.md` + `DECISIONS.md`.
3. Open the README of the team in the current phase; its "Status" and "Open issues" say exactly what's left.
4. Continue that phase following `PROJECT_PLAN.md` working rules (commit + push after every step).
4a. Check each team's `PLAN.md` Proposals table for rows with no Lead ruling — rule on them first (see PROJECT_PLAN.md "Team plans & change proposals").
5. When a phase finishes, run the Lead checklist in `PROJECT_PLAN.md`, update OVERVIEW, SPEC §8 and this file.

**Subagents do not survive the session that launched them.** A new session must relaunch members using the saved prompts in `00_lead/briefs/` (see `briefs/README.md`); each member resumes from its folder's README/PLAN. Any member that was mid-task when the old session ended has at most one unpushed file lost.

If using Claude Code: start a session in this repo and say *"You are the project lead. Read 00_lead/HANDOFF.md and continue from the current phase."*

## 4. Current state (2026-12-12) — team work complete; stakeholder building hardware
**2026-12-12 update (D60–D62):** board variant confirmed (30-pin DevKit V1, 2 × 400-point breadboards), 3D viewer `02_hardware/sim3d/` + Wokwi `02_hardware/wokwi/` built and verified (PASS_D60), stakeholder build (D63/D64): both sketches compile and run; soil steps 1–7 pass; moisture + pH calibrated; camera `[cam] ok`; next = WiFi/backend, TDS baseline, demo run, remaining B-tests — progress in `00_lead/build_log.md`, coached via `briefs/build_coach.md`; backend/cloud/AI setup coached via `briefs/software_coach.md` (log `00_lead/software_log.md`, D65).

Decisions through **D71**; **2026-12-13:** D67/D68 report wording applied + checked (D69); D70 demo-build scope (visual dashboard hub, Colab M1 + M3/M4, Grafilab NLP, Azure-only + laptop backup) planned in `03_software/PLAN.md` §7; **build on hold until the stakeholder says go (D71)** — then launch the Software member (`briefs/software.md`, PLAN §7.5 B-tasks), then SW Verification, then the software coach for deploy. SW Verification plan review `07_verification/software/PASS_D70_PLAN.md` (5826d00): 0 blockers, 3 majors S-27 (no metric numbers on screen by default, D51), S-28 (drone/LLM work off the DB lock / device path), S-29 (re-estimate ~30–38 h; MVP = Azure + devices end-to-end first, Colab M1 in parallel, M3/M4 last) + 9 minors; rule SW-P9…P13 with these when the build starts. **Grafilab docs are blocked on the campus network** (Taylor's web filter, "Newly Observed Domain"; also TLS inspection): stakeholder reads them on a phone hotspot or pastes base URL + model ID; Azure calls it server-side so the demo is unaffected; devices on the phone hotspot on the day. INTERFACES **v0.2.6**; no members running.
| Deliverable | Status | Location |
|---|---|---|
| Report | ✅ **DONE — submitted (D83)**; stakeholder formats the front matter on their side | `05_report/REPORT_FINAL.docx` |
| Presentation | ✅ Built + audit fixes (12:30 talk, 5 speakers, Q&A bank, drills) | `06_presentation/` (index.html, SCRIPT.md, REHEARSAL.md) |
| Technical summary | ✅ Current to D57 | `04_technical/TECHNICAL_SUMMARY.md` |
| Software | ✅ 35/35 tests; SW verification pass 3 clean | `03_software/` |
| Hardware | ✅ fw 0.2.6 compiled + running on real boards (D64); bench B-01/02/05/07/10 pass; D-13…D-18 retest + remaining B-tests after WiFi/backend | `02_hardware/` |
| Research | ✅ 119 sources | `01_research/` |


### 2026-12-17 — D104 ROUND CLOSED, READY TO REDEPLOY — RESUME HERE
Decisions through **D116** (v2 dashboard live on Azure, D116; private deck artifact D115). Fix + redesign round done and verified (passes 10a/10b/10c, 0 open defects): NLP wording `p4-d104` (change list #1–#4, reasoning_effort minimal), new dashboard from `08_design/` integrated into `03_software/src/static/`, pytest **1016 / 1 skip**. Presentation re-split for **4 speakers** (D109/D111, lecturer confirmed) + animation; `DASHBOARD_URL` = Azure. **No rehearsal**: stakeholder tests end to end tonight (D111).
- **Tonight (stakeholder):** Azure B1 + Always On (DEPLOY_AZURE §10) → `bash deploy/make_package.sh` (must say `p4-d104`) → `az webapp deploy` → `/meta` p4-d104 → dashboard `?token=` → §6a evidence reset → devices (HW R-03 TDS AO first) → TDS baseline → full deck run with `config.local.js` token; laptop backup `.env` already has key + D102 values. Fill `[Member 1]…[Member 4]`, `[GroupNo]` in 06_presentation. Delete the resource group after the presentation.

### 2026-12-16 — COACHING: AZURE + EE + LLM KEY DONE — RESUME HERE
Decisions through **D103**. Software coach (`00_lead/software_log.md`): S0 pytest 915/1 skip + smoke ✅; Earth Engine real Sentinel-2 (flags DEMO-A1, B1, C3; `3c65f16`) ✅; package `p3-d99` ✅; **Azure `sawitsense-16696` in Japan East** (D101, student subscription only allows 5 regions) ✅; Grafilab key live, AI-PHRASED, `max_tokens` 1500 / timeout 12 s in App Settings (D102) ✅. **Azure is parked on F1**: scale back to B1 + Always On before any device / S7 / rehearsal session (software_log "Next session"). Hardware unchanged since 12 Dec (`build_log.md`): WiFi/backend, TDS AO fix (HW R-03), B-tests, demo run all still open.
- **Next (no hardware needed):** software coach S7 dashboard walk-through on Azure with the simulator; stakeholder adds design wishes as #5 in `00_lead/software_change_requests.md`, then brings the list to the Lead. #1–#4 pre-ruled in D103 (one batch after S7, #1 needs SW Verification, cut-off rule).
- **Next (with hardware):** build coach + software coach together: R-03 TDS AO solder → S2–S4 devices → Azure → TDS baseline → S5 laptop failover (`.env` with the D102 values) → evidence reset §6a → S11 rehearsal. Delete the resource group after the presentation.
- Still open from earlier: revoke the old Kaggle token; buy 220–330 Ω LEDs; record core/library versions.

### 2026-12-15 — CODE CLEARED, HANDOVER TO COACHES — RESUME HERE
Decisions through **D100**. SW Verification passes 5–9 (D96–D100): LLM summaries now placeholder-locked (D97/D98: facts as ⟦Fn⟧ tokens in template order, 30 audited connectives, any failure → template); **Azure yes, Earth Engine yes, `SAWIT_LLM_API_KEY` yes only after rebuild (`make_package.sh`) + redeploy from HEAD and `/meta` shows `p3-d99`** (the local `deploy/sawitsense.zip` is stale). pytest **915 pass, 1 skip**. EE fixes: `system:time_start` kept, oil-palm map `v1_2` (Descals et al. 2024). Known minors accepted (D100): P9-m-1 ellipsis, P9-m-2 "Note:" lead-in; ~27 % of good LLM rewordings fall back to the template (safe). **Code freeze** except demo blockers. Tidy-ups all done (07 doc, README, round_days, presentation issues 1–4, tech-summary keys, H60-15 → viewer republished). HW: `07_verification/hardware/HW_REMAINING.md` 24 open items (buy 220–330 Ω resistors, borrow multimeter + USB meter, solder TDS AO). Artifacts (private): 3D viewer https://claude.ai/artifact/VSnWrvNkehvfUjRVjXFggf, presentation https://claude.ai/artifact/F181txgoetkXvfDgUBKyX4, dashboard snapshot https://claude.ai/artifact/BPkee9evAZj6tufoZDfs6j (pre-D97 snapshot).
- **Next:** stakeholder works with the **software coach** (`briefs/software_coach.md` "Current order": S0 → EE → package → Azure → key → devices → failover → rehearsal) and the **build coach** (`briefs/build_coach.md` + HW_REMAINING). Coaches are interactive: run them in a chat with the stakeholder.

### 2026-12-14 late — PAUSED (stakeholder usage limit) — RESUME HERE
Decisions through **D94**. Report DONE + submitted, Report member retired (D83/D91). Software: 342 pytest pass, allowlist NLP guard, Grafilab `gemini/gemini-3.6-flash` default (key-only, D87/D88), M1 PROVISIONAL + D1 test photos (D85/D89), presentation + tech summary + HW demo plan aligned (D89/D90). Artifacts (private): 3D viewer https://claude.ai/artifact/VSnWrvNkehvfUjRVjXFggf, presentation reference https://claude.ai/artifact/F181txgoetkXvfDgUBKyX4, dashboard snapshot (read-only, recorded simulator run) https://claude.ai/artifact/BPkee9evAZj6tufoZDfs6j.
- **Interrupted:** SW Verification pass 5 (`PASS_D70_P5.md` not written; untracked `07_verification/software/tests/p5_guard_adv5.py` is its in-progress script) — relaunch with the D94 pass-5 prompt (recheck P4 fixes, ~30 new adversarial cases, P4-m-1 transport, **D93 Earth Engine static check** with a synthetic satellite.json, verdicts a/b/c). HW Verification: TEST_PLAN aligned (d34a0e5) + PASS_D60 pass 3 (217136a, H60-11 closed, new minor H60-15 viewer demo table); **`HW_REMAINING.md` not yet written** — relaunch to finish it.
- **Stakeholder may already:** deploy to Azure (DEPLOY_AZURE §1–7) and hook up devices (pass 4 verdict: ready). **Do NOT add `SAWIT_LLM_API_KEY` until pass 5 says yes.** Earth Engine run (D93) with the software coach after pass 5 (needs EE Cloud project ID).
- **Then:** software coach (`briefs/software_coach.md`: Azure, Grafilab check + key, Earth Engine, devices, laptop backup drill) and build coach (`briefs/build_coach.md` + HW_REMAINING: WiFi→Azure, TDS AO fix + baseline, PLAIN-cup check B-19, camera on D1 print, remaining B-tests, versions, 220–330 Ω LEDs, timed demo). Small tidy-ups open: `07_actual_build_vs_target.md` header/Q&A, 03_software README test count, `estate_blocks.json` round_days note, presentation README issues 1/3/4, tech-summary source keys STAR2020/AWS2026B/AWS-CLARIFY-AVAIL, H60-15.

### 2026-12-14 (D83): report submitted and closed — software build continues (P2-3 → P2-4 → Phase 3 SW Verification → software coach)

### 2026-12-14 session (paused at the stakeholder's request) — earlier notes
- **Report (D81/D82, 14 Dec):** final = `05_report/REPORT_FINAL.docx` (stripped copy, committed). Compliance audits `07_verification/compliance/FINAL_DOCX_CHECK.md` + `FINAL_REFS.md`. Report member edited the full private copy → `~/ITS69404_GroupNo.docx` (13 section refs renumbered to Word's auto-numbering, Chong/Ramendran/The Star 2020 British spelling + working URLs, The Star 2020 kept instead of Jelani, Appendix B→A). **Next:** stakeholder sends the new stripped file → replace `REPORT_FINAL.docx`; stakeholder still to do in Word: update TOC (F9), body font 12 pt, progress report appendix, cover rows, remaining should-fixes in the two audits, export PDF ITS69404+GroupNo.
- Done: PASS_D70_P1 M-1/M-2/M-3 + m-2…m-6 fixed (148 pytest pass); notebooks rebuilt with 403 browser hints + D4 sha256; smoke test covers D70 endpoints (32/32 with real models); 05 API spec drone rows. Details: `03_software/README.md` Build progress.
- **Next:** rest of P2-3 (06 guide, DEPLOY_AZURE `SAWIT_DRONE_*`, 07 rows, RUN_* 403 notes) → P2-4 visual check → Phase 3 SW Verification (recheck M-1…m-6, finish PASS_D70_P1 §6) → software coach (Azure). m-1 deferred.

### D70 build status (2026-12-13, session wrap-up)
Decisions through **D75**. SW-P9…P13 accepted (D72). Build started (D73); no full training on the laptop, Colab T4 only, tiny smoke tests OK (D74/D75).
- **Phase 1 done** (12e08e7…55c1298): S-28 lock fix + golden device-contract test, Azure B1 deploy guide, NLP client (`src/app/nlp.py`, `SAWIT_LLM_*`, template fallback), `/models`, `/summary/*`, dashboard D2/D3/D8, Colab M1 notebook `03_software/training/colab/sawitsense_m1_colab.ipynb` (guide `training/RUN_ON_COLAB.md`).
- **M3/M4 done** (dcbc560…3dce013): `src/app/drone.py`, notebook `training/colab/m34_drone_yolo.ipynb` (guide `RUN_M34_ON_COLAB.md`, incl. wiring note), tests.
- **Phase 2 steps 1–2 done** (21af38a drone wiring + `/infer/drone`, `/drone/tiles`, review overrides, latency test; 1898c34 panels D0/D1/D4–D7/D9, projector theme). 116/116 tests; device golden test passes. **Remaining:** P2-3 (smoke for new endpoints; docs 05/06/07/deploy incl. `SAWIT_DRONE_*`; README status row) and P2-4 (visual check at 1280×720, small screenshots) — see the "Build progress (D73)" checklist in `03_software/README.md`.
- **FIRST when resuming (before dropping Colab outputs into models/):** fix SW Verification `07_verification/software/PASS_D70_P1.md` (5743a43) majors — **M-1** summary guard misses negation/over-ripe/invented IDs (cases in its §5), **M-2** review notes reach the LLM prompt (S-33/D72), **M-3** `/models` 500 with the notebook's `m34_drone.json` (licence dict, version/dataset keys; 21af38a may have changed this — re-check) — plus minors m-1…m-6; then finish its "not yet checked" list in a Phase 3 pass.
- **D1 + D4 download:** M1 notebook also fails (D1 from Mendeley saved the 403 HTML as d1.zip → checksum assert; no `--fail`, m-5); workaround: browser download from https://data.mendeley.com/datasets/424y96m6sw/1 → `MyDrive/sawitsense/data/d1.zip`. D4: Mendeley's `file_downloaded` URL returns **HTTP 403 to curl** (bot protection; fails in Colab with exit 22). Workaround in use: stakeholder downloads the zip in a browser from https://data.mendeley.com/datasets/s23jvbpnr3/2 and puts it at `MyDrive/sawitsense/data/d4.zip` (notebook step 4 copies it). Size 1,119,535,606 B, sha256 650c5f62ccd96c19844ad65367e349cce4753d345a27bbf78a26cb248e3fbe11. On resume: make the notebook say this on 403 and check the sha256; update RUN_M34_ON_COLAB.md.
- **Colab runs DONE (2026-12-14):** M1 `m1-effb0-0.2-colab` and M3/M4 `m34-yolov8n-0.1-colab` trained on T4. ONNX + json live in `03_software/models/` (git-ignored by design, on the stakeholder's disk only; ship in the deploy zip). Committed: `training/ripeness/m1_metrics_colab.json`, `training/ganoderma/m34_metrics_colab.json`, `src/static/precomputed/screening.json`, `drone/` tiles + `tiles.json`. Internal test only (D51, do not quote on screen): M1 D1 test acc 0.917 (n 707), but **D2 Malaysia zero-shot 0.365 (ripe recall 0.05; ripe mostly predicted underripe)**, so expect a domain-shift problem in the camera demo and keep the honest label. M3/M4 test mAP50 0.864, Ganoderma recall 0.85 (52/61). `03_software/m34_outputs.zip` left untracked. **Next session: start the build resume** = fix PASS_D70_P1 M-1/M-2/M-3 (M-3 against the real `models/m34_drone.json`) + D4/D1 403 notebook messages, finish Phase 2 (P2-3, P2-4), Phase 3 SW Verification, then software coach (Azure).
- **Stakeholder now:** runs both notebooks on Colab T4 (M1 ≈ 45–75 min; M3/M4 ≈ 1–1.5 h); sends the M3/M4 cell-5 output (D4 annotation format / split) for a check; brings back `m1` outputs + `m34_outputs.zip` and metrics. Still to supply: Grafilab base URL + model ID + key (campus network blocks grafilab.ai — use a hotspot), Azure device keys/admin token.
- **After results:** commit model json/metrics (ONNX per .gitignore/deploy rules), Phase 2 finish → Phase 3 SW Verification → presentation + technical summary D70 updates (not yet done) → software coach (`briefs/software_coach.md` S0–S12) for Azure deploy.

**Stakeholder to-dos (in order):**
1. **Report:** fill Appendix A contributions; add the cover page, TOC and declaration forms; export Figure 1 (Mermaid) as an image; format (TNR 12, 1.5 spacing, justified).
2. **Presentation:**
   - Open `06_presentation` via `python -m http.server 8080` and run the visual checklist in REHEARSAL.md §5.
   - Set `config.js` (DASHBOARD_URL, RESTART_CMD, CAMERA_CMD).
   - Prepare the FFB photo.
   - Fill the contribution lines; run the Q&A cross-training drill (§6).
3. **Software:**
   - Regenerate the Kaggle token, then follow `03_software/training/RUN_ON_KAGGLE.md`.
   - Run `gee/RUN_EARTH_ENGINE.md`.
   - Deploy with `deploy/DEPLOY_AZURE.md`, or use the laptop as primary (D39).
4. **Hardware:**
   - Buy the demo items.
   - First compile per `02_hardware/06_assembly_guide_beginner.md` §3.1.
   - Run bench tests B-01… (B-01 pH voltage first).
5. **Verification (after steps 3–4):** HW verification pass 3 (compile logs + bench results), SW verification pass 4 (Kaggle model, Azure URL, satellite.json). Relaunch from `00_lead/briefs/`.

**Relaunch:** subagents don't survive sessions; relaunch from `00_lead/briefs/` with the resume preamble.

## 5. Phase log
| Date | Event |
|---|---|
| 2026-12-17 | D104 round verified (10a/b/c), new dashboard, 4-speaker deck; ready to redeploy (D112) |
| 2026-12-16 | Software coach: EE real data, Azure (Japan East, D101), LLM key live (D102); Lead review D103 |
| 2026-11-23 | SW verif pass 1 (D39), report outline approved (D40); wrap-up requested by stakeholder |
| 2026-11-23 | HW verification pass 1 (D33), report Part 1 gate (D34), research wave 3 (101 sources) |
| 2026-11-23 | Research wave 2 (D32), SW smoke test, verification + report started; all paused at usage limit |
| 2026-11-23 | HW/SW plans ruled, INTERFACES v0.2, Step 2 + research wave 2 started |
| 2026-11-23 | Research gate passed; D14–D22; Hardware + Software launched (PLAN step) |
| 2026-11-23 | Member briefs saved to `00_lead/briefs/` for cross-session relaunch |
| 2026-11-23 | Team PLAN.md + proposal/ruling process added (D13) |
| 2026-11-23 | Baseline research must finish before other teams start (D12) |
| 2026-11-23 | Switched to parallel pipeline + on-demand research + citations in every section (D10, D11) |
| 2026-11-23 | Brief saved, assignment read, stakeholder Q&A done (D1–D9), Phase 0 files pushed |
