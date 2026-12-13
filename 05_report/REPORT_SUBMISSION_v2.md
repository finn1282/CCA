[Cover page]

[Declaration forms]

[Table of Contents]

Executive Summary

Malaysia produced record palm oil output in 2025, according to the Malaysian Palm Oil Board (MPOB, 2026). That output, however, rests on three fragile foundations: a scarce harvesting workforce, healthy palm stands and certified sustainable practice. This report analyses three producers named in the case, namely the Federal Land Development Authority (FELDA), SD Guthrie and IOI Corporation, and ranks three problems that cognitive computing can address. The first priority (P1) is the labour shortage and the harvest losses it causes. The second (P2) is declining stand productivity, driven chiefly by Ganoderma basal stem rot. The third (P3) is compliance with the Malaysian Sustainable Palm Oil (MSPO) standard together with fertiliser efficiency.

In response, the report proposes SawitSense, a cognitive decision-support application. SawitSense applies computer vision, multisource anomaly detection and knowledge-based reasoning to satellite, drone and soil-sensor data. With these capabilities it plans harvests, screens palms for disease and gives explained fertiliser advice.

Four enterprise platforms were evaluated against capability criteria derived from Part 1. Microsoft Azure (85 points out of 100) and Amazon Web Services (AWS) (83 points) are effectively tied on generic capability; AWS led until July 2026, when it closed two managed explainability and monitoring features to new customers. Microsoft Azure is recommended because it meets all three case-critical requirements with managed services: integration with estates that run SAP, resilience to long connectivity outages on remote blocks, and counterfactual explanations that compliance staff can file. AWS would need custom build for two of these requirements and has no documented evidence for the third.

A three-phase roadmap scales SawitSense from a pilot on one estate to use across the whole group. The solution's main novelty is an explain-to-audit evidence log, which keeps every decision as a tamper-evident record that supports MSPO certification and due diligence under the European Union Deforestation Regulation (EUDR).

Introduction

In 2025 Malaysia's 5.70 million hectares of oil palm produced 20.28 million tonnes of crude palm oil (CPO), the highest output in ten years, and exports of palm products earned RM112.4 billion (Malaysian Palm Oil Board (MPOB), 2026). The case concerns three producers that typify the sector: the FELDA settlement scheme, the multinational SD Guthrie and the digitising IOI Corporation.

All three producers face the same underlying difficulty. Their key field decisions depend on human judgement applied to images, sensor readings and regulations. Staff must decide when to harvest, which palms are diseased and how much fertiliser to apply. Yet the workforce that supplies this judgement is shrinking (The Edge Malaysia, 2026a). Cognitive computing systems perceive patterns in data, reason over domain knowledge and explain their conclusions, and these abilities make them well suited to the task.

The report is organised in three parts. Part 1 analyses the case and identifies and ranks the key problems. Part 2 proposes the SawitSense application, evaluates enterprise platforms and plans integration and implementation. Part 3 explains what makes the solution novel and how it can be extended in future.

Part 1 Case Analysis and Problem Identification

1.1 The Case: Organisations, Stakeholders and Current Situation

1.1.1 Organisations

The case involves three organisations with markedly different operating models. FELDA, the national land-settlement agency, controls about 870,000 hectares (ha). Around 490,000 ha of this land are worked by settlers, while about 330,000 ha of commercial estates are run by FGV, which FELDA has taken private (The Edge Malaysia, 2026b). The scheme supports 112,635 settler families (New Straits Times, 2019).

SD Guthrie, formerly Sime Darby Plantation, is a multinational estate group. It has raised its land-to-labour ratio from 10.7 to between 13 and 13.5 ha per worker, and it aims to reach 15 ha per worker by 2028. The company nevertheless states that harvesting still has no mechanised solution (The Edge Malaysia, 2025). Its estate master data are held in SAP, its enterprise resource planning (ERP) system (BSI Services Malaysia, 2023).

IOI Corporation is a digitising estate group that has rolled out SAP S/4HANA across its estates, mills and refinery (IOI Corporation Berhad, 2020). Connectivity is a further part of its digital programme: IOI partnered with CelcomDigi to build more than 100 4G/LTE sites across more than 100 estates, in order to connect them for Internet of Things (IoT) applications and data-led management (IOI Corporation Berhad, 2026). Estate connectivity is therefore something that producers must engineer for themselves rather than assume, and remote blocks remain exposed to outages.

Taken together, the three organisations represent three distinct operating models: a settler scheme, a multinational estate group and a digitising estate group. A useful solution must therefore work for smallholders as well as for estates that are integrated with an ERP system.

1.1.2 Stakeholders and Their Stakes

Several groups of stakeholders have a direct stake in the problems. Estate managers and harvest supervisors, known as mandores, are accountable for the crop recovered per worker. Agronomists must balance yield against a fertiliser bill that makes up about 30% of production cost (Chong, 2026). MSPO officers must provide evidence of certified practice, and mill graders settle disputes about oil content. Settlers and smallholders need certification at low cost. Finally, the regulators, MPOB and MSPO, together with buyers in the European Union (EU), require supply that is traceable and free of deforestation (MSPO and EFI, 2025; European Commission, 2026).

1.1.3 Current Situation

MPOB attributes the gains of 2025 to a better labour supply and a higher share of ripe bunches (MPOB, 2026). Field decisions, however, remain largely manual. Bunch ripeness is still mostly graded by eye, and mills inspect only 50 to 100 bunches from each consignment of 5 to 20 tonnes, which leads to disputes (Abdul Hadi et al., 2026). Ganoderma disease is found by visual census only once symptoms appear (Khoo and Chong, 2023). Fertiliser is applied at uniform rates per palm, and growers cut those rates across the board when prices rise (Chong, 2026). MSPO certification records are compiled as separate paperwork, and they lack the plot polygons and plot-level traceability that the EUDR requires (MSPO and EFI, 2025).

The sector is therefore high-performing but fragile. Its recent gains depend on labour and on manual judgement, both of which are under pressure.

1.2 Key Problems, Evidence and Prioritisation

1.2.1 Prioritisation Criteria

The problems named in the case brief were tested against published evidence and ranked on four criteria. The first criterion is the scale of loss. The second is urgency. The third is the extent to which today's remedy depends on scarce labour. The fourth is cognitive addressability, which asks whether the binding constraint on the problem is information and judgement, since these are what a cognitive system can supply. The ratings are qualitative judgements drawn from the cited evidence rather than outputs of a formal scoring model, and they were made before any solution or platform was considered. The ranking does not depend on the loss estimates alone: even if the employer estimate for P1 is heavily discounted, P1 still leads on urgency and on labour dependence.

Table 1 summarises the evidence for each problem against these criteria and gives the resulting rank. As the table shows, all three problems are serious and cognitively addressable, but P1 combines large, quantified losses and high urgency with the heaviest dependence on scarce labour, which places it first.

Table 1: Problem prioritisation
Problem	Scale of loss	Urgency	Labour dependence of current remedy	Cognitive addressability	Rank
P1 Labour shortage and harvest losses	About RM1 billion of ripe fruit unharvested (2021); RM7.5–20 billion a year (employer estimate); illustrative sensitivity: about RM2.2 billion per 0.5-point loss in oil extraction rate (OER)	High: 30,000 workers short (2026)	Very high: grading and harvesting rounds rely on scarce harvesters	High	1
P2 Ganoderma basal stem rot (with ageing stands)	43% loss of economic return within six months; 860,610 ha at risk by 2040	Medium to high: progressive and hidden	High: visual census	High for basal stem rot; low for ageing	2
P3 MSPO compliance and fertiliser efficiency	Fertiliser about 30% of production cost; market access	High: EUDR applies from December 2026	Medium: clerical	High	3

1.2.2 P1 Labour Shortage and Harvest Losses

The labour shortage is the most labour-bound of the three problems and carries the largest quantified cost. About 80% of plantation workers are foreign, and employers estimate that shortages cost the sector between RM7.5 billion and RM20 billion a year (Ramendran, 2026). In October 2026 the sector was 30,000 workers short, and replacing a worker takes about six months. In 2021 about RM1 billion of ripe fruit went unharvested (The Edge Malaysia, 2026a).

The shortage damages quality as well as volume. MPOB engineers report estates where, for lack of workers, the harvesting round had to be stretched to about once every 20 to 25 days, against a recommended interval of 10 to 12 days (Jelani et al., 2018, pp. 276–277). Bunches left too long over-ripen, shed loose fruit and lose quality (Yee, 2026). The OER is sensitive to that quality: MPOB attributes the rise in OER from 19.67% in 2024 to 19.74% in 2025 mainly to a higher proportion of ripe, good-quality bunches (MPOB, 2026). The observed change was small, at 0.07 percentage points, so the unharvested fruit noted above is the better measure of the problem's scale. A sensitivity calculation nevertheless shows why quality matters. Mills processed about 103 million tonnes of fresh fruit bunches (FFB) in 2025, a figure obtained by dividing 20.28 million tonnes of CPO by the OER of 19.74%. A hypothetical loss of 0.5 percentage points in OER would therefore equal about 0.51 million tonnes of CPO, or RM2.2 billion at a price of RM4,292.50 per tonne (authors' calculation from MPOB, 2026). This figure is an illustration of exposure, not an observed loss.

The shortage eased in 2024 and 2025 but is now returning (The Edge Malaysia, 2026a). The need is therefore not a one-off fix but structural resilience against a recurring constraint.

1.2.3 P2 Declining Stand Productivity: Ganoderma (Primary) and Ageing

The second problem is declining stand productivity, of which Ganoderma basal stem rot (BSR) is the primary cause that cognitive computing can address. BSR can cut a plantation's economic return by 43% within six months, and it could destroy 860,610 ha of Malaysian mature palms by 2040 (Olaniyi and Szulczyk, 2020, cited in Khoo and Chong, 2023).

Detection is the binding constraint. Infected palms show no symptoms until the infection is about 60 to 70% advanced, and laboratory tests are too slow and costly to apply to every palm (Khoo and Chong, 2023). By the time a visual census finds a diseased palm, the infection is therefore already well advanced.

Ageing stands also depress yield, but the constraint there is different: it is the capital needed for replanting. Blocks that miss the replanting window remain unsuited to mechanisation for decades (The Edge Malaysia, 2025). Because ageing is limited by capital rather than by information, BSR is the cognitively addressable part of P2, and it is the focus of the solution.

1.2.4 P3 MSPO Compliance and Fertiliser Efficiency

The third problem combines regulatory compliance with input efficiency. MSPO certification is mandatory and covers 87% of the planted area, and the 2022 version of the standard adds a deforestation cut-off date of 31 December 2019 (MSPO and EFI, 2025). Large estates of more than 500 ha are certified under MS 2530-3-2:2022, and mills under MS 2530-4-1:2022. The standard requires site-management standard operating procedures (SOPs) with implementation records, for example for fertilising (clause 4.1.3). It also requires traceability of FFB (clause 4.2.2) and annual reporting of greenhouse gas (GHG) emissions (clause 4.5.4), as set out by the Malaysian Palm Oil Certification Council (MPOCC) (MPOCC, 2023a; 2023b).

Fertiliser efficiency is closely linked to these records. Fertiliser accounts for about 30% of production cost, and a 40% cut in fertiliser can reduce yields by at least 20% (Chong, 2026). Growers therefore need advice that is specific to each site rather than blanket cuts. This fertiliser evidence rests mainly on a single press report (Chong, 2026), so the cost share and the yield penalty are treated as indicative and will be re-measured against the pilot baseline (Section 2.4.3). Compliance and fertiliser efficiency are nevertheless treated as one problem because they share the same records: clause 4.1.3 requires implementation records for fertilising (MPOCC, 2023a), so the data that make advice site-specific are also the evidence that an auditor asks for.

The EUDR adds further pressure, since it applies to large operators from 30 December 2026 (European Commission, 2026). The EU, however, takes only 6.8% of Malaysia's palm oil exports (MPOB, 2026). MSPO is therefore the driver that applies to every producer, while the EUDR is an additional requirement for those who export to the EU.

1.2.5 Interaction Between the Problems

The three problems are not independent. The Ganoderma census and the compliance paperwork draw on the same scarce labour as harvesting does (Khoo and Chong, 2023; The Edge Malaysia, 2026a). P1 is therefore the root priority, and one integrated system that relieves all three demands on labour is preferable to three separate tools.

1.3 Cognitive Computing Capabilities for Each Problem

Each problem is matched to the cognitive capability that removes its binding constraint. The following subsections explain each capability and why it is better suited than conventional systems, and Table 2 then summarises the comparison.

1.3.1 P1: Computer-Vision Pattern Recognition with Forecasting and Optimisation

For P1, deep-learning object detectors classify bunch ripeness from drone and ground images. The evidence that this is feasible is strong: a YOLO11 (You Only Look Once, version 11) model trained on 11,613 drone images reached 98.3% mean average precision (mAP) at about 7.7 milliseconds per frame (Che Hassan et al., 2026).

Grades alone do not solve the labour problem, so SawitSense turns them into a plan. Per-block counts of ripe bunches feed a time-to-ripe survival model, which estimates how long each bunch has until it ripens. The model starts from an agronomic rule baseline and then learns from the grades that are logged in use. A greedy assignment optimiser then allocates the available crews to the blocks where the most ripe bunches would otherwise become over-ripe.

Conventional methods fall short in two ways. Human grading needs the very workers who are missing, it samples less than 0.4% of each load, and it invites disputes (Abdul Hadi et al., 2026). An ERP system, for its part, cannot read images at all. To support trust, each grade is explained by a confidence score and by a gradient-weighted class activation mapping (Grad-CAM) heat-map, which highlights the parts of the image that drove the prediction.

1.3.2 P2: Multisource Machine-Learning Anomaly Detection with Spatial Reasoning

For P2, a screening cascade fuses several weak signals into one ranked assessment. First, Sentinel-2 satellite time series of the Normalised Difference Vegetation Index (NDVI) flag blocks that are losing vigour. Second, a detector applied to drone images flags suspect palm crowns. Third, a spatial rule raises the risk score of palms within the four-row root-contact zone around a suspect palm (Khoo and Chong, 2023).

This approach is better suited than the conventional census, which finds diseased palms only once symptoms show, whereas satellite screening covers every palm. The capability nevertheless has clear limits. Published accuracy for early detection ranges from 64% to 84% (Kwang et al., 2025). SawitSense therefore ranks palms for laboratory confirmation and does not diagnose them; it is a screening and prioritisation tool.

1.3.3 P3: Knowledge Representation and Reasoning with Explainable Machine Learning

For P3, a knowledge base encodes agronomic thresholds and MSPO criteria (MPOCC, 2023a). A recommender reads soil-sensor data on moisture, pH, conductivity and temperature, and proposes one of four actions: fertilise, lime, irrigate or skip. The knowledge base constrains each proposal and explains it, and natural language processing (NLP) renders the explanations in Bahasa Malaysia and English.

A conventional dashboard falls short because it can display an acidic reading but cannot infer that the block needs lime before fertiliser, nor record why. SawitSense adds counterfactual explanations, which state what would change the advice. An example is: "had pH been inside the knowledge base's optimal band, the advice would be to fertilise". Explanations of this kind let agronomists challenge the model, and the Azure Responsible AI dashboard generates them for tabular models such as this one (Microsoft, 2025).

Finally, each recommendation is stored together with its input data and the MSPO clause it supports. Much of the compliance evidence is therefore captured during normal work rather than compiled afterwards as a separate clerical task, although an auditor must still verify it.

1.3.4 Comparison with Conventional Approaches

Table 2 compares the conventional method for each problem with the proposed cognitive capability. As the table shows, in every case the conventional method is either labour-bound or blind between samples, whereas the cognitive capability works continuously and at scale.

Table 2: Conventional and cognitive approaches compared
Problem	Conventional method and its limit	Cognitive capability	Why it is better suited
P1	Visual grading on fixed rounds: needs scarce harvesters, samples less than 0.4% of loads and is blind between rounds	Computer vision with time-to-ripe forecasting and crew assignment	Grades every visible bunch consistently without extra labour and produces a harvest plan
P2	Visual census and laboratory tests: finds BSR only at 60–70% infection	Multisource anomaly detection with spatial reasoning	Screens all palms continuously and sends experts to the highest-risk palms first
P3	Uniform per-palm rates and paper records: blind between samples	Knowledge-based reasoning, explainable machine learning and NLP	Gives site-specific, explained advice and produces MSPO evidence automatically

In each case the binding constraint is judgement over unstructured, fast-changing evidence, applied at a scale that the workforce cannot supply. Conventional systems store such data, whereas cognitive systems perceive it, reason over it and explain their conclusions.

Part 2 Technology Evaluation and Solution Proposal

2.1 The Proposed Application: SawitSense

2.1.1 Name and Purpose

The name SawitSense joins sawit, the Malay word for oil palm, with sense, which refers both to sensing and to sense-making. SawitSense is a cognitive decision-support platform that turns satellite, drone, soil-sensor and bunch-image data into explained decisions.

2.1.2 Core Functions

SawitSense has five core functions. Each maps onto one of the Part 1 problems and onto the outcomes set out in the case brief, namely predicting ripe FFB harvest windows (O1), detecting Ganoderma early (O2), optimising fertiliser use (O3) and improving yield while meeting MSPO sustainability requirements (O4).

The first function (F1), ripeness grading and harvest window, addresses P1 and O1. It grades bunches from images, and a time-to-ripe model forecasts when each block will be ready for harvest. The second function (F2), harvester allocation, addresses P1 and O4 by assigning the available crews to the blocks with the most ripe bunches at risk.

The third function (F3) is the Ganoderma screening cascade, which addresses P2 and O2. It works from satellite to drone to ground observations and produces a ranked check-list of palms for confirmation. The fourth function (F4) provides explained fertiliser, lime and irrigation advice, addressing P3 and O3 by combining soil-sensor readings with the agronomic knowledge base.

The fifth function (F5) is the explain-to-audit evidence log, which addresses P3 and O4. It links each decision to an MSPO criterion and exports audit packs (MPOCC, 2023a).

2.1.3 Target Users

SawitSense serves six groups of users, each through an interface suited to their role. Estate managers use a dashboard of daily priorities and key performance indicators (KPIs). Harvest mandores use a mobile application with multilingual text, which suits a largely foreign workforce (Ramendran, 2026). Agronomists use a review queue in which they approve or override advice. Plant-health officers receive ranked check-lists of palms, MSPO officers receive audit packs, and the information technology (IT) team works through the model registry and the ERP integration.

Smallholder co-operatives, including FELDA's 112,635 settler families (New Straits Times, 2019), form a further user group that is planned for a later phase.

2.2 Underlying Technologies and Layered Architecture

2.2.1 Layered Architecture

Figure 1 adapts the layered reference architecture in the assignment brief (its Figure 4) to the plantation case. Each technology in the architecture was chosen for a capability that one of the Part 1 problems requires.

[Insert Figure 1: SawitSense layered architecture (adapted from the assignment's Figure 4)]

Figure 1: SawitSense layered architecture (adapted from the assignment's Figure 4)

Figure 1 shows five layers stacked from top to bottom, with data flowing from each layer to the next, and a cross-cutting band that applies to all five. The first layer, data sources, comprises Sentinel-2 satellite imagery, drone images in red-green-blue (RGB) and multispectral form, IoT soil sensors connected over a Long Range Wide Area Network (LoRaWAN), bunch photographs, the SAP ERP system and the MSPO standards. The second layer, ingestion and big data, comprises the Event Grid MQTT (Message Queuing Telemetry Transport) broker with certificate-based client registration, Event Hubs, Data Lake Storage and a SpatioTemporal Asset Catalog (STAC) for imagery.

The third layer, cognitive services, contains the vision models for ripeness grading and crown detection, NDVI anomaly detection, the fertiliser recommender, the MSPO knowledge base with its reasoning, and the NLP explanations. The fourth layer, cloud and deployment, contains Azure Machine Learning (Azure ML) for training, model registry, endpoints and monitoring, an application programming interface (API) hosted on Azure Functions and App Service, and Azure IoT Operations at the estate edge. The fifth layer, the application layer, provides the manager dashboard with Power BI, the mandore mobile application, the agronomist review queue, the MSPO audit pack and SAP work orders.

The cross-cutting band covers the data-residency split required by the Personal Data Protection Act 2010 (PDPA), identity and secret management through Microsoft Entra ID and Azure Key Vault, explainability through Grad-CAM and the Responsible AI dashboard, the evidence log held in Azure confidential ledger, and human review of decisions. The following subsections justify the technologies in each layer.

2.2.2 Data Sources

P2 needs evidence at several scales, so the data layer combines complementary sources. Open Sentinel-2 Level-2A imagery covers every block (Google Earth Engine, n.d.), while drones resolve individual palm crowns. Soil sensors give P3 the continuous readings that periodic sampling lacks.

2.2.3 Ingestion and Big Data

The ingestion layer handles the volume and variety of these data. The Event Grid MQTT broker handles device telemetry and commands. It is used instead of IoT Hub because it authenticates each device against a client registry with X.509 certificates (Microsoft, 2026c) and, unlike IoT Hub, is listed for Malaysia West (Microsoft, 2026a). Event Hubs streams events, and the data lake stores both raw and curated imagery and readings. Azure IoT Operations feeds these services from each estate (Microsoft, 2026e).

2.2.4 Cognitive Services

Each cognitive service is matched to the nature of its problem. Convolutional detectors suit ripeness grading (Che Hassan et al., 2026). Anomaly detection over NDVI time series suits a disease that is invisible in its early stages (Khoo and Chong, 2023). A recommender that is constrained by rules and supported by a knowledge base suits a regulated decision such as fertiliser application.

2.2.5 Cloud and Deployment

Azure ML provides managed training, versioned models and monitored endpoints. Its Responsible AI dashboard provides interpretability and counterfactual explanations for the tabular fertiliser model only (Microsoft, 2025), so the image models are explained with Grad-CAM.

2.2.6 Edge Processing

Azure IoT Operations keeps processing running locally during connectivity outages, with recovery validated after up to 45 days offline in tested configurations (Microsoft, 2026e). This capability matters for remote blocks where connectivity fails, as described in Section 1.1.1.

2.2.7 Natural Language Processing

A language model rewrites the structured explanations into Bahasa Malaysia and English. Microsoft's price listing shows Azure OpenAI in Malaysia West only as global or data-zone deployments, whereas Southeast Asia also offers regional deployments (Microsoft, 2026a). The service is therefore deployed in Southeast Asia and receives only non-personal text. It also never makes the decision itself; it only rephrases an explanation that the reasoning layer has already produced.

2.2.8 Technology Choices Against Their Main Alternatives

Each main technology was chosen against a credible alternative, and the reasoning below records why.

For sensor connectivity, LoRaWAN was preferred to cellular options such as 4G/LTE or Narrowband IoT (NB-IoT). IOI's 4G/LTE sites show that cellular coverage now reaches many estates (IOI Corporation Berhad, 2026), and NB-IoT modules could use that network directly. Cellular sensors, however, work only where the operator's signal reaches each block. LoRaWAN can instead run as an estate-owned private network, with a stated range of up to 15 km in rural areas and battery lives of more than ten years (LoRa Alliance, n.d.). A few gateways can therefore cover remote blocks and use whatever backhaul exists, including the LTE sites, while the edge buffers readings when backhaul fails (Section 2.2.6). Cellular modules remain the better choice for a block that already has reliable LTE coverage and needs only a few sensors.

For imagery, satellite data were combined with drone imagery rather than relying on either alone. Sentinel-2 pixels are 10 to 60 m across (Microsoft Planetary Computer, n.d.), which is enough to flag a block but too coarse for an individual palm. Drones resolve individual crowns, and a Malaysian study found drone multispectral imagery more accurate than very-high-resolution satellite imagery for early BSR detection, although overall accuracy was only in the mid-60s per cent (Ahmadi et al., 2023). Drones are therefore flown only over blocks that satellite screening flags, which keeps flight hours, and the labour they need, in proportion to the risk.

For harvest timing, a survival model was preferred to ordinary regression. Many bunches are harvested before they are seen to ripen, so their true time to ripeness is censored. Regression would either discard these bunches or treat the harvest date as the ripening date, which biases forecasts towards early ripening, whereas survival models are designed to use censored observations.

For crew allocation, a greedy assignment rule was preferred to an integer linear program (ILP) or a vehicle routing problem (VRP) formulation for the first two phases. The daily decision is expected to be small, a few crews across tens of blocks on each estate, and its inputs are uncertain forecasts, so an exact solver's gain in optimality is likely to be smaller than the forecast error. A greedy rule is also easy for a mandore to understand and override, which matters for adoption (Section 2.5), and routing between blocks is left to the mandore. An ILP can replace the rule in the long term if logged plans show systematic gaps, without changing the interfaces.

The data volumes and latency requirements are modest. Under the pilot assumptions in Section 2.5.3, sensors generate about 0.58 million messages a month and the imagery archive is about 2 terabytes. Harvest plans and fertiliser advice are daily decisions, so batch processing in the cloud is sufficient. Only bunch grading in the mobile application is interactive, and published detectors grade a frame in about 7.7 milliseconds (Che Hassan et al., 2026), which leaves ample margin.

2.3 Evaluation of Enterprise Platforms and Recommendation

2.3.1 Evaluation Approach

Four platforms were compared: Microsoft Azure, AWS, Google Cloud's Gemini Enterprise Agent Platform and IBM watsonx. Google launched the Gemini Enterprise Agent Platform in April 2026 as the evolution of Vertex AI, and all Vertex AI services are now delivered through it (Gerstenhaber and Bachman, 2026).

The evaluation has two stages, and both were defined before any platform was scored. The seven Stage 1 criteria and the three Stage 2 requirements (R1 to R3) were derived from the Part 1 problems and case facts: estates that run SAP (Section 1.1.1), connectivity that estates must build for themselves (Section 1.1.1) and MSPO's demand for documented decisions (Section 1.2.4). Stage 1 measures breadth. Each criterion is scored from 1 to 5 against vendor documentation, using the score anchors in Appendix B, which also gives the evidence for every score, and the scores are then weighted as shown in Table 3. Stage 2 tests the case-critical requirements in Table 4. These are requirements that a weighted sum cannot trade off, because failing any one of them blocks the use case regardless of how well a platform scores elsewhere.

Price is not a scoring criterion. At list prices, the pilot's cloud consumption is of the same order on the two leading platforms and is likely to be small compared with integration and change-management effort (Section 2.5.3). Cost is therefore managed as a risk rather than used to rank the platforms.

2.3.2 Stage 1: Weighted Capability Matrix

Table 3 presents the Stage 1 scores. The total for each platform is the sum of each score multiplied by its weight and divided by 5, which gives a maximum of 100. To test the robustness of the ranking, two sensitivity analyses were run. The first gives all criteria equal weights. The second is geospatial-heavy: it gives criterion C4 a weight of 30, criteria C1, C2, C5 and C7 a weight of 10 each, and criteria C3 and C6 a weight of 15 each.

Table 3: Stage 1 weighted capability matrix (scores 1–5; total = sum of score × weight ÷ 5)
Criterion (weight)	Linked problem	Azure	AWS	Google	IBM
C1 First-party IoT and device provisioning (15)	P3	5	5	2	1
C2 In-country hosting and residency (15)	P1, P3	4	5	2	1
C3 Vision model training (15)	P1, P2	4	5	5	3
C4 Geospatial and satellite services (15)	P2, P3	3	3	5	2
C5 Edge and offline operation (10)	P1–P3	5	4	3	3
C6 Machine-learning operations (MLOps), monitoring and explainability (15)	P1–P3	4	3	3	5
C7 Integration with estate ERP (15)	P1, P3	5	4	5	5
Total out of 100 (base weights)	–	85	83	72	57
Total with equal weights / geospatial-heavy weights	–	86 / 80	83 / 78	71 / 78	57 / 56

As Table 3 shows, Azure and AWS are effectively tied on breadth. Azure leads by two or three points under every weighting, a margin that lies within the subjectivity of scoring on a scale of 1 to 5. The order has changed during this evaluation. AWS previously led by three or four points, because SageMaker Clarify explains image models as well as tabular ones (Amazon Web Services, n.d.c). From 30 July 2026, however, AWS closed Clarify and SageMaker Model Monitor to new customers. Existing customers keep them, but new adopters are directed to self-managed SHapley Additive exPlanations (SHAP) code and published reference solutions (Amazon Web Services, n.d.b; 2026b). An estate group adopting AWS now would therefore build its own explanation and monitoring layer, which lowers AWS's C6 score from 5 to 3. Had Clarify remained open to new customers, AWS would still lead by 89 points to 85, so Stage 1 should not be read as showing a capability gap in Azure's favour.

AWS remains stronger on in-country hosting. Its Malaysian region hosts IoT Core, Greengrass, SageMaker and Rekognition (Amazon Web Services, 2025), whereas Microsoft's retail price listing shows no entries for IoT Hub or Azure ML in Malaysia West (Microsoft, 2026a). This listing is an indirect indicator, so availability must be confirmed against Microsoft's product-availability page at deployment (Microsoft, n.d.e). The gap explains why Azure scores 4 on C2 rather than 5: personal data and ingestion stay in Malaysia, but model training, the ledger and the language model run in Singapore with non-personal data only (Section 2.4.2).

Google leads on vision and geospatial data, and both Google and IBM offer managed SAP connectors that support the Intermediate Document (IDoc), Business Application Programming Interface (BAPI) and Remote Function Call (RFC) interfaces (Google Cloud, n.d.d; IBM, n.d.d), although IBM states that access to its connector is restricted rather than publicly available. Both, however, have retired their first-party IoT device services (Google Cloud, n.d.b; Clark, 2022), so the soil-sensor fleet would lack first-party device management. Google has not yet opened a Malaysian region: its nearest regions are in Singapore, Jakarta and Bangkok (Google Cloud, 2026), although it has announced an upcoming Malaysian region (Google, 2026). Google has also deprecated Vertex Explainable AI, which shuts down in March 2027 (Google Cloud, n.d.e), and IBM lists no Malaysian data centre (IBM, 2026). These gaps explain their lower totals. Under geospatial-heavy weights Google draws level with AWS, but it still trails Azure.

2.3.3 Stage 2: Case-Critical Requirements

Stage 2 compares the two leading platforms, Azure and AWS, against three requirements that follow directly from Part 1. Table 4 summarises the result and states what AWS would need to meet each requirement.

Table 4: Stage 2 case-critical requirements
Requirement (Part 1 link)	Azure	AWS	What AWS would need
R1 Native integration with SAP-run estates (P1, P3)	Met: managed connector for IDoc, BAPI and RFC on SAP ERP Central Component (ECC) and S/4HANA, listed for Malaysia West	Met with custom build: AWS Glue reads and writes SAP services over the Open Data Protocol (OData) version 2, in the Malaysian region; AppFlow is not offered there	Publish the required BAPI or RFC functions as OData services in SAP Gateway, or license third-party SAP middleware, and maintain those services
R2 Resilience to long outages on remote blocks (P1–P3)	Met: recovery validated after up to 45 days offline in tested configurations	Partially met: local action, but no documented offline duration	Estate-specific testing of Greengrass under outages of several weeks, plus custom buffering and recovery logic
R3 Audit-ready counterfactuals for tabular decisions (P3)	Met: managed counterfactuals and a PDF scorecard	Met with custom build: SHAP attributions; no managed counterfactuals	Run the open-source Diverse Counterfactual Explanations (DiCE) package in its own pipeline, build an auditor-facing report and own its maintenance

The first requirement (R1) is native integration with SAP-run estates, which serves P1 and P3. IOI runs SAP S/4HANA across its estates and mills (IOI Corporation Berhad, 2020), and SD Guthrie holds its estate master data in SAP (BSI Services Malaysia, 2023). Harvest plans and fertiliser actions only take effect once they become ERP work orders. Azure's Logic Apps SAP connector supports the IDoc, BAPI and RFC interfaces on both ECC and S/4HANA (Microsoft, n.d.b), and Logic Apps is listed for Malaysia West (Microsoft, 2026a), so existing SAP interfaces can be reused in-country. AWS's managed connector for SAP, AppFlow, uses OData and is not offered in AWS's Malaysian region (Amazon Web Services, n.d.e; 2025). AWS Glue, which is offered there, can read and write SAP OData services (Amazon Web Services, n.d.a; 2025), but each function must first be exposed as an OData service on the SAP side. Vendor-neutral middleware could close the gap on any platform, at the price of another product to license and run.

The second requirement (R2) is resilience to long outages on remote blocks, which affects all three problems. Estates must build their own connectivity (IOI Corporation Berhad, 2026). Azure IoT Operations has documented recovery after up to 45 days offline in tested configurations (Microsoft, 2026e), whereas the Greengrass documentation describes local action but states no offline duration (Amazon Web Services, n.d.g). Greengrass may well cope with long outages, but the estate group would have to establish this through its own testing.

The third requirement (R3) is audit-ready explanation, which serves P3. MSPO does not require counterfactuals as such: it requires implementation records for practices such as fertilising (MPOCC, 2023a). Counterfactuals are proposed because they show an agronomist or auditor what would have changed the advice, which makes a challenged recommendation easier to defend. Azure's counterfactual analysis is built on the open-source DiCE package (Microsoft, 2026b), so AWS users could produce the same explanations by running DiCE themselves. The difference is that Azure provides counterfactuals as a managed, documented component with a scorecard in PDF format that compliance staff can file (Microsoft, 2025).

2.3.4 Recommendation

Microsoft Azure is recommended on the basis of its fit to the case. Stage 1 does not separate Azure from AWS. Stage 2 does: Azure meets all three case-critical requirements with managed, documented services, whereas AWS would meet R1 and R3 only through custom build that the estate group must then own, and has no documented evidence for multi-week offline operation (R2). The recommendation therefore rests on lower integration effort and lower operating risk, not on a capability that AWS lacks outright. Each requirement is tied directly to the Part 1 problems: R1 to the work orders that put harvest plans (P1) and fertiliser actions (P3) into effect, R2 to operation on remote blocks for all three problems, and R3 to MSPO audit evidence (P3).

Choosing Azure has acknowledged costs. Azure ML, Azure OpenAI and the confidential ledger run in the Southeast Asia (Singapore) region, under the safeguards described in Section 2.4.2. Image models are explained with Grad-CAM rather than with a managed service. For an estate group without SAP, or with reliable connectivity, AWS would be an equally strong or better choice. The recommendation is therefore explicitly conditional on this case.

2.4 Integration with Existing IT and Phased Implementation Plan

2.4.1 Integration with Existing IT Infrastructure

SawitSense connects to the systems that estates already run rather than replacing them. The most important link is with SAP. The SAP connector (Microsoft, n.d.b) seeds the MSPO block reference from the SAP block master data. Approved fertiliser and lime actions become SAP work orders, and harvest tickets close the yield loop. FGV's estate ERP is not identified in the public sources reviewed, so the pilot for FGV estates begins with an interface discovery step. If the system is SAP, the same connector is reused; otherwise integration starts with read-only file or API exchange until a write-back interface is agreed with FGV's IT team.

Other existing systems are integrated in the same way. Mill grading results return to SawitSense as ripeness feedback and as OER KPIs. For MSPO reporting, evidence packs and fertiliser quantities flow out to support traceability (clause 4.2.2) and GHG (clause 4.5.4) reporting (MPOCC, 2023a; 2023b). Within Microsoft 365, Power BI dashboards and Microsoft Teams alerts serve management. In the field, soil sensors reach the cloud through a LoRaWAN network server and an IoT Operations edge cluster on the estate network (Microsoft, 2026e).

2.4.2 PDPA Data-Residency Split

The PDPA constrains where data can be processed, and this constraint shapes the integration design. The split described here follows Microsoft's retail price listing for each region (Microsoft, 2026a). Because that listing is an indirect indicator, service placement must be confirmed against Microsoft's product-availability page at deployment (Microsoft, n.d.e).

The Malaysia West region holds every service that touches personal data, such as the identities of workers and smallholders and plots linked to individuals. These services are the Event Grid MQTT broker, with devices registered by certificate, Event Hubs, Functions, App Service, Storage and Data Lake, Data Explorer and Fabric, Logic Apps and Azure Kubernetes Service (AKS). The IoT Operations edge remains on the estate itself.

The Southeast Asia region runs Azure ML, the confidential ledger and Azure OpenAI. These services receive only non-personal or hashed data. This matters for the ledger in particular, because it always replicates to a paired region (Microsoft, n.d.d). Any transfer of personal data relies on the safeguards in section 129 of the amended PDPA, namely a transfer impact assessment and a record of each transfer (Mayer Brown, 2025).

2.4.3 Phased Implementation Plan

Implementation follows three phases, from a short-term pilot through medium-term scaling to long-term optimisation and extension. Table 5 sets out the scope, functions and models, integration steps and success measures for each phase.

Table 5: Phased implementation plan
Phase	Scope	Functions and models	Integration	Success measure	Go/no-go gate to the next phase
Short term (0–6 months): pilot	One estate, two to three blocks, including one with a history of BSR	F1, F4 and F5 on a rule-based baseline; F3 screening trial; human approval of every action	Read-only ERP access; manual audit export	Baseline recorded (for example, round length against the 10–12-day norm); agronomist agreement of at least 80%; audit pack accepted by the internal auditor	Proceed only if agreement stays at or above 80% for two consecutive months, the audit pack is accepted and the data protection officer (DPO) has signed off the residency design
Medium term (6–18 months): scale and integrate	All estates in one region	Rule-based baseline replaced by estate-trained models; harvest window learned from logged grades; F2 live; drift monitoring	SAP work-order write-back; Power BI and Teams; ledger anchoring	Rounds back within 10–12 days; fewer over-ripe bunches; fertiliser skipped where not needed	Proceed only if round-length and over-ripe targets hold for two quarters and SAP write-back runs for a full quarter without manual correction
Long term (18–36 months): optimise and extend	Whole group plus smallholder co-operatives	Yield forecasting; multispectral BSR detection; continuous learning from overrides; quarterly model-governance review	MSPO GHG export; EUDR geolocation package; APIs for co-operatives	Measurable OER gain; MSPO audits with zero record findings	Annual review: continue only if the OER gain and audit results hold; otherwise return to the medium-term scope

The gates make each phase a decision rather than a fixed schedule, since the next phase is funded only when the current one has met its measures. Resourcing grows with scope. The pilot needs a small core team: a data scientist, an integration engineer, an agronomist who reviews advice and an estate champion, supported by the IT lead and the DPO named in Table 6. The medium term adds SAP and MLOps capacity for write-back and drift monitoring, and the long term adds a support function for co-operatives. The success measures reuse the harvest-round evidence from Part 1 (Jelani et al., 2018), so gains are measured against a stated baseline rather than assumed.

2.5 Integration and Implementation Risks and Mitigation

2.5.1 Risk Assessment Method

Each risk was scored on likelihood multiplied by impact, with each factor rated from 1 to 3. Table 6 lists the risks in priority order, grouped into the assignment's three categories of technical, operational, and vendor and cost risk, and assigns each a mitigation, a residual rating after mitigation and an owner.

Table 6: Prioritised risk register
No.	Category	Risk	Likelihood × impact	Mitigation	Residual likelihood × impact	Owner
1	Technical	Cold start: no labelled estate data at launch; early-BSR accuracy only 64–84% in research (Kwang et al., 2025)	3 × 3	Rule-based agronomic baseline with human review; Ganoderma framed as screening with ground confirmation; cross-country validation before go-live; retraining on pilot data when drift is detected	2 × 2: screening accuracy stays moderate until estate data accumulate	Data science lead
2	Operational	Low adoption and trust among a largely foreign, mixed-literacy workforce (Ramendran, 2026)	3 × 2	Multilingual counterfactual explanations; one-tap approve or override; mandore champions; paper fallback in the pilot	2 × 2: depends on champions staying in post	Estate manager
3	Technical	Legacy SAP customisation and weak coverage on remote blocks	2 × 3	Read-only integration first, write-back in phase 2 (Microsoft, n.d.b); block-master clean-up; edge buffering with local rules (Microsoft, 2026e)	1 × 3: write-back errors remain possible but are caught by reconciliation	IT lead
4	Vendor and cost	Platform lock-in	2 × 2	Open formats (Open Neural Network Exchange (ONNX), STAC, Kafka protocol, MLflow); containerised API; AWS documented as fallback with in-country IoT and machine learning (Amazon Web Services, 2025)	2 × 1: migration effort reduced but not removed	Architecture board
5	Vendor and cost	Enterprise spend growth from graphics processing unit (GPU) training, always-on endpoints and message volume	2 × 2	Budgets and alerts; edge aggregation; scheduled autoscaling; drift-triggered rather than calendar retraining; quarterly cloud financial operations (FinOps) review	1 × 2: alerts cap unexpected spend	Finance and IT
6	Vendor and cost (service availability)	Key services not offered in Malaysia West; PDPA cross-border transfer; vendor withdrawal of managed features	2 × 2	Residency split with only non-personal or hashed data offshore (Microsoft, 2026a); template text if the large language model (LLM) is unavailable; DPO sign-off before phase 2 (Mayer Brown, 2025); open-source fallbacks for explanation components	1 × 2: dependence on the Singapore region and vendor roadmaps remains	DPO

2.5.2 Interpretation and Residual Risk

The two highest risks concern data and people rather than technology, and they reinforce each other. Early advice from a rule-based baseline will sometimes be wrong, and each visible error lowers trust among supervisors who have so far worked without the system. Human approval of every action in the pilot addresses both risks, because errors are caught before they reach the field and every override becomes a training label (Section 3.1.5). The pilot therefore treats its first six months as a data-collection phase.

The residual column shows what the mitigations cannot remove: moderate early accuracy for Ganoderma screening (Kwang et al., 2025), dependence on a few local champions, and dependence on services hosted in Singapore. Risk 6 also covers vendor withdrawal of managed features, which this evaluation observed directly when AWS closed Clarify to new customers (Amazon Web Services, n.d.b). SawitSense limits that exposure by keeping explanation components replaceable with open-source equivalents such as DiCE (Microsoft, 2026b).

2.5.3 Indicative Pilot Cost

Cost was excluded from the platform scoring (Section 2.3.1), but the vendor and cost risk needs an order of magnitude. Table 7 estimates the pilot's monthly cloud consumption from public list prices under four stated assumptions: 200 soil sensors each send one message every 15 minutes, which gives about 0.58 million messages a month; training uses 100 GPU hours a month; one inference instance runs continuously; and 2 terabytes of imagery are kept in hot storage. Azure prices come from Microsoft's retail price interface, using Malaysia West for ingestion and storage and Southeast Asia for machine learning (Microsoft, 2026a); Azure ML itself adds no charge beyond the compute and storage it uses (Microsoft, n.d.c). AWS prices come from AWS's public price list for its Malaysian region (Amazon Web Services, 2026a).

Table 7: Indicative monthly cloud cost of the pilot (US dollars (USD), list prices, December 2026)
Item	Assumption	Azure (service and region)	Azure (USD)	AWS (service and region)	AWS (USD)
Device messaging	About 0.58 million messages a month from 200 sensors	Event Grid MQTT broker, one throughput unit, Malaysia West	30	IoT Core messages and connection time, Malaysia	1
Model training	100 GPU hours a month	NC4as T4 v3 (one NVIDIA T4 GPU), Southeast Asia	74	ml.g6.xlarge (one NVIDIA L4 GPU), Malaysia	142
Inference endpoint	One instance with two virtual central processing units (vCPUs), always on	D2as v5, Southeast Asia	79	ml.m6i.large hosting, Malaysia	89
Imagery storage	2 terabytes in the hot tier	Data Lake Storage, Malaysia West	37	S3 Standard, Malaysia	45
Total per month	–	–	220	–	277

As Table 7 shows, both totals are in the low hundreds of US dollars a month, or roughly USD 1,300 (Azure) and USD 1,700 (AWS) over the six-month pilot. The difference is not a like-for-like saving: the AWS GPU is a newer generation, and AWS's machine-learning services run in Malaysia rather than Singapore. The estimate also excludes tax, support plans, data egress, the web application, ledger and language-model usage, edge and sensor hardware, and staff. Its purpose is to show that the pilot's cloud spend is small compared with integration and change-management effort, and therefore does not discriminate between the platforms. At group scale the picture changes, because message volumes, always-on endpoints and GPU training grow with the number of estates; this is why Table 6 manages spend through budgets, edge aggregation and drift-triggered retraining. For FELDA's settlers the relevant measure is cost per member, so the long-term phase serves smallholders through co-operatives that share one deployment rather than through individual accounts.

Part 3 Creative Thinking and Innovation

3.1 Novelty Compared with an Off-the-Shelf Implementation

An off-the-shelf implementation would deploy separate point tools: a ripeness classifier, an NDVI dashboard and a sensor portal. Several tools already serve parts of the sector's needs, and Table 8 compares SawitSense with them.

Table 8: SawitSense compared with existing tools
Existing tool	What it does	What SawitSense adds
MSPO Trace (MSPO)	Publishes certification status, certified areas, plantation coordinates and audit summaries, and supports supply-chain traceability (MSPO and EFI, 2025, p. 6)	Records the field decisions behind certification, with their inputs, explanations and approvals
Sawit Intelligent Management System (SIMS) (MPOB)	Automates daily records and traces FFB transactions from supplier to manufacturer (MSPO and EFI, 2025, p. 7)	Adds decision support and links each decision to an MSPO clause, rather than tracing transactions only
GeoPalm portal (MPOB)	National oil palm map, with EUDR-aligned polygons being collected for plantations larger than 4 ha (MSPO and EFI, 2025, p. 7)	Uses such polygons as the block reference for screening and for the evidence log
Satellite deforestation monitoring, for example Starling (Airbus and Earthworm Foundation)	Uses satellite imagery and artificial intelligence (AI) to assess deforestation risk across buyers' supply chains (Earthworm Foundation, n.d.)	Works inside the estate on agronomic decisions; its plot records can complement buyers' deforestation checks
SawitSCAN (MPOB)	Spectral scanning and grading of FFB at the mill (Abdul Hadi et al., 2026)	Grades in the field before harvest and turns grades into crew plans
Published drone ripeness graders	Classify FFB ripeness from drone images with YOLO11 (Che Hassan et al., 2026)	Go beyond the grade to time-to-ripe forecasts and crew assignment

As Table 8 shows, existing tools either record outcomes (MSPO Trace, SIMS and GeoPalm), monitor land-use change for buyers (satellite deforestation services) or grade fruit (SawitSCAN and drone graders). None of those reviewed links a field decision to its inputs, explanation, human approval and MSPO clause. SawitSense is therefore designed to complement them rather than replace them: it would consume GeoPalm polygons and could feed evidence to MSPO Trace and SIMS. It differs from an off-the-shelf implementation in five ways, which the following subsections describe.

3.1.1 Explain-to-Audit Evidence Log

The first and most important difference is the explain-to-audit evidence log. Every decision is stored as a single record. The record contains the inputs and the model version, the explanation and its counterfactual, the human approval or override, and the geolocation of the block. It also lists the MSPO criteria that the decision supports, namely site-management SOP records (4.1.3.1), block reference (4.1.3.4), integrated pest management (4.1.3.5), traceability (4.2.2), GHG (4.5.4) and water (4.5.5) (MPOCC, 2023a).

The digests of these records are anchored in Azure confidential ledger, an append-only, tamper-evident store, so that any later edit is detectable (Microsoft, n.d.a). A single click produces an audit pack for each block and period. Much compliance evidence is therefore captured as a by-product of operations rather than compiled as parallel paperwork. The log also addresses the gaps in plot geolocation and traceability that the EUDR gap assessment identified (MSPO and EFI, 2025).

The ledger has a clear limit. Anchoring proves that a record has not been altered since it was written; it does not prove that the record was true when it was entered (Microsoft, n.d.a). A faulty sensor, a wrongly keyed block or a careless approval would be preserved just as faithfully as a correct record. SawitSense therefore pairs anchoring with checks at entry, namely plausibility ranges for sensor readings and block identifiers validated against the SAP master data, and it records who approved each decision. Auditors' sample checks in the field remain necessary; the log makes them easier to target but does not replace them.

3.1.2 Counterfactual, Plain-Language Explanations

The second difference lies in the form of the explanations. An example of SawitSense advice is: "Lime first: soil is more acidic than the knowledge base allows; inside the optimal band the advice would be to fertilise." A supervisor can read and challenge this advice in their own language, whereas standard feature-importance charts are written for data scientists (Microsoft, 2025).

3.1.3 A Multiscale Screening Cascade

The third difference is the multiscale screening cascade for Ganoderma. Satellite, drone and ground evidence are linked by spatial reasoning about how the disease spreads through root contact (Khoo and Chong, 2023). The cascade directs scarce experts to the right palms even though model accuracy is only moderate (Kwang et al., 2025).

3.1.4 Decisions, Not Just Detections

The fourth difference is that SawitSense produces decisions rather than detections alone. Ripeness grades become crew assignments, so the system acts on the labour constraint itself.

3.1.5 Planned Cross-Country Validation and a Learning Loop

The fifth difference is a planned approach to validation and learning. Before go-live, models trained on another producing country's public data will be tested on images from Malaysian estates, and any drop in accuracy will be reported. After go-live, every human override becomes a training label, so the models continue to learn from expert judgement in the field.

3.2 Future Extension to the Organisation and Other Sectors

3.2.1 Medium-Term Extension within the Organisation

The extension of SawitSense follows the roadmap in Table 5. In the medium term, within the organisation, logged harvest and fertiliser data will enable yield forecasting and automatic GHG inputs for MSPO criterion 4.5.4 (MPOCC, 2023a). Mills can then join the system through the traceability criterion of MS 2530-4-1 (MPOCC, 2023b).

3.2.2 Long-Term Extension to Smallholders

In the long term, a simplified application for co-operatives will extend the same advice and evidence log to FELDA's 112,635 settler families (New Straits Times, 2019). This would support group certification for smallholders.

3.2.3 Creating New Knowledge

Also in the long term, the system can create new knowledge. Pooled and anonymised override records from many estates would show where agronomists and models disagree, by soil, region and season. Together these records could form a shared benchmark of AI-assisted agronomy, which MPOB or MSPO could use to refine thresholds and guidance.

3.2.4 Extension to Other Sectors

The design can also cross sector boundaries. The EUDR covers cattle, cocoa, coffee, oil palm, rubber, soya and wood (European Commission, 2026). Malaysian rubber and cocoa face the same problem of smallholder geolocation and traceability, so satellite plot verification and the evidence log transfer to them directly. Disease screening can follow once crop-specific models have been trained.

3.2.5 Evolution Path

The system would therefore evolve in three steps. It would begin as decision support for estates. It would then become a traceability layer, in which buyers verify ledger digests instead of re-auditing. Finally, it would become a reusable pattern of explained, auditable decisions for regulated agricultural supply chains.

Conclusion

Malaysia's record palm oil output rests on fragile foundations: scarce harvesters, a hidden soil-borne disease and tightening sustainability rules (MPOB, 2026; Khoo and Chong, 2023; MSPO and EFI, 2025). This report ranked these problems on the basis of evidence. It showed that each is limited by judgement at scale, which cognitive computing supplies better than conventional systems.

SawitSense applies three cognitive capabilities to these problems. Computer vision plans harvests, multisource anomaly detection screens for Ganoderma, and knowledge-based reasoning gives explained fertiliser advice. All three feed an explain-to-audit evidence log.

The platform evaluation was reported transparently. Azure and AWS are effectively tied on generic capability, at 85 and 83 points, after AWS closed two managed explainability and monitoring features to new customers (Amazon Web Services, 2026b). Microsoft Azure best fits this case because it meets the case-critical requirements of SAP integration, resilience to long outages and audit-ready explanations with managed services rather than custom build (Microsoft, 2025; 2026e; n.d.b). A phased plan that begins with human review and a rule-based baseline contains the main risks, which are cold-start data and user trust. Beyond palm oil, the design offers EUDR-ready traceability for rubber and cocoa (European Commission, 2026).

References

Abdul Hadi, N., Amer, M.A., Che Mat, C.R., Jalani, N.F., Abu Bakar, N., Mohd Anwar, M.S. and Che Soh, M.N. (2026) SawitSCAN – Sawit (FFB) spectral capture and automatic scanning, MPOB Information Series TT No. 698, June. Available at: https://tot.mpob.gov.my/app/files/2026/07/TT698.pdf (Accessed: 23 November 2026).

Ahmadi, P., Mansor, S.B., Ahmadzadeh Araji, H. and Lu, B. (2023) 'Convolutional SVM networks for detection of Ganoderma boninense at early stage in oil palm using UAV and multispectral Pleiades images', ISPRS Annals of the Photogrammetry, Remote Sensing and Spatial Information Sciences, X-4/W1-2022, pp. 25–30. doi:10.5194/isprs-annals-X-4-W1-2022-25-2023.

Amazon Web Services (2025) AWS regional services list (machine-readable table, source version 2025-11-13). Available at: https://api.regional-table.region-services.aws.a2z.com/index.json (Accessed: 13 December 2026).

Amazon Web Services (2026a) AWS Price List bulk offer files for Amazon SageMaker, AWS IoT Core and Amazon S3, Asia Pacific (Malaysia) region (ap-southeast-5). Available at: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/ (offer files AmazonSageMaker, AWSIoT and AmazonS3) (Accessed: 13 December 2026).

Amazon Web Services (2026b) AWS service availability updates, 30 June. Available at: https://aws.amazon.com/about-aws/whats-new/2026/06/aws-service-availability/ (Accessed: 13 December 2026).

Amazon Web Services (n.d.a) AWS Glue support for SAP OData – AWS Glue User Guide. Available at: https://docs.aws.amazon.com/glue/latest/dg/sap-odata-support.html (Accessed: 13 December 2026).

Amazon Web Services (n.d.b) Clarify availability change – Amazon SageMaker AI Developer Guide. Available at: https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-availability-change.html (Accessed: 13 December 2026).

Amazon Web Services (n.d.c) Model explainability – Amazon SageMaker Clarify. Available at: https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-model-explainability.html (Accessed: 13 December 2026).

Amazon Web Services (n.d.d) Provisioning devices that don't have device certificates using fleet provisioning – AWS IoT Core Developer Guide. Available at: https://docs.aws.amazon.com/iot/latest/developerguide/provision-wo-cert.html (Accessed: 13 December 2026).

Amazon Web Services (n.d.e) SAP OData connector for Amazon AppFlow. Available at: https://docs.aws.amazon.com/appflow/latest/userguide/sapodata.html (Accessed: 23 November 2026).

Amazon Web Services (n.d.f) What is Amazon Rekognition Custom Labels? Available at: https://docs.aws.amazon.com/rekognition/latest/customlabels-dg/what-is.html (Accessed: 13 December 2026).

Amazon Web Services (n.d.g) What is AWS IoT Greengrass? – AWS IoT Greengrass V2 Developer Guide. Available at: https://docs.aws.amazon.com/greengrass/v2/developerguide/what-is-iot-greengrass.html (Accessed: 13 December 2026).

BSI Services Malaysia (2023) RSPO P&C public summary report – SD Hadapan POM (SOU 24), annual surveillance assessment 2_3 (Sime Darby Plantation / SD Guthrie). Available at: https://bsigroup.com/siteassets/pdf/en/about-us/rspo/rspo-pc-public-summary-report-sd-hadapan-pom-sou-24-asa-2-3.pdf (Accessed: 23 November 2026).

Che Hassan, C.A.Z., Muhammad Razif, M.R., Mohd, M.N., Abd Halim, A., Mohd Mustapha, N.H. and Azman, M.N. (2026) 'Real-time oil palm fresh fruit bunch drone image classification using YOLO11 architecture', Journal of Oil Palm Research (article in press, published online 17 August). doi:10.21894/jopr.2026.0033.

Chong, R. (2026) 'Lower palm oil yields loom as Sabah growers cut fertiliser', The Star, 20 August. Available at: https://www.thestar.com.my/news/nation/2026/08/20/lower-palm-oil-yields-loom-as-sabah-growers-cut-fertiliser (Accessed: 23 November 2026).

Clark, L. (2022) 'IBM to fire Watson IoT Platform from its cloud', The Register, 15 November. Available at: https://www.theregister.com/2022/11/15/ibm_set_to_retire_watson/ (Accessed: 23 November 2026).

Earthworm Foundation (n.d.) Starling: a monitoring tool to fight deforestation. Available at: https://earthworm.org/our-work/ventures/starling (Accessed: 13 December 2026).

European Commission (2026) Regulation on deforestation-free products (Regulation (EU) 2023/1115). Available at: https://environment.ec.europa.eu/topics/forests/deforestation/regulation-deforestation-free-products_en (Accessed: 23 November 2026).

Gerstenhaber, M. and Bachman, M. (2026) 'Introducing Gemini Enterprise Agent Platform, powering the next wave of agents', Google Cloud Blog, 23 April. Available at: https://cloud.google.com/blog/products/ai-machine-learning/introducing-gemini-enterprise-agent-platform (Accessed: 13 December 2026).

Google (2026) Google announces digital infrastructure expansion, local jobs, water replenishment, and clean energy initiatives with US$15 billion Malaysia investment [Press release], 4 November. Available at: https://www.googlecloudpresscorner.com/2026-11-04-Google-Announces-Digital-Infrastructure-Expansion-Local-Jobs-Water-Replenishment-and-Clean-Energy-Initiatives-with-US-15-Billion-Malaysia-Investment (Accessed: 13 December 2026).

Google Cloud (2026) Regions and zones (Compute Engine documentation). Available at: https://docs.cloud.google.com/compute/docs/regions-zones (Accessed: 13 December 2026).

Google Cloud (n.d.a) AutoML training overview – Gemini Enterprise Agent Platform documentation. Available at: https://docs.cloud.google.com/gemini-enterprise-agent-platform/machine-learning/training/automl-training-overview (Accessed: 13 December 2026).

Google Cloud (n.d.b) Google.Cloud.Iot.V1 .NET client library reference (deprecation notice). Available at: https://docs.cloud.google.com/dotnet/docs/reference/Google.Cloud.Iot.V1/latest (Accessed: 23 November 2026).

Google Cloud (n.d.c) How Distributed Cloud connected works – Google Distributed Cloud documentation. Available at: https://docs.cloud.google.com/distributed-cloud/edge/latest/docs/how-it-works (Accessed: 13 December 2026).

Google Cloud (n.d.d) SAP ERP – Integration Connectors documentation. Available at: https://docs.cloud.google.com/integration-connectors/docs/connectors/saperp/configure (Accessed: 13 December 2026).

Google Cloud (n.d.e) Vertex AI deprecations – Google Cloud documentation. Available at: https://docs.cloud.google.com/vertex-ai/docs/deprecations (Accessed: 13 December 2026).

Google Earth Engine (n.d.) Harmonized Sentinel-2 MSI: MultiSpectral Instrument, Level-2A (COPERNICUS/S2_SR_HARMONIZED). Available at: https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED (Accessed: 23 November 2026).

IBM (2026) IBM Cloud regions and data centers for high availability. IBM Cloud Docs. Available at: https://cloud.ibm.com/docs/overview?topic=overview-locations (Accessed: 13 December 2026).

IBM (n.d.a) AutoAI overview – IBM Cloud Pak for Data as a Service. Available at: https://dataplatform.cloud.ibm.com/docs/content/wsj/analyze-data/autoai-overview.html (Accessed: 13 December 2026).

IBM (n.d.b) Evaluation metrics – IBM watsonx.governance documentation. Available at: https://www.ibm.com/docs/en/DSXDOC/wsj/model/wos-evaluation-metrics.html (Accessed: 13 December 2026).

IBM (n.d.c) IBM Edge Application Manager 4.5.x – software lifecycle. IBM Support. Available at: https://www.ibm.com/support/pages/ibm-edge-application-manager45x (Accessed: 13 December 2026).

IBM (n.d.d) SAP ERP – IBM Integration SaaS: webMethods Integration SaaS documentation. Available at: https://www.ibm.com/docs/en/SSGOVO/re-sap_erp.html (Accessed: 13 December 2026).

IOI Corporation Berhad (2020) IOI Corp enhances operational efficiencies with S/4HANA (republished from New Straits Times, 29 July). Available at: https://www.ioigroup.com/news/ioi-corp-enhances-operational-efficiencies-with-s4hana (Accessed: 23 November 2026).

IOI Corporation Berhad (2026) IOI accelerates digital transformation across our plantations with estate-wide high-speed connectivity [Media release], 15 January. Available at: https://www.ioigroup.com/media-releases/ioi-accelerates-digital-transformation-across-our-plantations-with-estate-wide-high-speed-connectivity (Accessed: 23 November 2026).

Jelani, A.R., Ahmad, M.R., Azaman, M.I.H., Gono, Y., Mohamed, Z., Sukawai, S., Aduka, A., Aziz, A., Bakri, A., Mohamed, A., Selamat, M.B., Ismail, A., Deraman, M.S., Shuib, A.R., Kamarudin, N. and Kushairi, A. (2018) 'Development and evaluation of a new generation oil palm motorised cutter (Cantas Evo)', Journal of Oil Palm Research, 30(2), pp. 276–288. doi:10.21894/jopr.2018.0015.

Khoo, Y.W. and Chong, K.P. (2023) 'Ganoderma boninense: general characteristics of pathogenicity and methods of control', Frontiers in Plant Science, 14, 1156869. doi:10.3389/fpls.2023.1156869.

Kwang, C.S., Razak, S.F.A., Yogarayan, S., Bin Muhammad, A.M.M., Ling, C.A., Bakar, S.A. and Abidin, H. (2025) 'Ganoderma detection in oil palm plantations using UAV hyperspectral imaging and AI', in Proceedings of TENCON 2025 – IEEE Region 10 Conference. Kota Kinabalu, 27–30 October. Available at: https://shdl.mmu.edu.my/15767/ (Accessed: 23 November 2026).

LoRa Alliance (n.d.) About LoRaWAN. Available at: https://lora-alliance.org/about-lorawan/ (Accessed: 13 December 2026).

Malaysian Palm Oil Board (MPOB) (2026) Overview of the Malaysian Oil Palm Industry in 2025. Bangi: MPOB. Available at: https://bepi.mpob.gov.my/images/overview/Overview2025.pdf (Accessed: 13 December 2026).

Malaysian Palm Oil Certification Council (MPOCC) (2023a) Guidance document for MS2530-3-2:2022 General principles for oil palm plantations (more than 500 hectares), Version 1.0, May. Available at: https://mspo.org.my/wp-content/uploads/2025/08/Guidance-document-for-MSPO-Part-3-2.pdf (Accessed: 23 November 2026).

Malaysian Palm Oil Certification Council (MPOCC) (2023b) Guidance document for MS2530-4-1:2022 General principles for palm oil mill including supply chain requirements. Available at: https://mspo.org.my/wp-content/uploads/2025/08/Guidance-document-for-MSPO-Part-4-1.pdf (Accessed: 23 November 2026).

Malaysian Sustainable Palm Oil (MSPO) and European Forest Institute (EFI) (2025) Joint gap assessment of the EUDR information needs and information availability from the Malaysian Sustainable Palm Oil (MSPO) certification. Joensuu: EFI. Available at: https://efi.int/sites/default/files/2026-06/mspo_joint_gap_assessment.pdf (Accessed: 13 December 2026).

Mayer Brown (2025) From legislative reform to practical guidance: key amendments to Malaysia's PDPA and the launch of cross-border transfer guidelines, 25 July. Available at: https://www.mayerbrown.com/en/insights/publications/2025/07/from-legislative-reform-to-practical-guidance-key-amendments-to-malaysias-pdpa-and-the-launch-of-cross-border-transfer-guidelines (Accessed: 23 November 2026).

Microsoft (2025) Assess AI systems and make data-driven decisions with Azure Machine Learning Responsible AI dashboard. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/machine-learning/concept-responsible-ai-dashboard (Accessed: 23 November 2026).

Microsoft (2026a) Azure Retail Prices REST API (queried for the Malaysia West and Southeast Asia regions). Available at: https://prices.azure.com/api/retail/prices (Accessed: 13 December 2026).

Microsoft (2026b) Counterfactuals analysis and what-if – Azure Machine Learning. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/machine-learning/concept-counterfactual-analysis (Accessed: 13 December 2026).

Microsoft (2026c) MQTT (PubSub) broker – Azure Event Grid. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/event-grid/mqtt-overview (Accessed: 13 December 2026).

Microsoft (2026d) Set up AutoML for computer vision – Azure Machine Learning. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/machine-learning/how-to-auto-train-image-models (Accessed: 13 December 2026).

Microsoft (2026e) What is Azure IoT Operations? Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/iot-operations/overview-iot-operations (Accessed: 13 December 2026).

Microsoft (n.d.a) About Azure confidential ledger. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/confidential-ledger/overview (Accessed: 23 November 2026).

Microsoft (n.d.b) Access SAP from workflows (Azure Logic Apps SAP connector). Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-using-sap-connector (Accessed: 23 November 2026).

Microsoft (n.d.c) Azure Machine Learning pricing. Available at: https://azure.microsoft.com/en-us/pricing/details/machine-learning/ (Accessed: 13 December 2026).

Microsoft (n.d.d) Data residency for Azure confidential ledger. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/confidential-ledger/data-residency (Accessed: 23 November 2026).

Microsoft (n.d.e) Product availability by region. Available at: https://azure.microsoft.com/en-us/explore/global-infrastructure/products-by-region/table (Accessed: 13 December 2026).

Microsoft Planetary Computer (n.d.) Sentinel-2 Level-2A (STAC collection). Available at: https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a (Accessed: 13 December 2026).

New Straits Times (2019) 'Felda seeking investors for hitech agriculture and cash cropping', 25 February; republished by MPOB Palm News. Available at: https://prestasisawit.mpob.gov.my/en/palmnews/news/27078 (Accessed: 23 November 2026).

Ramendran, C. (2026) 'Plantation sector hit hard by labour shortage', The Star, 1 March. Available at: https://www.thestar.com.my/news/nation/2026/03/01/plantation-sector-hit-hard-by-labour-shortage (Accessed: 23 November 2026).

Registry of Open Data on AWS (n.d.) Sentinel-2 cloud-optimized GeoTIFFs. Available at: https://registry.opendata.aws/sentinel-2-l2a-cogs/ (Accessed: 13 December 2026).

The Edge Malaysia (2025) 'Cover Story: Positioning SD Guthrie for next stage of growth', The Edge Malaysia Weekly, 15–21 December. Available at: https://theedgemalaysia.com/node/786139 (Accessed: 23 November 2026).

The Edge Malaysia (2026a) 'Cover Story 1: Can Malaysian planters avert another migrant worker crunch?', The Edge Malaysia Weekly, 9–15 November. Available at: https://theedgemalaysia.com/node/825330 (Accessed: 23 November 2026).

The Edge Malaysia (2026b) 'Felda's road ahead in the spotlight', The Edge Malaysia, 6 October. Available at: https://theedgemalaysia.com/node/820636 (Accessed: 13 December 2026).

Yee, J.T.C. (2026) 'When oil palm estates run short of hands', The Star, 17 July. Available at: https://www.thestar.com.my/business/insight/2026/07/17/when-oil-palm-estates-run-short-of-hands (Accessed: 13 December 2026).

Appendix A Progress Report

Group: [Group number]. Lecturer: [Lecturer name].

This appendix records the progress of the group project. Table 9 sets out the project timeline from the selection of the case to the submission of the final report, together with the owner of each milestone, and Table 10 records each member's role and main contribution.

Table 9: Project timeline
Date (2026)	Milestone	Owner
23 November	Case selected; problems validated with evidence; sources compiled	[Member 1 name – Leader], [Member 2 name]
23–26 November	Problem prioritisation and cognitive-capability analysis (Part 1)	[Member 2 name]
26 November – 3 December	Solution design, architecture and AI models (Sections 2.1–2.2)	[Member 3 name]
3–6 December	Platform evaluation, integration plan and risks (Sections 2.3–2.5)	[Member 4 name]
6–10 December	Novelty and extension (Part 3); report drafting	[Member 5 name]
10–12 December	Compliance review against the rubric; revisions	[Member 1 name – Leader]
14 December	Final report submitted; presentation rehearsal	All members

As Table 9 shows, the work proceeded through the three parts of the assignment in sequence and closed with a compliance review against the marking rubric and a final revision before submission.

Table 10: Member contributions
Member	Student ID	Role	Main contribution
[Member 1 name]	[Student ID]	Project leader	[Member 1 name – contribution]
[Member 2 name]	[Student ID]	[Role]	[Member 2 name – contribution]
[Member 3 name]	[Student ID]	[Role]	[Member 3 name – contribution]
[Member 4 name]	[Student ID]	[Role]	[Member 4 name – contribution]
[Member 5 name]	[Student ID]	[Role]	[Member 5 name – contribution]

Appendix B Score Anchors and Evidence for Table 3

This appendix makes the Stage 1 scores in Table 3 auditable. For each criterion, Table 11 states what a score of 1, 3 and 5 means; scores of 2 and 4 lie between those anchors. Each platform cell gives the score and one line of evidence. Scores were assigned from vendor documentation accessed in December 2026, and a missing capability was scored only where the documentation reviewed showed the gap.

Table 11: Score anchors and evidence for the Stage 1 matrix
Criterion	Anchors (1 / 3 / 5)	Azure	AWS	Google	IBM
C1 First-party IoT and device provisioning	1: first-party IoT service retired with no direct replacement; 3: generic messaging only, device identity built by the customer; 5: managed MQTT broker with per-device certificate identity and provisioning	5: Event Grid MQTT broker authenticates devices against a client registry with X.509 certificates (Microsoft, 2026c)	5: IoT Core fleet provisioning issues device certificates on first connection (Amazon Web Services, n.d.d)	2: Cloud IoT Core retired (Google Cloud, n.d.b)	1: Watson IoT Platform retired without a direct replacement (Clark, 2022)
C2 In-country hosting and residency	1: no Malaysian region and no announced plan found; 3: a Malaysian region exists, but personal data would have to leave the country for ingestion or storage; 5: every service in the design offered in a Malaysian region	4: ingestion, storage and integration services listed for Malaysia West; IoT Hub and Azure ML not listed, so training runs in Singapore on non-personal data (Microsoft, 2026a)	5: IoT Core, Greengrass, SageMaker AI and Rekognition listed for the Malaysian region (Amazon Web Services, 2025)	2: no Malaysian region in the region list (Google Cloud, 2026), but one announced as upcoming (Google, 2026)	1: no Malaysian location in IBM Cloud's regions and data centres; the nearest is Singapore (IBM, 2026)
C3 Vision model training	1: no supported route to custom vision models; 3: custom training only, with no managed automated machine learning (AutoML) for images; 5: managed image AutoML for classification and detection with service-managed compute, plus custom training	4: AutoML for image classification, object detection and segmentation, but on customer-provisioned GPU clusters (Microsoft, 2026d)	5: Rekognition Custom Labels classifies and detects objects after training on typically a few hundred images (Amazon Web Services, n.d.f)	5: AutoML for image classification and object detection (Google Cloud, n.d.a)	3: AutoAI automates model building for tabular data; no managed image AutoML found (IBM, n.d.a)
C4 Geospatial and satellite services	1: no satellite data service; 3: open global Sentinel-2 archive in cloud-native formats, analysed on the customer's own compute; 5: planetary-scale imagery catalogue with server-side analysis	3: Planetary Computer hosts the global Sentinel-2 Level-2A archive as a STAC collection (Microsoft Planetary Computer, n.d.)	3: Sentinel-2 Level-2A held as cloud-optimised GeoTIFFs in the Registry of Open Data (Registry of Open Data on AWS, n.d.); SageMaker geospatial closed to new customers (Amazon Web Services, 2026b)	5: Earth Engine catalogue hosts harmonised Sentinel-2 Level-2A imagery for analysis within Earth Engine (Google Earth Engine, n.d.)	2: no first-party satellite catalogue found in the watsonx documentation reviewed
C5 Edge and offline operation	1: no edge offering; 3: first-party edge platform without a first-party IoT device service, or with offline operation documented only for days; 5: edge runtime integrated with a first-party IoT service, with multi-week offline operation documented	5: IoT Operations recovery validated after up to 45 days offline in tested configurations (Microsoft, 2026e)	4: Greengrass acts locally on device data with IoT Core, but states no offline duration (Amazon Web Services, n.d.g)	3: Distributed Cloud connected keeps workloads running for up to seven days offline, but no IoT device service remains (Google Cloud, n.d.c)	3: Edge Application Manager 4.5 supported until April 2027 (IBM, n.d.c), but no IoT device service remains (Clark, 2022)
C6 MLOps, monitoring and explainability	1: no MLOps support; 3: managed pipelines and registry, but monitoring or explanations self-built or being withdrawn; 5: managed monitoring, attributions and counterfactual or contrastive explanations with audit documentation, beyond tabular models	4: Responsible AI dashboard with counterfactuals and a PDF scorecard, for tabular models only (Microsoft, 2025)	3: Clarify and Model Monitor closed to new customers from 30 July 2026; replacements are self-managed (Amazon Web Services, n.d.b; 2026b)	3: Vertex Explainable AI deprecated, with shutdown on 16 March 2027 (Google Cloud, n.d.e)	5: watsonx.governance evaluates drift, fairness and quality across machine-learning and generative models, and offers Local Interpretable Model-agnostic Explanations (LIME), SHAP and contrastive explanations for machine-learning models (IBM, n.d.b)
C7 Integration with estate ERP	1: no route to SAP; 3: generic integration tools, with SAP access custom-built; 5: managed connector for SAP IDoc, BAPI and RFC interfaces	5: Logic Apps SAP connector supports IDoc, BAPI and RFC on ECC and S/4HANA (Microsoft, n.d.b)	4: Glue reads and writes SAP OData version 2 in the Malaysian region; AppFlow is not offered there (Amazon Web Services, n.d.a; 2025)	5: Integration Connectors SAP ERP connector supports BAPI, RFC and IDoc on ECC and on-premises S/4HANA (Google Cloud, n.d.d)	5: webMethods Integration SaaS SAP ERP connector supports RFC, BAPI and IDoc, although IBM states that access to the connector is restricted and not publicly available (IBM, n.d.d)

As Table 11 shows, three rows changed after the first scoring round, all because of vendor evidence verified in December 2026: AWS and Google fell on C6 when their managed explanation services were closed or deprecated, Google and IBM rose on C7 once their SAP connectors were verified, and Google and IBM rose on C5 once their edge platforms were verified. None of these changes alters the Stage 2 comparison of Azure and AWS.
