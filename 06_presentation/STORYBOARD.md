# 06 — Presentation Storyboard

> Owner: Presentation member (Outputs Team). Status: **v2: approved with changes (D48), built (Step 2); v4 brings the demo up to the D70 build (14 Dec 2026).**

## Changelog
| Date | Version | Change | Trigger |
|---|---|---|---|
| 2026-12-14 | v4 | Demo brought up to the D70 build: 8 beats walking the real dashboard (header model chips with status labels, estate map layers, decision flow reading → rules → recommendation → summary → hash, camera grade + heat-map on a D1 test-split photo, crew allocation, drone tile → suspects → ground-check list, Verify + MSPO audit pack); NUTRIENT cup dropped; M3 narrates 1:45–2:30 (2:40 total), M5 3:05. Hosting = Azure App Service primary, laptop offline backup, phone hotspot (D70d). Figures, names, table numbers and citation years aligned with the submitted `REPORT_FINAL.docx` (Azure 85 / AWS 83; 10–12-day round norm; Kwang 74 % early; 4.5.4 GHG; Tables 5/6) | D70, D81, D85, D86 |
| 2026-11-24 | v3 | Presentation Audit 1 fixes X-01…X-13: ingestion = Event Grid MQTT broker with certificate registration, no IoT Hub/DPS, Southeast Asia = Azure ML, ledger, OpenAI only (D57); citation keys and table numbers matched to REPORT rev 2 (Microsoft n.d.a/b/c, 2026a/b; MPOCC 2023a/b; Tables 5 and 6); report-form counterfactual on scene 4; Functions/App Service, Power BI/Teams, 7–13-day baselines, governance review in scenes 6–7; SawitSCAN contrast, validation + learning-loop chip, mills and sector-wide benchmark in scenes 9–10; restart/hotspot/camera fallbacks (S modal shows the commands); demo de-risking (parallel probe swaps, merge beats, skip harvester at 9:40); Q&A additions and cross-training drill | Audit 1, D57 |
| 2026-11-24 | v2 | Talk cut to **12:30** (Q&A inside the 15 min). **Platform-comparison scene dropped**; Azure appears as the chosen platform with one line in the architecture scene. Its time is redistributed: [Member 4] also takes the extension scene, and [Member 3] narrates the harvest and cascade panels in the demo. **Palm-plantation theme** (estate greens, FFB orange/red, soil browns, frond motif), plus a daylight variant. Dashboard embedded with a one-key new-tab fallback. **No pre-recorded video and no V key**: fallbacks are F (laptop backend), O (new tab) and S (simulator). No Bahasa Malaysia line. No lime beat. **Harvester-allocation and screening-cascade panels added to the demo**, honestly labelled. Placeholders kept. Residency wording per D50. No ripeness-model accuracy figure anywhere (D51). Cascade animation moved out of the novelty scene because the demo now shows the real panel | D48, D50, D51 |
| 2026-11-23 | v1 | First storyboard (11 scenes, 14:30, platform matrix scene, video fallback) | Brief Step 1 |

## 0. Ground rules
- 15-minute slot, **talk 12:30, Q&A 2:30**, all 5 members speak (assignment p.2; D48).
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
| 3 | Three problems, ranked | 1:35–3:10 | 1:35 | [Member 2] | 4 |
| 4 | Why cognitive | 3:10–4:05 | 0:55 | [Member 2] | 4 |
| 5 | Meet SawitSense | 4:05–4:45 | 0:40 | [Member 3] | 2 |
| 6 | Architecture (+ Azure line, residency) | 4:45–6:00 | 1:15 | [Member 3] | 8 |
| 7 | Integration, roadmap, risks | 6:00–7:30 | 1:30 | [Member 4] | 4 |
| 8 | **Live demo** (D70 dashboard) | 7:30–10:15 | 2:45 | [Member 5]; [Member 3] operates and narrates 1:45–2:30 | 8 |
| 9 | Novelty: explain-to-audit (tamper moment) | 10:15–11:20 | 1:05 | [Member 5] | 3 |
| 10 | Extension | 11:20–12:05 | 0:45 | [Member 4] | 3 |
| 11 | Close + "Questions?" | 12:05–12:30 | 0:25 | [Member 1] | 2 |
| — | Q&A | 12:30–15:00 | 2:30 | all | — |

**Speaking time:** [Member 1] 2:00 · [Member 2] 2:30 · [Member 3] 2:40 (plus operating the laptop) · [Member 4] 2:15 · [Member 5] 3:05. Total 12:30.

**Recurring motif:** an 8-block demo estate drawn in SVG (block IDs from `03_software/src/static/precomputed/estate_blocks.json`). Scene 2 shows the manual practices on it. In scene 3, ripe bunches go over-ripe (P1) and an X-ray reveals the hidden *Ganoderma* infection (P2).

## 2. Scenes (as built)
1. **Hook.** Three counters run: 20.28 Mt record CPO, ~80 % foreign workforce, 30,000 short. Then the SawitSense title card with the placeholders `[GroupNo]` and `[Member 1]…[Member 5]`.
2. **Case.** FELDA, SD Guthrie and IOI cards. Then user and affected chips. Then the estate map with "manual" stickers (ripeness by eye, visual census, blanket fertiliser, paper MSPO records).
3. **Problems.** One step per problem:
   - P1: ripe bunches turn red on the map, with RM2.2 bn per 0.5-pt OER labelled as our calculation.
   - P2: soil X-ray showing root infection spreading in block B2; invisible until 60–70 %, −43 % in 6 months.
   - P3: a live EUDR countdown to 30 Dec 2026, fertiliser ≈30 % of cost, and MS 2530 clause stamps (4.1.3, 4.2.2, 4.5.4 GHG reporting).
   - Then the Table 1 ranking overlay with the interaction line.
4. **Why cognitive.** Three cards flip from conventional to cognitive (P1, P2, P3). P3 shows the report's counterfactual "Lime first: the soil is more acidic than the knowledge base allows; if the pH were within the optimum range, the advice would be to fertilise".
5. **SawitSense.** Name meaning, functions F1–F5 with their problem and outcome, then the user strip.
6. **Architecture.** Five layers build bottom-up, one per key press. Clicking a layer shows "why this technology". The cross-cutting band follows, with data particles flowing upward. The last step shows "Built on **Microsoft Azure**, our chosen platform" and two region pins with the D57 residency split.
7. **Integration, roadmap and risks.**
   - Integration hub: SAP ERP, mill grading, MSPO reporting, field data.
   - Short/medium/long timeline (report Table 5).
   - 3×3 likelihood × impact risk grid (report Table 6); clicking a chip shows its mitigation and owner.
   - Final step: "Top risks are data and people → a human approves every decision in the pilot."
8. **Live demo.** The D70 dashboard (one page linking every model, panels D0–D9) is embedded beside an 8-beat rail. It is served from the **Azure App Service URL** (primary); the laptop is the offline backup (key F, D70d). Each beat scrolls the dashboard to its panel, and a health light pings `GET /api/v1/health`. The choreography is in §3.
9. **Novelty.**
   - Five evidence records, chained with real SHA-256 hashes computed in the browser.
   - **Tamper** types pH 3.8 → 5.0 into record 3. Record 3 and every later record turn red and the verdict reads "TAMPERED at record 3". **Undo** (or R) restores "VERIFIED".
   - Then five novelty chips.
10. **Extension.** Co-operative app for FELDA settlers. EUDR's seven commodities with rubber highlighted. The three-step evolution arc.
11. **Close.** Each hook problem is paired with SawitSense's answer, then the closing line and "Questions?".

## 3. Demo choreography (2:45, D70 dashboard as built)
| t | Who | Table / laptop action | Dashboard panel (status labels as shown) |
|---|---|---|---|
| 0:00 | M5 (+M3 clicks) | Point at the header; M3 clicks map layer NDVI, then Soil action | D0 header: model chips M1 **PROVISIONAL**, M3/M4 **REAL DATA**, M2 **RULE-BASED**, M5/M6/F2 **SIMULATED**, M7 **KNOWLEDGE-BASED**, NLP **TEMPLATE** or **AI-PHRASED**; mode/chain pills. D1 estate map (**SIMULATED estate**), NDVI layer flags B2, C1 |
| 0:25 | M5 | Pot is dry, press send | D3 decision flow + timeline: reading → rules fired (MOIST_LOW) → M6 tree path → IRRIGATE + counterfactual → plain summary (TEMPLATE/AI-PHRASED chip) → prev → this hash |
| 0:50 | M5 | Pour ~100 mL water, press send | D3: new dot on the timeline, flow OK, new hash link |
| 1:05 | M5 | Probes → PLAIN cup (M4 holds it), press send | Recommendation: FERTILISE (**SIMULATED agronomy**); "skip after fertilising" is said, not shown (NUTRIENT cup dropped) |
| 1:20 | M5 + M3 | D1 test-split FFB print under the ESP32-CAM; M3 clicks Capture, slides heat-map opacity | D4 camera: grade + confidence + CAM overlay, class bars, M2 advice **RULE-BASED** (**no accuracy figure**, D51; M1 chip **PROVISIONAL**, spoken: provisional for Malaysian bunches, D85/D89) |
| 1:45 | M3 | Crew 30 → 20 (skippable) | D6 crew allocation (**SIMULATED**): stacked bars, bunches at risk |
| 2:00 | M3 | Pick the D4 tile, click Run detector | D5 cascade: (1) NDVI z-scores, B2 and C1 below −1.5 (**SIMULATED** until the GEE export); (2) drone tile, M4 palm boxes + M3 red suspect (**REAL DATA** + **ILLUSTRATIVE**: Indonesian survey tile shown against a demo block); (3) ground-check list. "Screening, not diagnosis" |
| 2:30 | M5 | M3 clicks Verify chain, then opens the MSPO audit pack | D7 chain links green, MSPO coverage bars, audit pack |

**Fallbacks (operator calls it, presenter keeps talking):**
- **F:** switch the frame from Azure to the laptop backup (`FALLBACK_URL`, D70d); the devices fall back to the laptop by themselves (all on the phone hotspot).
- **O:** open the current panel in a new tab.
- **S:** simulator mode. Shows the prepared `simulator.py` command and a "Simulated device feed" badge on the frame.
- **U:** reload the frame.
- No video fallback (D48).

## 4. Tech approach (as built)
- Plain HTML/CSS/JS, **no third-party libraries, no CDN, no web fonts**. Classic scripts, so it also opens from `file://`. 1920×1080 stage scaled to the window.
- Hand-written SVG and CSS animations. Own SHA-256 implementation (`js/sha256.js`), self-tested at load and cross-checked against `crypto.subtle` when that is available.
- Network: only the configured dashboard URL (iframe + `/api/v1/health`). The admin token is read from the git-ignored `config.local.js`.
- Presenter window (`P`): cues per step, talk clock vs plan, scene timer, time left in the slot. Synced by `postMessage` and `BroadcastChannel`.
- Files: `index.html`, `presenter.html`, `config.js`, `css/style.css`, `js/data.js` (timings, cues, report figures), `js/main.js`, `js/sha256.js`. The whole folder is well under 1 MB.
