// SawitSense presentation: shared data (scenes, timings, cues, figures).
// Figures match the submitted report 05_report/REPORT_FINAL.docx (Tables 1, 5, 6; sections 1.1-3.2). Update them here only.
window.SAWIT = {};

// Talk = 12:30 (D48). Q&A fills 12:30-15:00. dur in seconds; start is computed.
SAWIT.SCENES = [
  { id: "hook", title: "Record harvest, missing harvesters", speaker: "[Member 1]", dur: 35,
    cues: ["Let the three counters run. Say the hook line slowly.",
           "Title appears: introduce SawitSense and the team in one sentence."] },
  { id: "case", title: "The case: FELDA, SD Guthrie, IOI", speaker: "[Member 1]", dur: 60,
    cues: ["Three operating models: settler scheme, multinational, digitising group.",
           "Who uses it and who is affected.",
           "Same weak point everywhere: manual decisions, records kept apart. Hand over to [Member 2]."] },
  { id: "problems", title: "Three problems, ranked", speaker: "[Member 2]", dur: 95,
    cues: ["P1: ripe bunches go over-ripe because harvesters are missing; rounds stretch from 10-12 to ~20 days. RM2.2 bn per 0.5 OER point (our calculation).",
           "P2: press for the X-ray. Ganoderma is invisible until 60-70 % infected; -43 % in 6 months.",
           "P3: MSPO records (fertilising, traceability, GHG reporting) + EUDR from 30 Dec 2026; fertiliser is ~30 % of cost.",
           "Ranking: four criteria, P1 > P2 > P3. They share the same scarce labour."] },
  { id: "cognitive", title: "Why cognitive, not conventional", speaker: "[Member 2]", dur: 55,
    cues: ["Conventional methods on the left: all need scarce people.",
           "P1 flips: computer vision + harvest window + crew optimisation.",
           "P2 flips: satellite -> drone -> ground screening. Screening, not diagnosis (best Malaysian model: 74 % of early infections).",
           "P3 flips: reasoning + explanation. Read the counterfactual aloud. Hand over to [Member 3]."] },
  { id: "sawitsense", title: "Meet SawitSense", speaker: "[Member 3]", dur: 40,
    cues: ["Sawit = oil palm; sense = sensing and sense-making. Five functions, one per decision.",
           "The users: each gets the view they need."] },
  { id: "architecture", title: "Architecture", speaker: "[Member 3]", dur: 75,
    cues: ["The layers build from the bottom up. Press once per layer.",
           "1 Data sources: satellite, drone, soil sensors, bunch photos, ERP, MSPO standard.",
           "2 Ingestion and big data.",
           "3 Cognitive services: the brain.",
           "4 Cloud and deployment, including the edge for offline blocks.",
           "5 Applications: what each user touches.",
           "Cross-cutting: residency, security, explainability, evidence log, human review.",
           "Built on Microsoft Azure, our chosen platform. Personal data stays in Malaysia West; Azure ML, ledger and OpenAI in Southeast Asia get non-personal or hashed data only. Hand over to [Member 4]."] },
  { id: "roadmap", title: "Integration, roadmap and risks", speaker: "[Member 4]", dur: 90,
    cues: ["Integration: SAP ERP, mill grading, MSPO reporting, Microsoft 365, field data via LoRaWAN -> Event Grid MQTT.",
           "Roadmap: pilot -> scale and integrate -> optimise and extend. Measure a baseline first.",
           "Risks on likelihood x impact. Click a chip to show its mitigation.",
           "Top two risks are data and people, so a human approves every decision in the pilot. Hand over to [Member 5]: 'let's show you one'."] },
  { id: "demo", title: "Live demo: one dashboard, every model", speaker: "[Member 5] + [Member 3]", dur: 165,
    cues: ["[M5] 0:00 Header: one chip per model, each with an honest label (REAL DATA / PROVISIONAL (M1) / RULE-BASED / SIMULATED / KNOWLEDGE-BASED); summaries chip TEMPLATE or AI-PHRASED. [M3] clicks map layer NDVI (B2, C1 flagged), then back to Soil action.",
           "[M5] 0:25 Dry pot, press send. Decision flow: reading -> rules fired -> tree path -> IRRIGATE + counterfactual -> plain summary (chip) -> hash linked to the previous record. Strip wraps to a second row: [M3] scrolls down a little if summary, review and hash are below the frame.",
           "[M5] 0:50 Pour ~100 mL, press send. New dot on the timeline, flow turns OK, new hash. If the clock is past 8:35, skip the PLAIN cup beat.",
           "[M5] 1:05 Probes to PLAIN cup ([Member 4] holds it ready), press send: FERTILISE, SIMULATED agronomy label. Say 'after fertilising, the same rule says skip'. No NUTRIENT cup.",
           "[M5] 1:20 D1 test-split FFB print under the camera; [M3] clicks Capture. Grade, confidence, heat-map overlay (slide opacity), M1 chip PROVISIONAL, M2 harvest advice RULE-BASED. No accuracy figure.",
           "[M3] 1:45 Crew allocation (SIMULATED estate): crew 30 -> 20, bunches at risk rise. SKIP if the master clock is past 9:15.",
           "[M3] 2:00 Cascade: satellite z-scores flag B2, C1 (SIMULATED). Pick D4 tile, Run detector, scroll down: palm boxes (M4), red suspect (M3), ILLUSTRATIVE; then the ground-check list. 'Screening, not diagnosis.'",
           "[M5] 2:30 [M3] clicks Verify chain: green links; MSPO coverage bars; open the audit pack. 'And that evidence log is our main idea.'"] },
  { id: "novelty", title: "Novelty: explain-to-audit", speaker: "[Member 5]", dur: 65,
    cues: ["Every decision is a record: data, model, explanation, counterfactual, approval, block, MSPO clause. Each record is hashed and chained.",
           "Click 'Tamper' (pH 3.8 -> 5.0). The chain breaks from record 3. Then Undo: VERIFIED.",
           "Five things off-the-shelf tools (even SawitSCAN) don't do. Keep it short. Hand over to [Member 4]."] },
  { id: "extension", title: "Extension", speaker: "[Member 4]", dur: 45,
    cues: ["Medium term: yield forecasting, GHG inputs, mills join. Long term: FELDA settlers + sector-wide benchmark.",
           "Other sectors: EUDR's seven commodities; rubber is next.",
           "Evolution: estate tool -> shared traceability layer -> reusable pattern. Hand over to [Member 1]."] },
  { id: "close", title: "Close", speaker: "[Member 1]", dur: 25,
    cues: ["The hook numbers return with the SawitSense answers.",
           "Closing line, then 'Questions?' Q&A runs to 15:00."] }
];
(function () { let t = 0; for (const s of SAWIT.SCENES) { s.start = t; t += s.dur; } SAWIT.TALK_S = t; })();
SAWIT.SLOT_S = 15 * 60;

SAWIT.fmt = function (s) {
  const neg = s < 0; s = Math.abs(Math.round(s));
  return (neg ? "-" : "") + Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
};

// Demo estate (SIMULATED), mirrors 03_software/src/static/precomputed/estate_blocks.json
SAWIT.BLOCKS = [
  { id: "A1", over: 0.07, ripe: 690, z: -0.61 }, { id: "A2", over: 0.21, ripe: 292, z: -0.64 },
  { id: "A3", over: 0.08, ripe: 376, z: -1.04 }, { id: "B1", over: 0.25, ripe: 529, z: -0.61 },
  { id: "B2", over: 0.06, ripe: 375, z: -2.10 }, { id: "B3", over: 0.03, ripe: 277, z: -0.37 },
  { id: "C1", over: 0.14, ripe: 556, z: -1.58 }, { id: "C2", over: 0.06, ripe: 208, z: -0.93 }
];

// Demo beats (D70 dashboard, panels D0-D9): which dashboard element each beat scrolls to (ids from 03_software/src/static/index.html;
// "mode" is the header pill, so beat 1 shows the top of the page: model chips, brief and estate map)
SAWIT.DEMO_BEATS = [
  { t: "0:00", who: "M5", label: "Model chips + estate map", panel: "mode" },
  { t: "0:25", who: "M5", label: "Dry pot: decision flow to hash", panel: "flow-card" },
  { t: "0:50", who: "M5", label: "Water: OK + new hash", panel: "flow-card" },
  { t: "1:05", who: "M5", label: "PLAIN cup: FERTILISE (simulated)", panel: "rec-card" },
  { t: "1:20", who: "M5", label: "Camera: grade + heat-map", panel: "cam-card" },
  { t: "1:45", who: "M3", label: "Crew allocation (skippable)", panel: "harvest-card" },
  { t: "2:00", who: "M3", label: "Drone tile + ground-check list", panel: "cascade-card" },
  { t: "2:30", who: "M5", label: "Verify chain + MSPO audit pack", panel: "ev-card" }
];

// Evidence chain for the tamper moment (illustrative records; same scheme as evidence.py: sha256(prev + body))
SAWIT.CHAIN = [
  { id: "EV-0101", block: "B2", decision: "IRRIGATE", reason: "moisture 24 % < 30 %", cf: "OK at moisture >= 30 %", approval: "approved: agronomist", clause: "MS 2530 4.5.5" },
  { id: "EV-0102", block: "B2", decision: "FERTILISE", reason: "nutrients 0.6 x block baseline", cf: "skip at >= 1.3 x baseline", approval: "approved: agronomist", clause: "MS 2530 4.1.3.1" },
  { id: "EV-0103", block: "C1", decision: "LIME NOW", reason: "pH 3.8: more acidic than the KB band", cf: "fertilise inside the optimal band", approval: "approved: agronomist", clause: "MS 2530 4.1.3.1", editable: true },
  { id: "EV-0104", block: "C1", decision: "HARVEST: RIPE", reason: "ripeness grade + heat-map reviewed", cf: "re-check in 3 days if under-ripe", approval: "approved: mandore", clause: "MS 2530 4.1.3.1" },
  { id: "EV-0105", block: "B2", decision: "GROUND CHECK", reason: "NDVI z -2.1; neighbour of confirmed palm", cf: "no check if z > -1.5", approval: "override: re-check in 30 days", clause: "MS 2530 4.1.3.5" }
];

// Table 6 (report 2.5): prioritised risk register
SAWIT.RISKS = [
  { n: 1, cat: "tech", L: 3, I: 3, risk: "Cold start: no labelled estate data; best research model detects only 74 % of early-infected palms", mit: "Rule-based agronomic logic with human review; Ganoderma as screening with ground confirmation; validation on Malaysian images before go-live; retrain on pilot data when drift is detected", owner: "Data science lead" },
  { n: 2, cat: "ops", L: 3, I: 2, risk: "Low adoption and trust in a largely foreign, mixed-literacy workforce", mit: "Multilingual counterfactual explanations; one-tap approve/override; mandore champions; paper fallback in pilot", owner: "Estate manager" },
  { n: 3, cat: "tech", L: 2, I: 3, risk: "Legacy SAP customisation; weak coverage on remote blocks", mit: "Read-only integration first, write-back in phase 2; block-master clean-up; edge buffering with local rules", owner: "IT lead" },
  { n: 4, cat: "vendor", L: 2, I: 2, risk: "Platform lock-in", mit: "Open formats (ONNX, STAC, Kafka protocol, MLflow); containerised API; AWS documented as fallback", owner: "Architecture board" },
  { n: 5, cat: "vendor", L: 2, I: 2, risk: "Enterprise spend growth (GPU training, endpoints, messages)", mit: "Budgets and alerts; edge aggregation; scheduled autoscale; drift-triggered retraining; quarterly FinOps review", owner: "Finance and IT" },
  { n: 6, cat: "vendor", L: 2, I: 2, risk: "Key services not offered in Malaysia West; PDPA cross-border transfer; vendor withdrawal of managed features", mit: "Residency split, only non-personal or hashed data offshore; template text if the LLM is unavailable; DPO approval before phase 2; open-source fallbacks for explanation components", owner: "DPO (data protection officer)" }
];
