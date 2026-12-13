# CHECK_D76: REPORT_SUBMISSION.md vs REPORT.md

Date: 13 Dec 2026. Checked: `05_report/REPORT_SUBMISSION.md` at 25f07c1 (Word-ready prose version, about 8,200 words) against the audited source `05_report/REPORT.md`, the assignment PDF (case brief p.3, tasks pp.5–8, rubric p.9), RUBRIC_MAP.md and D20, D23, D32, D51, D57, D59, D67–D69 and D76.

## Verdict

**PASS. The file is fit to submit tonight** once the stakeholder completes the placeholder and Word-formatting actions in M-1 and M-2. I found no content errors: every fact, number, citation and reference matches REPORT.md, and all rubric sub-tasks and Outstanding-band markers are present. I made two format fixes (F-1, F-2). The should-fix items below are language polish only.

## Scripted checks (all pass)

| Check | Result |
|---|---|
| Numbers in the REPORT.md body that are missing from SUBMISSION | **none** |
| Numbers in SUBMISSION that are not in REPORT.md | only heading numbers and "2010" (Personal Data Protection Act 2010, named on PDF p.6) |
| In-text citations, SUBMISSION vs REPORT.md | identical sets (no citation dropped or added) |
| Reference list | 34 entries, alphabetical, text identical to REPORT.md apart from lost italics |
| Markdown symbols (`#`, `**`, `*`, `\|`, `---`, leading `- `, backticks, numbered-list markers) | none |
| Table column counts (TAB-separated) | T1 6/6/6/6, T2 4×4, T3 6×10, T4 3×4, T5 5×4, T6 6×7, T7 3×8, T8 4×6: consistent within each table |
| Table 3 arithmetic (Σ score × weight ÷ 5) | base 85/89/67/49; equal weights 86/89/66/49; geospatial-heavy (C4 30, C1/C2/C5/C7 10, C3/C6 15) 80/84/75/50: all recomputed and correct |
| Forbidden wording (Kaggle, Colab, student, prototype, simulated, credit, demo, IoT Hub/DPS as target, "private 4G", "regression", "uniquely") | only "Student ID" (Table 8 header, allowed) and "IoT Hub" at l.217 (Azure availability contrast, identical to REPORT.md) |
| American spellings / doubled words / trailing spaces | none (the "Harmonized" spelling is in a dataset title in a reference) |

## Fidelity (point 1)

- **Tables 1–6** were compared cell by cell. All values match: 85/89/67/49; sensitivity rows 86/80, 89/84, 66/75, 49/50; every criterion score; R1–R3 with ✔/◐ rewritten as "Met" / "Partially met"; phases, scope, KPIs (≥80 %, 7–13 days); and risk L×I values 3×3, 3×2, 2×3, 2×2, 2×2, 2×2 with the same mitigations and owners. Tables A1/A2 were renumbered as Tables 7/8, and the text references them correctly.
- **O1–O4 (l.139)** were verified against PDF p.3, which reads: "predict ripe Fresh Fruit Bunch (FFB) harvest windows, detect Ganoderma disease early, and optimize fertilizer use, improving yield while meeting sustainability certification requirements". The SUBMISSION mapping (O1 harvest windows, O2 early Ganoderma, O3 fertiliser, O4 yield plus MSPO/sustainability) is faithful. This is an improvement, because REPORT.md cites O1–O4 without defining them.
- **D67** (l.35, IOI partnered with CelcomDigi for 100+ 4G/LTE sites) and **D68** (l.99, time-to-ripe survival model) are both applied.
- **Additions** were all checked. They are either expansions of acronyms or connectives derived from existing REPORT.md sentences: the FELDA expansion, the ERP/IoT/OER/NDVI/Grad-CAM/YOLO/MQTT/LoRaWAN/STAC/PDPA/AKS/ONNX/GPU/FinOps/LLM/DPO expansions, the l.239 linkage of R1–R3 to P1–P3, the l.75 and l.77 inferences, and the l.85 "additional requirement for EU exporters". The only mild new claim is in S-1.
- Nothing that RUBRIC_MAP relies on has been dropped.

## Rubric coverage (point 2)

Every sub-task has a findable heading, and each RUBRIC_MAP Outstanding marker is still present:

- Part 1: 1.1.1–1.1.3, 1.2.1–1.2.5 with Table 1, and 1.3.1–1.3.4 with Table 2. The four ranking criteria, the counter-evidence (labour returning at l.69, capital-bound ageing at l.77, the EU's 6.8 % share at l.85), the problem interaction, why cognitive computing is better, and the screening-not-diagnosis limits are all present.
- Part 2: 2.1.1–2.1.3 (name, five functions traced to P/O, six user groups); 2.2.1–2.2.7 with Figure 1; 2.3.1–2.3.4 with Tables 3–4 (both sensitivity rows, AWS as runner-up, two-stage method, conditional recommendation); 2.4.1–2.4.3 with Table 5 and the PDPA split; 2.5.1–2.5.5 with Table 6 (six risks in three categories, L×I ranking, owners).
- Part 3: 3.1.1–3.1.5 and 3.2.1–3.2.5, including new knowledge (l.354) and boundary-crossing to other sectors (l.358) with an evolution path (l.362).
- General: Harvard citations in every section and 34 references. Appendix A holds the progress report (Tables 7–8).

## Framing (point 3)

- D20: pass. D23: pass (price excluded from the platform comparison; the CPO price is used only for the loss estimate).
- D32: pass. The residency split (Malaysia West vs Southeast Asia, s129 safeguards) is in 2.4.2. Responsible AI is limited to the tabular model and Grad-CAM covers images (l.183, l.241), and Ganoderma is framed as screening (l.107).
- D51: pass (no M1 accuracy figure; 98.3 % is a published literature figure, as in REPORT.md).
- D57: pass (Event Grid MQTT broker at l.163 and l.255; no IoT Hub/DPS in the target design).
- D67 and D68: pass.

## Fixed directly (format/typo only)

| ID | Line | Before | After | Why |
|---|---|---|---|---|
| F-1 | 17 | `1 Introduction` | `Introduction` | Numbering clash: "1 Introduction" was followed by "Part 1" and "1.1", so 1.1 appeared to sit under Introduction. Now unnumbered, like Executive Summary and Conclusion. |
| F-2 | 269 | `against the 7 to 13-day norm` | `against the 7–13-day norm` | Malformed compound; now matches Table 5 |

## Findings

### Must-fix: stakeholder actions before upload (I cannot do these in the text file)

| ID | Line | Issue | Action |
|---|---|---|---|
| M-1 | 1, 3, 5, 159, 444, 450–466 | Placeholders remain: [Cover page], [Declaration forms], [Table of Contents], [Insert Figure 1 …], [Group number], [Lecturer name], member names, student IDs and contributions | Replace each one. Insert the Figure 1 image (draw.io, a746909) at l.159 and delete the bracketed placeholder line, but keep the caption at l.161. |
| M-2 | throughout | Italics were lost in plain text | In Word, italicise *Ganoderma* (l.9, 45, 60, 71, 73, 89, 143, 285, 294, 332, 368) and *Ganoderma boninense* (l.406); *sawit* (l.135); *mandores* (l.41, 149, 165, 286, 300), if the team wants to keep the source style. Also italicise the Harvard title or journal element of every reference, following REPORT.md (e.g. *Frontiers in Plant Science*, *The Star*). Harvard style requires this. |

### Should-fix (language polish; proposed wording)

| ID | Line | Issue | Proposed wording |
|---|---|---|---|
| S-1 | 55, 65 | "P1 combines the largest losses" and "the most costly … of the three problems" are a mild new comparative claim: P1's RM losses and P2's 43 %/ha losses are not on one scale | l.55: "…but P1 combines large, quantified losses and high urgency with the heaviest dependence on scarce labour, which places it first." l.65: "The labour shortage is the most labour-bound of the three problems and carries the largest quantified cost." Alternatively, delete "most costly and". |
| S-2 | 59, 212, 227, 289–290 | Acronyms appear in tables before their prose definitions: OER (T1, defined l.67); MLOps (T3, l.217); IDoc/BAPI/RFC/ECC/OData (T4, l.231); GPU, ONNX, FinOps, LLM, DPO (T6, l.304–308) | Either expand them in the cells (e.g. T1 "…per 0.5-point loss in oil extraction rate (OER)"; T3 C6 "Machine-learning operations (MLOps), monitoring and explainability"; T6 row 6 "…if the large language model (LLM) is unavailable; data protection officer (DPO) sign-off…") or accept them, since the following paragraph defines them |
| S-3 | 273 | Tautology: "Success is measured by a measurable gain in OER" | "Success is shown by a measurable gain in OER and by MSPO audits with zero findings on records." |
| S-4 | 308 | Number agreement: "The mitigation is the residency split …, template text …, and sign-off …" lists three mitigations | "The mitigations are the residency split…" |
| S-5 | 456 | Table 7 gives "14 December" as the submission date, but submission is tonight (13 Dec); the compliance row (l.455, "10–12 December") also predates today's check | If submitting on 13 Dec, change l.456 to "13 December", and optionally l.455 to "10–13 December" |

### Optional

| ID | Line | Issue | Proposed wording |
|---|---|---|---|
| O-1 | 139 | The case brief's O4 wording is "sustainability certification requirements" | "…improving yield while meeting sustainability certification requirements such as MSPO (O4)" |
| O-2 | 63–79 vs 95–109 | Heading style is inconsistent: "1.2.2 P1 Labour…" has no colon, while "1.3.1 P1: Computer-Vision…" has one | Add a colon after P1/P2/P3 in 1.2.2–1.2.4, or remove it in 1.3.1–1.3.3 |
| O-3 | 269–273 | These paragraphs restate Table 5 row by row, which is redundant but harmless now that length is no longer a constraint (D76) | Keep as is, or cut to one sentence per phase |
| O-4 | 47 | The added sentence "Its recent gains depend on labour and on manual judgement…" is interpretive but follows from l.45 | Keep as is |
