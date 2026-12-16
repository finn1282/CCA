# 06 — Presentation Storyboard

> Owner: Presentation member (Outputs Team). Status: **v2: approved with changes (D48), built (Step 2); v4 brings the demo up to the D70 build (14 Dec 2026); v5 = 4 speakers, D106 dashboard views, more animation (D109, 16 Dec 2026).**

## Changelog
| Date | Version | Change | Trigger |
|---|---|---|---|
| 2026-12-16 | v5 | **4 speakers** (D109): M1 scenes 1–3 (3:10), M2 scenes 4–6 (2:50) + demo operator, M3 scene 7 + demo 0:00–1:45 (3:15), M4 demo 1:45–2:45 + scenes 9–11 (3:15); three handovers (3:10, 6:00, 9:15); Q&A primaries per member. Demo aligned with the **D106/D108 dashboard**: each beat names its view (Estate, Decisions, Harvest, Screening, Evidence), mode pill CLOUD Azure / LAPTOP offline backup, M5 satellite now REAL DATA (Sentinel-2, three blocks flagged), frame zoom 100 % (no scrolling; `FRAME_ZOOM`), rehearsal **stills** shown only when the dashboard is unreachable (labelled not live). **Animation:** directional scene transitions, counters for the problem figures + EUDR countdown, architecture build pulses, decision-flow strip + chain drop-in on the novelty scene, record-by-record tamper break and re-verify, estate motif 3 × 3 like the dashboard; presenter view shows the next handover. Same scenes, timings, figures and claims; Japan East demo region as a Q&A answer only (D101) | D101, D106, D108, D109 |
| 2026-12-14 | v4 | Demo brought up to the D70 build: 8 beats walking the real dashboard (header model chips with status labels, estate map layers, decision flow reading → rules → recommendation → summary → hash, camera grade + heat-map on a D1 test-split photo, crew allocation, drone tile → suspects → ground-check list, Verify + MSPO audit pack); NUTRIENT cup dropped; speaker split of the time superseded by v5. Hosting = Azure App Service primary, laptop offline backup, phone hotspot (D70d). Figures, names, table numbers and citation years aligned with the submitted `REPORT_FINAL.docx` (Azure 85 / AWS 83; 10–12-day round norm; Kwang 74 % early; 4.5.4 GHG; Tables 5/6) | D70, D81, D85, D86 |
| 2026-11-24 | v3 | Presentation Audit 1 fixes X-01…X-13: ingestion = Event Grid MQTT broker with certificate registration, no IoT Hub/DPS, Southeast Asia = Azure ML, ledger, OpenAI only (D57); citation keys and table numbers matched to REPORT rev 2 (Microsoft n.d.a/b/c, 2026a/b; MPOCC 2023a/b; Tables 5 and 6); report-form counterfactual on scene 4; Functions/App Service, Power BI/Teams, 7–13-day baselines, governance review in scenes 6–7; SawitSCAN contrast, validation + learning-loop chip, mills and sector-wide benchmark in scenes 9–10; restart/hotspot/camera fallbacks (S modal shows the commands); demo de-risking (parallel probe swaps, merge beats, skip harvester at 9:40); Q&A additions and cross-training drill | Audit 1, D57 |
| 2026-11-24 | v2 | Talk cut to **12:30** (Q&A inside the 15 min). **Platform-comparison scene dropped**; Azure appears as the chosen platform with one line in the architecture scene. Its time is redistributed: [Member 4] also takes the extension scene, and [Member 3] narrates the harvest and cascade panels in the demo. **Palm-plantation theme** (estate greens, FFB orange/red, soil browns, frond motif), plus a daylight variant. Dashboard embedded with a one-key new-tab fallback. **No pre-recorded video and no V key**: fallbacks are F (laptop backend), O (new tab) and S (simulator). No Bahasa Malaysia line. No lime beat. **Harvester-allocation and screening-cascade panels added to the demo**, honestly labelled. Placeholders kept. Residency wording per D50. No ripeness-model accuracy figure anywhere (D51). Cascade animation moved out of the novelty scene because the demo now shows the real panel | D48, D50, D51 |
| 2026-11-23 | v1 | First storyboard (11 scenes, 14:30, platform matrix scene, video fallback) | Brief Step 1 |

## 0. Ground rules
- 15-minute slot, **talk 12:30, Q&A 2:30**, all members speak: **4 presenters** (D109; assignment p.2, D48).
- Story order follows the report: hook → case → problems (D19: P1 labour & harvest losses > P2 *Ganoderma* > P3 MSPO & fertiliser) → cognitive capability → SawitSense → architecture → integration, roadmap, risks → **live demo** → novelty → extension → close.
- **Azure-native framing (D20/D23):** Azure is presented as the chosen platform, with no comparison matrix and no justification on the slides (D48). Residency (D57): everything touching personal data stays in **Malaysia West** (Event Grid MQTT broker with certificate-based registration, Event Hubs, Functions, App Service, Storage). **Only Azure ML, the confidential ledger and Azure OpenAI run in Southeast Asia**, on non-personal or hashed data. No IoT Hub/DPS anywhere.
- **Hardware appears only in the demo.** No Kaggle, student, credit or price talk.
- **No ripeness-model accuracy figure** in the slides, script or Q&A (D51). The demo shows the live grade, its confidence and the heat-map only. The only accuracy number shown is the *literature* figure for early *Ganoderma* detection (best Malaysian model: 74 % of early infections, 84 % overall; Kwang et al., 2025), used to justify "screening, not diagnosis".
- Every number on screen carries a short Harvard citation (D11). RM2.2 bn is labelled "authors' calculation".

## 1. Run-of-show (12:30)

| # | Scene | Time | Dur. | Speaker | Steps |
|---|---|---|---|---|---|
| 1 | Hook | 0:00–0:35 | 0:35 | [Member 1] | 2 |
| 2 | The case | 0:35–1:35 | 1:00 | [Member 1] | 3 |
| 3 | Three problems, ranked | 1:35–3:10 | 1:35 | [Member 1] | 4 |
| 4 | Why cognitive | 3:10–4:05 | 0:55 | [Member 2] | 4 |
| 5 | Meet SawitSense | 4:05–4:45 | 0:40 | [Member 2] | 2 |
| 6 | Architecture (+ Azure line, residency) | 4:45–6:00 | 1:15 | [Member 2] | 8 |
| 7 | Integration, roadmap, risks | 6:00–7:30 | 1:30 | [Member 3] | 4 |
| 8 | **Live demo** (D106 dashboard) | 7:30–10:15 | 2:45 | [Member 3] 0:00–1:45, [Member 4] 1:45–2:45; [Member 2] operates | 8 |
| 9 | Novelty: explain-to-audit (tamper moment) | 10:15–11:20 | 1:05 | [Member 4] | 3 |
| 10 | Extension | 11:20–12:05 | 0:45 | [Member 4] | 3 |
| 11 | Close + "Questions?" | 12:05–12:30 | 0:25 | [Member 4] | 2 |
| — | Q&A | 12:30–15:00 | 2:30 | all | — |

**Speaking time:** [Member 1] 3:10 · [Member 2] 2:50 (plus operating the laptop in scenes 8–9) · [Member 3] 3:15 · [Member 4] 3:15. Total 12:30. Handovers at 3:10, 6:00 and 9:15 only.

**Recurring motif:** a 3 × 3-block demo estate drawn in SVG, the same grid as the dashboard's Estate view (`03_software/src/static/precomputed/estate_blocks.json`; illustrative). Scene 2 shows the manual practices on it. In scene 3, ripe bunches go over-ripe (P1) and an X-ray reveals the hidden *Ganoderma* infection (P2).

## 2. Scenes (as built)
1. **Hook.** Three counters run: 20.28 Mt record CPO, ~80 % foreign workforce, 30,000 short. Then the SawitSense title card with the placeholders `[GroupNo]` and `[Member 1]…[Member 4]`.
2. **Case.** FELDA, SD Guthrie and IOI cards. Then user and affected chips. Then the estate map with "manual" stickers (ripeness by eye, visual census, blanket fertiliser, paper MSPO records).
3. **Problems.** One step per problem:
   - P1: ripe bunches turn red on the map, with RM2.2 bn per 0.5-pt OER (counts up) labelled as our calculation.
   - P2: soil X-ray showing root infection spreading in block B2; invisible until 60–70 %, −43 % in 6 months (both count up).
   - P3: a live EUDR countdown to 30 Dec 2026 (ticks down to today's value), fertiliser ≈30 % of cost, and MS 2530 clause stamps (4.1.3, 4.2.2, 4.5.4 GHG reporting).
   - Then the Table 1 ranking overlay with the interaction line.
4. **Why cognitive.** Three cards flip from conventional to cognitive (P1, P2, P3). P3 shows the report's counterfactual "Lime first: the soil is more acidic than the knowledge base allows; if the pH were within the optimum range, the advice would be to fertilise".
5. **SawitSense.** Name meaning, functions F1–F5 with their problem and outcome, then the user strip.
6. **Architecture.** Five layers build bottom-up, one per key press; a data pulse climbs a spine to each new layer, which glows once. Clicking a layer shows "why this technology". The cross-cutting band follows, with data particles flowing upward. The last step shows "Built on **Microsoft Azure**, our chosen platform" and two region pins with the D57 residency split.
7. **Integration, roadmap and risks.**
   - Integration hub: SAP ERP, mill grading, MSPO reporting, field data.
   - Short/medium/long timeline (report Table 5).
   - 3×3 likelihood × impact risk grid (report Table 6); clicking a chip shows its mitigation and owner.
   - Final step: "Top risks are data and people → a human approves every decision in the pilot."
8. **Live demo.** The D106/D108 dashboard (nav rail: Estate, Decisions, Harvest, Screening, Evidence, Models; status rail with mode pill, chain, summaries and model chips on every view) is embedded at 100 % beside an 8-beat rail. Each beat shows the view it opens; the anchors (`#mode`, `#flow-card`, `#rec-card`, `#cam-card`, `#harvest-card`, `#cascade-card`, `#ev-card`) open the right view through the dashboard's hash router. It is served from the **Azure App Service URL** (primary); the laptop is the offline backup (key F, D70d). A health light pings `GET /api/v1/health`; if the dashboard is unreachable, the card shows a rehearsal still of that view, labelled "not live". The choreography is in §3.
9. **Novelty.**
   - A flow strip lights up stage by stage (reading → rules fired → recommendation → plain summary → human approval → evidence hash), then five evidence records drop into the chain, with real SHA-256 hashes computed in the browser.
   - **Tamper** types pH 3.8 → 5.0 into record 3. Record 3 shakes and the red runs on record by record and the verdict reads "TAMPERED at record 3". **Undo** (or R) restores "VERIFIED".
   - Then five novelty chips.
10. **Extension.** Co-operative app for FELDA settlers. EUDR's seven commodities with rubber highlighted. The three-step evolution arc.
11. **Close.** Each hook problem is paired with SawitSense's answer, then the closing line and "Questions?".

## 3. Demo choreography (2:45, D106/D108 dashboard)
Speakers: [Member 3] 0:00–1:45, [Member 4] 1:45–2:45. [Member 2] operates the laptop (every click). [Member 1] is the table assistant (PLAIN cup, probes, FFB print).

| t | Who | View (anchor) | Table / laptop action | On screen (status labels as shown) |
|---|---|---|---|---|
| 0:00 | M3 | **Estate** (`#mode`) | Point at the status rail; M2 clicks the map tab NDVI, then Soil action | Mode pill **CLOUD Azure**; model chips M1 **PROVISIONAL**, M2 **RULE-BASED**, M3/M4/M5 **REAL DATA**, M6/F2 **SIMULATED**, M7 **KNOWLEDGE-BASED**, NLP **TEMPLATE** or **AI-PHRASED**; 3 × 3 block map (**SIMULATED estate**); NDVI tab (**REAL DATA**, Sentinel-2) flags three blocks |
| 0:25 | M3 | **Decisions** (`#flow-card`) | Pot is dry, press send | Timeline + numbered flow: 1 reading → 2 rules fired (MOIST_LOW) → 3 M6 tree (**SIMULATED**) → 4 IRRIGATE + "would be OK if" → 5 summary (chip) → 6 human review → 7 evidence hash |
| 0:50 | M3 | **Decisions** (`#flow-card`) | Pour ~100 mL water, press send | New dot, flow OK, new hash |
| 1:05 | M3 | **Estate**, Recommendation card (`#rec-card`) | Probes → PLAIN cup (M1 holds it), press send | FERTILISE (**SIMULATED agronomy**); "skip after fertilising" is said, not shown |
| 1:20 | M3 → handover | **Harvest** (`#cam-card`) | M1 lays the D1 test-split FFB print under the ESP32-CAM; M2 clicks Capture, slides heat-map opacity | Grade + confidence + CAM overlay, class bars, M2 advice **RULE-BASED**; camera label **PROVISIONAL** (**no accuracy figure**, D51) |
| 1:45 | M4 | **Harvest**, Crew allocation (`#harvest-card`) | M2 drags crew 30 → 20 (skippable) | Bars per block, bunches at risk (**SIMULATED estate**) |
| 2:00 | M4 | **Screening** (`#cascade-card`) | M2 keeps the D4 tile, clicks Run detector | (1) Sentinel-2 NDVI z-scores (**REAL DATA**), three blocks below −1.5; (2) drone tile, M4 palm boxes + M3 red suspect (**REAL DATA** + **ILLUSTRATIVE**); (3) ground-check list. All three columns in view. "Screening, not diagnosis" |
| 2:30 | M4 | **Evidence** (`#ev-card`) | M2 clicks Verify chain, then MSPO audit pack ↗ | Chain links green, MSPO coverage (**KNOWLEDGE-BASED**), audit pack |

**Fallbacks (operator calls it, presenter keeps talking):**
- **F:** switch the frame from Azure to the laptop backup (`FALLBACK_URL`, D70d); the devices fall back to the laptop by themselves (all on the phone hotspot).
- **O:** open the current panel in a new tab.
- **S:** simulator mode. Shows the prepared `simulator.py` command and a "Simulated device feed" badge on the frame.
- **U:** reload the frame.
- **Still:** if the dashboard is unreachable, the down card shows a rehearsal screenshot of the current view (`img/still-*.jpg`), badged "STILL · not live". The presenter says so once and talks the beat over it.
- No video fallback (D48).

## 4. Tech approach (as built)
- Plain HTML/CSS/JS, **no third-party libraries, no CDN, no web fonts**. Classic scripts, so it also opens from `file://`. 1920×1080 stage scaled to the window.
- Hand-written SVG and CSS animations (scene transitions, counters, pulses, flow strip, chain drop-in, tamper cascade); all respect `prefers-reduced-motion` (final state at once, no pulses). Own SHA-256 implementation (`js/sha256.js`), self-tested at load and cross-checked against `crypto.subtle` when that is available.
- Network: only the configured dashboard URL (iframe + `/api/v1/health`). The admin token is read from the git-ignored `config.local.js`.
- Demo frame zoom = `config.js` `FRAME_ZOOM` (1 = 100 %). Rehearsal stills in `img/` (5 JPEGs, ~100–130 KB each).
- Presenter window (`P`): cues per step, talk clock vs plan, scene timer, time left in the slot, the four speakers and the next handover. Synced by `postMessage` and `BroadcastChannel`.
- Files: `index.html`, `presenter.html`, `config.js`, `css/style.css`, `js/data.js` (timings, cues, report figures), `js/main.js`, `js/sha256.js`, `img/still-*.jpg`. The whole folder stays under 1 MB.
