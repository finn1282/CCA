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
           "Same weak point everywhere: manual decisions, records kept apart. 'Here is what that costs.'"] },
  { id: "problems", title: "Three problems, ranked", speaker: "[Member 1]", dur: 95,
    cues: ["P1: ripe bunches go over-ripe because harvesters are missing; rounds stretch from 10-12 to ~20 days. RM2.2 bn per 0.5 OER point (our calculation) counts up.",
           "P2: press for the X-ray. Ganoderma is invisible until 60-70 % infected; -43 % in 6 months.",
           "P3: MSPO records (fertilising, traceability, GHG reporting) + EUDR from 30 Dec 2026 (days count down); fertiliser is ~30 % of cost.",
           "Ranking: four criteria, P1 > P2 > P3. They share the same scarce labour. HANDOVER to [Member 2]: 'why it has to be cognitive'."] },
  { id: "cognitive", title: "Why cognitive, not conventional", speaker: "[Member 2]", dur: 55,
    cues: ["Conventional methods on the left: all need scarce people.",
           "P1 flips: computer vision + harvest window + crew optimisation.",
           "P2 flips: satellite -> drone -> ground screening. Screening, not diagnosis (best Malaysian model: 74 % of early infections).",
           "P3 flips: reasoning + explanation. Read the counterfactual aloud. Go straight on to SawitSense."] },
  { id: "sawitsense", title: "Meet SawitSense", speaker: "[Member 2]", dur: 40,
    cues: ["Sawit = oil palm; sense = sensing and sense-making. Five functions, one per decision.",
           "The users: each gets the view they need."] },
  { id: "architecture", title: "Architecture", speaker: "[Member 2]", dur: 75,
    cues: ["The layers build from the bottom up. Press once per layer; a pulse runs up to each new layer.",
           "1 Data sources: satellite, drone, soil sensors, bunch photos, ERP, MSPO standard.",
           "2 Ingestion and big data.",
           "3 Cognitive services: the brain.",
           "4 Cloud and deployment, including the edge for offline blocks.",
           "5 Applications: what each user touches.",
           "Cross-cutting: residency, security, explainability, evidence log, human review.",
           "Built on Microsoft Azure, our chosen platform. Personal data stays in Malaysia West; Azure ML, ledger and OpenAI in Southeast Asia get non-personal or hashed data only. HANDOVER to [Member 3]."] },
  { id: "roadmap", title: "Integration, roadmap and risks", speaker: "[Member 3]", dur: 90,
    cues: ["Integration: SAP ERP, mill grading, MSPO reporting, Microsoft 365, field data via LoRaWAN -> Event Grid MQTT.",
           "Roadmap: pilot -> scale and integrate -> optimise and extend. Measure a baseline first.",
           "Risks on likelihood x impact. Click a chip to show its mitigation.",
           "Top two risks are data and people, so a human approves every decision in the pilot. 'Let us show you one of those decisions, live.' Walk to the table."] },
  { id: "demo", title: "Live demo: one dashboard, every model", speaker: "[Member 3] -> [Member 4] at 1:45 · [Member 2] operates", dur: 165,
    cues: ["[M3] 0:00 ESTATE view. Mode pill (CLOUD Azure; LAPTOP offline backup only after F). Model chips with honest labels: M1 PROVISIONAL, M2 RULE-BASED, M3/M4/M5 REAL DATA, M6/F2 SIMULATED, M7 KNOWLEDGE-BASED, NLP TEMPLATE or AI-PHRASED. [M2] clicks the NDVI map tab (real Sentinel-2 flags three blocks), then Soil action.",
           "[M3] 0:25 DECISIONS view. Dry pot, press send. Numbered flow: 1 reading -> 2 rules fired -> 3 M6 tree -> 4 recommendation IRRIGATE + 'would be OK if' -> 5 summary (chip) -> 6 human review -> 7 evidence hash. Fits the frame, no scrolling.",
           "[M3] 0:50 DECISIONS view. Pour ~100 mL, press send. New dot on the timeline, flow turns WATCH (amber: tap water pH > 6.5, D117), new hash. If the clock is past 8:35, skip the PLAIN cup beat.",
           "[M3] 1:05 ESTATE view, Recommendation card. Probes to the PLAIN cup ([Member 1] holds it), press send: FERTILISE, SIMULATED agronomy label. Say 'after fertilising, the same rule says skip'.",
           "[M3] 1:20 HARVEST view. [M2] runs ./upload.sh 1_ripe_FullyRipe1032.jpg (uploaded D1 held-out test photo, say so; D118). Grade, confidence, heat-map (slide opacity), M1 PROVISIONAL, M2 advice RULE-BASED. No accuracy figure. HANDOVER to [Member 4].",
           "[M4] 1:45 HARVEST view, Crew allocation (SIMULATED estate): [M2] drags crew 30 -> 20, bunches at risk rise. SKIP if the master clock is past 9:15 (M4 starts at the cascade).",
           "[M4] 2:00 SCREENING view: 1 satellite (REAL DATA, three blocks below z -1.5) -> 2 drone tile: [M2] keeps the D4 tile, clicks Run detector: palm boxes (M4), red suspect (M3), ILLUSTRATIVE -> 3 ground-check list. All three columns fit. 'Screening, not diagnosis.'",
           "[M4] 2:30 EVIDENCE view. [M2] clicks Verify chain: links green; MSPO coverage on the right; opens the MSPO audit pack. 'And that evidence log is our main idea.'"] },
  { id: "novelty", title: "Novelty: explain-to-audit", speaker: "[Member 4]", dur: 65,
    cues: ["The flow strip runs reading -> rules -> recommendation -> summary -> hash, and the five records drop into the chain. Every decision is a record: data, model, explanation, counterfactual, approval, block, MSPO clause.",
           "[M2] clicks 'Tamper' (pH 3.8 -> 5.0). The break runs from record 3 to the end. Then Undo: re-verifies left to right, VERIFIED.",
           "Five things off-the-shelf tools (even SawitSCAN) don't do. Keep it short and go straight on."] },
  { id: "extension", title: "Extension", speaker: "[Member 4]", dur: 45,
    cues: ["Medium term: yield forecasting, GHG inputs, mills join. Long term: FELDA settlers + sector-wide benchmark.",
           "Other sectors: EUDR's seven commodities; rubber is next.",
           "Evolution: estate tool -> shared traceability layer -> reusable pattern. Go straight on to the close."] },
  { id: "close", title: "Close", speaker: "[Member 4]", dur: 25,
    cues: ["The hook numbers return with the SawitSense answers.",
           "Closing line, then 'Questions?' Q&A runs to 15:00; each member takes their own part first (SCRIPT.md Q&A bank)."] }
];
// 4 speakers (D109): who talks when, on the master clock (seconds). Used by the presenter view for handover warnings.
SAWIT.SPEAKERS = [
  { who: "[Member 1]", part: "Opening, case, problems", from: 0, to: 190 },
  { who: "[Member 2]", part: "Why cognitive, SawitSense, architecture (then demo operator)", from: 190, to: 360 },
  { who: "[Member 3]", part: "Integration, roadmap, risks; demo 0:00-1:45", from: 360, to: 555 },
  { who: "[Member 4]", part: "Demo 1:45-2:45, novelty, extension, close", from: 555, to: 750 }
];
(function () { let t = 0; for (const s of SAWIT.SCENES) { s.start = t; t += s.dur; } SAWIT.TALK_S = t; })();
SAWIT.SLOT_S = 15 * 60;

SAWIT.fmt = function (s) {
  const neg = s < 0; s = Math.abs(Math.round(s));
  return (neg ? "-" : "") + Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
};

// Demo estate motif (SIMULATED, illustrative): the same 3 x 3 block grid as the dashboard's Estate view
// (03_software/src/static: DEMO-A1 ... C3). "over" only sets how many ripe bunches turn over-ripe in the P1 animation.
SAWIT.BLOCKS = [
  { id: "A1", over: 0.07 }, { id: "A2", over: 0.21 }, { id: "A3", over: 0.08 },
  { id: "B1", over: 0.25 }, { id: "B2", over: 0.06 }, { id: "B3", over: 0.03 },
  { id: "C1", over: 0.14 }, { id: "C2", over: 0.06 }, { id: "C3", over: 0.10 }
];

// Demo beats (D106/D108 dashboard: nav rail views Estate / Decisions / Harvest / Screening / Evidence / Models).
// panel = the dashboard anchor; its hash router opens the view that holds the card. view = the view name shown on screen.
// still = rehearsal screenshot shown only if the dashboard is unreachable (labelled "not live").
SAWIT.DEMO_BEATS = [
  { t: "0:00", who: "M3", view: "Estate", label: "Mode pill, model chips, block map", panel: "mode", still: "img/still-estate.jpg" },
  { t: "0:25", who: "M3", view: "Decisions", label: "Dry pot: flow to the hash", panel: "flow-card", still: "img/still-decisions.jpg" },
  { t: "0:50", who: "M3", view: "Decisions", label: "Water: WATCH + new hash", panel: "flow-card", still: "img/still-decisions.jpg" },
  { t: "1:05", who: "M3", view: "Estate", label: "PLAIN cup: FERTILISE (simulated)", panel: "rec-card", still: "img/still-estate.jpg" },
  { t: "1:20", who: "M3", view: "Harvest", label: "Photo upload: grade + heat-map", panel: "cam-card", still: "img/still-harvest.jpg" },
  { t: "1:45", who: "M4", view: "Harvest", label: "Crew allocation (skippable)", panel: "harvest-card", still: "img/still-harvest.jpg" },
  { t: "2:00", who: "M4", view: "Screening", label: "Satellite, drone, ground check", panel: "cascade-card", still: "img/still-screening.jpg" },
  { t: "2:30", who: "M4", view: "Evidence", label: "Verify chain + MSPO audit pack", panel: "ev-card", still: "img/still-evidence.jpg" }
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

// Member names (D119): kept out of the public repo. Put them in the git-ignored config.local.js:
// window.SAWIT_LOCAL = { token: "…", names: ["Full 1", "Full 2", "Full 3", "Full 4"], short: ["Short 1", …] };
(function () {
  const L = window.SAWIT_LOCAL || {}, N = L.names, S = L.short || [];
  if (!Array.isArray(N)) return;
  const rep = (s) => s.replace(/\[Member ([1-4])\]/g, (m, i) => N[i - 1] || m)
                      .replace(/\[M([1-4])\]/g, (m, i) => (S[i - 1] ? "[" + S[i - 1] + "]" : m));
  const walk = (o) => { for (const k in o) { if (typeof o[k] === "string") o[k] = rep(o[k]); else if (o[k] && typeof o[k] === "object") walk(o[k]); } };
  walk(window.SAWIT);
  const dom = () => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) if (/\[M(ember )?[1-4]\]/.test(n.nodeValue)) n.nodeValue = rep(n.nodeValue); };
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", dom) : dom();
  let q = 0; new MutationObserver(() => { if (!q && document.body) q = requestAnimationFrame(() => { q = 0; dom(); }); }).observe(document.documentElement, { childList: true, subtree: true, characterData: false });
})();
