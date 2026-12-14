# SawitSense — Technical Summary (whole system)

> **Audience:** the team, presenters, and anyone taking over the build. **Internal document (D20):** it covers **both layers of truth**: the **target (enterprise) design**, which the submitted report and the presentation describe, and the **actual build** in this repo. Every section is labelled **[TARGET]**, **[BUILD]** or **[BOTH]**.
> **Status as of 14 Dec 2026 (refreshed for D58–D90).** The report is **submitted** (`05_report/REPORT_FINAL.docx`, D81–D83); target figures here follow it. The presentation is aligned to the D70 build and the submitted report (D89). The D70 demo build is code-complete (D90), with **Azure not yet deployed, Grafilab not yet connected and Earth Engine not yet run** (stakeholder steps C5, C3, C4). Sources: `00_lead/` (SPEC, DECISIONS D1–D90, INTERFACES v0.2.6, `build_log.md`), `01_research/`, `02_hardware/`, `03_software/` (README, PLAN §7, docs 05–07, `deploy/`), `07_verification/`, `06_presentation/README.md`. Citation keys in brackets refer to `01_research/sources.md` (Harvard list).
> **Rule for reuse:** do not copy [BUILD] content (Colab, Grafilab, Azure for Students, App Service B1, laptop backup, hardware detail, simulated numbers, any model metric) into report-facing material (D20, D23, D40, D51).

---

## 1. System overview [BOTH]

**Case.** ITS69404 Case #4, Smart Palm Oil Plantation Management (Malaysia). In 2025 Malaysia's 5.70 M ha of oil palm produced 20.28 Mt CPO, the highest in ten years [MPOB2025]. About 80 % of plantation workers are foreign, and the sector was 30,000 workers short in October 2026 [STAR-LAB2026] [EDGE-LAB2026].

**Problems (D19 order) → outcomes → SawitSense functions** (as in the submitted report):

| Problem (D19) | Key evidence | Outcome | SawitSense function |
|---|---|---|---|
| **P1** Labour shortage & harvest losses | Harvesting relies on scarce harvesters [EDGE-SDG2025]; during shortages rounds stretched to about 20 days against the normal **10–12 days** (The Star, 2020)¹; late rounds mean over-ripe bunches and fruit drop | **O1** predict ripe-FFB harvest windows | **F1** ripeness grading + harvest window · **F2** harvester allocation |
| **P2** Declining stand productivity: Ganoderma BSR (primary) + ageing | BSR on 9.2 % of surveyed smallholdings [IBRAHIM2020]; found by visual census only once symptoms show [KHOO2023]; early detection ≈ 64 % with drone/Pleiades imagery [AHMADI2023], and the best Malaysian model finds **74 % of early infections (84 % overall)** [KWANG2025] | **O2** detect Ganoderma early | **F3** satellite → drone → ground screening cascade (**screening, not diagnosis**, D32e) |
| **P3** MSPO compliance & fertiliser efficiency | MS 2530-3-2:2022 (estates > 500 ha) and 4-1:2022 (mills) require SOP records incl. fertilising (4.1.3), FFB traceability (4.2.2) and yearly GHG reporting (4.5.4) [MPOCC-P32] [MPOCC-P41]; fertiliser ≈ 30 % of estate cost [STAR-FERT2026]; EUDR applies from 30 Dec 2026 [HL-EUDR2026] | **O3** optimise fertiliser · **O4** yield + MSPO | **F4** explained fertiliser/lime/irrigation advice · **F5** explain-to-audit evidence log · F6 productivity & compliance analytics |

¹ The Star (2020) is cited in the submitted report but has **no key in `sources.md`** (flagged in the README). It replaced the earlier 7–13-day / 20–25-day wording [AHMAD2020], which the report no longer uses.

```mermaid
flowchart LR
  subgraph IN["Inputs (SPEC §3)"]
    S1[Sentinel-2 satellite]
    S2[UAV / drone RGB]
    S3[IoT soil sensors]
    S4[Bunch camera]
  end
  subgraph F["SawitSense functions"]
    F1["F1 Ripeness + harvest window<br/>(M1 vision, M2 time-to-ripe)"]
    F2["F2 Harvester allocation"]
    F3["F3 Screening cascade<br/>(M5 NDVI → M3/M4 drone → ranked ground list)"]
    F4["F4 Explained soil advice<br/>(rules + M6 tree, counterfactual)"]
    F5["F5 Explain-to-audit evidence log<br/>(hash chain, M7 MSPO clauses)"]
  end
  subgraph O["Outcomes"]
    O1[O1 harvest windows]
    O2[O2 early Ganoderma]
    O3[O3 fertiliser use]
    O4[O4 yield + MSPO]
  end
  S4 --> F1 --> F2 --> O1
  S1 --> F3
  S2 --> F3 --> O2
  S3 --> F4 --> O3
  F1 & F3 & F4 --> F5 --> O4
```

**Novelty anchor (Part 3, D18/D28):** every AI decision becomes a tamper-evident MSPO evidence record with inputs, model version, explanation, counterfactual, human approval and block. The supporting ideas are the cross-scale cascade, turning ripeness grades into crew allocation, and a human-review retraining loop. The report states the limit honestly: the ledger shows a record was not altered, not that it was right when written.

> The brief names F1–F5. `01_solution_overview.md` also defines **F6** (analytics), kept here for completeness.

---

## 2. Target (enterprise) architecture [TARGET]

Summarises `03_software/02–04` and the submitted report §2. The platform is **Microsoft Azure, chosen on case fit** (D50). Report scores (base weights, out of 100): **Azure 85 / AWS 83 / Google Cloud 72 / IBM 57**; Azure and AWS are "effectively tied" on general capability. AWS led (**89 vs 85**) until AWS closed SageMaker Clarify and Model Monitor to new customers from 30 July 2026 (Amazon Web Services, 2026b)²; with that counterfactual stated, the ranking is not read as a capability gap. Azure is recommended because it meets the three case-critical requirements with managed services: SAP-run estates (Logic Apps SAP connector over IDoc/BAPI/RFC [AZ-SAP]; AWS AppFlow is OData-only [AWS-APPFLOW-SAP]); long offline periods on remote blocks (IoT Operations, recovery validated after up to 45 days offline [AZ-IOTOPS]); and audit-ready counterfactual explanations [AZ-RAI]. AWS remains stronger on in-country hosting, and for an estate group without SAP or with reliable connectivity it would be an equal or better choice. Never say "uniquely". Google Cloud IoT Core and IBM Watson IoT are retired [GCP-IOTCORE] [REG-WIOT].

² Cited in the report as Amazon Web Services (2026b) and (n.d.b); no `sources.md` key (README). The older [AWS-CLARIFY] key describes Clarify's capability only.

```mermaid
flowchart TB
  subgraph L1["1 · Data sources"]
    A1[Sentinel-2 L2A] --- A2[UAV surveys] --- A3[LoRaWAN soil nodes] --- A4[Field camera / phone] --- A5[SAP ERP · MSPO standards]
  end
  subgraph L2["2 · Ingestion & big data"]
    B1["IoT Operations edge (offline)"] --> B2["Event Grid MQTT broker<br/>(X.509 client registry, Malaysia West)"]
    B3["Event Hubs"] --- B4[("Data Lake bronze/silver/gold")] --- B5["STAC imagery catalogue"]
  end
  subgraph L3["3 · Cognitive services"]
    C1["Azure ML models M1, M3/M4, M5, M6"] --- C2["Knowledge base M7 (MPOB thresholds, MS 2530)"] --- C3["Reasoners: M2 survival, cascade, allocation, counterfactuals"] --- C4["Azure OpenAI (SEA, non-personal) BM/EN text"]
  end
  subgraph L4["4 · Cloud & deployment"]
    D1["Azure ML endpoints (blue/green)"] --- D2["App Service / AKS API + Functions"] --- D3["Model monitoring → Event Grid → retrain"]
  end
  subgraph L5["5 · Application"]
    E1[Manager dashboard / Power BI] --- E2[Harvester app] --- E3[Agronomist review queue] --- E4[MSPO audit pack] --- E5[SAP work orders via Logic Apps]
  end
  L1 --> L2 --> L3 --> L4 --> L5
  X["Cross-cutting: PDPA residency split · Entra ID · Key Vault · Grad-CAM + RAI dashboard · confidential ledger (digests, SEA) · human review"]
```

**Data residency split (D32a as corrected by D50/D57; availability "per Microsoft products-by-region at deployment" [AZ-PRICES-API]).**
- **Malaysia West** hosts every service that handles personal data: Event Grid MQTT broker (the only ingestion path; **no IoT Hub or DPS**, D57), Event Hubs, Functions, App Service, Storage/Data Lake, Data Explorer/Fabric, Logic Apps, AKS; IoT Operations stays at the estate edge.
- **Southeast Asia (Singapore) hosts only three services**, each receiving non-personal or hashed data under PDPA s129 safeguards (transfer impact assessment, transfer records) [MAYER-PDPA2025]: **Azure ML**; **Azure confidential ledger** (SHA-256 digests only; it always replicates to a paired region) [AZ-ACL] [AZ-ACL-RES]; **Azure OpenAI** (only non-personal text; Malaysia West lists only global/data-zone deployments) [AZ-AOAI-MODELS].

**Models (target).** M1 ripeness CNN; M2 harvest timing as a **time-to-ripe survival model** (handles bunches harvested before observed ripening; starts from agronomic rules and is refined on captured grades, D68/D69); M3/M4 YOLO drone Ganoderma screening and palm count; M5 Sentinel-2 NDVI anomaly; M6 rules + tabular tree for fertiliser/lime/irrigation; M7 MSPO knowledge base; plus a language model that rewrites explanations into Bahasa Malaysia and English but **never decides** (D28).

**MLOps.** Azure ML registry, managed online endpoints with blue/green split and mirroring [AZ-ENDPOINTS]; monitoring alerts via Event Grid trigger retraining [AZ-MONITOR]; agronomist and grader overrides become labels; AutoML for images is an enterprise benchmark only (D32d) [AZ-AUTOML-IMG].

**Explainability (D32b).** The RAI dashboard is tabular-only, so it covers **M6** (importance, DiCE counterfactuals, error analysis) [AZ-RAI]; image models (M1, M3) use Grad-CAM; M5 is a transparent statistic; M7 shows clause traces.

**Evidence log clauses (report §3):** 4.1.3.1 SOP records, 4.1.3.4 block reference, 4.1.3.5 IPM, 4.2.2 traceability, 4.5.4 GHG reporting, 4.5.5 water management [MPOCC-P32].

**Roadmap, gates and risks** (report Tables 5–6): short (pilot on one estate; baseline round length against the 10–12-day norm; ≥ 80 % agronomist agreement; audit pack accepted; DPO approves residency), medium (SAP write-back, Power BI/Teams, ledger anchoring; rounds back within 10–12 days), long (MSPO GHG export, EUDR geolocation package, co-operative APIs). Top risk: cold start with no labelled estate data, mitigated by rules + human review and screening-not-diagnosis (D40).

---

## 3. Actual build [BUILD]

Summarises `03_software/07_actual_build_vs_target.md`, PLAN §7 and the README "Build progress". The demo is a **scaled-down instance of the same API**; ONNX is the shared model format. Since **D70** (presentation build; report unaffected) the final output is **one visual dashboard** linking every model; M1 and M3/M4 were trained on **Google Colab T4** (D74/D75: no full training on the laptop); NLP goes through **Grafilab**; hosting is **Azure App Service only**, with the laptop as an **offline backup** (supersedes the D39 laptop-primary option).

| Function | In the repo (build) | Target equivalent |
|---|---|---|
| Backend / API | **FastAPI** (`03_software/src/app/`): `main.py`, `rules.py`, `recommender.py` (rules + M6), `evidence.py`, `compliance.py` (M7), `inference.py` (M1 + CAM, M2), `drone.py` (M3/M4), `nlp.py`, `analytics.py` (allocation, cascade), SQLite `db.py`. Inference and LLM calls run outside the DB lock (S-28) | App Service/AKS + Functions + API Management; Data Lake + Data Explorer |
| Dashboard (single final output) | One static page (vanilla JS, vendored Chart.js only, no CDN), panels **D0–D9**: D0 model chips + mode/connection/chain/NLP pills; D1 3×3 block map with layers; D2 live sensor charts with threshold bands; D3 decision flow (reading → rules → M6 path → recommendation → summary → review → hash); D4 ripeness image + CAM overlay, class bars, M2 advice; D5 NDVI z-scores + live drone boxes + ranked ground list; D6 crew allocation; D7 chain, verify, MSPO coverage, audit pack; D8 model cards (labels only); D9 plain-language estate brief. Flow strip wraps and the drone cascade fits one 1920×1080 screen (D89) | Web app + Power BI + harvester app |
| Simulator | `src/simulator.py` (stdlib): dry, wet, acidic, low_nutrient, over_fertilised, … plus `cycle`; optional camera image | Stand-in for the soil node |
| Device link | HTTPS POST with `X-Device-Id`/`X-Device-Key`; synchronous recommendation; camera polls for commands | Event Grid MQTT broker, X.509 client registration, per-device topics (D57) |
| Evidence log | SHA-256 hash chain in SQLite; `/evidence/verify`; head hash printed in the audit pack (S-10) | Confidential-ledger anchoring (SEA, digests) |
| NLP | `nlp.py`: English templates always available; optional OpenAI-compatible client to **Grafilab** (`https://llm.grafilab.ai/v1`, default model **`gemini/gemini-3.6-flash`**, temperature 0.2, D87/D88). It only rephrases the structured rule/model output; a **conservative guard** rejects added numbers, changed/negated/deferred actions, near-class ripeness wording and invented IDs, and any doubt falls back to the template (D86/D90). 6 s deadline, cache, 401/403/404/429/500 and empty reasoning replies → template; 429 = out of credit, no retry. **Enabled only when the stakeholder adds `SAWIT_LLM_API_KEY`**; until then the chip shows TEMPLATE | Azure OpenAI (SEA, non-personal), BM/EN |
| Auth | Device keys from `SAWIT_DEVICE_KEYS`; admin token; **cloud mode fails closed** (demo keys off, token mandatory, reads protected) | Entra ID RBAC |
| Metric display | **No model metric numbers on screen or in default JSON** (S-27/D51): `/models` hides metrics unless asked and serving-path-verified; `/meta`, `/screening`, `/drone/tiles` strip metric keys (P3-M-2, test over 11 read endpoints) | Model monitoring dashboards |

**Models in the build** (status labels on the D8 cards):
- **M1 ripeness — `m1-effb0-0.2-colab`**, EfficientNet-B0 trained on D1 (Indonesia) on Colab T4, ONNX on CPU with an exact CAM heat-map. Card and camera chip show **PROVISIONAL** (`SAWIT_M1_LABEL`, D89), because the shipped head grades Malaysian (D2) bunches poorly (D85). The camera beat and its fallback therefore use **D1 held-out test-split photos only** (`training/ripeness/d1_test_photos.py`). The earlier D2-only CPU model (`0.1-provisional`) is superseded.
- **M2 harvest window.** Rule in `inference.harvest_advice`; round interval default 10 days (within the 10–12-day norm), ripening 19–24 weeks after anthesis [RAMLI2026]. Labelled RULE-BASED; the survival model is target-only.
- **M3/M4 drone — `m34-yolov8n-0.1-colab`**, YOLOv8n fine-tuned on D4 on Colab T4 (Ultralytics for training/export only), served by `drone.py` (ONNX Runtime + numpy NMS, 1 thread). `POST /infer/drone` (admin) runs on one of 5 bundled D4 tiles and writes a `ganoderma_screening` record; tiles are labelled ILLUSTRATIVE against a demo block.
- **M5 satellite.** Earth Engine script `gee/ndvi_estate.py` [GEE-S2] [GEE-OILPALM]; **SIMULATED placeholder** until the stakeholder runs it (C4).
- **M6 fertiliser.** Rule engine authoritative; depth-7 JSON tree trained on **SIMULATED** data tempers confidence (< 0.6 or disagreement → review).
- **M7 compliance.** `compliance.py`, clauses as in §2.
- **Cascade.** Satellite z ≤ −1.5 → drone suspects (live run shown in stage 2) → priority = p × (1 + 0.5·e^(−d/36 m)) [KHOO2023] [COOPER2011].
- **Crew allocation (F2).** Greedy allocator over a **SIMULATED 9-block estate**, crew 30; productivity by palm height [AHMAD2020].

**Hosting (D70d, SW-P12).**
1. **Azure App Service B1 (Linux)**, Malaysia West if the student subscription allows, else Southeast Asia (`deploy/DEPLOY_AZURE.md`). Both ONNX models ship **inside the deploy zip** (`make_package.sh`, ≈ 26 MB); SQLite on `/home/data` in DELETE journal mode; pinned `requirements.txt`. Evidence-log reset for the day is manual (§6a: SSH/Kudu, move the DB + images, restart, verify). **Deploy-ready, not yet deployed (C5).**
2. **Laptop (uvicorn) = offline backup only**, same package and **same `SAWIT_DEVICE_KEYS`**; devices and laptop on the phone hotspot.
3. **One backend at a time** (D39 rule kept): the two keep separate databases and command queues; `API_BASE` = Azure, `API_BASE_LOCAL` = laptop.

**Internal prototype metrics (07 §6; internal only, never on screen or in the report, D51/S-27; not yet reproduced by SW Verification):**
- M1 `0.2-colab`: D1 test (n = 707) accuracy / macro-F1 **0.92 / 0.92**; D2 Malaysia zero-shot **0.35** accuracy (most ripe → underripe). The D2 head-adapted variant (0.92) was **not** exported.
- M3/M4 `0.1-colab`, D4 disjoint test (n = 118 tiles): mAP@0.5 **0.86**; Ganoderma recall **0.85**, precision **0.91**; palm-count MAE **0.93**/tile.
- M6: **0.88** on a SIMULATED hold-out (n = 4,000).

---

## 4. Hardware demo [BUILD]

Summarises `02_hardware/` and `00_lead/build_log.md`. The hardware is a **small live demo of the IoT soil-sensor layer only** (SPEC §4); it never goes into the report (D23).

**Boards (D60/D61).**
- **Soil node:** **30-pin ESP32 DevKit V1**, firmware **0.2.6 (frozen, D61)**, on a potted plant standing in for a block: capacitive moisture, pH E-201-C with a PH-4502C board, TDS ("TDS BOARD V1.0", signal on the `AO` header), DS18B20, DHT22, OLED, 3 LEDs, button. Power bank (D26).
- **Camera:** **AI-Thinker ESP32-CAM on the MB USB base**, capture/upload only (no on-device inference), laptop USB power.
- **Layout:** two 400-point breadboards; ESP32 across BB1 j29–j15 / BB2 a29–a15 with a ≈ 7–8 mm gap; sensor modules off-board on F-M jumpers.
- **Tools:** `sim3d/` browser 3D assembly viewer (Three.js, offline, step-by-step from `wiring.json`) and `wokwi/` firmware simulation (pots stand in for analog sensors), kept consistent with the firmware by `sim3d/check_consistency.py`.

**Pin map (soil node; GPIO (`silkscreen`))**

| GPIO | Connected to | Notes |
|---|---|---|
| 34 (`D34`) | Moisture AO | ADC1 |
| 35 (`D35`) | pH PO via 10 kΩ/20 kΩ divider | ADC1; pin = 0.667 × PO, ≤ 3.1 V |
| 32 (`D32`) | TDS AO | ADC1 |
| 25 (`D25`) | TDS VCC (switched) | LOW while pH is read |
| 4 (`D4`) | DS18B20 DQ | 4.7 kΩ pull-up |
| 16 (`RX2`) | DHT22 DATA | pull-up |
| 21 / 22 | OLED SDA / SCL | I²C 0x3C |
| 18 / 19 / 23 | LED green / amber / red | 220 Ω (4.7 kΩ dim stand-in for bench tests, D62) |
| 2 | On-board LED (network status) | output |
| 27 (`D27`) | Button to GND | short = send, 1.5 s = page, 5 s on CALIB = capture |

5 V = `VIN`. All analog inputs are on ADC1 (ADC2 fails with Wi-Fi on); no strapping pins as inputs [ESPFAQ].

**Data flow and network modes (INTERFACES v0.2.6).** Every 10 s or on a button press the node reads moisture, pH (TDS off), TDS, temperatures and RH; replays up to 5 buffered readings, then posts the fresh one; the backend answers synchronously with `action`, `oled[]`, `led`, `evidence_id`. The TDS baseline is fetched at boot and every 5 min. The camera polls for commands every 2.5 s and POSTs a raw JPEG on `capture`. Mode is tagged by the base that answered: **CLOUD** (`API_BASE`, https), **LAN** (`API_BASE_LOCAL`, http; cloud retried every 5 min), **LOCAL** (neither; on-device rules, 30-entry ring buffer). Readings are dropped only on 400/413/422; all-null soil sensors show amber NO DATA; TLS pins DigiCert Global Root G2 with Microsoft RSA Root CA 2017 as backup [AZ-CA].

**First real-hardware run (D63/D64, 12–13 Dec 2026; `build_log.md`).**
- Both sketches compile and run (K-01/K-02); soil steps 1–7 pass; camera `[cam] ok`, Wi-Fi joined, `/preview` works.
- **B-01/B-02 done without a multimeter** (D63): ESP32 as the meter via `raw` and a temporary 10k/10k jumper, PO = pin mV × 2; ratio ≈ 1.33. **B-05, B-07, B-10 pass.**
- **Calibration logged** (`04_calibration.md` §6): moisture dry **2308 mV** / wet **1071 mV**; pH V6.86 = 2.534 V, V4.01 = 3.044 V, slope **0.179 V/pH** at 29.1 °C (within the expected 0.16–0.19 [RAW-PH]); `tdsK` 1.000; `cal_id` set.
- **Open:** TDS read 302 ppm (≈ 0.9 V) after step 7, likely a floating `AO` contact (solder the header); core/library versions not recorded; 220–330 Ω LED resistors to buy; Wi-Fi/backend link, TDS baseline, camera inference and the remaining B-tests not yet done.

**Calibration method.** Moisture two-point dry/wet (relative %, ADC accurate ≈ 150–2450 mV [ESP32-DS]); pH offset then 6.86/4.01 buffers with temperature correction, on a 1:2.5 soil-water slurry; TDS with DS18B20 compensation [DFR-SEN0244], judged **relative to a per-device baseline** set from the REFERENCE cup in the dashboard.

**Shared thresholds (INTERFACES §4; D17, D25).** Priority `irrigate`/`drain` > `lime` > `fertilise`/`skip_fertiliser` > `watch` > `ok`.

| Rule | Condition | Action | LED |
|---|---|---|---|
| MOIST_LOW / MOIST_HIGH | moisture < 30 % / > 80 % | irrigate / drain | red / amber |
| PH_LIME | pH < 4.0 | lime | red |
| PH_LOW_WATCH / PH_HIGH | 4.0 ≤ pH < 4.2 / pH > 6.5 | watch | amber |
| — | 4.2–6.5 (5.5–6.5 above the typical band) | ok | green |
| TDS_LOW / TDS_HIGH | below/above baseline × (1 ∓ 0.30) | fertilise / skip_fertiliser (**simulated agronomy**) | amber |

pH bands from [KANANG2026] [AAR-SOIL]; moisture thresholds are demo calibration values motivated by [CARR2011].

**Demo (D89; `05_demo_plan.md`, presentation scene 8, 7:30–10:15, 8 beats).** Model chips + map layers → decision flow to hash → dry pot IRRIGATE then water → OK → **PLAIN cup only** → FERTILISE (SIMULATED; "skip after fertilising" is said, not shown) → camera on a printed **D1 test-split photo** (grade, heat-map, M2 advice) → crew allocation (skippable) → drone tile → suspects → ground-check list ("screening, not diagnosis") → Verify + MSPO audit pack. The REFERENCE-cup TDS baseline is a pre-demo step; NUTRIENT and acidic cups are rehearsal checks only. Fallbacks: laptop backup (F), new tab (O), simulator (S); no video fallback (D48).

---

## 5. Interfaces (INTERFACES v0.2.6 + D70 dashboard endpoints) [BUILD]

Base path `/api/v1`; full spec `03_software/05_api_spec.md`. The device contract is unchanged since v0.2.6 (golden byte-identical test, `test_device_contract.py`).

| Method & path | Caller / auth | Purpose |
|---|---|---|
| `POST /readings` | Soil node (device headers) | Store a reading → synchronous recommendation + evidence |
| `GET /readings?device_id=&limit=` | Dashboard | Chart series ordered by `captured_at` |
| `GET` / `POST /devices/{id}/calibration` | Device / admin | Per-device TDS baseline and margin |
| `POST` / `GET /devices/{id}/commands` | Admin / camera poll | `capture` / `none`; coalesced, 60 s expiry |
| `POST /infer/ripeness` | Camera (raw JPEG) | M1 label, probs, M2 advice, CAM heat-map, evidence ID (503 if no model) |
| `GET /latest` | Dashboard (2 s) | Most recently captured non-buffered reading per device, last ripeness |
| `GET /evidence`, `/evidence/{id}`; `POST /evidence/{id}/review` | Dashboard / admin | Log, one record + reviews; approve/override appended (overrides → `retraining_candidate`; review stores the summary source + hash shown) |
| `GET /evidence/verify`, `/evidence/export` | Dashboard | Chain check; MSPO audit pack |
| `GET /compliance/coverage`, `/harvest/plan?crew=`, `/screening`, `/satellite` | Dashboard | M7 coverage; allocation; cascade (incl. latest live drone run); M5 panel |
| **`GET /models`** | Dashboard | Model cards M1–M7, F2, summary service; status labels, metrics hidden by default |
| **`GET /summary/estate`, `/summary/{id}`** | Dashboard | Plain-language brief / decision summary (`source` = template or LLM) |
| **`GET /drone/tiles`; `POST /infer/drone`** | Dashboard / admin | Bundled D4 tiles; run M3/M4 on one tile → boxes, palm count, suspects, evidence |
| `GET /meta`, `/health` | Any | Thresholds/model identity (no metrics); liveness |

In cloud mode every read except `/health` needs the admin token; image/heat-map paths stay open (S-08). The bold rows are **dashboard-only** D70 additions (SW-P9); no device-facing change.

**Soil payload (v0.2.6):** `device_id`, `seq`, `ts`, `age_s`, `buffered`, `block_id`, `soil_moisture_pct`, `soil_ph`, `tds_ppm`, `ec_us_cm`, `soil_temp_c`, `air_temp_c`, `air_rh_pct`, `rssi_dbm`, `cal_id`, `fw_version`. Failed sensors are `null`; EC is derived if null; `captured_at` = `ts` else `received_at − age_s`; identical repeat `(device_id, seq)` → original response with `duplicate: true` (D42). **Response:** `action`, `reason`, `confidence`, `actions[]`, `counterfactual`, `simulated`, `evidence_id`, `oled`, `led`.

---

## 6. Datasets & models [BOTH — status column is BUILD]

| Model | Data | Licence | Build status | Metrics (internal, D51) |
|---|---|---|---|---|
| M1 ripeness (EfficientNet-B0 + CAM) | D1 Kamal et al., 4,728 images, Indonesia [D1-KAMAL2024]; D2 Rosbi, Malaysia, cross-country test [D2-ROSBI2024] [OMAR2024] | CC BY 4.0 | `m1-effb0-0.2-colab` trained on Colab T4, shipped; **PROVISIONAL** on screen (D85/D89); demo uses D1 test-split photos | D1 test 0.92 acc; D2 zero-shot 0.35 (domain shift). Never on screen or in the report |
| M2 harvest window | Rule from ripening physiology and round intervals [RAMLI2026] [AHMAD2020] [MPOB-NEWS2020] | — | Rule-based (target: survival model) | n/a |
| M3/M4 drone Ganoderma + palm count (YOLOv8n) | D4 Mimboro et al. v2: UAV tiles, provided splits 1128/106/118 [D4-MIMBORO2026] | CC BY 4.0 (weights AGPL-3.0 via Ultralytics) | `m34-yolov8n-0.1-colab` trained on Colab T4, wired to `/infer/drone` | mAP@0.5 0.86; Ganoderma recall 0.85 / precision 0.91; count MAE 0.93 |
| M5 NDVI anomaly | Sentinel-2 L2A + oil-palm mask via Earth Engine [GEE-S2] [GEE-OILPALM] | Copernicus notice [COPERNICUS-LEGAL]; GEE noncommercial [GEE-NONCOM] | Script ready (3×3 grid DEMO-A1…C3); **SIMULATED** until C4 runs | Flagged blocks (z ≤ −1.5) |
| M6 fertiliser/lime/irrigation | **SIMULATED** dataset from literature thresholds [KANANG2026] [AAR-SOIL] [CARR2011] | own | Trained (`m6_tree.json`); rules authoritative | 0.88 on simulated hold-out |
| M7 MSPO compliance | MS 2530-3-2 / 4-1 clauses [MPOCC-P32] [MPOCC-P41] | — | Built | Coverage per block/period |
| Allocation (F2) | **SIMULATED** 9-block estate, crew 30 [AHMAD2020] | own | Built | n/a |
| NLP summaries | Template text from rule IDs; Grafilab `gemini/gemini-3.6-flash` optional | — | Built, guarded; **not connected** (no key yet) | n/a |

There is no public data for harvest timing, oil-palm soil sensors or multispectral BSR (`01_research/03_datasets.md`). Simulated outputs carry `simulated: true` and a SIMULATED badge.

---

## 7. Verification status [BUILD]

**Software (D86, D90).**
- Owner suite **267 pytest pass + 1 opt-in live test skipped** (`SAWIT_LIVE_TESTS=1`, real uvicorn latency), re-run by the Lead (D90); smoke test passed (31 checks with real M1 + M3/M4).
- **PASS_D70_P3** (14 Dec): 0 blockers, 2 majors, 7 minors; verdict "ready for the Azure deploy with the LLM off". Independent contract suite 156 pass / 0 fail / 8 obs. **All findings fixed** (P3-M-1 conservative guard, P3-M-2 metrics stripped from default JSON, minors incl. pinned versions; m-6 closed by D85), plus D87/D88 Grafilab client and D89 fixes. Lead rulings (D90): guard over-rejection accepted (template is the safe fallback); per-tile `gt_palms`/`pred_palms` are observations, not metrics.
- **SW Verification pass 4** (recheck of P3, Grafilab client vs D87 facts, Python 3.12 installability of the pins) **dispatched, result pending**.

**Hardware.**
- Real-hardware results as in §4 (K-01/K-02, steps 1–7, B-01/02/05/07/10 pass).
- HW Verification **PASS_D60 pass 2**: layout passes with one major (H60-11, red-LED jumper under the OLED) and three minors; the hardware README reports a footprint keep-out check (checker 233/233); a re-check is pending. Pass-2 firmware defects D-13…D-18 were fixed in 0.2.6 and still await an independent retest.

**Still to verify:**
- Devices over Wi-Fi to a backend; TDS baseline + **B-09** cups; camera → `/infer/ripeness`; B-03, B-04, B-06, B-08, B-11…B-16 (null on failure, power-bank auto-off, 60 min run, CAM brownout, full-wiring boot, button).
- **Azure** (C5): health `mode: cloud`, R-03/R-03b, device end-to-end over the pinned TLS root to `*.azurewebsites.net`.
- **Grafilab** (C3): `src/tools/grafilab_check.py` on a hotspot, then the live guard rejection rate.
- **Earth Engine** (C4) export.
- Reproduction of the Colab metrics through the serving path by SW Verification.

**Rehearsal:** `07_verification/software/TEST_PLAN.md` §H R-01…R-14, `06_presentation/REHEARSAL.md` (Azure primary, laptop drill, §6a reset) and `02_hardware/05_demo_plan.md` pre-show checklist.

---

## 8. Build & run order for the team [BUILD]

**D53:** browser use only for visually testing our own localhost pages. **D43:** heavy downloads and installs happen on the builder's (stakeholder's) machine. **D31/D74:** account-bound steps (Colab, Azure, Earth Engine, Grafilab) are run by the stakeholder; full training only on Colab T4. Secrets live only in env vars, App Settings or git-ignored `secrets.h` / `.env`.

1. **Get the code:** `git pull`; read this summary, then `00_lead/INTERFACES.md`.
2. **Software locally** (`06_implementation_guide_beginner.md` §1–3): venv + `src/requirements.txt` (pinned); `uvicorn app.main:app --host 0.0.0.0 --port 8000`; `simulator.py --scenario cycle`; `pytest -q` and `./smoke_test.sh`.
3. **Models** (§6 of the guide): place `m1-effb0-0.2-colab` and `m34-yolov8n-0.1-colab` ONNX + JSON in `03_software/models/` (git-ignored; from the stakeholder's Colab runs, `training/RUN_ON_COLAB.md`, `training/colab/RUN_M34_ON_COLAB.md`). Pick camera photos with `training/ripeness/d1_test_photos.py`.
4. **Satellite panel (C4):** `gee/RUN_EARTH_ENGINE.md`, commit `satellite.json` + PNG.
5. **Hardware:** `02_hardware/06_assembly_guide_beginner.md` (optionally preview in `sim3d/` and `wokwi/`); B-01 before wiring pH PO (D63 method if no multimeter); one sensor at a time.
6. **Flash + calibrate:** `secrets.h` per board (`API_BASE` = Azure, `API_BASE_LOCAL` = laptop, device key, root CA); `04_calibration.md` (done once; repeat pH on the day); TDS baseline from REFERENCE in the dashboard.
7. **Deploy (C5):** `deploy/DEPLOY_AZURE.md` §1–6: `make_package.sh`, B1 in Malaysia West else Southeast Asia, `SAWIT_MODE=cloud`, `SAWIT_DEVICE_KEYS`, `SAWIT_ADMIN_TOKEN`; smoke-check the URL; §7 devices end-to-end first (S-29).
8. **LLM (C3, optional):** run `grafilab_check.py`, then add only `SAWIT_LLM_API_KEY` in App Settings (§4a/§4b). Without it the dashboard uses templates.
9. **Presentation:** `06_presentation/config.js` → Azure URL; admin token in git-ignored `config.local.js`.
10. **Rehearse (C6):** R-01…R-14, REHEARSAL.md, laptop offline-backup drill with the same device keys, one backend at a time.
11. **On the day:** reset the Azure evidence log (DEPLOY_AZURE §6a) and the laptop DB; warm up; afterwards stop servers, scale down or delete the resource group (§10), confirm no secrets are committed.

---

## 9. Known limitations & next steps [BOTH]

**Limitations:**
- **M1 domain shift:** trained on Indonesian D1; zero-shot on Malaysian D2 it performs poorly (internal), so it is labelled PROVISIONAL and the demo uses D1 test photos. D2 has no *underripe* class.
- **M3/M4:** Indonesian RGB tiles shown against a demo block are ILLUSTRATIVE; Ganoderma stays **screening, not diagnosis** [KWANG2025].
- **Simulated agronomy and estate:** M6 data, TDS fertilise rules, estate/crew data and (until C4) the satellite panel are SIMULATED; TDS is a relative nutrient proxy, not NPK; moisture is a relative %.
- **NLP guard is conservative** and checks actions, numbers, classes and IDs, not added causes; it has not yet run against the real Grafilab API.
- **Integrity:** the local hash chain is tamper-evident, not tamper-proof; without an external anchor it cannot detect truncation of the newest records (printed head hash is the interim mitigation).
- **Demo-scale plumbing:** SQLite, one worker, shared-secret device keys, polling instead of MQTT, English only, no ERP.
- **Hardware:** bench tests partly done; power figures (≈ 260 mA node, CAM peaks > 300 mA) are estimates; TDS `AO` contact to be soldered.

**Next steps (priority order):**
1. SW Verification pass 4 result.
2. Devices to backend over Wi-Fi, TDS baseline + B-09, camera inference; remaining B-tests; record versions; fit 220–330 Ω LEDs.
3. **C5 Azure deploy** + device end-to-end over TLS; then C3 Grafilab key (optional) and C4 Earth Engine (optional).
4. HW re-check of H60-11 and retest of D-13…D-18.
5. C6 rehearsal on Azure with the laptop drill.
6. Target roadmap (report): estate-trained M6, the M2 survival model, yield forecasting, multispectral BSR detection, SAP write-back and ledger anchoring [AZ-SAP] [AZ-ACL].
