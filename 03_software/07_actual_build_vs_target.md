# 07 — Actual Build vs Target Design (internal, D20)

> **Internal only.** Report-facing docs (01–05) describe the target: a fully Azure-native production design, justified by capability (D23). This page records what the demonstration build actually runs, and maps each piece to its production equivalent. Use it to answer Q&A honestly ("the demo is a scaled-down instance of the same API").
> Decisions: D20 (two layers of truth), D29 (build platform), D31 (the stakeholder runs account steps), D57 (target ingestion = Event Grid MQTT broker with certificate-based client registration; **no IoT Hub or DPS**), D69 (this page aligned with D57), **D70 (presentation build: one visual dashboard, Colab training for M1 and M3/M4, NLP via Grafilab, Azure-only hosting; plan in `PLAN.md` §7)**. Rows marked *(D70, planned)* describe the planned build; they become current when the work in PLAN §7.5 is done.

## 1. Component mapping

| Function | Actual build (demo) | Production target (report) | Gap / why |
|---|---|---|---|
| Soil sensing | One Wi-Fi ESP32 node posting HTTPS JSON to the API (INTERFACES v0.2.6) | LoRaWAN (AS923) soil nodes → gateway → network server at the estate edge; the network server and the **IoT Operations** edge broker bridge decoded uplinks to the **Event Grid MQTT broker (Malaysia West)** as registered MQTT clients — the only ingestion path (D57) | Demo scale: one node on Wi-Fi, no LoRaWAN gateway or broker to stand up. Same payload semantics (seq, buffered, capture time, nulls) |
| Device identity | `X-Device-Id` + `X-Device-Key` from `SAWIT_DEVICE_KEYS` (fail-closed in cloud mode) | **Certificate-based client registration** in the Event Grid namespace: each edge gateway / client has an X.509 certificate and a client entry; topic spaces + permission bindings restrict it to its own topics (D57; no DPS) | Shared-secret keys over HTTPS are adequate for two demo devices; issuing and rotating X.509 client certificates is production work |
| Command to device | `POST/GET /devices/{id}/commands` (poll every 2–3 s, coalesced, 60 s expiry) | Message published by the back-end on the device's **per-device command topic** on the Event Grid MQTT broker; the edge broker relays it downlink (D57) | Polling over HTTPS avoids standing up a broker, topic spaces and client certificates for one camera |
| Recommendation back to node | Synchronous in the POST response (`oled`, `led`) | Published on the node's **per-device recommendation/config topic** (MQTT, Event Grid broker → edge → LoRaWAN downlink); configuration such as the TDS baseline travels the same way | Same content; a request/response call is simpler than a pub/sub round trip at demo scale |
| Ingestion / storage | FastAPI + **SQLite** (one file, `/home/data` on App Service) | Event Grid MQTT broker (telemetry) + Event Hubs (ERP/weather streams) → **ADLS Gen2** bronze/silver/gold + **Azure Data Explorer / Fabric** for time series and latest state (04 §2) | Single process; one worker; demo data volume fits one file |
| API hosting | **Azure App Service B1 (Linux, Python)** on Azure for Students, Malaysia West if allowed, else Southeast Asia — **the only host** for API, dashboard, models and DB (D70d); laptop (uvicorn) is an **offline backup** on presentation day only. Deploy files ready (`deploy/DEPLOY_AZURE.md`, `make_package.sh`, D73 phase 1); **not yet deployed** (stakeholder step C5) | **Azure App Service** (or AKS at group scale) + **Azure Functions** event handlers + API Management, Malaysia West (04 §2) | Same service family; one B1 instance instead of a scaled, private-networked deployment |
| Model artefact storage | M1 and *(D70, planned)* M3/M4 ONNX files **inside the deploy zip** on App Service (S-18); Blob only for an after-demo DB backup | **Azure ML registry** + managed online endpoints (blue/green) | No GPU or endpoint quota on student credit (MSQA-GPU); two small ONNX files (~30 MB) do not need a registry |
| M1 training | *(D70)* **Google Colab T4 notebook written** (`training/colab/sawitsense_m1_colab.ipynb`, GPU required, D1 → D2 cross-country, Drive cache + checkpoint/resume); **not yet run** (stakeholder step C1); Kaggle notebook kept as the alternative; **CPU script** fallback; provisional D2-only model built locally (current) | **Azure ML** training jobs on NC/ND GPU; AutoML for images as a benchmark (enterprise only, D32d) | No student GPU quota |
| M1 serving | ONNX Runtime CPU inside the API; CAM heat-map computed from the final-layer weights | Azure ML managed online endpoint; Grad-CAM via RAI Toolbox | Same model file format (ONNX) |
| M2 harvest window | Rule in `inference.harvest_advice` (round interval env var, default 10 days) | Same rule, then a learned time-to-ripe model once estate data exists | — |
| Harvester allocation | Greedy allocator over a **SIMULATED** 8-block estate (`estate_blocks.json`) | Same logic on ERP block master + M1/M2 aggregates; **Azure Maps** matrix routing | No public block-level data |
| M3/M4 drone detector | Current: **not trained**; cascade stage 2 shows "not yet available". *(D70, planned)* **YOLOv8n trained on D4 in Colab**, exported to ONNX, served on CPU in the API (ONNX Runtime + numpy NMS); detections drawn on the drone tile; palm count = all boxes; stage 2 of the cascade lights up | YOLO on Azure ML GPU; batch scoring of orthomosaics | One RGB tile set (Indonesia) instead of estate multispectral orthomosaics; tiles shown against a demo block are illustrative (SW-P10) |
| M5 satellite | **Google Earth Engine** script (stakeholder, `gee/RUN_EARTH_ENGINE.md`) → static `satellite.json` + PNG; SIMULATED placeholder until it runs | **Planetary Computer STAC** → Azure ML monthly pipeline → ADLS gold (MPC-S2) | GEE gives noncommercial access with Cloud Score+ masking |
| M6 fertiliser | Rules + JSON decision tree trained on **SIMULATED** data; pure-Python inference | sklearn/MLflow model in Azure ML → **RAI dashboard** + drift monitoring (tabular only, D32b) | No public soil-sensor data; the rule-based baseline is replaced by estate-trained data in the pilot |
| M7 compliance | Python knowledge base (`compliance.py`) mapping to MS 2530 4.1.3.1/.4/.5, 4.2.2, 4.5.4, 4.5.5 | Same knowledge base + Purview classification; Power BI coverage view | — |
| Evidence integrity | SHA-256 hash chain in SQLite; `/evidence/verify`; head hash printed in the audit pack | **Azure confidential ledger** (Southeast Asia, digests only) anchoring the head hash | Local chain cannot detect truncation of the newest records without an external anchor (S-10) |
| NLP explanations | *(D70, built)* `src/app/nlp.py`: English templates (always available) plus an optional OpenAI-compatible chat-completions client that rephrases the structured rule/model output only; numeric/action guard, SQLite cache, 6 s overall deadline, off the DB lock; key in App Settings / `.env`. Tested against a fake server only. **Grafilab not yet connected**: base URL and model ID TO CONFIRM (stakeholder step C3), so the live demo currently shows TEMPLATE | **Azure OpenAI** (Southeast Asia, non-personal prompts) for BM/EN/ID/NE rewording + audit narrative | Stakeholder already holds Grafilab credits; same role (phrase, never decide); the demo still works with no LLM |
| Dashboard | Single static page (vanilla JS, Chart.js stored locally), served by the API; `/harvester` mobile page. *(D70)* the **single final output**. **Built (phase 1):** live sensor charts with threshold bands, decision-flow timeline (reading → rules → M6 tree path → recommendation → summary → review → hash), model cards with status labels, chain/summary status chips. **Planned (phase 2):** estate map, ripeness heat-map overlay, drone detections, NDVI panel rework, crew chart, evidence-chain view, plain-language estate brief (PLAN §7.1) | Web app + **Power BI** + native harvester app | One page instead of several products; same data and decisions |
| Auth for users | Admin token (`?token=` / `X-Admin-Token`); reads protected in cloud mode | **Entra ID** RBAC | Demo scope |
| ERP integration | Not built (documented only) | **Logic Apps SAP connector** (IDoc/BAPI/RFC) + API Management | Out of demo scope |
| Monitoring | `/api/v1/health`; App Service log stream | Azure Monitor + Azure ML model monitoring + Event Grid retrain triggers | — |

## 2. Data actually used

| Data | Build status | Licence / label |
|---|---|---|
| D1 Kamal et al. (2024) | Used in the Kaggle run; local download blocked by very slow Mendeley S3 transfer from this machine | CC BY 4.0 |
| D2 Rosbi (2024) | Downloaded from the GitHub mirror (subset of train + full test) | CC BY 4.0 |
| Sentinel-2 L2A + global oil-palm map | Via Earth Engine (stakeholder) | Copernicus notice + CC BY 4.0 |
| Soil-sensor training data | **SIMULATED** (`train_m6.py`) | Labelled in UI, API (`simulated`) and audit pack |
| Estate blocks / crew | **SIMULATED** (`make_demo_estate.py`), productivity from AHMAD2020 | Labelled |

## 3. Q&A lines (honest, short)
- *"Is this running on Azure ML?"* The API, dashboard, models and database run on Azure App Service. Training is planned on a GPU notebook (Colab; the notebook is written but not yet run), and the ONNX models ship with the app. In production, training and serving move to Azure ML endpoints. The model file (ONNX) is the same.
- *"Which LLM writes the summaries?"* The client is built for a hosted model reached through an OpenAI-compatible API (Grafilab planned for the demo, once its endpoint is confirmed; Azure OpenAI in the target). It only rewords the decision the rules and models already made. A numeric/action guard rejects text that adds numbers, or that changes, negates or adds an action; it does not check added causes. Until the LLM is connected, and whenever it fails, the English template text appears.
- *"Is the fertiliser model real?"* The thresholds come from oil-palm literature. The ML layer was trained on simulated sensor data because no public oil-palm soil-sensor dataset exists, and the dashboard labels it as such. The pilot replaces this rule-based baseline with estate-trained data.
- *"Can you detect Ganoderma?"* We screen and prioritise; we do not diagnose. Satellite anomaly → drone scoring → a ranked ground check, consistent with published early-detection accuracy of 64–84 %.
- *"Why HTTPS and not MQTT / IoT Hub?"* The target uses the Event Grid MQTT broker in Malaysia West, with certificate-registered clients, because IoT Hub is not evidenced in-country (D57). The demo posts the same payload over HTTPS to one API, which is simpler for two devices; the payload fields carry over unchanged.
- *"Is the evidence log tamper-proof?"* It is tamper-evident. Any edit breaks the SHA-256 chain, and verification shows where. In production the chain head is anchored in Azure confidential ledger.

## 4. Known deviations from the brief
- Brief item 4 asked for "student implementation within credits; local fallback; cost table" in `04_cloud_design.md`. Under D23 these moved here and to `deploy/` (internal). Doc 04 keeps enterprise cost drivers framed only as a vendor & cost risk.
- M3/M4 (drone YOLO) is not trained yet: a stretch goal (SW-P6), not reached because of time and network limits. **D70 promotes it to in scope** (Colab, PLAN §7.2); if the Colab run cannot happen, the cascade shows the D4 ground-truth boxes labelled "dataset annotations — model not trained".

## 5. Demonstration sequence (live presentation; moved from 02 per S-22)

> D70: the same sequence runs against the Azure URL (cloud primary). The dashboard's decision-flow panel (PLAN §7.1, D3) shows each step below as it happens; the drone stage is a live CPU inference on one D4 tile, and each record gets a plain-language summary (LLM or template).

```mermaid
sequenceDiagram
  autonumber
  participant Node as IoT soil node
  participant Cam as Field camera
  participant API as SawitSense API
  participant ML as Model endpoints
  participant EV as Evidence log
  participant UI as Dashboard
  Note over UI: Pre-computed: Sentinel-2 NDVI anomaly flags block B2 → drone scores → ranked ground list
  Node->>API: POST reading (pH 3.8, moisture 45 %)
  API->>API: Rules → LIME (PH_LIME), counterfactual "OK if pH ≥ 4.2"
  API->>ML: M6 check → agrees, confidence 0.87
  API->>EV: append record (+ MSPO 4.1.3.1), hash-chain
  API-->>Node: action, short text, colour
  UI->>API: Capture request
  Cam->>API: poll → capture → POST image
  API->>ML: M1 → "ripe 0.9" + heat-map
  API->>EV: append record (harvest SOP, traceability)
  UI->>API: Approve / override recommendation
  API->>EV: append review record
  UI->>API: Verify chain → "all N records intact"; export MSPO pack
```

## 6. Measured prototype results (moved from 03 §9 per S-22/D40 — not for the report)

| Model | Test set | Metric | Result |
|---|---|---|---|
| M1 (provisional, CPU) | D2 Malaysia test **after removing 8 train duplicates** (S-17), n = 81 (unripe 32, ripe 36, overripe 13); trained on a 190-image D2-train subset | accuracy / macro-F1, **serving path** (exported ONNX + the API's own preprocessing, S-16) | **0.91 / 0.92**. Recall: unripe 0.78, ripe 1.00, overripe 1.00. Errors: 6 unripe→ripe, 1 unripe→overripe. Same-country test, and no *underripe* class in D2, so this is a sanity check, **not** the cross-country result. Superseded figure (before the fixes): 0.93 on n = 89 including duplicates; 0.90 through the old serving path |
| M1 (final) | D1 test (Indonesia) and D2 (Malaysia, cross-country) | accuracy / macro-F1 / within-one-class | From the Colab run (D70; PLAN §7.2), Kaggle as the alternative. Insert the values from `training/ripeness/m1_metrics_colab.json`. The report is frozen (D59). Numbers are not shown on the dashboard by default (S-27); one may appear collapsed as "internal test, not a field result" only after SW Verification reproduces it through the serving path |
| M6 | Simulated hold-out (n = 4,000) | accuracy vs noisy labels | **0.88** (irrigate F1 0.94, lime 0.88, drain 0.92, fertilise 0.82, watch 0.58: the narrow 4.0–4.2 band is where sensor noise matters most) |
| M3 / M4 | D4 disjoint test blocks (n = 118 tiles) | Ganoderma recall and precision at IoU 0.5, mAP@0.5, palm-count MAE per tile, CPU latency — all through the ONNX serving path | Planned (D70, Colab). Insert from `training/ganoderma/m34_metrics_colab.json` |
| M5 | Sentinel-2 over a Malaysian estate AOI | flagged blocks | Pre-computed export (`gee/`) |
