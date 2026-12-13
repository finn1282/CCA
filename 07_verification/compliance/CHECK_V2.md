# CHECK_V2: REPORT_SUBMISSION_v2.md (2158153) against BLIND_MARK_1 W1–W10 and the house rules

Date: 13 Dec 2026. Checked `05_report/REPORT_SUBMISSION_v2.md` at 2158153 (561 lines, 11,812 words). v1 (`REPORT_SUBMISSION.md`, f50d5b8) was used only as a baseline and was not edited. The rules applied were D20, D23, D32, D50, D51, D57, D67, D68 and D76–D79, BLIND_MARK_1 and CHECK_D76. A separate blind re-mark is running in parallel; this check does not depend on it.

## Verdict

**PASS. v2 is fit to submit if the stakeholder chooses it.**

- **Content:** no must-fix content errors.
- **Arithmetic:** every Table 3 and Table 7 figure recomputes exactly.
- **Sources:** all 19 load-bearing sources I checked on the web support the claims made, including every source behind a Table 3 score change, the Table 7 prices and Jelani et al. (2018).
- **Rules and format:** the framing rules and the D76 format rules pass.
- **Should-fix (3):** source precision on IBM's SAP connector, IBM explanation scope, and the MPOCC acronym.
- **Must-fix (2):**
  - the stakeholder placeholder and italics actions carried over from CHECK_D76;
  - if v2 is chosen, the presentation, technical summary and SPEC must be synced (the list is at the end of this file), because they still say "AWS 89 / Azure 85" and "7–13 days".

**Direct fixes: none.** I found no unambiguous typo or format error to correct. v2 is unchanged by this check.

## 1. Source verification (19 sources checked on the web)

| # | Source (v2 key) | v2 claim and line | Result |
|---|---|---|---|
| 1 | Amazon Web Services (2026b), What's New, 30 Jun 2026 | Clarify and Model Monitor closed to new customers from 30 July 2026 (l.233, 558); SageMaker geospatial closed (l.556) | **Confirmed.** The page is "Posted on Jun 30, 2026" and says services "will no longer be accessible to new customers starting July 30, 2026". The SageMaker AI features list includes Clarify, Model Monitor and GeoSpatial. Existing customers continue. |
| 2 | Amazon Web Services (n.d.b), Clarify availability change | Existing customers keep it; new adopters are directed to self-managed SHAP and reference solutions (l.233) | **Confirmed** ("no longer open to new customers … SHAP library … AWS-published reference solutions"). |
| 3 | Gerstenhaber and Bachman (2026) | Gemini Enterprise Agent Platform launched in April 2026 as the evolution of Vertex AI; all Vertex AI services are delivered through it (l.211) | **Confirmed.** Dated 23 April 2026; the authors are correct. The post says "the evolution of Vertex AI" and "all Vertex AI services and roadmap evolutions will be delivered exclusively through the Agent Platform". The naming is correct (W9 closed). |
| 4 | Google (2026), press release, 4 Nov 2026 | Malaysian region announced as upcoming (l.237, 554) | **Confirmed** ("its upcoming Google Cloud region in Malaysia"). |
| 5 | Google Cloud (2026), Regions and zones | No Malaysian region; nearest regions are Singapore, Jakarta and Bangkok (l.237) | **Confirmed** (asia-southeast1/2/3 = Singapore, Jakarta, Bangkok). W9 closed. |
| 6 | Google Cloud (n.d.e), Vertex AI deprecations | Vertex Explainable AI deprecated; shutdown 16 March 2027 (l.237, 558) → Google C6 4→3 | **Confirmed** (deprecated 16 Mar 2026; sunset 16 Mar 2027). |
| 7 | Google Cloud (n.d.d), SAP ERP connector | BAPI, RFC and IDoc on ECC and on-premises S/4HANA (l.559) → Google C7 3→5 | **Confirmed.** |
| 8 | IBM (n.d.d), webMethods SAP ERP connector | Supports RFC, BAPI and IDoc (l.559) → IBM C7 3→5 | **Confirmed, with an omission.** The same page says "SAP ERP connector access is restricted and is not publicly available" (see S-1). |
| 9 | Google Cloud (n.d.c), Distributed Cloud connected | Up to seven days offline (l.557) → Google C5 2→3 | **Confirmed** ("continue to run while disconnected … for up to seven days"). |
| 10 | IBM (n.d.c), Edge Application Manager 4.5.x lifecycle | Supported until April 2027 (l.557) → IBM C5 2→3 | **Confirmed.** End of standard support is 30 Apr 2027; extended support runs to 30 Apr 2028 (see O-4). |
| 11 | IBM (n.d.b), watsonx.governance evaluation metrics | Drift, fairness and quality, plus LIME, SHAP and contrastive explanations "across machine-learning and generative models" (l.558) | **Partly accurate.** Drift and fairness cover both model types, but LIME, SHAP and contrastive explanations are listed for machine-learning models only (see S-2). The score is unaffected. |
| 12 | Amazon Web Services (2025), regional table (source version 20251113) | ap-southeast-5 hosts IoT Core, Greengrass, SageMaker AI, Rekognition and Glue, but not AppFlow (l.235, 249, 554, 559) | **Confirmed** by script against the live JSON (metadata `source:version` 20251113063700). |
| 13 | Amazon Web Services (n.d.a), Glue SAP OData | Glue reads and writes SAP OData v2 (l.245, 249, 559) | **Confirmed** (source and target; v2.0 only; services must be enabled in SAP Gateway, as l.245 says). |
| 14 | Amazon Web Services (n.d.f), Rekognition Custom Labels | Classification and detection from "typically a few hundred images" (l.555) | **Confirmed.** The page carries no maintenance notice, so AWS C3 = 5 still holds. |
| 15 | Microsoft (2026c), Event Grid MQTT broker | Client registry with X.509 authentication (l.175, 553) | **Confirmed.** |
| 16 | Microsoft (2026e), IoT Operations | "Recovery validated after up to 45 days offline in tested configurations" (l.187, 246, 251, 557) | **Confirmed verbatim.** W9 closed. |
| 17 | Jelani et al. (2018), JOPR 30(2), pp. 276–288 | Rounds stretched "to about once every 20 to 25 days" against a "recommended interval of 10 to 12 days" (l.67) | **Confirmed** from the full-text PDF: p.276 says "harvesting round has to be extended to about once in 20 to 25 days due to insufficient workers", and p.277 says "harvesting rounds of the recommended 10 to 12 days' interval". The authors, title, volume, pages and DOI all match. W8 closed. The evidence dates from 2018 (see O-1). |
| 18 | MSPO and EFI (2025), EFI copy | MSPO Trace p.6; SIMS and GeoPalm p.7; GeoPalm polygons collected for plantations > 4 ha (Table 8) | **Confirmed** against the printed page numbers ("Polygon information in line with EUDR requirements is being collected for plantations larger than four hectares"). |
| 19 | Microsoft (2026a) and Amazon Web Services (2026a) price lists | Table 7 unit prices | **Confirmed** by querying both live APIs (see section 2). |

All six Table 3 score changes (AWS C6, Google C6, Google and IBM C7, Google and IBM C5) rest on sources that say what v2 claims. The one qualification is IBM C7 (S-1).

## 2. Arithmetic (own script)

### Table 3: Σ(score × weight) ÷ (5 × Σweights) × 100

| Weighting | Azure | AWS | Google | IBM | v2 states |
|---|---|---|---|---|---|
| Base (15,15,15,15,10,15,15) | 85.00 | 83.00 | 72.00 | 57.00 | 85 / 83 / 72 / 57 ✔ |
| Equal | 85.71 | 82.86 | 71.43 | 57.14 | 86 / 83 / 71 / 57 ✔ |
| Geospatial-heavy (C4 30; C1, C2, C5, C7 10; C3, C6 15) | 80.00 | 78.00 | 78.00 | 56.00 | 80 / 78 / 78 / 56 ✔ |
| AWS with C6 restored to 5 | – | 89 / 88.57 / 84 | – | – | "AWS would still lead by 89 points to 85" ✔ |

**Claims in the text:**
- "Azure leads by two or three points under every weighting" ✔ (margins of 2, 3 and 2).
- "AWS previously led by three or four points" ✔ (v1: 4, 3 and 4).
- "Under geospatial-heavy weights Google draws level with AWS but still trails Azure" ✔ (78 = 78 < 80).

**Consistency across the report:**
- Executive Summary (l.13, 85/83), 2.3.2 (l.230–233) and the Conclusion (l.393, 85/83) all agree.
- Appendix B: all 28 cells of Table 11 (l.553–559) equal Table 3 (l.223–229), checked by cell.
- l.561, "three rows changed", matches the diff against v1 (C5, C6 and C7).

### Table 7, recomputed from the live price APIs

| Item | Unit price (queried 13 Dec 2026) | Computed | v2 |
|---|---|---|---|
| Azure Event Grid, 1 TU, Malaysia West | USD 0.04/h × 730 h + first 1M MQTT operations free | 29.2 (+ routing operations) | 30 ✔ |
| Azure NC4as T4 v3, Southeast Asia | USD 0.736/h × 100 h | 73.6 | 74 ✔ |
| Azure D2as v5 Linux, Southeast Asia | USD 0.108/h × 730 h | 78.8 | 79 ✔ |
| Azure Data Lake Storage Gen2 Hot LRS, Malaysia West | USD 0.0184/GB × 2,000 GB | 36.8 | 37 ✔ |
| **Azure total** | | 220 | **220 ✔** |
| AWS IoT Core, ap-southeast-5 | USD 1.05/M messages × 0.58M + connection minutes 8.76M × USD 0.086/M | 1.4 | 1 ✔ |
| AWS ml.g6.xlarge training | USD 1.419/h × 100 h | 141.9 | 142 ✔ |
| AWS ml.m6i.large hosting | USD 0.1224/h × 730 h | 89.4 | 89 ✔ |
| AWS S3 Standard | USD 0.0225/GB × 2,000 GB | 45.0 | 45 ✔ |
| **AWS total** | | 277 | **277 ✔** |

**Message volume:** 200 sensors × 4 messages an hour × 24 × 30.4 = 0.584M a month ✔.

**Six-month totals:** 1,320 and 1,662, stated as "roughly USD 1,300 and 1,700" ✔.

**Labelling:** the heading reads "Indicative Pilot Cost" and the caption reads "list prices, December 2026". The prose states the four assumptions, the exclusions (tax, support, egress, web app, ledger, LLM, hardware, staff) and the reason the difference is not like-for-like (GPU generation; in-country ML). These assumptions are reasonable and honestly labelled.

## 3. Internal consistency

**10–12-day rounds**
- Used at l.67 ("10 to 12 days") and in both Table 5 success criteria (l.283 "10–12-day norm"; l.284 "Rounds back within 10–12 days").
- l.287 cites Jelani et al. (2018).
- Zero hits for 7–13, "7 to 13" or Ahmad et al. ✔

**v1 scores**
- None of v1's 89/84/67/49 (or 88/79) remain as platform scores.
- The only "89" (l.233) is the deliberate counterfactual "AWS would still lead by 89 points to 85".
- Other hits are unrelated: "64% to 84%" is detection accuracy and "79" is a Table 7 price. ✔

**R1–R3 statuses**

| Place | R1 | R2 | R3 | Result |
|---|---|---|---|---|
| Table 4 (l.245–247) | Met with custom build | Partially met | Met with custom build | – |
| Executive Summary (l.13) | "custom build for two of these requirements" | "no documented evidence for the third" | (covered by "two") | ✔ |
| 2.3.4 (l.257) | "R1 and R3 only through custom build" | "no documented evidence for multi-week offline operation (R2)" | (covered) | ✔ |
| Conclusion (l.393) | "managed services rather than custom build" | – | – | ✔ |

**Recommendation logic**
- With Azure now leading Stage 1 by 2–3 points, v2 explicitly says that this lead lies within scoring noise (l.233). It also says the lead comes only from AWS's July 2026 withdrawal, and that AWS would otherwise lead 89–85.
- The recommendation still rests on Stage 2 alone (l.257): lower integration effort and lower operating risk, "not on a capability that AWS lacks outright".
- It stays conditional on this case (l.259).
- The logic holds. v2 does not over-claim from the new Stage 1 lead.

**Section cross-references**
- All are correct: 1.1.1, 2.2.6, 2.3.1, 2.4.2, 2.4.3, 2.5, 2.5.3 and 3.1.5.
- "IT lead and DPO named in Table 6" (l.287) matches the Table 6 owners.
- Table 5's gate requires DPO sign-off, which matches risk 6 ("DPO sign-off before phase 2").

## 4. Framing rules

| Rule | Result |
|---|---|
| D20 | Pass. Professional Azure-native design only; no Kaggle, Colab, student, credit, demo, prototype or simulated wording. |
| D23 | **Pass with one optional note (O-2).** Cost appears in only two places. The first is 2.3.1 l.215, which explains why price is *not* a criterion. The second is 2.5.3, inside 2.5 Risks, as the order of magnitude for the vendor and cost risk. Two sentences state that the cost table "does not discriminate between the platforms" and that the difference "is not a like-for-like saving". No choice is justified by price. BLIND_MARK_1 W2 asked for this table, and D77 approved it. The Table 7 cells name VM SKUs and GPU models (T4, L4), which is hardware-level detail. It is acceptable here because it makes the indicative prices reproducible. |
| D32 | Pass. Malaysia West vs Southeast Asia split with s129 safeguards (l.273–275). The Responsible AI dashboard covers the tabular model only, and the image models use Grad-CAM (l.183). Ganoderma is screening only (l.107). |
| D50 | Pass. Azure on case fit; no "uniquely"; AWS is the credible alternative and documented fallback (Table 6, risk 4). The D50 *numbers* are superseded by v2 (see section 6). |
| D51 | Pass. No M1 accuracy figure; 98.3% is a published figure (Che Hassan et al., 2026). |
| D57 | Pass. Event Grid MQTT broker with certificate registration. IoT Hub appears only as a contrast (l.175) and as unlisted in Malaysia West (l.235, 554). |
| D67 | Pass. l.35 reads "IOI partnered with CelcomDigi to build more than 100 4G/LTE sites". |
| D68 | Pass. l.99 uses a survival model. l.201 names ordinary regression only as the rejected alternative, with the censoring rationale (W4). |

## 5. Format (D76)

**Markdown symbols:** none (`#`, `**`, `*`, `|`, `---`, leading `- `, backticks, numbered-list markers). No doubled spaces, trailing spaces or doubled words.

**Tables:**
- Eleven tables, numbered 1–11 in sequence.
- Each has a caption line and TAB-separated rows with consistent column counts:

| Table | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Columns | 6 | 4 | 6 | 4 | 6 | 7 | 6 | 3 | 3 | 4 | 6 |

- Every table is referred to in the text, and every reference points to the right table.

**Headings:** numbering is sequential (1.1–1.3.4, 2.1–2.5.3, 3.1–3.2.5). Introduction and Conclusion are unnumbered, as fixed in CHECK_D76.

**References (script):**
- 62 entries, in alphabetical order. This is 34 from v1, minus Ahmad et al. (2020), plus 29 new; the brief's "28 new" is off by one.
- Letter suffixes run alphabetically by title within each author-year group, and all are correct:
  - AWS 2026a–b and n.d.a–g
  - Google Cloud n.d.a–e
  - IBM n.d.a–d
  - Microsoft 2026a–e and n.d.a–e
  - MPOCC 2023a–b
  - The Edge Malaysia 2026a–b
- DOI entries have no access dates (W10 ✔).

**In-text citations vs the list (script):**
- No in-text citation is missing from the list.
- No list entry is uncited.
- The only two flags were parser false positives: the Table 7 caption, and "authors' calculation from MPOB, 2026".

**Acronyms (script):** all are defined at first use, except those covered in S-3 and O-3 below. The script covered OER, FFB, BSR, MLOps, IDoc, BAPI, RFC, ECC, OData, DiCE, SHAP, LIME, AutoML, GPU, vCPU, DPO, ILP, VRP, NB-IoT, STAC, MQTT and KPI.

## Findings

### Must-fix

| ID | Line | Issue | Action |
|---|---|---|---|
| M-1 | 1, 3, 5, 159, 523, 529–545 | Placeholders carried over from CHECK_D76 M-1: cover page, declarations, table of contents, Figure 1 image, group, lecturer, member names, IDs and contributions | Stakeholder fills these in Word (W6) |
| M-2 | throughout | Italics lost in plain text (CHECK_D76 M-2). v2 adds *Cantas Evo* (l.465), and Harvard requires italic titles and journals for the 28 new entries | Italicise in Word |
| M-3 | other files | **If v2 is chosen**, the presentation, technical summary and SPEC contradict it (see section 6) | Lead syncs these after the choice |

### Should-fix (proposed wording)

| ID | Line | Issue | Proposed wording |
|---|---|---|---|
| S-1 | 559 (and 237) | IBM's webMethods SAP ERP connector is **restricted-access and "not publicly available"** (IBM, n.d.d), so a score of 5 against the anchor "managed connector" overstates it a little. Re-scoring IBM C7 to 4 would give IBM 54 / 54 / 54 instead of 57 / 57 / 56. Nothing else changes, and the ranking and recommendation are unaffected. | **Minimum change (keep the 5):** l.559 IBM cell: "5: webMethods Integration SaaS SAP ERP connector supports RFC, BAPI and IDoc, although access to it is restricted (IBM, n.d.d)". l.237: "…both Google and IBM offer managed SAP connectors … (Google Cloud, n.d.d; IBM, n.d.d), although IBM's is available only on request." **Alternative:** score 4, then update l.229 (IBM 4), l.230 (54), l.231 (54 / 54) and l.559. Under this alternative, l.561 stays true but should say "IBM rose on C7 by one point". |
| S-2 | 558 | The IBM C6 evidence implies LIME, SHAP and contrastive explanations "across machine-learning and generative models". The IBM page lists these explanations for machine-learning models only; drift and fairness do cover both types. The score is unaffected. | "5: watsonx.governance evaluates drift, fairness and quality across machine-learning and generative models, and offers LIME, SHAP and contrastive explanations for machine-learning models (IBM, n.d.b)" |
| S-3 | 81 | MPOCC is never expanded in the body; it is expanded only in the reference list. This is a D76 acronym rule issue carried over from v1. | "…(clause 4.5.4) (Malaysian Palm Oil Certification Council (MPOCC), 2023a; 2023b)." Alternatively, add a sentence earlier in l.81: "…set by the Malaysian Palm Oil Certification Council (MPOCC)…" |

### Optional

| ID | Line | Issue | Proposed wording |
|---|---|---|---|
| O-1 | 67 | Jelani et al. (2018) is the MPOB engineers' 2018 observation. The present tense "report" suggests the observation is current. | "In 2018, MPOB engineers reported estates where, for lack of workers, the harvesting round had to be stretched…" |
| O-2 | 317, 322 | D23(a) concerns hardware-level detail. GPU model names in Table 7 are borderline; they are kept for reproducibility. | Optionally drop "(one NVIDIA T4 GPU)" and "(one NVIDIA L4 GPU)", and at l.322 write "the AWS training instance is a newer generation". |
| O-3 | 19, 35, 247 | MPOB is defined twice (l.9 and l.19). LTE (l.35) and PDF (l.247) are not expanded; both are common terms. | l.19: "(MPOB, 2026)". l.35: "4G Long-Term Evolution (LTE) sites"; PDF may stay as is. |
| O-4 | 557 | IBM Edge Application Manager 4.5 reaches end of standard support on 30 Apr 2027, inside the 36-month roadmap. A score of 3 is generous, though the cell does disclose the date. | Keep as is, or add "(extended support to April 2028)". A score of 2 would give IBM 55 and changes nothing else. |
| O-5 | 553 | Google C1 = 2 and IBM C1 = 1 rest on the same kind of evidence (a retired IoT service). This was carried over from v1. | Add the reason Google gets 2, or score both 1. A Google score of 1 gives 69 / 69 / 76; the ranking is unchanged. |
| O-6 | 13 | "AWS led until July 2026" may read as a market claim. | "…AWS would lead had it not closed two managed explainability and monitoring features to new customers in July 2026." |
| O-7 | 534–535 | Table 9 dates carried over from CHECK_D76 S-5: compliance "10–12 December", submission "14 December" | Adjust them to the actual dates in Word |

## 6. Cross-deliverable impact if v2 is chosen (no files edited)

| File | Line | Current text | Contradiction with v2 | Suggested sync |
|---|---|---|---|---|
| 06_presentation/SCRIPT.md | 100 | "On generic capability AWS scores slightly higher, 89 against 85, which is within scoring noise … IoT Operations is validated after 45 days offline … AWS would be the better choice." | v2: Azure 85, AWS 83; AWS would score 89 only without the Clarify closure. "In tested configurations" is missing (W9). v2 l.259 says AWS is "equally strong or better". | "On generic capability Azure and AWS are effectively tied, 85 against 83; AWS would lead 89 to 85 had it not closed Clarify and Model Monitor to new customers in July 2026 … validated after up to 45 days offline in tested configurations … AWS would be an equally strong or better choice." |
| 06_presentation/SCRIPT.md | 101 | "FGV would use the same integration pattern with its own ERP" | v2 l.265: FGV's ERP is not identified; the pilot begins with interface discovery | "FGV's ERP isn't public, so the FGV pilot starts with an interface-discovery step: SAP reuses the connector, anything else starts read-only." |
| 06_presentation/SCRIPT.md | 102 | "Google … has no Malaysian region" | v2 l.237: no region *yet*; an upcoming region was announced (Google, 2026); Vertex Explainable AI shuts down in March 2027; the platform is now the Gemini Enterprise Agent Platform | "…has not yet opened its announced Malaysian region, and has retired its IoT platform." |
| 06_presentation/SCRIPT.md | 70 | "the first sector-wide benchmark of AI-assisted agronomy" | v2 dropped "first" (W5) | "a shared benchmark of AI-assisted agronomy" |
| 06_presentation/SCRIPT.md | 93 | "validated after up to 45 days offline" | v2 adds "in tested configurations" (W9) | Add "in tested configurations" |
| 06_presentation/SCRIPT.md | 82 | RM2.2 bn answer | v2 l.67 labels it a hypothetical sensitivity and leads with RM1 bn unharvested (W7) | Add: "It's an illustration of exposure, not an observed loss; the observed figure is about RM1 bn of unharvested fruit in 2021." |
| 06_presentation/SCRIPT.md | 85 | "The EU is only 6.8 % of exports" | v2 l.85: "6.8% of Malaysia's palm oil exports" (W9) | "…of Malaysia's palm oil exports" |
| 06_presentation/REHEARSAL.md | 87 | "the 89 vs 85 Azure answer" | v2: 85 vs 83 | "the 85 vs 83 Azure answer (89 vs 85 before the Clarify closure)" |
| 06_presentation/index.html | 88–89 | Headline "RM2.2 bn per 0.5-point oil extraction rate lost" | v2 makes this a secondary illustrative sensitivity (W7). It is not strictly contradictory, because it is labelled as the authors' calculation. | Optionally lead with "≈RM1 bn ripe fruit unharvested (2021)", or add "illustrative" to the badge |
| 06_presentation/index.html | 91 | "Rounds stretch from 7–13 to 20–25 days" | v2: 10–12 days | "Rounds stretch from 10–12 to 20–25 days" |
| 06_presentation/index.html | 111 | Table cell "≈RM2.2 bn per 0.5-pt OER" | v2 Table 1 leads with RM1 bn (2021) | "≈RM1 bn unharvested (2021); illustrative RM2.2 bn per 0.5-pt OER" |
| 06_presentation/index.html | 117, 215 | Source "Ahmad et al. (2020)" | Source replaced in v2 | "Jelani et al. (2018)" |
| 06_presentation/index.html | 46, 117 | "The Edge Malaysia (2026)" | v2 letters it 2026a | "The Edge Malaysia (2026a)" |
| 06_presentation/index.html | 76 | "The Edge Malaysia (n.d.; 2025)" | v2: 2026b (dated) | "The Edge Malaysia (2025; 2026b)" |
| 06_presentation/index.html | 184 | "Microsoft (… 2026a, indicative availability; 2026b; n.d.c)" | v2 renumbered the Microsoft keys: IoT Operations is now 2026e and ledger residency is now n.d.d. W10 dropped "indicative" from the citation. | "Microsoft (2025; 2026a; 2026e; n.d.d)" |
| 06_presentation/index.html | 172 | "validated after up to 45 days" | W9 | Add "in tested configurations" |
| 06_presentation/index.html | 201, 203 | "round length vs 7–13-day norm"; "rounds back within 7–13 days" | v2 Table 5: 10–12 | Replace with "10–12" |
| 06_presentation/index.html | 206 | "(7–13-day norm, Ahmad et al., 2020)" | v2 | "(10–12-day norm, Jelani et al., 2018)" |
| 06_presentation/index.html | 215 | "Microsoft (n.d.b; 2026a; 2026b)" | 2026b is now the counterfactuals page; IoT Operations is 2026e | "Microsoft (n.d.b; 2026a; 2026e)" |
| 04_technical/TECHNICAL_SUMMARY.md | 17 | "rounds stretch to 20–25 days against a recommended 7–13 [AHMAD2020]" | v2 | "…against a recommended 10–12 [JELANI2018]". Also add JELANI2018 to 01_research/sources.md. |
| 04_technical/TECHNICAL_SUMMARY.md | 57 | "AWS 89 / Azure 85 / Google 67 / IBM 49 … AppFlow OData-only … 45 days validated … AWS is the strong runner-up (image explainability via Clarify [AWS-CLARIFY])" | v2: Azure 85 / AWS 83 / Google 72 / IBM 57; Clarify closed to new customers; R1 AWS = Glue OData in-country (custom build); "in tested configurations" | "Azure 85 / AWS 83 / Google 72 / IBM 57 (AWS 89 before Clarify and Model Monitor closed to new customers on 30 Jul 2026) … vs AWS Glue OData v2 with custom SAP Gateway services … 45 days in tested configurations … AWS remains the credible alternative." |
| 04_technical/TECHNICAL_SUMMARY.md | 121, 126, 250, 255 | "[AHMAD2020]" for the 10-day round default and palm-height productivity | Internal build document: the 10-day default is consistent with 10–12, and AHMAD2020 is still valid for productivity. **No contradiction.** | Optionally add [JELANI2018] at l.121 |
| 00_lead/SPEC.md | 58 | "matrix shown honestly (AWS 89 / Azure 85 / Google 67 / IBM 49)" | v2 numbers | "(Azure 85 / AWS 83 / Google 72 / IBM 57; equal 86/83/71/57; geo-heavy 80/78/78/56)", via a new Lead decision that supersedes the D50 numbers |
| 00_lead/DECISIONS.md | D50 | Wave-4 numbers | This is a historical log entry, so it should not be edited | The Lead records a new decision for the v2 rescoring if v2 is chosen |

**Already consistent:**
- STORYBOARD.md, presenter.html and config.js contain no platform scores or 7–13 references.
- The 64–84%, 30,000, 6.8 and 45-day figures in index.html and SCRIPT.md agree with v2, apart from the wording noted above.
