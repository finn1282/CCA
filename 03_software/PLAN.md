# Software & Cloud AI — PLAN

> Owner: Software & Cloud AI member. Status: **Step 1 rulings done (SW-P1–P8 accepted, D24–D29); Step 2 delivered. New: §7 D70 build plan (2026-12-13), proposals SW-P9–SW-P13 pending Lead rulings.** 
> Inputs read: SPEC, PROJECT_PLAN, DECISIONS D1–D23, INTERFACES v0.1, assignment PDF pp.5–8 (Fig. 4, Fig. 6), `01_research/00_baseline_brief.md`, 01–05, `sources.md`.
> Two layers of truth (D20): docs 01–05 = report-facing, fully Azure-native, capability-justified (D23). `src/`, `training/`, 06, 07 = actual build (Kaggle/CPU training, Azure for Students deployment, Earth Engine pre-compute).

## 1. Approach

### 1.1 What the system is (one paragraph)
A cognitive decision-support platform for an estate (working name **SawitSense**, see SW-P1) that fuses three inputs from the brief (Sentinel-2 satellite, UAV imagery, IoT soil sensors) plus ground images and estate records into four explained decisions: **where to harvest and with whom** (O1, P1), **which palms to check for Ganoderma first** (O2, P2), **what to apply to each block** (O3, P3) and **an audit-ready MSPO evidence log + productivity KPIs** (O4, P3). Every decision is stored with its inputs, model version, explanation and geolocation → "explain-to-audit" (D18).

### 1.2 Models (consistent with D16; simulated parts labelled)
| ID | Outcome | Data | Method (build) | Explainability | Status |
|---|---|---|---|---|---|
| M1 Ripeness | O1 | D1 train/val (Indonesia) → **D2 test (Malaysia)**, 4 harmonised classes `unripe/underripe/ripe/overripe` (D2 Empty/Damaged excluded) | EfficientNet-B0 transfer learning (frozen-backbone head first, then partial fine-tune), export **ONNX** for CPU inference | **CAM from final-layer weights** (exactly Grad-CAM for a GAP→linear head, so no gradients/torch needed at inference) + per-class probabilities | Real data |
| M2 Harvest window | O1 | M1 output + ripening rule 19–24 weeks after anthesis (RAMLI2026) | Rule: class → "harvest now / next round in N days" | Rule trace | **Rule-based / SIMULATED schedule** |
| M3 Ganoderma screening | O2 | D4 UAV RGB, provided geographic split | YOLOv8n detector, class weights; report Ganoderma recall (stretch, see SW-P6) | Box + confidence; rank list | Real data (RGB proxy for multispectral) |
| M4 Palm count | O2/O4 | D4 boxes collapsed to "palm" | same YOLO model, one class | — | Real data (stretch) |
| M5 Satellite stress | O2/O4 | Sentinel-2 L2A + Cloud Score+ + global oil-palm mask (GEE) over a real Malaysian estate AOI | Monthly NDVI median per block → z-score anomaly; pre-computed, exported PNG/GeoJSON | z-score + time-series plot | Real data, unlabelled |
| M6 Fertiliser / irrigation | O3 | **SIMULATED** dataset from D17 thresholds + noise; live soil readings | **Hybrid:** rule engine (D17, hard safety guard) + shallow decision tree / gradient boosting for confidence & ranking | Rule IDs + SHAP top features + **counterfactual** ("would be OK if pH ≥ 4.2") | **SIMULATED agronomy** |
| M7 Compliance reasoner | O4 | Evidence log + MSPO MS 2530:2022 criteria map (MPOCC-P21) | Knowledge base (criterion → required evidence) + coverage check | Which criterion each record satisfies / what is missing | Knowledge-based |

No public yield or harvest-timing dataset exists (SPEC §8) → yield **forecasting** is described report-facing as a medium-term capability that the pilot's own logged data enables; the build shows NDVI-trend and evidence-log KPIs only.

### 1.3 Actual build (internal)
- **Backend:** Python FastAPI + SQLite (file on persistent storage) — ingest soil JSON, rules+ML recommender, ONNX image endpoint, evidence log (SHA-256 hash chain), pre-computed satellite/drone panels, harvester view.
- **Simulator:** emits realistic soil payloads (scenarios: normal, dry, acidic, low-nutrient, over-fertilised) → demo works without hardware.
- **Dashboard:** one static page served by FastAPI (vanilla JS, Chart.js + Leaflet **vendored locally**, no CDN dependency on presentation day), polls API every 2 s; panels: live readings, recommendation + reasoning, camera result + heatmap, satellite/drone pre-computed, evidence log, harvester view (mobile layout).
- **Deploy:** Azure App Service (Linux, Python) + Blob Storage on Azure for Students; **local fallback** = same app on the presenting laptop (`uvicorn`, ESP32s point at laptop IP). Training: Kaggle notebook, with a **CPU path** that runs on an ordinary laptop (feature extraction + head training) so training is not blocked on accounts (see Open issues).
- Mapped to production Azure equivalents in `07_actual_build_vs_target.md`.

### 1.4 Report-facing target (docs 01–05)
Adapted Fig. 4: **Data sources** (Sentinel-2/Landsat, UAV, IoT soil nodes, field images, estate ERP, weather, MSPO records) → **Ingestion & big data** (**Event Grid MQTT broker with certificate-based client registration, no IoT Hub/DPS — D57 supersedes the IoT Hub + DPS wording this plan originally had**, Azure IoT Operations at estate edge, Event Hubs for ERP/weather streams, Data Lake Storage Gen2 bronze/silver/gold, Planetary Computer STAC for Sentinel-2) → **Cognitive services** (Azure ML models M1–M6, MSPO/MPOB knowledge base M7, reasoning/prioritisation cascade, NLP: plain-language explanations + audit narrative via Azure OpenAI, analytics) → **Cloud & deployment** (Azure ML managed endpoints, registry, pipelines, Responsible AI dashboard, data-drift monitoring; Container Apps/Functions; Malaysia West) → **Application** (manager dashboard/Power BI, harvester mobile app, agronomist review queue, MSPO audit pack) with cross-cutting PDPA 2010 residency, Entra ID, Key Vault, Purview governance, tamper-evident ledger (Azure Confidential Ledger, see SW-P4). Every choice justified by capability only (D23); cost appears only as a vendor & cost risk.

## 2. Task breakdown, order, dependencies

| # | Task (Step 2) | Output | Depends on | Others depend on it |
|---|---|---|---|---|
| T0 | `.gitignore` (data/, models/, .venv, secrets), README | 03_software/ | — | — |
| T1 | API contract v0.2 draft (`05_api_spec.md`) | 05 | Lead ruling SW-P2/P3 | **Hardware firmware**, SW tester |
| T2 | FastAPI skeleton: `/readings`, rules engine (D17), evidence log, `/health` + simulator + dashboard skeleton | `src/` | T1 | Presentation (embeds dashboard), SW tester |
| T3 | M6 simulated dataset + tree/GBM + SHAP + counterfactual | `training/fertiliser/`, `src/` | T2 | — |
| T4 | M1 training notebook (Kaggle) + CPU script; metrics on D1 test and D2 Malaysian test; ONNX export | `training/ripeness/`, `models/` (gitignored) | D1/D2 download | T5 |
| T5 | `/infer/ripeness` (ONNX + CAM heatmap) + M2 harvest rule + harvester allocation | `src/` | T4 | Hardware ESP32-CAM, Presentation |
| T6 | M5 Earth Engine script → NDVI anomaly PNG/GeoJSON; M3 YOLOv8n on D4 (stretch) → screening panel; cascade ranking | `training/satellite/`, `training/ganoderma/`, `src/static/precomputed/` | GEE account (Open issue) | Presentation visuals |
| T7 | Smoke test simulator → API → dashboard, record in README | README | T2–T5 | SW tester gate |
| T8 | Docs 01–04 (report-facing, cited) | 01–04 | Rulings; T4 metrics for 03 | **Report** Part 2/3, Technical summary |
| T9 | Deploy to Azure for Students; `06_implementation_guide_beginner.md`; `07_actual_build_vs_target.md` | 06, 07 | Azure sign-up (Open issue) | Presentation (live URL), HW (endpoint URL) |

Order: T0 → T1 → T2 → (T3 ∥ T4) → T5 → T6 → T7 → T8 → T9. Docs 01–02 can be drafted in parallel with T2 once SW-P1/P4/P5 are ruled. Target: code + smoke test by **30 Nov**, docs by **2 Dec**, deployment by **3 Dec** (P2 gate).

```mermaid
flowchart LR
  L[Lead rulings] --> T1[API v0.2] --> T2[Backend+sim+dashboard]
  T1 --> HW[Hardware firmware]
  T2 --> T3[M6 simulated recommender]
  D[D1/D2 download] --> T4[M1 training] --> T5[Image endpoint + harvest]
  GEE[GEE account] --> T6[NDVI + Ganoderma panels]
  T3 & T5 & T6 --> T7[Smoke test] --> T9[Azure deploy + guide]
  T4 --> T8[Docs 01-04] --> REP[Report / Tech summary]
  T2 --> PRES[Presentation embeds dashboard]
```

## 3. Ideas (beyond the brief) — Part 3 novelty, all building on D18
1. **Tamper-evident explain-to-audit ledger.** Each decision record = input snapshot + model version + explanation + counterfactual + human approve/override + block geolocation + MSPO criterion IDs, chained by SHA-256 (build) / Azure Confidential Ledger (target). One click exports an **MSPO audit pack** (per block, per period) and a verification check proves nothing was edited afterwards. Grounded in MS 2530:2022 records/traceability/GHG criteria (MPOCC-P21) and EUDR geolocation gaps (MSPO-EFI2025). Turns compliance from paperwork into a by-product of operations.
2. **Counterfactual + plain-language explanations** for every recommendation ("Lime: pH 3.8 is below 4.0; if pH were ≥ 4.2 the action would be OK") — readable by a supervisor, not just a data scientist; multilingual (BM/EN, Bahasa Indonesia/Nepali for foreign harvesters) as a target-design feature, template-based in the build.
3. **Satellite → drone → ground cascade with spatial priority.** Sentinel-2 anomaly selects blocks → UAV model scores palms → ground check list ranked by P(Ganoderma) × proximity to confirmed cases (BSR spreads root-to-root to neighbours — source requested) → "screening, not diagnosis" (SPEC §8). Saves scarce labour, links P2 to P1.
4. **Harvester allocation from ripeness.** Ripe-bunch estimate per block (M1+M2) + crew availability → greedy assignment of the limited crew to blocks with most ripe FFB this round; directly attacks P1 instead of only reporting ripeness.
5. **Human-in-the-loop learning loop.** Low-confidence results go to an agronomist review queue; their corrections become new labels and trigger Azure ML retraining (MLOps story, closes the data gap for M2/M6 in the pilot).
6. **Cross-country validation.** Train on Indonesian D1, test on Malaysian D2 and report the drop honestly — uncommon in student work and credible for "validated on Malaysian estates".
7. **Extension (Part 3, 2 marks):** same stack for rubber and cocoa (EUDR commodities), smallholder app via cooperatives/MPOB, carbon/N₂O accounting from the fertiliser log.

## 4. Conflicts / gaps found
1. **Recommendation action enum too narrow (INTERFACES v0.1).** D17 and `05_hardware_notes.md` §3 define *watch* (pH 4.0–4.2), *flag* (pH > 5.5), *drainage warning* (moisture > 80 %) and *over-fertilised → skip round* (TDS high), but the response enum is only `fertilise|irrigate|lime|ok`, and one reading can trigger several actions. → SW-P2.
2. **Payload carries both `tds_ppm` and `ec_us_cm`**, but the hardware only has a TDS sensor; EC ≈ TDS/0.5 is a derived approximation (DFR-SEN0244). Sending both invites inconsistency. → SW-P3.
3. **`ts` needs NTP on the ESP32**; if Wi-Fi/NTP fails the timestamp is wrong. → SW-P3 (server adds `received_at`; `ts` optional).
4. **TDS "calibrated on the day" has no owner/location** in INTERFACES. → SW-P3 (backend stores per-device calibration, set from the dashboard).
5. **Brief item 3 asks for an O4 "yield" model** but no public yield data exists (SPEC §8). → handled as M7 + NDVI KPIs; yield forecasting is target-design only (labelled). → SW-P5.
6. **Fig. 4 has an NLP box; our design had none.** → SW-P5 adds NLP (plain-language explanations + audit narrative).
7. **ESP32-CAM "HTTP trigger" cannot work from the cloud** (device is behind the venue NAT). → SW-P3: button press primary; optional poll of a command endpoint.
8. **Internal only:** Azure for Students may restrict regions; if Malaysia West is not allowed for the student subscription, the build deploys to Southeast Asia — the report-facing design stays Malaysia West. Also IoT Hub F1 allows 8,000 msgs/day, below 10 s × 24 h (8,640) → demo uses HTTPS direct (SW-P3). *(Historical: since D57 the target has no IoT Hub at all; it uses the Event Grid MQTT broker.)*

## 5. Proposals

| ID | Proposal | Why (evidence) | Impact on other teams | Lead ruling |
|---|---|---|---|---|
| SW-P1 | App name: **SawitSense** (recommended; "sawit" = oil palm in Malay, "sense" = sensing + sense-making); alternatives *PalmPulse*, *Sawit360*. Tagline "From sensor to signed-off decision". | Local identity + says what it does; needs a quick name-collision check | Report, Presentation, dashboard title | ACCEPTED — SawitSense (name clash check in research wave 2) |
| SW-P2 | **INTERFACES v0.2 recommendation response:** keep `action`, `reason`, `confidence` (backward-compatible) and add `actions[]` (each `{action, severity, rule_id, reason}`), `counterfactual`, `simulated` (bool), `evidence_id`, `oled` (≤ 2 × 16-char lines), `led` (`green|amber|red`). Action enum: `ok \| irrigate \| drain \| lime \| fertilise \| skip_fertiliser \| watch`. Primary action priority: drain/irrigate > lime > fertilise/skip_fertiliser > watch > ok. | Conflict 1; D17; explain-to-audit (D18) needs an id per decision; node shows server's decision on OLED/LED | **Hardware:** parse `oled`/`led` from the POST response; keep local D17 pH/moisture rules only as offline fallback. SW tester: new fields | ACCEPTED with merge (v0.2 §2, §4) |
| SW-P3 | **Transport & payload v0.2:** HTTPS `POST /api/v1/readings` (JSON) returns the recommendation in the same response (no second call). Header `X-Device-Key` (per-device key in an uncommitted `secrets.h`). `ec_us_cm` optional (backend derives EC = TDS/0.5, labelled approximation); `ts` optional, server adds `received_at`; add optional `seq` (for offline buffer replay) and `rssi_dbm`. TDS low/high calibration stored in the backend per device (`PUT /api/v1/devices/{id}/calibration`, set from dashboard on the day). ESP32-CAM: `POST /api/v1/infer/ripeness` raw `image/jpeg` with `X-Device-Key`; trigger = button; optional `GET /api/v1/devices/{id}/commands` poll for a dashboard "capture" button. Response `{label, confidence, explanation}` kept + `class_probs`, `harvest_advice`, `heatmap_url`, `model_version`, `evidence_id`. TLS: root-CA pinned in firmware for Azure, plain HTTP allowed only for the local-laptop fallback. MQTT/IoT Hub = report-facing target only *(target later changed to the Event Grid MQTT broker, D57)*. | Conflicts 2, 3, 4, 7; HTTPS is the simplest reliable path on ESP32 and keeps one endpoint for cloud + local fallback | **Hardware:** firmware HTTP client, headers, buffer/replay with `seq`, CA cert. Presentation: live URL. | ACCEPTED (v0.2 §1–3) |
| SW-P4 | **Part 3 novelty package (extends D18):** tamper-evident hash-chained evidence log with human approve/override + MSPO criterion mapping + one-click audit pack (Idea 1); counterfactual explanations (Idea 2); cascade with spatial priority (Idea 3); harvester allocation (Idea 4); HITL retraining loop (Idea 5). Target design names **Azure Confidential Ledger**; build uses SHA-256 chain in SQLite. | Rubric Part 3 rewards explainability, unique combinations, new interfaces (SPEC §2); MPOCC-P21, MSPO-EFI2025 | Report Part 3 and Presentation demo story (add "verify ledger" + "audit pack" moment); Research: sources requested | ACCEPTED (D28) |
| SW-P5 | **Cognitive-services scope:** O4 = knowledge-based MSPO compliance reasoner (M7) + NDVI/evidence KPIs, **no yield ML in the build** (yield forecasting = medium-term roadmap once estate data is logged). Add an **NLP** component to Fig. 4: plain-language/multilingual explanations and audit-narrative generation (Azure OpenAI in target design; template NLG in the build, no LLM dependency in the demo). | Conflicts 5, 6; honest data gaps (SPEC §8); Fig. 4 lists NLP | Report Part 1 capability table (NLP for P3), Part 2 technologies | ACCEPTED (D28) |
| SW-P6 | **Training scope:** M1 (must) — EfficientNet-B0 → ONNX, metrics on D1 test **and** D2 Malaysian test; M6 (must, simulated); M5 NDVI pre-compute (must, real Sentinel-2 if GEE access works, else Copernicus Browser export); **M3/M4 YOLOv8n on D4 = stretch** (train only if M1 is done by 28 Nov; otherwise show D4 ground-truth boxes labelled "dataset annotations, model in roadmap"). | Protects the demo-critical path; D4 1.12 GB + YOLO training is the costliest item | SW tester: what to verify; Presentation: which panels are real model output | ACCEPTED |
| SW-P7 | **Build platform specifics (internal, D20):** Azure App Service (Linux, Python) + Blob Storage for the API/dashboard; region Malaysia West if the student subscription allows, else Southeast Asia (internal only); local laptop fallback always ready. Training: Kaggle notebook **plus** a CPU-only script (frozen-backbone features + head) so the agent can produce a working model without Kaggle credentials. | No GPU/Kaggle/Azure CLI on the build machine; avoids blocking on accounts | Stakeholder: Azure sign-up + GEE registration (Open issues); SW tester: run both paths | ACCEPTED; accounts pending stakeholder (D29) |
| SW-P8 | **Research request** (appended to `01_research/REQUESTS.md` as R1): official docs for Azure services named in the target design (Azure ML managed endpoints / Responsible AI dashboard / data-drift monitoring, IoT Hub + DPS tiers, IoT Operations, Event Hubs, ADLS Gen2, Planetary Computer STAC, Azure OpenAI and Confidential Ledger availability in Malaysia West, Azure Maps, Purview, Logic Apps SAP connector); MS 2530:2022 criterion numbers for fertiliser records/traceability/GHG; PDPA 2010 cross-border transfer section; Ganoderma neighbour-spread evidence; typical harvesting round interval and harvester productivity. | Docs 02–04 need cited vendor capabilities (Research marked many as "not opened"); D11 citations in every section | Research wave 2 | ACCEPTED — research wave 2 dispatched |
| SW-P9 | **Dashboard-only API additions for D70 (no device-facing change):** `GET /api/v1/models` (model cards), `GET /api/v1/summary/{evidence_id}` + `GET /api/v1/summary/estate` (NLP), `GET /api/v1/drone/tiles` + `POST /api/v1/infer/drone` (admin token; M3/M4 CPU inference), plus additive fields inside new evidence records: M6 tree path (`output.ml.path`) and a raw CAM overlay URL (`cam_url`). `POST /readings`, `POST /infer/ripeness`, `/commands` and `/calibration` stay byte-compatible with INTERFACES v0.2.6 (the device response is built from a fixed key list, so the new `ml.path` never reaches the device). Documented in `05_api_spec.md` as "v0.2.6 + dashboard extensions (D70)" | D70(a) needs decision flow, model cards, live drone result and summaries; firmware is frozen at 0.2.6 (D61) | **Hardware: none.** SW tester: new endpoints + regression on the frozen device contract. Lead: decide whether INTERFACES.md records the dashboard extensions or only 05 does | ACCEPTED (D72) with S-28, S-30, S-36: endpoints recorded in 05_api_spec.md only (no Grafilab/Colab/student wording there); INTERFACES stays v0.2.6; add test that device responses incl. duplicate replay are byte-identical |
| SW-P10 | **Honest status labels and metric display on the dashboard (D51 extension):** every model card carries one label: REAL DATA · PROVISIONAL · SIMULATED · RULE-BASED · KNOWLEDGE-BASED · NOT AVAILABLE; NLP shows AI-PHRASED (model) or TEMPLATE. Metric numbers appear on model cards only for the **Colab** models (M1 final, M3/M4), tagged "internal test, not a field result"; the provisional M1 shows no number (D51). The drone panel states that D4 tiles are **Indonesian survey tiles displayed against a demo block** (illustrative mapping), and the satellite panel keeps SIMULATED until the GEE export exists | Q&A honesty (D20, D51); D4 (Indonesia) and M5 AOI (Johor) are different places | Presentation: what may be said aloud; Report: none (frozen, D59) | ACCEPTED (D72) with S-27: labels yes; no metric number visible by default; a number only collapsed, marked "internal test, n = …", after SW Verification reproduces it through the serving path |
| SW-P11 | **NLP (Grafilab) guard rails:** the LLM only rephrases a JSON of facts already produced by rules/models; a number-and-action guard rejects any output containing a number or action not in the facts (→ English template); 6 s timeout; cache by facts hash; never in the device request path; prompt holds block IDs, readings and rule text only (no names, keys or device secrets); **LLM text is not hashed into the evidence chain** (derived, non-authoritative; the audit pack may print it labelled "AI-phrased summary"). Base URL and model ID **TO CONFIRM** from the Grafilab console | D70(c); keeps "LLM never decides" verifiable; PDPA data minimisation | Presentation: say "the LLM phrases, the rules decide"; Q&A line in 07 maps it to Azure OpenAI (target) | ACCEPTED (D72) with S-33 + S-28: normalised number/negation/action guard, review notes not in prompt, review stores summary source + hash; LLM text out of hash chain; LLM call off the DB lock with an overall deadline |
| SW-P12 | **Azure-only hosting details (D70d):** App Service **B1 Linux** (not F1: 60 CPU-min/day and no Always On), Malaysia West else Southeast Asia (internal), one worker, SQLite on `/home/data` (persistent; `journal_mode=DELETE`, S-19) is sufficient — no Azure SQL/Cosmos; both ONNX models ship in the zip; Blob only for an after-demo DB backup. Devices' `API_BASE` = Azure URL (a `secrets.h` value, no firmware code change; soil node already pins DigiCert Global Root G2), `API_BASE_LOCAL` = laptop as the offline backup. Supersedes the D39 laptop-primary option for software docs (06, DEPLOY_AZURE, ALTERNATIVES) | D70(d); B1 limits fit (1 vCPU, 1.75 GB RAM, 10 GB `/home`) | Hardware: set `API_BASE` in `secrets.h` only. Presentation: `config.js` → Azure URL. Lead: update `briefs/software_coach.md` S7/S9 | ACCEPTED (D72) with S-34: B1 + SQLite on /home, Azure primary, laptop offline backup only (D39 laptop-primary retired); to stop billing scale to F1 or delete the RG; CA sentence = "both nodes, verified against the live chain on 13 Dec" |
| SW-P13 | **Software-coach sequence for D70** (Lead edits the brief; Software cannot edit `00_lead/`): S5 = Colab M1 (replaces Kaggle), new S5b = Colab M3/M4, new S7b = Grafilab key into `.env` then App Settings, S7 = Azure deploy as **primary** (not optional), S9 rehearsal includes the laptop offline-backup switch. Kaggle stays as a documented alternative for M1 only. Also: Ultralytics (AGPL-3.0) is used **only in Colab** for training/export; the API runs the exported ONNX with onnxruntime + numpy post-processing (no ultralytics/torch on App Service) | D65 sequence predates D70; keeps App Service image small; licence hygiene | Software coach log; no other team | ACCEPTED (D72) with S-29 order: Azure deploy + devices end-to-end + laptop drill first, Colab M1 in parallel, decision views, NLP (template then Grafilab), M3/M4 last; D4 URL (S-38) + AGPL notice (S-35); re-estimate 30–38 h SW / 7–10 h stakeholder. Lead updates software_coach brief |
| SW-P14 | **M1 export for Malaysian demo photos (proposal, 14 Dec, P2-4 finding):** the shipped `m1-effb0-0.2-colab` ONNX keeps the D1-trained head; on the D2 Malaysia test it scores 0.35 accuracy zero-shot (ripe recall 0.06, ripe → underripe; a D2 FFBtest ripe photo graded *underripe 95 %* in the P2-4 check). The notebook already measures a D2 head-adapted variant (0.92, training path) but does not export it. Options: (a) re-run the Colab M1 notebook with a flag that exports the adapted head (backbone unchanged, so only `fc_weight`/`fc_bias` in the JSON and the ONNX head change; then re-measure through the serving path); (b) keep the model and use D1 test photos (Indonesia) for the live camera beat; (c) keep both and show D2 photos only with the PROVISIONAL label. Recommend (a), with (b) as fallback if no Colab time | The live camera demo uses printed D2 FFBtest photos (06 §9); with the current model most ripe bunches are graded underripe on stage | Stakeholder: one ~15 min Colab re-run for (a); Software: small `train_m1.py`/notebook change + serving-path re-check; SW Verification re-checks | **Accepted option (b), D85 (stakeholder).** Shipped M1 kept; camera beat + fallback photo use D1 test-split photos (`training/ripeness/d1_test_photos.py`, 06 §9) |

## 6. Work unaffected by proposals (first on resume)
`.gitignore`, dataset download scripts (D1/D2), M1 training script, simulator scenarios, rule engine core using D17 numbers. Nothing touching the API shape, app name or report-facing docs until SW-P1–P5 are ruled.

---

## 7. D70 build plan (2026-12-13)

> Scope: the **actual build** only (D20 [BUILD] layer). The report is frozen (D59) and keeps describing the target (Azure ML, Azure OpenAI, Event Grid MQTT broker per D57). Order (D70): the stakeholder submits the report first (15 Dec 00:00), then this work runs with the software coach.
> This section is the plan; no implementation code was written with it. Code steps marked **SW** are pre-written by the Software member; steps marked **ST+coach** are run by the stakeholder with the software coach (D31: accounts, keys, Colab runs, Azure).
> Contract: INTERFACES **v0.2.6 stays frozen** with firmware 0.2.6 (D61). Everything below is backend/dashboard-only (SW-P9).

### 7.1 Visual dashboard: the single final output (D70a)
One page (`src/static/index.html` + `app.js` + `style.css`), served by the API, that links every model and shows how inputs, decisions and results change over time. The mobile `/harvester` page stays as is.

**Libraries (vendored in `src/static/vendor/`, no CDN, licence file next to each):** Chart.js 4 (already vendored, MIT) for all charts. Threshold bands are a ~30-line custom Chart.js plugin (filled rectangles drawn before the datasets), so no annotation plugin is needed. The block map, decision flow and hash chain are plain **SVG/HTML** built in `app.js`; drone boxes and the CAM overlay use **canvas**. No Leaflet (the NDVI result is a 3×3 block grid plus a PNG, not a slippy map). Fonts are system fonts.

**Polling budget (B1 has one vCPU):** `/latest` every 2 s; every other panel refreshes only when `evidence_count` changes or the user acts (block click, slider, Capture).

| # | Panel | Visual components and what changes over time | Models shown | Feeds (existing endpoints) | New / changed |
|---|---|---|---|---|---|
| D0 | Status bar | Mode pill (CLOUD/LOCAL), connection, chain status (green "N records intact" / red "broken at ev_…"), one chip per model with its status label (SW-P10), NLP source chip (AI-PHRASED / TEMPLATE) | all | `/health`, `/evidence/verify` | `/models` |
| D1 | Estate map | SVG 3×3 block grid (`DEMO-A1…C3`) with a layer switch: NDVI z (M5), ripe bunches and crew assigned (F2), latest soil action (M6 colour), drone suspects (M3), MSPO coverage (M7). Clicking a block filters D2–D7. Blocks pulse when a new decision arrives | M5, F2, M6, M3, M7 | `/satellite`, `/harvest/plan`, `/latest`, `/screening`, `/compliance/coverage?block_id=` | — |
| D2 | Live sensors | Tiles with sparklines; four Chart.js line charts (moisture, pH, TDS, soil temp) over `captured_at`, with **threshold bands** from `/meta` (moisture 30–80 % green; pH < 4.0 red, 4.0–4.2 amber, 4.2–5.5 green, > 5.5 amber; TDS baseline ± margin band once calibrated). Vertical markers where the recommended action changed, coloured by severity; buffered replays drawn hollow | rules, M6 | `/readings?device_id=&limit=`, `/meta`, `/latest` | — |
| D3 | **Decision flow + timeline** (centre-piece) | (a) Timeline strip: one dot per evidence record in lanes (soil, ripeness, drone, review), colour = action/severity, click to select. (b) Flow for the selected record, as linked step boxes that animate when a new record arrives: **reading** (values, age, buffered) → **rules fired** (rule IDs, the threshold each crossed) → **M6 tree path** (node conditions, leaf probabilities, agrees/disagrees) → **recommendation** (action, confidence, counterfactual) → **plain-language summary** (NLP, source chip) → **human review** (approve/override, by, time; Approve/Override buttons) → **evidence** (short `prev_hash → hash`, MSPO clauses, verify status) | rules, M6, M2, M1, NLP, M7 | `/evidence?limit=200`, `/evidence/{id}` (already returns record, reviews, `prev_hash`, `hash`), `/evidence/{id}/review`, `/evidence/verify` | `/summary/{id}`; tree path stored in new records (`output.ml.path`) |
| D4 | Ripeness (camera) | Bunch image with the **CAM heat-map as an overlay** (opacity slider) instead of side-by-side; class-probability bars; M2 harvest advice; strip of the last 8 captures (thumbnail, label, review flag). Capture button | M1, M2 | `/latest` (`ripeness`), `/evidence?kind=ripeness`, `/devices/cam-01/commands` | raw CAM PNG saved per record (`cam_url`) |
| D5 | Ganoderma cascade | Stage 1: NDVI anomaly PNG + bar chart of block z-scores with the −1.5 cut line + per-block NDVI series (Chart.js). Stage 2: drone tile on canvas with **detections drawn** (class colour, confidence), a confidence slider that re-filters boxes client-side and updates counts (**palm count = M4**, Ganoderma suspects = M3), tile picker → live CPU inference. Stage 3: ranked ground-check list with priority bars and distance to confirmed cases. Label: "D4 survey tiles (Indonesia) shown against demo block B2 — illustrative" | M5, M3, M4 | `/satellite`, `/screening` | `/drone/tiles`, `/infer/drone`; `screening.json` produced by the M3/M4 notebook |
| D6 | Crew allocation (F2) | Horizontal stacked bar chart per block (assigned vs still needed, at-risk bunches as a marker); crew slider re-queries the plan; total bunches at risk as a KPI. A new ripe/overripe camera grade visibly nudges block A1 (data fusion) | F2, M1 | `/harvest/plan?crew=` | — |
| D7 | Evidence chain + MSPO | Chain view: last 12 records as linked chips (short hash, arrow from `prev_hash`); Verify turns them green or marks the first broken link red. Evidence table (filter by block/kind). MSPO coverage bar per MS 2530 criterion (satisfied / missing evidence). Audit-pack link | M7 | `/evidence`, `/evidence/verify`, `/compliance/coverage`, `/evidence/export` | — |
| D8 | Model cards | One card each for M1, M2, M3, M4, M5, M6, M7, F2, NLP: purpose, input, method, data, version, **status label**, last used, caveat line; metric only where SW-P10 allows | all | `/meta`, `/health` | `/models` (aggregates M1 meta, M6 meta, drone meta, satellite source, NLP status) |
| D9 | Plain-language briefs | Estate brief (what changed today, which blocks need action, crew shortfall, chain status) and the selected decision's summary, each with its source chip | NLP over all | — | `/summary/estate`, `/summary/{id}` |
| — | Setup (collapsed) | Existing TDS calibration card, device list | — | `/devices/{id}/calibration` | — |

**New endpoints (all dashboard-side, SW-P9):** `GET /api/v1/models`; `GET /api/v1/summary/{evidence_id}`; `GET /api/v1/summary/estate`; `GET /api/v1/drone/tiles`; `POST /api/v1/infer/drone` (admin token; body = a bundled tile name or a JPEG ≤ 5 MB; appends a `drone_screening` evidence record). Read endpoints follow the existing rule: open locally, admin token in cloud mode (S-08). Tests: one per endpoint, plus a regression that the `POST /readings` response keys are unchanged.

### 7.2 Colab training for M1 and M3/M4 (D70b)
Both notebooks are generated by small builder scripts (like `training/kaggle/build_notebook.py`) so the logic stays in reviewed Python and the `.ipynb` is reproducible. New guide: `training/RUN_ON_COLAB.md` (Kaggle guide kept as the alternative for M1).

**Common Colab rules**
- Runtime → Change runtime type → **T4 GPU** (free tier). GPU is not guaranteed on the free tier; sessions end after at most ~12 h and after an idle period, and usage limits change without notice. Keep the browser tab active, and checkpoint to Drive so a disconnect costs minutes, not the run.
- Cell 1 mounts Google Drive at `/content/drive`; everything persistent lives in `MyDrive/sawitsense/` (`data/` cache, `runs/` checkpoints, `outputs/`).
- **Datasets:** (A, default) direct HTTPS download from the public source (D1 Mendeley, D2 Zenodo, D4 Mendeley v2) into the Drive cache on the first run, re-used afterwards; no token needed. (B) if Mendeley is slow, download the zip in a browser and upload it to `MyDrive/sawitsense/data/`; the notebook detects it. (C) only if a Kaggle-hosted copy is used (none confirmed for D1/D4 — TO CONFIRM), store a **new** Kaggle token in Colab **Secrets** (key icon, read with `google.colab.userdata`), never in a cell; the old token was exposed (software log).
- Outputs are written to `MyDrive/sawitsense/outputs/` and downloaded to `03_software/models/` (git-ignored). Small metrics JSONs are copied into `training/` and committed.

**M1 notebook** — `training/colab/sawitsense_m1_colab.ipynb` (adapted from the Kaggle notebook)
- Same pipeline as now: D1 train/val → **D2 test** (cross-country), S-17 dHash dedupe, S-16 serving-path evaluation through the exported ONNX and `src/app/preprocess.py`, ONNX export + parity check.
- Changes: paths `/content/...`; Drive cache and checkpoints; `train_m1.py` gains `--ckpt-dir` and `--resume` (stage-1 head and each fine-tune epoch saved).
- Outputs: `m1_ripeness.onnx`, `m1_ripeness.json`, `m1_metrics.json` → `models/`; copy metrics to `training/ripeness/m1_metrics_colab.json`. Model version `m1-effb0-0.2-colab`.
- Expected time on a T4: download 5–15 min first time (cached later), training 25–45 min, export/eval 2–5 min → **≈ 45–75 min**.

**M3/M4 notebook** — `training/colab/sawitsense_m34_colab.ipynb` (new)
1. GPU check, Drive mount, `pip install ultralytics onnx onnxruntime` (version pinned in the builder after a first run — TO CONFIRM).
2. D4 download (Mendeley v2, doi:10.17632/s23jvbpnr3.2, 1.12 GB, 13 files; exact file URLs TO CONFIRM from the dataset page; fallback B above).
3. COCO JSON → YOLO txt with the **provided geographic split kept** (train 1,128 / val 106 / test 118; no reshuffling, spatial leakage). Prints the category names and maps them to `0 ganoderma`, `1 normal`.
4. Class imbalance (≈ 1:12): oversample train tiles that contain a Ganoderma crown ×3 (train list only); pick the operating confidence threshold on **val** for Ganoderma recall ≥ 0.80 where possible, then report it on test.
5. Train `yolov8n.pt`, `imgsz=640`, `epochs=60`, `patience=15`, `batch=16`, `project=MyDrive/sawitsense/runs`, `save_period=5`; resume with `YOLO(".../last.pt").train(resume=True)` after a disconnect.
6. `model.val(split="test")` → mAP@0.5, mAP@0.5:0.95, per-class precision/recall.
7. Export `model.export(format="onnx", imgsz=640, opset=12, simplify=True)` (≈ 12 MB).
8. **Serving-path evaluation** (S-16 rule): run the ONNX through the same numpy pre/post-processing the API will use (`src/app/drone.py`: letterbox, decode `[1, 4+nc, 8400]`, class-aware NMS) on the test split → **Ganoderma recall and precision at IoU 0.5** at the chosen threshold, mAP@0.5, **palm-count MAE per tile** (M4 = all boxes), CPU latency per tile.
9. Write `m34_drone.onnx`, `m34_drone.json` (classes, imgsz, thresholds, version `m34-yolov8n-0.1`, dataset + CC BY 4.0 attribution, licence note), `m34_metrics.json`, plus `screening.json` and 4–6 demo test tiles (JPEG ≤ 200 KB) for the cascade.
- Expected time on a T4: download 5–15 min, conversion 2 min, training 60 epochs × ~40–70 s ≈ **40–70 min**, eval/export 5–10 min → **≈ 1–1.5 h**.
- Placement: `models/m34_drone.onnx` + `.json` (git-ignored, shipped in the deploy zip); `src/static/precomputed/screening.json` + `src/static/precomputed/drone/*.jpg` (committed, small); `training/ganoderma/m34_metrics_colab.json` (committed).

**API integration (SW):** new `src/app/drone.py` mirrors `inference.py` (lazy ONNX Runtime CPU session, `intra_op_num_threads=1` on B1, `ModelUnavailable` → 503). No ultralytics or torch at runtime (SW-P13). `analytics.cascade` already reads `screening.json`; when it exists with `source = "M3 YOLOv8n (D4 test tiles)"`, **cascade stage 2 lights up** and stage 3 ranks real detections. `screening.json` `confirmed` = detections matching a D4 field-survey Ganoderma label (IoU ≥ 0.5), labelled "survey-recorded case"; pixel → metre via the D4 GSD (≈ 4 cm).

### 7.3 NLP via Grafilab (D70c)
- **Client:** `src/app/nlp.py`, an OpenAI-compatible **chat-completions** client written with the standard library (`urllib`), so no new dependency: `POST {SAWIT_LLM_BASE_URL}/chat/completions`, header `Authorization: Bearer <key>`, body `{model, messages, temperature: 0.2, max_tokens}`.
- **Config (env vars):** `SAWIT_LLM_BASE_URL` (**TO CONFIRM** from the Grafilab console; the docs site could not be fetched), `SAWIT_LLM_MODEL` (**TO CONFIRM**), `SAWIT_LLM_API_KEY`, `SAWIT_LLM_TIMEOUT_S` (default 6), `SAWIT_LLM_MAX_TOKENS` (default 160), `SAWIT_LLM_LANG` (`en`; `ms` optional). The LLM is enabled only when base URL, model and key are all set.
- **Grounded prompt:** system message = "rephrase the facts for an estate supervisor in ≤ 60 words; use only the facts; add no numbers, actions, causes or advice; say 'simulated' when a fact is simulated". User message = compact JSON of facts already produced by the rules/models (action, rule IDs and reasons, counterfactual, confidence, M6 agreement, block, readings, simulated flags, review state; for the estate brief: plan, cascade, chain status).
- **Guard:** every number in the reply must appear in the facts, and the action word must match; otherwise the reply is discarded and the **English template** is used. Response carries `source: "llm:<model>" | "template"`.
- **Cache + timeout:** key = SHA-256 of (model, prompt version, facts) in a SQLite `summaries` table, so repeated simulator scenarios do not call the API; one call at a time, ~30 calls/min cap; 6 s timeout.
- **Never on the device path:** summaries are generated when the dashboard asks (`/summary/...`); the dashboard shows the template at once and swaps in the LLM text when it returns. LLM text is **not** hashed into the evidence chain (SW-P11).
- **Fallback:** key missing, timeout, HTTP error, guard failure → template (current English text). The demo never depends on the LLM.
- **Secrets:** key only in Azure **App Settings** and in a local git-ignored `03_software/.env` (`.env` is already in `.gitignore`); commit only `.env.example` with empty values; run locally with `uvicorn … --env-file ../.env`. The key is never logged.
- **Privacy:** prompts contain block IDs, readings and rule text only (no names, device keys or tokens). Target mapping (07): Azure OpenAI in Southeast Asia, non-personal prompts.

### 7.4 Azure-only hosting (D70d)
| Item | Plan |
|---|---|
| Service | **App Service, Linux, Python 3.12, plan B1** on Azure for Students; Malaysia West, else Southeast Asia (internal only). F1 is not used: 60 CPU-minutes/day, 1 GB storage and no Always On would stall a live demo |
| B1 limits | 1 vCPU, 1.75 GB RAM, 10 GB persistent `/home`. Expected use: Python + FastAPI + ONNX Runtime + M1 (16 MB) + M3/M4 (~12 MB) ≈ 300–500 MB RAM; zip ≈ 30 MB. If drone inference exceeds ~1.5 s per tile, the dashboard uses the pre-computed `screening.json` boxes (same post-processing) and keeps live inference for one tile |
| Storage | **SQLite on `/home/data` is sufficient**: one worker, a few writes per second at most, `journal_mode=DELETE` because `/home` is a network share (S-19). Images, heat-maps and the LLM cache live in the same folder. Never scale out to 2 instances (SQLite + in-process lock). No Azure SQL or Cosmos DB. Blob container `backups` only to copy the DB after the demo |
| Models | Both ONNX models + JSON metadata **inside the deploy zip** (S-18; `make_package.sh` extended for `m34_drone.*`). Optional `SAWIT_PRELOAD_MODELS=1` loads them at start-up so the first call on stage is fast |
| Runtime deps | Unchanged `src/requirements.txt` (fastapi, uvicorn[standard], numpy, pillow, onnxruntime, pydantic); no torch/ultralytics/openai SDK |
| Startup command | `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 --proxy-headers` (unchanged); Always On; HTTPS only; health-check path `/api/v1/health` |
| App settings | `SAWIT_MODE=cloud`, `SAWIT_DEVICE_KEYS`, `SAWIT_ADMIN_TOKEN`, `SAWIT_RUNTIME_DIR=/home/data`, `SCM_DO_BUILD_DURING_DEPLOYMENT=true`, `WEBSITES_ENABLE_APP_SERVICE_STORAGE=true`, `SAWIT_LLM_BASE_URL`, `SAWIT_LLM_MODEL`, `SAWIT_LLM_API_KEY`, `SAWIT_LLM_TIMEOUT_S`, `SAWIT_PRELOAD_MODELS=1`, optional `SAWIT_HARVEST_ROUND_DAYS` |
| Devices | `API_BASE` = `https://<app>.azurewebsites.net` (cloud primary); `API_BASE_LOCAL` = laptop. Only `secrets.h` values change; the soil node already pins DigiCert Global Root G2 for `*.azurewebsites.net` |
| Laptop | **Offline backup only** on presentation day: same code and models, same `SAWIT_DEVICE_KEYS`, LLM optional (template fallback). If the venue internet fails, open `http://localhost:8000` on the laptop; devices fail over to `API_BASE_LOCAL` by themselves (INTERFACES v0.2.2). One backend at a time still applies (D39) |
| Credit | B1 is the only continuously billed resource; stop the app when idle (`az webapp stop`), delete the resource group after the presentation |

Docs to update in the implementation task: `deploy/DEPLOY_AZURE.md` (settings, both models, Azure-primary), `deploy/ALTERNATIVES.md` (laptop = offline backup), `06` §6/§8/§9, `05_api_spec.md` (dashboard extensions), `07` (rows below), README.

### 7.5 Task breakdown, order, owners
**SW** = Software member pre-writes code + tests (pytest and smoke must stay green). **ST+coach** = stakeholder runs it with the software coach (accounts, keys, Colab, Azure; D31). Times are working estimates.

| # | Task | Owner | Depends on | Est. |
|---|---|---|---|---|
| B0 | Lead rulings SW-P9–SW-P13 | Lead | this plan | — |
| B1 | M1 Colab builder + notebook; `train_m1.py --ckpt-dir/--resume`; `RUN_ON_COLAB.md` (M1 part) | SW | — | 2 h |
| B2 | M3/M4 Colab builder + notebook (download, COCO→YOLO, train, val, ONNX, serving-path eval, `screening.json` + tiles); `RUN_ON_COLAB.md` (M3/M4 part) | SW | B3 post-processing module | 3 h |
| B3 | `drone.py` (ONNX + numpy letterbox/decode/NMS), `/drone/tiles`, `/infer/drone`, evidence kind `drone_screening`; unit tests on synthetic tensors; 503 path | SW | — | 3 h |
| B4 | `nlp.py` (client, guard, cache, template fallback), `/summary/{id}`, `/summary/estate`, `.env.example`; tests with a stub HTTP server (success, timeout, guard reject, no key) | SW | — | 2.5 h |
| B5 | `/models`, M6 tree path in new records, raw CAM PNG + `cam_url`; regression test on the frozen device response | SW | — | 1.5 h |
| B6 | Dashboard rebuild D0–D9 (bands plugin, SVG map/flow/chain, canvas boxes/overlay), status labels | SW | B3–B5 (fixtures until B2/C2 outputs exist) | 8–10 h |
| B7 | `make_package.sh` (both models), DEPLOY_AZURE / ALTERNATIVES / 06 / 05 / 07 / README updates; smoke test extended to new endpoints | SW | B3–B6 | 2 h |
| C1 | Run M1 Colab; download outputs to `models/`; commit `m1_metrics_colab.json` | ST+coach | B1 | 1–1.5 h wall |
| C2 | Run M3/M4 Colab; outputs to `models/` and `precomputed/`; commit metrics, `screening.json`, tiles | ST+coach | B2 | 1.5–2.5 h wall |
| C3 | Grafilab console: copy base URL, model ID, key into local `.env`; check `/summary/estate` returns `llm:<model>` | ST+coach | B4 | 20–30 min |
| C4 | Earth Engine run (existing guide), commit `satellite.json` + PNG | ST+coach | — | 15–30 min |
| C5 | Azure deploy (B1, settings incl. LLM, zip with both models); smoke-check URL; devices' `API_BASE` → Azure | ST+coach | B7 (C1/C2 can be redeployed later) | 45–60 min |
| C6 | Rehearsal on Azure + laptop offline-backup drill; `06_presentation/config.js` → Azure URL; hand to Lead for SW verification | ST+coach | C5 | 1–1.5 h |

Order: B0 → (B1 ∥ B3 ∥ B4 ∥ B5) → B2 → B6 → B7; stakeholder track C1 after B1, C2 after B2, C3 after B4, C4 any time, then C5 → C6. Total ≈ 22–25 h SW, ≈ 5–7 h stakeholder (mostly waiting on Colab).

```mermaid
flowchart LR
  B0[Rulings SW-P9..P13] --> B1[M1 Colab nb] --> C1[Run M1 Colab]
  B0 --> B3[drone.py + endpoints] --> B2[M3/M4 Colab nb] --> C2[Run M3/M4 Colab]
  B0 --> B4[nlp.py + summary] --> C3[Grafilab key]
  B0 --> B5[models + tree path + CAM]
  B3 & B4 & B5 --> B6[Dashboard D0-D9] --> B7[Package + docs] --> C5[Azure deploy]
  C1 & C2 & C3 & C4[GEE run] --> C5 --> C6[Rehearsal + laptop drill]
```

**Minimum viable path (if time runs short, do in this order and stop anywhere):**
1. C5 Azure deploy of the current build (cloud primary, laptop backup).
2. B5 + the D3 decision-flow/timeline, D2 threshold bands and D8 model cards with honest labels (biggest visual gain for the least code).
3. B4 NLP with the template fallback (works with no key); C3 only if the key is at hand.
4. C1 Colab M1; otherwise keep the provisional M1 labelled PROVISIONAL (no accuracy quoted, D51).
5. M3/M4: if C2 cannot run, generate `screening.json` from the **D4 ground-truth boxes** labelled "dataset annotations — model not trained" (SW-P6 fallback; a 30-line script, no GPU), and skip `/infer/drone`.
6. M5 stays SIMULATED unless C4 runs.

### 7.6 Risks
| Risk | Mitigation |
|---|---|
| Colab GPU unavailable / disconnect | Drive checkpoints + resume; M1 can fall back to Kaggle (existing guide) or CPU `--finetune-epochs 0` |
| D4 download slow or URLs differ | Manual browser download to Drive (option B); MVP step 5 |
| YOLO too slow on B1 | Pre-computed boxes for the demo tiles; live inference on one tile; B2 plan only if needed (doubles the burn) |
| Grafilab endpoint/model differ from OpenAI format | Template fallback is automatic; base URL/model TO CONFIRM in C3 before C5 |
| Ultralytics AGPL-3.0 | Used only in Colab for training/export; runtime is ONNX + own code; licence noted on the model card |
| Venue internet fails | Laptop offline backup; devices fail over automatically; dashboard opened on localhost |
