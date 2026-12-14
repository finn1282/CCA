# 06 — Rehearsal: run-of-show, setup, fallback drill

> Links: `02_hardware/05_demo_plan.md` (§4 setup timeline, §6 pre-show checklist), `07_verification/software/TEST_PLAN.md` §H (R-01…R-14), `SCRIPT.md`.

## 1. Run-of-show (15:00 slot)
| Clock | Scene | Speaker | Operator ([Member 3]) |
|---|---|---|---|
| 0:00 | 1 Hook | [Member 1] | Presentation full screen (F11); presenter window on laptop screen |
| 0:35 | 2 Case | [Member 1] | — |
| 1:35 | 3 Problems | [Member 2] | — |
| 3:10 | 4 Why cognitive | [Member 2] | — |
| 4:05 | 5 SawitSense | [Member 3] | — |
| 4:45 | 6 Architecture | [Member 3] | — |
| 6:00 | 7 Integration, roadmap, risks | [Member 4] | Click risk chips if asked |
| 7:30 | 8 **Live demo** (8 beats) | [Member 5] + [Member 3]; [Member 4] at the cups | Advance beats; map layer NDVI → Soil action; Capture + heat-map slider; crew 30→20; pick the D4 tile + Run detector; Verify chain + audit pack; call fallbacks. M4 rinses the probes and holds the PLAIN cup |
| 10:15 | 9 Novelty (tamper) | [Member 5] | Click Tamper, then Undo |
| 11:20 | 10 Extension | [Member 4] | — |
| 12:05 | 11 Close | [Member 1] | — |
| 12:30 | Q&A | all | Leave "Questions?" on screen; B blacks out |
| 15:00 | End | | Stop servers (R-14) |
**Checkpoints:** start of demo ≤ 7:45, end of demo ≤ 10:30, "Questions?" ≤ 12:45. If you're late at the demo, use the X-08 rules in SCRIPT.md (scene 8): skip the PLAIN cup beat if past 8:35 after the water beat, skip the crew beat if past 9:15 after the camera beat, no live detector run if past 9:50; hard stop 10:15.

## 2. Hosting: Azure primary, laptop offline backup (D70d; one backend at a time, D39 S-05)
- **Primary = the Azure App Service URL.** Set `DASHBOARD_URL` in `config.js` to `https://<app-name>.azurewebsites.net` (from `03_software/deploy/DEPLOY_AZURE.md`). The admin token goes in `06_presentation/config.local.js` (git-ignored): `window.SAWIT_LOCAL = { token: "…" };`. Never commit it.
- **Backup = the laptop.** `FALLBACK_URL` = `http://localhost:8000`. It runs the same code and models with the **same `SAWIT_DEVICE_KEYS`** (S-02), as a standby only; nobody opens its dashboard unless the operator presses **F**.
- **Network:** both devices **and the presentation laptop** join the **phone hotspot** we control (no venue Wi-Fi: client isolation, captive portals and TLS inspection on the campus network, HANDOFF). Devices: `API_BASE` = Azure URL, `API_BASE_LOCAL` = the laptop's IP on the hotspot (DEPLOY_AZURE §7).
- If Azure or the hotspot's internet fails on stage, the devices switch to the laptop by themselves (INTERFACES v0.2.2; OLED shows LAN/LOCAL). The operator presses **F**, and the rail label changes from "PRIMARY (Azure)" to "BACKUP (laptop)". The two backends keep **separate evidence logs**: after F, the chain on screen is the laptop's.
- **Grafilab (summaries):** if the LLM is connected on Azure, the summaries chip reads AI-PHRASED; otherwise it reads **TEMPLATE**. Both are fine. Never claim AI phrasing on stage if the chip says TEMPLATE (Q&A line in SCRIPT.md). The laptop backup shows TEMPLATE unless it has the key in `03_software/.env`.

## 3. Setup checklist (presentation laptop)
| T− | Task | ✓ |
|---|---|---|
| Day before | Full rehearsal on the same phone hotspot, power and projector, **against the Azure URL**. Run TEST_PLAN §H R-01…R-13, the DEPLOY_AZURE §7 end-to-end checklist and this file's §4 drill (incl. the laptop failover), and practise the Azure evidence-log reset (`03_software/deploy/DEPLOY_AZURE.md` §6a) once. Time the whole talk with the presenter window | ☐ |
| Day before | Azure: plan back on **B1** with Always On (DEPLOY_AZURE §10 if it was scaled to F1), `SAWIT_PRELOAD_MODELS=1`. Set `DASHBOARD_URL` in `config.js` to the Azure URL and the token in `config.local.js` | ☐ |
| Day before | Chrome: zoom 100 %, notifications off, bookmarks bar hidden; laptop sleep/power saving off | ☐ |
| Day before | Save the original D1 test-split file that was printed for the A5 FFB print, and already checked through camera → `/infer` (`03_software/06_implementation_guide_beginner.md` §9, `training/ripeness/d1_test_photos.py`; D85), on the laptop as the prepared image for `CAMERA_CMD`. Not a phone photo of the print; fill the real paths in `config.js` (`RESTART_CMD`, `CAMERA_CMD`) | ☐ |
| 45 min | **Clean Azure evidence log (D89):** devices and simulator **off**; DEPLOY_AZURE §6a (`az webapp ssh` or Kudu → in `/home/data` move `sawitsense.db*`, `images`, `heatmaps` to `old-<time>/` → `az webapp restart` → `/api/v1/evidence/verify` shows `"checked":0`). Then re-run the TDS calibration (06 §5): the baseline lives in the same database | ☐ |
| 30 min | Laptop and both devices on the **phone hotspot**. Open the Azure dashboard once (`https://<app-name>.azurewebsites.net/?token=…`): health green, mode pill CLOUD, model chips loaded (M1 **PROVISIONAL**; M3, M4 REAL DATA; M2 RULE-BASED; M5, M6, F2 SIMULATED; M7 KNOWLEDGE-BASED; NLP TEMPLATE or AI-PHRASED). Note which one the summaries chip shows and tell [Member 5]. If M1 says REAL DATA, `SAWIT_M1_LABEL` is set in App Settings: remove it (D89) | ☐ |
| 30 min | Start the standby laptop backup: `cd 03_software/src && ../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000` with the same `SAWIT_DEVICE_KEYS` as Azure; check `http://localhost:8000/api/v1/health` | ☐ |
| 30 min | Laptop backup: fresh demo DB (R-13: new `SAWIT_RUNTIME_DIR`). Azure (after the §6a reset): 3 warm-up readings from the soil node, one Capture and one drone **Run detector** (first calls load the models); then Verify is green | ☐ |
| 20 min | Start the presentation server: `cd 06_presentation && python -m http.server 8080`; open `http://localhost:8080/` in Chrome | ☐ |
| 15 min | Hardware table per demo plan §4 (probes in REFERENCE, PLAIN cup ready, pot dry, **D1 test-split FFB print**, CAM framing). The NUTRIENT cup is not used in the D70 demo | ☐ |
| 10 min | Press `8` → demo scene: health light **green**, rail shows "PRIMARY (Azure)", beat 1 shows the header chips and estate map; step through the 8 beats once (each scrolls to its panel). Set the drone tile picker to the D4 tile used at rehearsal. Then `Home` to go back to scene 1 | ☐ |
| 10 min | Press `P` → presenter window opens; drag it to the laptop screen; Chrome full screen (F11) on the projector | ☐ |
| 5 min | Projector check: text readable from the back row. In a bright room press `T` for the daylight theme | ☐ |
| 2 min | Press `Z` (or "Restart clock") just before starting. The talk clock otherwise starts on the first Next | ☐ |

**Keys:** → / Space / PageDown next · ← / PageUp back · `1`–`9`, `0` (scene 10), `-` (scene 11) jump · `Home`/`End` · `P` presenter · `T` theme · `B` or `.` black screen · `Z` restart talk clock · demo only: `F` `O` `S` `Shift+S` `U` · novelty: `R` reset chain.
**Frame layout (1920×1080):** the dashboard is zoomed 130 % in the frame, so it shows two columns (about 1,000 CSS px wide). In beat 2 the decision-flow strip now **wraps** onto a second row (Software, D89/D90), so summary, review and hash are visible without sideways scrolling; scroll down a little if the second row is below the frame edge. In beat 7 the frame is still below the dashboard's 1,100 px breakpoint, so the cascade stays one column: scroll down from the satellite bars to the drone boxes and the ground-check list. Practise this at rehearsal.
**Focus:** after clicking inside the dashboard (map layer, Capture, heat-map slider, crew, tile picker, Run detector, Verify), keys go to the dashboard. An orange hint appears; click the beat rail on the left to give control back to the slides. The clicker also works from the presenter window.

## 4. Fallback drill (practise each one at least once)
| Failure | Signal | Operator action | Presenter keeps saying |
|---|---|---|---|
| Azure slow/down, or the hotspot loses internet | Health light red; "Dashboard not reachable" card; OLED tag CLOUD → LAN | Press **F** (frame switches to the laptop backup; rail shows "BACKUP (laptop)"). The devices are already posting to the laptop. Press F again to go back | "The node has already failed over to the estate's local server, which is exactly what the edge layer is for." |
| Frame blank or refuses (token/TLS) | Health green but white or error frame | Press **U** (reload frame); check `config.local.js` has the token; if still blank, press **O** (new tab on the same panel), then Alt+Tab back | Continue the beat |
| Devices fail, backend up | No new readings after pressing the button | Press **S**, copy the command, run it in a terminal at the repo root (Azure: add `--device` and `--key` from `SAWIT_DEVICE_KEYS`). The badge "Simulated device feed" shows on the frame. `Shift+S` clears it | "We'll drive the same block from a simulated node", then narrate the same beats as readings cycle |
| Camera Capture does nothing | No result after 5 s | Open `http://<cam-ip>/capture` (demo plan §5), else use the camera command below | "At harvest time the same platform grades bunches…" |
| Camera offline | Capture gives nothing; CAM unreachable | Press **S**, run the **camera** command (posts the checked D1 test-split original file once as cam-01; Azure: add `--cam-key`), then show the camera panel | "Here is the same grade from the estate's camera feed." |
| Drone detector slow or errors | No boxes after ~5 s, or an error note | Don't retry on stage. Point at the satellite bars and the ground-check list | "The drone stage flags suspect crowns for a ground check; it screens, it doesn't diagnose." |
| Sensor reads `--` | NO DATA (amber) | Reseat the wire | "Failed sensors are sent as null, never faked." |
| Laptop backup (after F) crashed | Health light red on the laptop URL | Press **S**, copy the **restart** command (same `SAWIT_RUNTIME_DIR`, same `SAWIT_DEVICE_KEYS`), run it, wait ~5 s, press **U** | "The node keeps deciding locally on the OLED while the server restarts." |
| Hotspot lost completely (phone off) | Nodes show LOCAL / NO NET; Azure health red | Press **F** (laptop dashboard on localhost still works with no network); devices can't reach the laptop either, so press **S** and run the simulator against localhost to continue the beats | "No signal under the canopy is normal: the edge keeps working and buffers." |
| Summaries chip says TEMPLATE | Grafilab not connected or rejected by the guard | Nothing to do: the template is the designed fallback | Say "summary" (not "AI summary"); Q&A line in SCRIPT.md |
| Running long | Presenter clock amber/red | SCRIPT.md scene 8 rules: skip PLAIN cup (past 8:35), skip crew (past 9:15), no live detector run (past 9:50); hard stop 10:15 | — |
There is **no video fallback** (D48). If everything fails, finish the beats verbally on the OLED/LEDs (LOCAL mode) and move to scene 9 at 10:15.

## 5. Visual check by stakeholder (first time you open it)
Open `http://localhost:8080/` and step through with →. Check:
1. **Hook:** counters count up smoothly to 20.28 Mt / ~80 % / 30,000; on the second press the title card fades in with the placeholders. Nothing is cut off at the right edge.
2. **Case:** three organisation cards; user chips; the estate map with four brown "manual" stickers that don't hide the block labels.
3. **Problems:**
   - P1: orange bunches appear and some turn red, with two gold harvester figures.
   - P2: the map goes brown and red root circles spread in block B2.
   - P3: the EUDR countdown shows a sensible number of days.
   - Ranking: the table covers the map completely.
4. **Why cognitive:** each press flips one card from brown (today) to green (cognitive); the P3 counterfactual text is readable.
5. **SawitSense:** five coloured tiles in one row; the user chips on the second press.
6. **Architecture:** layers stack from the bottom (1 at the bottom, 5 on top); clicking a layer shows a "why" line; orange particles rise after the cross-cutting box appears; the final line says Azure with Malaysia West / Southeast Asia pins. Check the wording matches D57: no IoT Hub; only Azure ML, ledger and OpenAI in Southeast Asia.
7. **Roadmap:** hub diagram, then a three-phase timeline, then the risk grid. Risk 1 sits top-right (L3×I3), risk 2 in L3×I2, risk 3 in L2×I3, and risks 4–6 in L2×I2. Clicking a chip shows its mitigation.
8. **Demo:** with the backend running, the dashboard appears in the frame and each of the 8 beats scrolls it to the right panel (header chips + map, decision flow twice, recommendation, camera, crew, cascade, evidence); the health light is green and the rail says PRIMARY (Azure) when `DASHBOARD_URL` is the Azure URL. Stop the backend: within 5 s the "not reachable" card appears. Try F, O and S (the S panel also shows the camera and restart commands).
9. **Novelty:** five records with hashes; "Tamper" types 5.0, record 3 and later turn red and the verdict says "TAMPERED at record 3"; "Undo" returns to VERIFIED.
10. **Extension and close:** rubber highlighted in orange; the arc of three cards; "Questions?" in large orange type.
11. **Presenter window (`P`):** the current cue is highlighted, the clocks run, and its Next/Back buttons move the slides.
12. **Daylight theme (`T`):** everything is still readable on cream.
Tell [Member 3] or the Presentation member about anything that looks off (colours, sizes, wording).

## 6. Q&A cross-training drill (X-07; assignment p.2: anyone may be asked about any part)
Run this twice before the day, about 10 minutes each time.
1. Each member answers **two questions from another member's area**, picked at random from the SCRIPT.md Q&A bank: M1 takes M4's, M2 takes M5's, M3 takes M2's, M4 takes M3's, M5 takes M1/M2's. Rotate the pairing in the second run.
2. Keep each answer to 20 s. The owner of that area corrects it in one sentence.
3. Each member then gives a **15 s contribution statement** ("I worked on …, mainly …, and I can answer on …"), matching Appendix A2 of the report.
4. Must-know for everyone: what each model-chip label means (REAL DATA, PROVISIONAL, RULE-BASED, KNOWLEDGE-BASED, SIMULATED; TEMPLATE vs AI-PHRASED), "the rules decide, the language model only rewords, and a guard falls back to the template", Azure primary with the laptop as offline backup, the Azure answer (effectively tied, Azure 85 vs AWS 83; chosen on the three case-critical requirements, not the score), the residency split (no IoT Hub; only Azure ML, ledger and OpenAI in Southeast Asia), "screening, not diagnosis", and the ripeness-accuracy answer (validation plan; no figure).
