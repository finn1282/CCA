# 06 — Rehearsal: run-of-show, setup, fallback drill

> Links: `02_hardware/05_demo_plan.md` (§4 setup timeline, §6 pre-show checklist), `07_verification/software/TEST_PLAN.md` §H (R-01…R-14), `SCRIPT.md`.

## 1. Run-of-show (15:00 slot, 4 speakers, D109)
| Clock | Scene | Speaker | Operator ([Member 2] at the laptop) / table |
|---|---|---|---|
| 0:00 | 1 Hook | [Member 1] | Presentation full screen (F11); presenter window on the laptop screen. Speakers advance with the clicker |
| 0:35 | 2 Case | [Member 1] | — |
| 1:35 | 3 Problems | [Member 1] → hands over at 3:10 | — |
| 3:10 | 4 Why cognitive | [Member 2] | (M2 speaks with the clicker, standing next to the laptop) |
| 4:05 | 5 SawitSense | [Member 2] | — |
| 4:45 | 6 Architecture | [Member 2] → hands over at 6:00 | — |
| 6:00 | 7 Integration, roadmap, risks | [Member 3] | M2: click risk chips if asked. [Member 1] goes to the demo table |
| 7:30 | 8 **Live demo** (8 beats) | [Member 3] 0:00–1:45, then [Member 4] 1:45–2:45 | **M2**: → per beat; NDVI tab → Soil action (Estate); photo upload `upload.sh` + heat-map slider (Harvest); crew 30→20 (Harvest); keep the D4 tile + Run detector (Screening); Verify chain + audit pack (Evidence); calls fallbacks. **M1**: rinses probes, holds the PLAIN cup, lays the FFB print under the camera. **M3**: soil node, pot, water |
| 10:15 | 9 Novelty (tamper) | [Member 4] | M2 clicks Tamper, then Undo |
| 11:20 | 10 Extension | [Member 4] | — |
| 12:05 | 11 Close | [Member 4] | — |
| 12:30 | Q&A | all; each member takes their own part first (SCRIPT.md table) | Leave "Questions?" on screen; B blacks out |
| 15:00 | End | | Stop servers (R-14) |

**Speaking time:** [Member 1] 3:10 · [Member 2] 2:50 (+ operates the demo) · [Member 3] 3:15 · [Member 4] 3:15. Total 12:30.
**Handovers (one line each, in SCRIPT.md):** 3:10 M1 → M2 ("[Member 2] shows why that system has to be cognitive"), 6:00 M2 → M3 ("[Member 3] shows how it fits into an estate"), 9:15 M3 → M4 inside the demo ("[Member 4] follows the grades into the field"). The presenter window shows the next handover and turns gold 30 s before it.
**Checkpoints:** start of demo ≤ 7:45, M4 takes over ≤ 9:30, end of demo ≤ 10:30, "Questions?" ≤ 12:45. If you're late at the demo, use the X-08 rules in SCRIPT.md (scene 8): skip the PLAIN cup beat if past 8:35 after the water beat, skip the crew beat if past 9:15 after the camera beat (M4 then starts at the cascade), no live detector run if past 9:50; hard stop 10:15.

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
| 30 min | Laptop and both devices on the **phone hotspot**. Open the Azure dashboard once (`https://<app-name>.azurewebsites.net/?token=…`): health green, mode pill **CLOUD Azure**, model chips loaded (M1 **PROVISIONAL**; M3, M4, M5 REAL DATA; M2 RULE-BASED; M6, F2 SIMULATED; M7 KNOWLEDGE-BASED; NLP TEMPLATE or AI-PHRASED). Note which one the summaries chip shows and tell [Member 3] and [Member 4]. If M1 says REAL DATA, `SAWIT_M1_LABEL` is set in App Settings: remove it (D89) | ☐ |
| 30 min | Start the standby laptop backup: `cd 03_software/src && ../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000` with the same `SAWIT_DEVICE_KEYS` as Azure; check `http://localhost:8000/api/v1/health` | ☐ |
| 30 min | Laptop backup: fresh demo DB (R-13: new `SAWIT_RUNTIME_DIR`). Azure (after the §6a reset): 3 warm-up readings from the soil node, one photo upload and one drone **Run detector** (first calls load the models); then Verify is green | ☐ |
| 20 min | Start the presentation server: `cd 06_presentation && python -m http.server 8080`; open `http://localhost:8080/` in Chrome | ☐ |
| 15 min | Hardware table per demo plan §4 (probes in REFERENCE, PLAIN cup ready, pot dry, terminal open in `~/sawitsense_demo_photos` (photo upload, D118)). The NUTRIENT cup is not used in the D70 demo | ☐ |
| 10 min | Press `8` → demo scene: health light **green**, rail shows "PRIMARY (Azure)", beat 1 opens the **Estate** view (mode pill, chips, block map); step through the 8 beats once: each opens its view (Estate, Decisions, Decisions, Estate, Harvest, Harvest, Screening, Evidence) with no scrolling. Set the drone tile picker to the D4 tile used at rehearsal. Then `Home` to go back to scene 1 | ☐ |
| 10 min | Press `P` → presenter window opens; drag it to the laptop screen; Chrome full screen (F11) on the projector | ☐ |
| 5 min | Projector check: text readable from the back row. In a bright room press `T` for the daylight theme | ☐ |
| 2 min | Press `Z` (or "Restart clock") just before starting. The talk clock otherwise starts on the first Next | ☐ |

**Keys:** → / Space / PageDown next · ← / PageUp back · `1`–`9`, `0` (scene 10), `-` (scene 11) jump · `Home`/`End` · `P` presenter · `T` theme · `B` or `.` black screen · `Z` restart talk clock · demo only: `F` `O` `S` `Shift+S` `U` · novelty: `R` reset chain.
**Frame layout (D106/D108 dashboard, D109 check):** the frame is about 1,520 × 960 CSS px and the dashboard runs at **100 %** (`config.js` `FRAME_ZOOM: 1`; the frame size does not depend on the projector resolution, because the whole stage is scaled). At 100 % every demo view fits without scrolling: Estate (block map, Recommendation, Live soil node, Today on the estate), Decisions (numbered flow 1–7 + soil series), Harvest (camera + crew side by side), Screening (all three cascade columns), Evidence (chain + MSPO coverage). Checked headless at 1280×720 and 1920×1080 against a local backend. At the old 130 % the Estate brief and the Screening ground-check list fell below the frame edge. **If the back row can't read the dashboard on the real projector,** try `FRAME_ZOOM: 1.15` and re-check Estate and Screening; the dashboard's light theme (toggle in its header) is the other option (D106).
**Dashboard clicks per view (operator):** Estate → map tabs `Soil action | NDVI | Ripe / crew | Drone | MSPO` (beat 1: NDVI, then Soil action). Harvest → photo upload (terminal), heat-map slider, crew slider. Screening → tile picker + `Run detector`. Evidence → `Verify chain`, `MSPO audit pack ↗` (opens a new tab: show it, then Alt+Tab back). Mode pill top right: **CLOUD Azure** normally, **LAPTOP offline backup** after F.
**Focus:** after clicking inside the dashboard (map layer, Capture, heat-map slider, crew, tile picker, Run detector, Verify), keys go to the dashboard. An orange hint appears; click the beat rail on the left to give control back to the slides. The clicker also works from the presenter window.

## 4. Fallback drill (practise each one at least once)
| Failure | Signal | Operator action | Presenter keeps saying |
|---|---|---|---|
| Azure slow/down, or the hotspot loses internet | Health light red; "Dashboard not reachable" card with a **STILL** (rehearsal screenshot of the current view, labelled "not live"); OLED tag CLOUD → LAN | Press **F** (frame switches to the laptop backup; rail shows "BACKUP (laptop)"). The devices are already posting to the laptop. Press F again to go back | "The node has already failed over to the estate's local server, which is exactly what the edge layer is for." |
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
There is **no video fallback** (D48). If everything fails, the down card shows a **rehearsal still** of the current beat's view (`img/still-*.jpg`, from `03_software/docs/screenshots/` and a local run, 16 Dec): talk the beat over it, say once that it is a screenshot, finish the beats on the OLED/LEDs (LOCAL mode) and move to scene 9 at 10:15. Retake the stills at the day-before rehearsal on Azure if time allows (same file names, keep each ≤ 150 KB).

## 5. Visual check by stakeholder (first time you open it)
Open `http://localhost:8080/` and step through with →. Check:
0. **Transitions:** → slides the next scene in from the right, ← slides it in from the left; no flicker.
1. **Hook:** counters count up smoothly to 20.28 Mt / ~80 % / 30,000; on the second press the title card fades in with the placeholders (`[Member 1]`…`[Member 4]`). Nothing is cut off at the right edge.
2. **Case:** three organisation cards; user chips; the estate map (3 × 3 blocks, like the dashboard's Estate view) with four brown "manual" stickers that don't hide the block labels.
3. **Problems:**
   - P1: orange bunches appear and some turn red, with two gold harvester figures; RM2.2 bn counts up.
   - P2: the map goes brown and red root circles spread in block B2; 60–70 % and −43 % count up.
   - P3: the EUDR countdown ticks down to a sensible number of days.
   - Ranking: the table covers the map completely.
4. **Why cognitive:** each press flips one card from brown (today) to green (cognitive); the P3 counterfactual text is readable.
5. **SawitSense:** five coloured tiles in one row; the user chips on the second press.
6. **Architecture:** layers stack from the bottom (1 at the bottom, 5 on top); an orange pulse climbs the spine on the left to each new layer, which glows briefly; clicking a layer shows a "why" line; orange particles rise after the cross-cutting box appears; the final line says Azure with Malaysia West / Southeast Asia pins. Check the wording matches D57: no IoT Hub; only Azure ML, ledger and OpenAI in Southeast Asia.
7. **Roadmap:** hub diagram, then a three-phase timeline, then the risk grid. Risk 1 sits top-right (L3×I3), risk 2 in L3×I2, risk 3 in L2×I3, and risks 4–6 in L2×I2. Clicking a chip shows its mitigation.
8. **Demo:** with the backend running, the dashboard appears in the frame at 100 % and each of the 8 beats opens the right view (the rail shows the view name: Estate, Decisions, Decisions, Estate, Harvest, Harvest, Screening, Evidence) with nothing cut off; the health light is green and the rail says PRIMARY (Azure) when `DASHBOARD_URL` is the Azure URL. Stop the backend: within 5 s the "not reachable" card appears with the STILL of the current view. Try F, O and S (the S panel also shows the camera and restart commands).
9. **Novelty:** the flow strip lights up stage by stage (reading → … → evidence hash) and the five records drop in; "Tamper" types 5.0, record 3 shakes, the red runs on to records 4 and 5 one after the other and the verdict says "TAMPERED at record 3"; "Undo" re-verifies left to right and returns to VERIFIED.
10. **Extension and close:** rubber highlighted in orange; the arc of three cards; "Questions?" in large orange type.
11. **Presenter window (`P`):** the current cue is highlighted, the clocks run, the four speaker chips show who is on, "Handover to [Member N] at m:ss" turns gold 30 s before the handover, and its Next/Back buttons move the slides.
13. **Reduced motion:** with the OS setting "reduce motion" on, scenes switch without sliding, counters show their final values at once and no pulses run. Everything else is unchanged.
12. **Daylight theme (`T`):** everything is still readable on cream.
Tell [Member 2] or the Presentation member about anything that looks off (colours, sizes, wording).

## 6. Q&A cross-training drill (X-07; assignment p.2: anyone may be asked about any part)
Run this twice before the day, about 10 minutes each time. Areas (SCRIPT.md Q&A table): **M1** case and problems · **M2** cognitive, architecture, platform, demo hosting and training · **M3** integration, roadmap, risks, demo devices and chips · **M4** screening, evidence log, novelty, extension.
1. Each member answers **two questions from another member's area**, picked at random from the SCRIPT.md Q&A bank. Run 1: M1 takes M3's, M2 takes M4's, M3 takes M1's, M4 takes M2's. Run 2: M1 takes M4's, M2 takes M1's, M3 takes M2's, M4 takes M3's. After two runs everyone has answered from two areas besides their own.
2. Keep each answer to 20 s. The owner of that area corrects it in one sentence.
3. Each member then gives a **15 s contribution statement** ("I worked on …, mainly …, and I can answer on …"), matching Appendix A2 of the report.
4. Practise the **handover lines** (3:10, 6:00, 9:15) and the demo hand-off at the camera beat twice, with the clock: M4 must be standing next to the table by 9:10.
5. Must-know for everyone: what each model-chip label means (REAL DATA incl. the Sentinel-2 satellite stage, PROVISIONAL, RULE-BASED, KNOWLEDGE-BASED, SIMULATED; TEMPLATE vs AI-PHRASED; CLOUD Azure vs LAPTOP offline backup), "the rules decide, the language model only rewords, and a guard falls back to the template", Azure primary with the laptop as offline backup, the demo region answer (Japan East because of the subscription's region policy; report design stays Malaysia West; D101), the Azure answer (effectively tied, Azure 85 vs AWS 83; chosen on the three case-critical requirements, not the score), the residency split (no IoT Hub; only Azure ML, ledger and OpenAI in Southeast Asia), "screening, not diagnosis", and the ripeness-accuracy answer (validation plan; no figure).
