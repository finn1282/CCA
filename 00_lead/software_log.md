# Software Log — SawitSense backend / cloud / AI (kept by the software coach, `briefs/software_coach.md`)

## Setup
- Laptop: Arch Linux; `03_software/.venv` (Python 3.14). `earthengine-api` 1.7.57 and Azure CLI installed by the stakeholder (16 Dec).
- Models (git-ignored, `03_software/models/`): M1 `m1-effb0-0.2-colab` (PROVISIONAL, D85/D89) + M3/M4 `m34-yolov8n-0.1-colab`. Never quote M1 accuracy (D51).
- Secrets: soil-node key, camera key, admin token in the stakeholder's `~/secrets.txt` (outside the repo, set to mode 600 on 16 Dec). The coach reads them only inside commands; values never printed.
- Azure: subscription "Azure for Students"; RG `sawitsense-rg`, plan `sawitsense-plan` (B1 Linux), app `sawitsense-16696` → `https://sawitsense-16696.azurewebsites.net`, region **Japan East** (D101).
- Hardware state: see `00_lead/build_log.md` and `07_verification/hardware/HW_REMAINING.md`.

## Progress (order per brief "Current order", D85–D100)
| Step | Status | Date | Evidence |
|---|---|---|---|
| S0 Local pytest + smoke | ✅ | 2026-12-16 | `915 passed, 1 skipped` (15 s); `SMOKE TEST PASSED (all assertions)` |
| EE Earth Engine M5 | ✅ | 2026-12-16 | Option B: mask covers the AOI, estate NDVI ≈ 0.75–0.85, one hazy dip (2026-09, 0.65). Option A (`EE_PROJECT=sawitsense`, default AOI 103.30/1.96, 24 months): latest month 2026-11; z: DEMO-A1 −2.81, B1 −3.74, C3 −1.69 flagged (≤ −1.5), C1 −1.1, rest > −1. Committed `3c65f16`. Drone tile is shown against DEMO-A1, which is flagged → cascade consistent |
| Package (`make_package.sh`) | ✅ | 2026-12-16 | 26 MB, both models, both satellite files, `p3-d99 (git 3c65f16)`; no .env/secrets/db in the zip |
| S1 Azure deploy | ✅ | 2026-12-16 | malaysiawest + southeastasia refused by subscription policy (allowed: japaneast, uaenorth, koreacentral, indiasouthcentral, australiaeast) → Japan East (D101). App settings per DEPLOY_AZURE §4, no LLM key. Deploy: CLI showed Kudu 504 but deployment log "Deployment successful", 0 errors. `/health` ok, cloud, `m1-effb0-0.2-colab`; `/meta` `p3-d99`, M1 PROVISIONAL; `/models` nlp `p3-d99 TEMPLATE`; `/screening` stage 1 source Sentinel-2 (EE), flagged B1, DEMO-A1, C3; no token → 403; wrong device key → 401; simulator acidic ×6 → `lime red` from seq 4; `/` 200 in 0.34 s. Dashboard with token (headless Chromium screenshot, 1600 px): CLOUD, live, chain 9 intact, summaries TEMPLATE; chips M1 PROVISIONAL, M5 REAL DATA, M6/F2 SIMULATED; brief names B1, DEMO-A1, C3; DEMO-A1 LIME flow end to end; camera empty (until S4) |
| S8 Grafilab key | ✅ (wording quality open) | 2026-12-16 | `grafilab_check.py` steps 1–2 OK (HTTP 200, 2.8 s); step 3 cut off at max_tokens 400 → D102: `SAWIT_LLM_MAX_TOKENS=1500`, `SAWIT_LLM_TIMEOUT_S=12`, model 3.6-flash. Key added by the stakeholder in the portal (slot setting not needed: one slot); took effect only after the new container came up (~1–2 min after restart). `/models` nlp `p3-d99 AI-PHRASED`, gemini/gemini-3.6-flash. Record summaries ev_000001/05/09 `llm:gemini/gemini-3.6-flash` (≈ 7 s), ev_000003 guard-rejected (question), estate brief guard-rejected (⟦F3⟧ missing) → template; 0 timeouts/errors |
| Redeploy D104 round | ✅ | 2026-12-17 | Lead: plan F1 → **B1 + Always On**; `make_package.sh` from 3bcbeb0 → 26 MB, both models, `p4-d104`, no .env/secrets/db; `az webapp deploy` (Oryx build 0 errors, finished 16:41 UTC, container recycled ~16:44). `/meta` `p4-d104`; `/models` nlp AI-PHRASED, gemini-3.6-flash, `reasoning_effort_sent` true; `/static/api.js` 200; `/` 200 0.30 s; no token → 403, `?token=` → 200; screening Sentinel-2. Headless screenshot 1920×1080: new dashboard, CLOUD Azure, LIVE, chain 9 intact, summaries AI-PHRASED. Old simulated records ev_000001–09 still in the log → §6a reset still to do. `06_presentation/config.local.js` written from `~/secrets.txt` (mode 600, git-ignored) |
| S2–S4 devices → Azure | ⏳ | | With build coach, `HW_REMAINING.md` (R-03 TDS AO fix first) |
| S5 Laptop failover drill | ⏳ | | |
| S7 Dashboard walk-through | ⏳ | | |
| S11 Demo setup + rehearsal + cost control | ⏳ | | B1 billed 16 Dec ≈ 09:10–09:56 UTC; **parked on F1 (Always On off) 16 Dec 09:56 UTC**, health OK after scale-down. Back to B1 + Always On before any device/S7/rehearsal session (DEPLOY_AZURE §10); delete RG after the presentation |
| S12 Hand to Lead | ⏳ | | |

## Open issues
- AI-PHRASED wording is clumsy ("Block DEMO-A1 has apply lime. This is with Reason: …"); facts always correct. **Stakeholder decision 16 Dec: keep the key.** Wording fix queued in `00_lead/software_change_requests.md` #1, to go to the Lead together with the S7 design wishes (D100).
- Dashboard redesign: stakeholder collects wishes during S7, one batch to the Lead after S7 (D100 freeze); Software edits once, then pytest + smoke + rebuild + redeploy.
- Browser tools: Playwright MCP timed out at session start, Chrome extension not connected; headless shell in `~/.cache/ms-playwright` works for screenshots.
- Simulated test readings (ev_000001–ev_000009 + whatever follows) are in the Azure evidence log: reset per DEPLOY_AZURE §6a before rehearsal/demo, then redo the TDS baseline.
- Doc nit (queued, change requests #4): DEPLOY_AZURE §6 `--scenario acidic --count 3` expects `lime red`, but the simulator drifts 35 %/step from pH 5.0, so lime appears at reading 4–5 → `--count 6`.
- `07_actual_build_vs_target.md` line 17 still says "Malaysia West if allowed, else Southeast Asia … not yet deployed" (stakeholder chose not to edit it on 16 Dec; D101 records the real region).
- `REHEARSAL.md` §5.6 slide pins (Malaysia West / Southeast Asia) describe the report target and stay; Q&A answer: the demo runs in Japan East because Azure for Students only allows five regions; the target design keeps Malaysia West.
- TDS AO contact (≈0.9 V floating) must be fixed before S3 (HW R-03).
- Old Kaggle token was exposed earlier: revoke it if not done (Kaggle no longer used, D70).

## Next session
- **First: scale back to B1** (`az appservice plan update -g sawitsense-rg -n sawitsense-plan --sku B1` + `az webapp config set -g sawitsense-rg -n sawitsense-16696 --always-on true`), check `/api/v1/health`.
- Without hardware: S7 dashboard walk-through on Azure with the simulator (collect design wishes into the change list); optional laptop-backup `.env`. With hardware: S2–S4 devices → Azure with the build coach (`HW_REMAINING.md`, R-03 TDS AO fix first); `secrets.h` keys = the ones in `~/secrets.txt`.

## For the Lead (session 16 Dec, software coach)
- Done: S0, Earth Engine (real Sentinel-2, flagged DEMO-A1/B1/C3), package from `3c65f16`, S1 Azure (`sawitsense-16696`, **Japan East**, D101), S8 Grafilab key live (AI-PHRASED; D102 max_tokens 1500 / timeout 12 s). Azure parked on F1.
- Decisions needing the Lead's eye: D101 (demo region ≠ report region; `07_actual_build_vs_target.md` line 17 left unedited at the stakeholder's request), D102 (two LLM defaults overridden in App Settings).
- `00_lead/software_change_requests.md`: batch for Software after S7 (NLP wording #1 needs SW Verification; #2–#4 small). Code freeze (D100) unchanged; no application code was changed this session.
- Waiting on hardware: S2–S4, S5; then S7, S11 rehearsal (evidence reset §6a first).
