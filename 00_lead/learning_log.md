# Learning Log — SawitSense educator
## Learner profile
- Background / comfort level: university student (Taylor's, ITS69404); currently building the hardware (D62–D64). Comfort level with theory to be assessed.
- Preferences (pace, analogies, depth): fast pace; says "move on" quickly; **skips mini-quizzes** (said Module 1 quiz "doesn't do much") — keep checks optional and minimal, don't push quizzes; short tables work well.
## Progress
| Module | Level reached (1–4) | Confidence (low/med/high) | Date | Notes |
|---|---|---|---|---|
| 1 Assignment & marking | 3 | med (not quizzed) | 2026-12-13 | Logistics, 3 parts/30 marks, rubric bands + holistic marking, RUBRIC_MAP walk-through, audit 3 ≈27/30; quiz skipped at learner's request; big picture given |
| 2 Palm oil industry & case | 3 | med |  2026-12-13 | L1 FFB/CPO/OER/MPOB/MSPO/EUDR + 3 players; L2 what each player needs + real-world (SD Guthrie Project Infinity, IOI/CelcomDigi 4G, FELDA SPMS). Learner asked for more on the 3 players → also revisit in Module 9 (SAP integration); L3 MSPO/EUDR (web: EUDR date 30 Dec 2026 confirmed, no further delay) |
| 3 Three problems & ranking | 4 | med | 2026-12-13 | 4 criteria, Table 1, interaction argument, counter-evidence; L4 pushback answers |
| 5A AI models (overview + build) | 3 | med | 2026-12-13 | All models M1–M7+NLP explained (job/how/why/status); build layer per 07_actual_build_vs_target. NB build plan changed by D70 (Colab for M1 + M3/M4 in scope, Grafilab NLP, one linked dashboard) — teach model code from the D70 plan; build on hold (D71) until report submitted |
| 5B Explainability + Azure | 4 | med | 2026-12-13 | CAM/Grad-CAM, counterfactuals, SHAP, RAI tabular-only; traps (Clarify vs RAI); laptop vs Azure, Figure 1 layers, what RAI is |
| 6 Data | 4 | med | 2026-12-13 | Datasets/licences (not named in report, D20), splits & leakage (duplicates, spatial, cross-country), simulated vs real, metrics (confusion matrix, recall-first, mAP); also why Colab not Azure ML (student GPU quota, ONNX portability) |
| 7 Cloud & architecture | 3 | med | 2026-12-13 | Edge→MQTT→lake→models→SAP flow, PDPA residency split, MLOps; L4 traps skipped (learner jumped to M8) |
| 8 Platform evaluation | 4 | med | 2026-12-13 | Two-stage method, sensitivity, R1–R3, 5 hardest questions; Clarify closure → AWS C6 5→4 would give 86 vs 85 (Q&A point only) |
| 9 Integration/roadmap/risks | 3 | med | 2026-12-13 | 3 players' IT + SAP (what SAP/IDoc/BAPI/RFC is), Table 5 phases, Table 6 risks; L4 skipped |
| 10 Innovation | 4 | med | 2026-12-13 | Explain-to-audit hash chain (tamper-evident, truncation limit S-10), 5 novelties, §3.2 extensions; L4 traps |
| 4 Cognitive computing basics | 4 | med | 2026-12-13 | AI vs ML vs cognitive; Table 2; traps ("just if-else rules?"). Learner asked how M2 would look with data → explained survival (time-to-event) model, censoring, block aggregation → F2; proposed report wording → D68 PENDING |
## Open questions / doubts to revisit
- ✅ D67 (IOI/CelcomDigi wording) and D68 (M2 survival model) applied everywhere (D69/D71).
- Learner should be able to explain censoring / survival model if asked (D68 now in report §1.3).
- 🌐 Azure ML / OpenAI in Malaysia West: secondary sources (Jul 2026 gov deck) say yes, not confirmed on Microsoft's official list; report hedged ("indicative"), Q&A line: split designed to shrink.
- 🌐 SageMaker Clarify closed to new customers (AWS docs, Dec 2026; snippet date 30 Jul 2026, unconfirmed). Report R3 still correct and strengthened; offered to log as a Q&A-only addition for SCRIPT.md — learner hasn't decided (not logged in DECISIONS).
- Lecture 7 (~/Downloads, 'Process of Building a Cognitive Application', 7 steps; slide says it aligns to MLO2 = the Test) vs report: steps 1, 3, 5 (sources/storage), 6, 7 covered in substance; weaker/implicit: step 2 SMEs not named as trainers, step 4 'question-answer pairs vs anticipatory analytics' not framed, step 5 data-quality evaluation/documentation light (in build docs only). Recommended no report change (frozen, length); use as Q&A/presentation framing + Test revision. Learner to decide whether to ask Lead for a Q&A-bank addition.
- Length: learner confirmed the 15-page cap is self-imposed (D35/D49; PDF p.2 says no word limit). Discussed possible §2.2 addition (per-model metrics, data quality, SME role, ~150–250 words); **learner decided to keep the report as is** (2026-12-13). Teach those points orally for Q&A instead.
## Mock Q&A results
| Date | Question | Answer quality | Follow-up |
|---|---|---|---|
## Further reading (external sources shared)
| Date | Topic | Source (link) | Why useful |
|---|---|---|---|
| 2026-12-13 | AWS Clarify | https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-model-explainability.html | Clarify closed to new customers; SHAP/PDP only, no counterfactuals |
| 2026-12-13 | EUDR date | https://taxnews.ey.com/news/2026-0237-eu-deforestation-regulation-application-postponed-to-30-december-2026 | Reg 2025/2650: 30 Dec 2026; May 2026 package, no further delay |
| 2026-12-13 | SD Guthrie mechanisation | https://www.thestar.com.my/news/nation/2026/11/20/ai-adoption-in-plantations-must-benefit-smallholders | Project Infinity: 444 machines, −29 % manpower; smallholders must not be left behind |
| 2026-12-13 | IOI connectivity | https://www.ioigroup.com/news/celcomdigi-powers-iois-digital-transformation-journey-with-estate-wide-high-speed-connectivity | 100+ 4G sites built by CelcomDigi across IOI estates (Jan 2026) |
| 2026-12-13 | FELDA drones | https://www.nst.com.my/amp/business/2022/03/784723/feldas-smart-solutions-advance-farm-management | FELDA SPMS: drone data + e-GIS for tree counts/plant health (2022) |
## Next session plan
- Learner is finishing report submission first (due 15 Dec 00:00 = end of 14 Dec); build on hold (D71).
- Next: Module 14 presentation + mock Q&A (learner has skipped all quizzes so far — offer mock Q&A, don't force); Module 7/9 L4 traps if time.
- Then: Modules 11–13 build (teach from D70 plan: Colab M1 + M3/M4, Grafilab NLP, one linked dashboard, Azure-only hosting) incl. the model code walkthrough the learner asked for; Module 15 capstone.
