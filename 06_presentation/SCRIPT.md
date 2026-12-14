# 06 — Presentation Script (5 speakers, 12:30 talk + 2:30 Q&A)

> Source of content: the submitted report `05_report/REPORT_FINAL.docx` (D81/D83; figures and names checked against it 14 Dec 2026). Rules: D19 order, Azure as the chosen platform with no comparison (D48), D57 residency wording (Event Grid MQTT broker, no IoT Hub; only Azure ML, ledger and OpenAI in Southeast Asia), **no ripeness-model accuracy figure and no metric numbers from our own models (D51, S-27)**, no Kaggle/student/price talk (Colab training only as a Q&A answer, D70), hardware only in the demo. Demo = the D70 dashboard on Azure App Service, laptop as offline backup (D70d).
> **[→]** = press Next (clicker, → or Space). Target pace ≈ 140 words/min. Each block shows its planned start–end on the master clock (the presenter window shows this live).

| Speaker | Owns | Scenes | Time |
|---|---|---|---|
| [Member 1] | Opening, case, close | 1, 2, 11 | 2:00 |
| [Member 2] | Part 1: problems and cognitive capability | 3, 4 | 2:30 |
| [Member 3] | Part 2: solution and architecture; demo operator | 5, 6, demo 1:45–2:30 | 2:40 |
| [Member 4] | Part 2: integration, roadmap, risks; Part 3 extension | 7, 10 | 2:15 |
| [Member 5] | Live demo and Part 3 novelty | 8, 9 | 3:05 |

---

## Scene 1 — Hook · [Member 1] · 0:00–0:35
*(Counters run by themselves.)*
"Last year Malaysia produced a record twenty point three million tonnes of crude palm oil. Yet about eighty per cent of the people who harvest it are foreign workers, and the industry is thirty thousand workers short again. **[→]** We are Group [GroupNo]. This is SawitSense: explained, auditable decisions for Malaysian oil palm."

## Scene 2 — The case · [Member 1] · 0:35–1:35
"Our case covers three producers with three different operating models. FELDA is a settler scheme with about 870,000 hectares and over 112,000 settler families. SD Guthrie is a multinational group that has stretched each worker to thirteen hectares and says harvesting still has no mechanised solution. IOI is digitising, with 4G across more than a hundred estates. **[→]**
The people who make the decisions are estate managers, harvest *mandores*, agronomists, plant-health and MSPO officers and mill graders. Settlers, regulators and EU buyers are affected by those decisions. **[→]**
What they share is a weak point. Ripeness is judged by eye, *Ganoderma* is found by walking the rows, fertiliser follows a blanket schedule, and the MSPO records are kept as separate paperwork. The sector performs well, but it rests on scarce people. [Member 2] will show what that costs."

## Scene 3 — Three problems, ranked · [Member 2] · 1:35–3:10
"We tested the case brief's problems against evidence and ranked them.
Number one is labour. When harvesters are missing, ripe bunches go over-ripe, as you can see on the map, or they get cut under-ripe. Either way the oil extraction rate drops. Losing half a point of extraction is about **2.2 billion ringgit** a year. That's our own calculation from MPOB figures. **[→]**
Number two is *Ganoderma* basal stem rot. On the surface these palms look healthy. **[the X-ray runs]** Underground, the fungus is spreading from root to root. A palm shows nothing until it's sixty to seventy per cent infected, and an outbreak can cut a plantation's economic returns by up to forty-three per cent within six months. **[→]**
Number three is compliance. MSPO certification is mandatory and needs records of fertilising, traceability and greenhouse-gas reporting. The EU deforestation regulation applies in [read the countdown] days. Fertiliser is about thirty per cent of production cost. **[→]**
We ranked them on scale, urgency, how much today's fix depends on scarce labour, and whether the real constraint is judgement. The key point is that all three draw on the same scarce field labour. That's why one integrated system is better than three separate tools."

## Scene 4 — Why cognitive · [Member 2] · 3:10–4:05
"Here is how each problem is handled today. Every one of these methods needs people the estates don't have. **[→]**
For P1, computer vision grades every visible bunch the same way, shows a heat-map and a confidence, and turns the grades into a crew plan. **[→]**
For P2, a cascade goes from satellite to drone to ground. We're careful here: the best recent Malaysian model caught only seventy-four per cent of early infections, so SawitSense ranks palms for lab confirmation. It screens; it doesn't diagnose. **[→]**
For P3, a normal dashboard shows an acidic reading. SawitSense says: lime first, because the soil is more acidic than the knowledge base allows; if the pH were within the optimum range, the advice would be to fertilise. Conventional systems store the data. Cognitive systems reason over it and explain the result. [Member 3]."

## Scene 5 — Meet SawitSense · [Member 3] · 4:05–4:45
"*Sawit* is Malay for oil palm, and *sense* means both sensing and making sense. SawitSense has five functions, one for each decision that depends on a scarce person today: ripeness and harvest window, harvester allocation, the *Ganoderma* screening cascade, explained fertiliser advice, and the explain-to-audit evidence log. **[→]**
Every user gets the view for the decision they own. The *mandore* gets a multilingual mobile app, the agronomist a review queue, and the MSPO officer an audit pack."

## Scene 6 — Architecture · [Member 3] · 4:45–6:00
"We adapted the assignment's layered architecture to the estate, and each layer is there because a problem needs it. **[→]** The data sources are satellite, drone, soil sensors, bunch photos, the ERP and the MSPO standard itself. **[→]** Ingestion uses an MQTT broker, with devices registered by certificate, and streams everything into one data lake. **[→]** The cognitive services are the brain: vision models, NDVI anomaly detection, a fertiliser recommender and an MSPO knowledge base. A language model only rewrites explanations; it never makes the decision. **[→]** Models are trained, versioned and monitored in the cloud, and an edge runtime keeps remote blocks working offline. **[→]** The application layer is what users touch. **[→]** Running across all of it are data residency, security, explainability, the evidence ledger and human review. **[→]**
It's built on Microsoft Azure, our chosen platform. Everything that touches personal data stays in the Malaysia West region. Only the machine-learning, ledger and language services run in Southeast Asia, and they only ever receive non-personal or hashed data. [Member 4]."

## Scene 7 — Integration, roadmap, risks · [Member 4] · 6:00–7:30
"SawitSense plugs into what estates already run. It reads the block master from SAP, sends approved actions back as work orders, takes mill grading as feedback, feeds MSPO reporting, and alerts managers through Power BI and Teams. Field sensors come in over LoRaWAN to the MQTT broker, with an edge cluster for blocks that lose signal. **[→]**
We roll it out in three phases. The pilot is one estate and two or three blocks, on a rule-based baseline, with a human approving every action. Then come all estates in a region, with estate-trained models and SAP write-back. After that it goes group-wide, out to smallholder co-operatives, with yield forecasting. Success is measured against the normal 10-to-12-day harvesting round from Part 1, so the gains are shown rather than assumed. **[→]**
We scored the risks on likelihood times impact. **[click chip 3 or 4 if time]** **[→]** The top two are cold-start data and user trust. Those are about data and people, not technology, which is why the pilot keeps a human in every decision. [Member 5] will show you one of those decisions."

## Scene 8 — Live demo · [Member 5] (+ [Member 3] 1:45–2:30) · 7:30–10:15
*(D70 build: the dashboard is the single final output and links every model. It runs on the Azure App Service URL; the laptop is only the offline backup. M3 presses → at each beat and the frame scrolls to the panel. Times are demo-relative; master clock = 7:30 + demo time.)*
- **0:00 [M5]** *(header and estate map)* "This is SawitSense, live. One dashboard links every model, and each chip says honestly what it runs on: real data, provisional, rule-based, knowledge-based, or simulated where we have no estate data yet. Summaries show TEMPLATE or AI-PHRASED. **[M3 clicks the NDVI layer]** The satellite layer flags blocks B2 and C1." **[M3 clicks Soil action, →]**
- **0:25 [M5]** *(pot is dry; press the node's send button; the flow strip wraps onto a second row, so M3 only scrolls down a little if summary and hash sit below the frame edge)* "This pot stands in for one block. Follow the decision left to right: the reading, the rule that fired, moisture below thirty per cent, the tree's second opinion, the action, irrigate, what would change it, a plain summary, and the hash linking it to the previous record." **[→]**
- **0:50 [M5]** *(pour water, press send)* "Water it, and a new dot appears on the timeline. The advice clears, and the new record is chained to the last one." **[→]**
- **1:05 [M5]** *(probes into the PLAIN cup that [Member 4] holds ready, press send)* "A nutrient-depleted block: fertilise. This agronomy is labelled simulated. After fertilising, the same rule says skip the next round." **[→]**
- **1:20 [M5]** *(FFB print under the camera; M3 clicks Capture)* "At harvest time the same platform grades bunches: the grade, its confidence, and the heat-map of what the model looked at. **[M3 slides the heat-map opacity]** This photo is from a public Indonesian dataset's held-out test set, so for Malaysian bunches the model stays provisional until the pilot retrains it." *(No accuracy figure, D51.)* **[→]**
- **1:45 [M3]** *(crew slider 30 → 20)* "Grades feed harvester allocation on a simulated estate. With twenty harvesters instead of thirty, you see which blocks put bunches at risk first." **[→]**
- **2:00 [M3]** *(pick the D4 tile, click Run detector, scroll down to the boxes and then the ground-check list; the cascade is one column in the frame)* "The *Ganoderma* cascade. The satellite stage flags B2 and C1; it's labelled simulated until our Sentinel-2 export runs. The drone model counts the palms and boxes a suspect crown in red, on a real survey tile shown against our demo block for illustration. Suspects go onto the ground-check list for a person to confirm. Screening, not diagnosis." **[→]**
- **2:30 [M5]** *(M3 clicks Verify chain, then opens the MSPO audit pack)* "Finally, verify. Every link is intact, each decision maps to its MSPO clause, and here is the audit pack. That evidence log is our main idea." **[→]**

*Timing de-risking (X-08), cut rather than overrun:* [Member 4] stands by the cups, rinses the probes and holds the PLAIN cup, so M5 only dips and presses (the NUTRIENT cup is no longer used; "skip" is said, not shown). If the master clock is past **8:35** when the water beat ends, skip the PLAIN cup beat. If it is past **9:15** when the camera beat ends, skip the crew beat (never the camera) and go to the cascade. If it is past **9:50** at the cascade, don't run the detector: point at the satellite bars and the ground-check list in one sentence, then Verify. Hard stop for the demo: **10:15**.
*If the summaries chip shows TEMPLATE (Grafilab not connected on the day):* say nothing extra on stage; the line "the summaries chip says TEMPLATE or AI-PHRASED" already covers it. See the Q&A answer below.

## Scene 9 — Novelty: explain-to-audit · [Member 5] · 10:15–11:20
"Off-the-shelf tools stop at the prediction; even MPOB's new SawitSCAN only grades. In SawitSense every decision becomes a record: data, model version, explanation, approval, block and MSPO clause, each hashed with the one before. **[→]**
Say someone tidies the records before an audit. **[click Tamper]** pH 3.8 becomes 5.0, record three no longer matches, and every link after it breaks. **[click Undo]** Put it back, and it verifies. In production the digests are anchored in Azure confidential ledger. **[→]**
Add counterfactual explanations, the screening cascade, decisions rather than detections, and validation plus a learning loop where every override becomes a training label. [Member 4]."

## Scene 10 — Extension · [Member 4] · 11:20–12:05
"In the medium term, logged harvests and fertiliser enable yield forecasting and GHG inputs, and mills join through MSPO's supply-chain traceability. Longer term, a co-operative app brings it to FELDA's settlers, and pooled override records become the first sector-wide benchmark of AI-assisted agronomy. **[→]** Beyond palm oil, the EU regulation covers seven commodities. Malaysian rubber and cocoa share the smallholder traceability problem, so plot verification and the evidence log transfer directly. **[→]** So SawitSense grows from estate decision support, to a traceability layer where buyers verify ledger digests instead of re-auditing, to a reusable pattern for regulated farm supply chains. [Member 1]."

## Scene 11 — Close · [Member 1] · 12:05–12:30
"Record output resting on fragile foundations: scarce harvesters, a hidden disease and tightening rules. SawitSense turns ripeness grades into harvest plans, screens for *Ganoderma* across three scales, and gives explained advice that becomes audit evidence. One estate first, then the whole supply chain. **[→]** Thank you. We'd welcome your questions."

---

## Q&A bank (anyone can answer; the primary answerer is in brackets)
Keep each answer to about 20 seconds. If unsure, say what the report says and offer the section number.

### Case and problems ([Member 1], [Member 2])
- **Why is labour ranked above *Ganoderma*?** Labour scores highest on scale, urgency and dependence on scarce people, and it's the root: *Ganoderma* census and compliance paperwork draw on the same labour (report 1.2, Table 1).
- **Where does RM2.2 bn come from?** It's our calculation. About 103 Mt of FFB was processed in 2025, so 0.5 points of OER is about 0.51 Mt of CPO, which is about RM2.2 bn at RM4,292.50/t (MPOB, 2026). It's labelled as ours on the slide.
- **Isn't the labour shortage easing?** MPOB credits part of the 2025 gain to a better labour situation, but by late 2026 the shortage was back: 30,000 workers short in October 2026. It keeps returning, so the need is ongoing resilience (report 1.2.2).
- **Why not tackle ageing trees?** The constraint there is replanting capital, not judgement, so it isn't cognitively addressable. BSR is the part of P2 we can address.
- **The EU is only 6.8 % of exports, so why care about EUDR?** MSPO applies to every producer and is the main driver. EUDR adds plot-level geolocation, which the evidence log supports.

### Cognitive capability ([Member 2])
- **What makes this cognitive and not just analytics?** It perceives unstructured data (images, spectra), reasons over domain knowledge (agronomic thresholds, MS 2530 clauses) and explains its conclusions. A dashboard only stores and displays.
- **How accurate is early *Ganoderma* detection?** The best recent Malaysian model caught 74 % of early-infected trees, with 84 % overall accuracy (Kwang et al., 2025); a drone-versus-satellite study reported only about 64 % at the early stage (Ahmadi et al., 2023). That's why SawitSense ranks palms for lab confirmation instead of diagnosing them.
- **What about false positives?** They cost one ground check, not a felled palm. Spectral signals can confuse BSR with nutrient deficiency, so the soil data and the ground check both matter.

### Solution and architecture ([Member 3])
- **What happens on a remote block with no signal?** The edge runtime keeps processing locally and has been validated after up to 45 days offline. Readings buffer and sync when the link returns.
- **Why is a language model in the stack? Can it decide?** No. It only rewrites the structured explanation into plain language (English and Bahasa Malaysia in the target design). It receives non-personal text, and the decision comes from the rules and models. In the demo a guard checks every reworded sentence and falls back to the template (see the demo answers).
- **Where is personal data kept?** Everything that touches personal data is in Malaysia West: the Event Grid MQTT broker, Event Hubs, Functions, App Service and Storage. Only Azure ML, the confidential ledger and Azure OpenAI run in Southeast Asia, and they receive non-personal or hashed data only. Any transfer follows PDPA s129 safeguards. Placement is indicative and checked against Microsoft's region listing at deployment.
- **Why not IoT Hub?** The Event Grid MQTT broker, with devices registered by certificate, is offered in Malaysia West, so device data and the identities linked to it stay in-country. IoT Hub doesn't appear in the Malaysia West listing.
- **Why LoRaWAN, not 4G or NB-IoT sensors?** Cellular sensors only work where the operator's signal reaches each block. LoRaWAN runs as a private network the estate owns, with long range and multi-year batteries, and a few gateways forward over whatever link exists, including IOI's LTE sites; the edge queues readings when that link drops. A block with good LTE coverage and few sensors would use cellular sensors (report 2.2.7).

### Platform, plan and risks ([Member 4])
- **Why Azure, not AWS?** "On general capability the two are effectively tied: Azure 85, AWS 83 out of 100, which is within scoring noise. AWS was ahead until July 2026, when it closed its managed explainability and monitoring features to new customers; with them it would still lead, 89 to 85. So we didn't decide on the score. We chose Azure because its managed services meet all three case-critical requirements: SAP-run estates (IOI runs S/4HANA, SD Guthrie keeps its estate master data in SAP), long outages on remote blocks (IoT Operations recovery validated after up to 45 days offline), and audit-ready counterfactual explanations. AWS would need custom development for two of those and has no published offline duration for the third. For an estate without SAP, or with reliable connectivity, AWS would be equally strong or better." Report section 2.3, Tables 3 and 4.
- **What about an estate without SAP, like FGV?** FGV's estate ERP isn't named in the public sources, so an FGV pilot starts by discovering the interfaces: if it is SAP, the same connector is reused; otherwise we start read-only (file or API exchange) until a write-back interface is agreed. The recommendation is explicitly conditional: for an estate group without SAP, or with reliable connectivity, AWS would be an equally strong or better choice (report 2.3.4, 2.4.1).
- **What about Google, which is strong on geospatial?** Google is strongest on vision and geospatial, but it hasn't opened its announced Malaysian region yet, has retired its own IoT device service and is shutting down Vertex Explainable AI. We use open Sentinel-2 data through a standard STAC catalogue anyway.
- **Isn't that lock-in?** It's a listed risk (Table 6, risk 4). We use open formats (ONNX, STAC, Kafka protocol, MLflow) and a containerised API, and AWS is documented as the fallback, with IoT and machine learning available in its Malaysian region.
- **Why is the pilot only 2–3 blocks?** It's the cold-start phase. We measure baselines, collect labels and keep a human on every decision before scaling.
- **What does it cost?** At enterprise scale we treat cost as a risk with controls: budgets and alerts, edge aggregation, autoscaling, and retraining triggered by drift. We didn't choose the platform on price.

### Demo and novelty ([Member 5]; [Member 3] for the dashboard and hosting)
*No metric numbers on screen or in these answers (D51, S-27): speak qualitatively. Only literature figures already in the report may be quoted.*
- **What do the labels on the model chips mean?** "Each chip says what that model really runs on today. REAL DATA: trained on a real public dataset, the drone detector. PROVISIONAL: the ripeness model, trained on real Indonesian photos but not yet checked on Malaysian bunches. RULE-BASED: agronomy rules, like the harvest advice. KNOWLEDGE-BASED: the MSPO clause mapping from the standard. SIMULATED: no estate data exists yet, so the satellite stage, the fertiliser tree and the crew plan run on simulated data. The summaries chip says TEMPLATE for fixed English text, or AI-PHRASED when a language model reworded it."
- **How accurate is the ripeness model?** "Validation plan: train on one country's data, test on Malaysian data; results come from the pilot." *(Never quote a figure, D51.)*
- **Was the ripeness model trained on Malaysian bunches?** "No. It was trained on a public Indonesian bunch dataset, so it is provisional for Malaysian bunches. The demo photo comes from that dataset's held-out test set, and the pilot retrains and validates on estate photos before go-live." *(No figures, D51.)*
- **How did you train the models?** ([Member 3]) "The ripeness model and the drone detector were trained in a GPU notebook on Google Colab, on public datasets, and exported to ONNX, so the app runs them on an ordinary CPU. The fertiliser tree is small and trained on simulated data. In the production design, training, versioning and monitoring move to Azure Machine Learning; the model file format stays the same."
- **Can the language model change a decision?** ([Member 3]) "No. The rules and models decide first. The language model only gets the finished facts and is asked to reword them. A guard then checks its text: every number must come from the facts, the action must match, and anything that reverses, negates or defers the action, or invents a block, is thrown away and the template is shown instead. When in doubt, it falls back to the template. The reworded text is also kept out of the hashed evidence record."
- **The summaries say TEMPLATE. Isn't there AI?** *(Use if the chip shows TEMPLATE on the day.)* "Right, today the language-model connection is [not connected / not answering], so you're seeing the template, which is the designed fallback. The decisions are identical either way, because the language model never makes them."
- **Why is the drone result screening and not diagnosis?** "Early *Ganoderma* shows almost nothing on the crown, and even the best recent Malaysian model caught only about three quarters of early infections (Kwang et al., 2025). Our detector was trained on survey tiles from Indonesia, and the tile on screen is shown against our demo block for illustration. So a red box means 'send someone to check this palm', and the ground check or lab test confirms it."
- **How accurate is the drone detector?** "We have an internal test on held-back survey tiles, but that is not a field result, so we don't quote it. The pilot validates it on a Malaysian block with a history of BSR before anyone relies on it." *(No figures, S-27.)*
- **Is the satellite data real?** "The pipeline uses open Sentinel-2 data through Earth Engine, but today the satellite stage is labelled simulated until our export for the estate runs. We'd rather label it than fake it."
- **Is the demo running on Azure right now?** ([Member 3]) Answer truthfully: "Yes, the dashboard, API, models and database run on Azure App Service. This laptop holds the same package as an offline backup." *(If F was pressed: "We switched to the laptop backup because [the network dropped]; that's the same failover the edge layer gives a remote block.")* *(If Azure was not deployed in time, say so: "Today it runs on this laptop; the same package is built for Azure App Service.")* "In production, training and serving move to Azure Machine Learning, with the full architecture we showed."
- **What if Azure or the network fails during the demo?** ([Member 3]) "The devices and this laptop share a phone hotspot. If the cloud can't be reached, the devices post to the laptop by themselves, and we press one key to show the laptop's dashboard. Same code, same models, same device keys."
- **Why are pH and TDS measured in a cup and not in soil?** Those probes are liquid probes, so they measure a soil-water slurry. That's standard practice for these sensors. The demo stands in for the IoT soil-sensing layer.
- **Why is fertilise labelled "simulated"?** No public dataset links soil-sensor readings to fertiliser outcomes. The advice uses literature thresholds now, and the roadmap replaces them with estate-trained models.
- **How is the ledger different from a database?** Each record's hash includes the previous one, so any edit is detectable, and in production the record digests are stored in Azure confidential ledger, an append-only, tamper-evident store.
- **Couldn't someone just recompute the whole chain?** Locally, yes. That's why production anchors the digests externally in Azure confidential ledger; in the demo, the audit pack prints the chain's head hash so it can be kept outside the system. A recomputed chain wouldn't match the anchor. The ledger shows a record wasn't changed, not that it was right when entered, so entry checks and approvals still matter (report 3.1.1).

### Extra answers (Audit 1)
- **What is your biggest risk?** ([Member 4]) Cold start: no labelled estate data at launch, and the best research model detects only 74 % of early-infected palms. We launch on rule-based logic with human review, treat *Ganoderma* as screening with ground confirmation, validate on Malaysian images before go-live, and retrain on pilot data when drift appears (Table 6, risk 1).
- **How is this different from MPOB's SawitSCAN?** ([Member 5]) SawitSCAN grades bunches at the mill. SawitSense links grading to harvest planning, disease screening, fertiliser advice and an auditable evidence log across the estate.
- **Why these three organisations?** ([Member 1]) They cover the sector's three operating models: a settler scheme (FELDA), a multinational (SD Guthrie) and a digitising group (IOI).
- **What did you personally contribute?** (each member, 15 s) "[Member N]: I worked on [part], mainly [one concrete output], and I can answer on [area]." Fill this in from Appendix A2 of the report before the rehearsal.

### Extension ([Member 4], [Member 1])
- **Why rubber next?** It's an EUDR commodity that Malaysia exports, with the same smallholder geolocation and traceability problem, so the plot verification and evidence log transfer directly.
