# FINAL_DOCX_CHECK: final Word report against v2, the brief and the D-rules

Date: 14 Dec 2026 (deadline 15 Dec 2026 00:00).

**Files checked**
- **Primary (D81):** `05_report/REPORT_FINAL.docx` (commit 6f7ed97). This is the cleaned copy. Its cover, declaration and member names were removed by design, so they are not flagged as missing here.
- **Full version:** `05_report/ITS69404_GroupNo.docx` (untracked). It was used only to confirm that the private parts exist and to compare its front and back matter. No private detail is copied into this file.
- **Baseline:** `REPORT_SUBMISSION_v2.md` at 23214e7 (`git show 23214e7:05_report/REPORT_SUBMISSION_v2.md`), which was checked in CHECK_V2 and marked 26.5/30 in BLIND_MARK_2.
- **Brief:** `CCA Group Assignment.pdf`, pp. 2, 5–9.

**Method.** Both files were read with Python's standard library only (`zipfile` and ElementTree on `document.xml`, `styles.xml`, `numbering.xml`, `settings.xml`, the footers, `docProps` and `media`). The diff, citation, number and format checks were run by script. Paragraphs were aligned with v2 and changed pairs were read side by side.

## Verdict

**PASS WITH FIXES. The report is not submittable as it stands.**

- **Content:** the body is sound. Every platform score, sensitivity row, cost figure, R1–R3 status and recommendation matches v2. CHECK_V2 S-1, S-2 and S-3 are resolved.
- **Must-fix:** there are 7 blocking items:
  - the progress report is missing;
  - the full version has 4 of 5 declaration rows empty;
  - REPORT_FINAL has no reference list or appendix;
  - body text is 11 pt;
  - heading numbering is off by one against every in-text "Section x.y" reference;
  - two reference titles and URLs were rewritten into American spelling;
  - the harvest-round evidence source was swapped for a weaker one.
- **Time to fix:** all of these can be fixed in Word in about an hour.

**Body text, REPORT_FINAL vs ITS69404_GroupNo.** The two files are identical from the Executive Summary to the Conclusion; the script found zero differences. They differ only in their front and back matter:

| Part | REPORT_FINAL | ITS69404_GroupNo |
|---|---|---|
| Cover, declaration, rubric page | Absent | Present |
| Table of contents | Absent | Present |
| References | Absent | Present |
| Score-definitions appendix | Absent | Present |

## Defects

Locations use the heading text as Word renders it. Quotes are short, so they can be found with Ctrl+F.

| ID | Severity | Location (section + quote) | Issue | Exact suggested fix |
|---|---|---|---|---|
| M-1 | must-fix | Both files, end of document: "Appendix A Score Definitions and Evidence for Table 3" is the only appendix (full version); REPORT_FINAL has none | **The progress report is missing.** v2 Appendix A (Table 9 project timeline, Table 10 member contributions) was dropped. The brief (p. 2) says: "Progress report must be submitted along with the assignment. The progress report must include each member's contribution." | Re-insert v2's "Appendix A Progress Report" (Tables 9 and 10, `git show 23214e7:05_report/REPORT_SUBMISSION_v2.md`, lines 521–545) before the score appendix. Fill in group number, lecturer, each member's role and contribution, and student IDs (full version only). Rename the score appendix "Appendix B Score Definitions and Evidence for Table 3", which matches the in-text "Appendix B" (see M-6). Set the submission row in Table 9 to 14 December, and the compliance row to "10–14 December" (CHECK_V2 O-7). |
| M-2 | must-fix | Full version, cover: declaration table, "Name / Student ID / Signature" rows 2–5 | Only member 1's row is filled in. The brief (p. 2) says "ALL the names (full names as per your IC or Passport), and student ID of the group members are clearly indicated on the cover page". | Fill in rows 2–5 (full name as on IC or passport, student ID, signature) and replace "1. Group Leader's Name" wording as needed. Each member must also submit their own "ASSESSMENT SUBMISSION DECLARATION FORM" (brief p. 2). That form is separate from the report. |
| M-3 | must-fix | REPORT_FINAL, after "Conclusion" (document ends with a page break) | **No reference list.** The body has more than 150 Harvard in-text citations and two "Appendix B" and Table 11 pointers, but no list. The brief requires Harvard references and at least 10 sources. If this file were submitted, every citation would be unsupported. | If REPORT_FINAL is what gets turned into the PDF, paste in the "References" section (64 entries) and the score appendix from the full version, after applying R-fixes M-6 and M-7. If the PDF will be made from the full version, record that decision in a D-entry so nobody uploads REPORT_FINAL. |
| M-4 | must-fix | Both files, all body text (style "Normal") | **The body font is 11 pt, not 12 pt.** The Normal style sets Times New Roman but no size, so it inherits the document default `w:sz w:val="22"` (11 pt). About 66,000 body characters carry no direct size. Headings are 12 pt. The brief says "Times New Roman, Size 12". | Home → Styles → right-click "Normal" → Modify → size 12 → OK. Also check table text: cells are 11 pt with some runs at 9.5 pt, which is acceptable for tables, or set them to 10–12. |
| M-5 | must-fix | Both files, heading numbering vs text. The full version's TOC shows "1 Executive Summary", "1.1 Introduction", "2 Part 1 Case Analysis…", "2.1.1 Organizations", "3.5.3 Indicative Pilot Cost", "4.1.5 Planned Cross-Country…", "5 Conclusion", "6 References", "7 Appendix A…" | **Every in-text section reference points one number too low.** Headings use Word auto-numbering (multilevel list on Heading 1–3). "Executive Summary" restarts the list at 1, so Part 1 becomes 2, Part 2 becomes 3 and Part 3 becomes 4. The text still uses v2 numbering, in 15 places: "Section 1.1.1" ×3, "1.2.4", "2.2.6", "2.3.1", "2.4.2" ×2, "2.4.3", "2.5", "2.5.3" ×2 and "3.1.5" (e.g. "as stated in Section 1.1.1", "Pilot assumptions in Section 2.5.3", "a training label (Section 3.1.5)"). It also numbers Executive Summary, Introduction (as 1.1, a subsection of Executive Summary), Conclusion and References, and in the full version it probably numbers the cover line "SEPTEMBER 2026 SEMESTER" (Heading 1) and "Rubrics for Assignment 1" (Heading 2). | Click each of "Executive Summary", "Introduction", "Conclusion", "References" and both appendix headings, then Home → Numbering → None. Change "Introduction" to Heading 1. Part 1, 2 and 3 then render as 1, 2 and 3, their subsections as 1.1, 1.1.1 and so on, and all 15 references become correct with no text edits. To avoid "1 Part 1 Case Analysis…", either delete the typed words "Part 1 " / "Part 2 " / "Part 3 " from the three headings and set the list's level-1 format to "Part %1", or keep the typed words and set the level-1 number style to none. On the cover, set "SEPTEMBER 2026 SEMESTER" to Normal style (bold, centred). Then right-click the TOC → Update Field → Update entire table (see S-1). |
| M-6 | must-fix | Full version, References: "Ramendran, C. (2026) 'Plantation sector hit hard by labor shortage' … /plantation-sector-hit-hard-by-labor-shortage" and "Chong, R. (2026) 'Lower palm oil yields loom as Sabah growers cut fertilizer' … /cut-fertilizer" | **Source titles and URLs were changed to American spelling.** v2 (verified) has "labour" and "fertiliser" in both the title and the URL. The edited URLs no longer match the source and will probably return 404. A Harvard title must be reproduced as published. "The Star (2020) 'Labor shortage worsens in oil palm sector…'" is new and should be checked for the same problem, since The Star uses British spelling. | Restore v2's text: "…hit hard by labour shortage" with `…/plantation-sector-hit-hard-by-labour-shortage`, and "…Sabah growers cut fertiliser" with `…/cut-fertiliser`. Open the The Star (2020) link and copy its exact title. Rule: keep American spelling in prose if the team wants it, but never change a quoted title or URL. |
| M-7 | must-fix | Part 1, "P1 Labor Shortage and Harvest Losses": "planters were forced to extend the harvesting interval to approximately 20 days as opposed to the normal 10-12 days (The Star, 2020)". Also "Phased Implementation Plan": "harvest round evidence shown in Part 1 (The Star, 2020)" | **Evidence regression.** v2 cited the peer-reviewed MPOB paper Jelani et al. (2018, pp. 276–277): "20 to 25 days" against a "recommended 10 to 12 days". CHECK_V2 verified it, and it closed BLIND_MARK_1 W8. The docx replaces it with a 2020 press item and narrows the claim to "approximately 20 days". The 10–12-day norm that Table 5 relies on now rests on a newspaper instead of MPOB research. Jelani et al. was removed from the reference list. | Restore v2's sentence: "MPOB engineers reported estates where, for lack of workers, the harvesting round had to be stretched to about once every 20 to 25 days, against a recommended interval of 10 to 12 days (Jelani et al., 2018, pp. 276–277)." Restore the Jelani et al. (2018) reference entry (v2 list). Cite "(Jelani et al., 2018)" in the Phased Implementation Plan paragraph. The Star (2020) may stay as a second citation. |
| S-1 | should-fix | Full version, "Table of Contents" | The TOC is stale: every page number reads "1". REPORT_FINAL has no TOC at all. | After M-5, References → Update Table → entire table. Make sure the PDF is exported after the update. |
| S-2 | should-fix | Full version, cover pages: "Rubrics for Assignment 1 (Total: 30%)" table and "Sub-task marks in the Assignment Tasks show relative weighting…" | The brief's rubric page (p. 9) was pasted into the report. It is not report content, it adds copied text to the Turnitin match, and it sits in a landscape section between the cover and the TOC. | Delete the rubric heading, the rubric table and the "Sub-task marks…" paragraph, plus the landscape section break if nothing else needs it. Keep the cover and declaration (brief p. 2 layout). |
| S-3 | should-fix | Part 1, Table 1 P1 row: "earlier government estimate of about RM1 billion a year in unharvested ripe bunches". "P1 Labor Shortage…": "an earlier estimate by the government indicated that unharvested ripe bunches cost about RM1 billion annually (The Edge Malaysia, 2026a)" | **Claim changed.** v2 (from the source) said "In 2021 about RM1 billion of ripe fruit went unharvested", a single year. "A year" / "annually" turns this into a recurring figure, which the cited source was not checked for. | Table 1: "About RM1 billion of ripe fruit unharvested (2021); RM7.5–20 billion a year (employer estimate)". Text: "…and in 2021 about RM1 billion of ripe fruit went unharvested (The Edge Malaysia, 2026a)." |
| S-4 | should-fix | "P1 Labor Shortage…": "The Plantation Minister revealed to Parliament on 29th October 2026 that the sector was facing a workforce shortage of 30,000" and "as per estimate by the Malaysian Employers Federation". "P2 Declining…": "the first visible symptoms often appear only when infection reaches about 60-70%"; "Approximately 25 years". "Current Situation"/"Organizations": "10.7 ha per worker in 2019" | New specific facts (date, speaker, body, year) not in v2. They may be in the cited articles, but nobody verified them. The first sentence has no citation of its own. | Check each against the cited source (The Edge Malaysia, 2026a; Ramendran, 2026; The Edge Malaysia, 2025). If confirmed, add the citation directly after the minister sentence and write "29 October 2026", not "29th". If not confirmed, revert to v2's wording ("In October 2026 the sector was 30,000 workers short"). |
| S-5 | should-fix | Part 1, "P2: Multisource…": "The highest accuracy model in a recent study conducted in Malaysia was able to correctly classify only 74% of early infected trees with an overall accuracy of 84% (Kwang et al., 2025)". Table 6 risk 1: "best research model detects only 74%" | v2 and D40 give "64% to 84%" for this source. The new 74% and 84% split is a different reading. The Kwang et al. author list was also changed ("Abdul Razak, S.F." and "Choo, A.L." vs v2/sources.md "Razak, S.F.A." and "Ling, C.A."). | Check both points against the paper (https://shdl.mmu.edu.my/15767/). If unsure, revert to v2: "Published accuracy for early detection ranges from 64% to 84% (Kwang et al., 2025)" and the v2 author list. (Passed to the reference checker.) |
| S-6 | should-fix | Reference list and in-text: "MSPO and EFI, 2024" (×9), "BSI Services Malaysia, 2024", "Amazon Web Services, 2025a/2025b/2025c" | Year and key changes from v2: MSPO and EFI 2025 → 2024, BSI 2023 → 2024; AWS 2025 split into three entries (two new What's New pages). v2's verified MSPO/EFI page pinpoints "p. 6" and "p. 7" (Table 8) were dropped. Possibly correct, but not verified. | The reference checker (FINAL_REFS.md) should confirm the publication years. Restore "(MSPO and EFI, 20xx, p. 6)" / "p. 7" in the Table 8 rows for MSPO Trace, SIMS and GeoPalm. |
| S-7 | should-fix | Throughout: "It's not something that's just going to go away", "Grades by themselves can't resolve", "An ERP system however, can't even read images", "MSPO doesn't need", "that AWS doesn't have", "That's where Table 6 comes in", "There is definitely a limit on the ledger", "Now, the fifth distinction…", "The report therefore is proposing…" | Contractions and conversational phrasing, which are below academic register. These sentences were not in v2. | Use the v2 sentences, or for example: "The shortage is therefore recurrent, and the need is structural resilience rather than a one-off fix."; "Grades alone do not solve the labour problem…"; "An ERP system cannot read images."; "MSPO does not require counterfactuals…"; "Table 6 controls this through budgets…"; "The ledger has a clear limit."; "The fifth difference is…"; "The report therefore proposes SawitSense…". |
| S-8 | should-fix | Throughout, in-text: Ganoderma, Ganoderma boninense (Ahmadi and Khoo and Chong titles), mandores, sawit | CHECK_D76 and CHECK_V2 M-2 are only half done. Reference titles and journals are correctly italicised, but genus and species names are roman in the body. Italic scientific names are a convention markers notice. | Ctrl+H → Find "Ganoderma" → More → Format → Font → Italic → Replace All. Do the same for "boninense", "sawit" (in "Name and Purpose") and "mandores"/"mandore" (optional, as a Malay loanword). |
| S-9 | should-fix | REPORT_FINAL and full version, File → Info → Properties: Comments/Description = "Claude Docs docx-w19" | Tool-generated metadata is still there, and it can carry into the PDF properties. The brief's AI clause is waived by the stakeholder (D77), but the string serves no purpose. | File → Info → Properties → Advanced Properties → Summary → clear "Comments". Or use File → Info → Check for Issues → Inspect Document → Document Properties → Remove All before exporting the PDF. |
| S-10 | should-fix | "Phased Implementation Plan": "The pilot requires a small core group including: Data scientist, Integration engineer, Agronomist to review the advice and Estate champion with IT lead…". "Indicative Pilot Cost": "however a vendor/ cost risk needs to be estimated"; "the retail price list instances from Microsoft"; "where ingestion is in Malaysia West and storage is Malaysia West" | Grammar and capitalisation slips introduced in the edit. | "The pilot needs a small core team: a data scientist, an integration engineer, an agronomist who reviews advice and an estate champion, supported by the IT lead and the DPO named in Table 6." "Cost was excluded from the platform scoring (Section 2.3.1), but the vendor and cost risk needs an order of magnitude." "Azure prices come from Microsoft's retail price list, using Malaysia West for ingestion and storage and Southeast Asia for machine learning (Microsoft, 2026a)." |
| m-1 | minor | Throughout | Mixed spelling. Body prose is now American ("labor", "fertilizer", "organizations", "optimize", "prioritization"), but "ageing", "judgement", "labelled", "optimisation/expansion" (Phased plan intro), "data centres", "harmonised", "cloud-optimised" and Figure 1's "fertiliser"/"catalogue" remain British. | Pick one variety. Malaysian academic usage and v2 are British: the simplest fix is Review → Language → English (UK) plus a spell-check pass. Never change quoted titles (M-6). |
| m-2 | minor | Full version, "Table 11: Definitions of scores and evidence for the stage 1 matrix" | This caption is plain text with a colon, while Tables 1–8 and Figure 1 are SEQ-field captions without colons. Tables 9 and 10 are missing, so numbering jumps from 8 to 11. | After M-1, insert Tables 9 and 10 with References → Insert Caption, and recreate Table 11's caption the same way ("Table 11 Score definitions and evidence for the Stage 1 matrix"). |
| m-3 | minor | Page setup, both files | Paper is US Letter (12240 × 15840 twips), and margins are 1 inch on all sides. | Layout → Size → A4 (the Malaysian standard), then re-check that the tables fit. |
| m-4 | minor | Headings 1–3 (style) | Headings have bold set only for complex scripts (`w:bCs`), so Latin text in headings is not bold. They are 12 pt, the same as body text after M-4. | Modify Heading 1/2/3 → Bold. Optionally set Heading 1 to 14 pt. |
| m-5 | minor | Full version, page numbering | There is no different first page, so the cover and the TOC carry footer page numbers, and numbering restarts at 1 only in the final section. | Layout → Breaks → Next Page after the TOC. Tick "Different First Page" on the cover, and use roman numerals for the front matter if desired. |
| m-6 | minor | "P1 Labor Shortage…": "Foreign workers make up approximately 80 per cent" | Mixed "per cent" and "%" (all other figures use %). | "about 80%". |
| m-7 | minor | "Introduction": "20.28 million tons", also "5 to 20 tons", "103 million tons" | v2 used "tonnes" (metric, as in MPOB). "Ton" is ambiguous. | Replace "tons" with "tonnes" (5 places). |

Passed to the reference checker: M-6, S-5 (Kwang author list), S-6 (years and the AWS split), and the new The Star (2020) entry.

## Content diff summary (docx body vs v2 at 23214e7)

Body length: v2 had 9,191 words and the docx has 9,854 (including tables); REPORT_FINAL has 8,410 words of prose plus 1,444 words in tables. 216 of 217 paragraphs align. The whole text has been reworded sentence by sentence; most of this is paraphrase with the same meaning. The substantive changes are listed below.

| Area | Change | Assessment |
|---|---|---|
| Figures in the text | 85/83/72/57; 86/83/71/57; 80/78/78/56; R1–R3 statuses; 45 days "in tested configurations"; USD 220/277 and ~1,300/1,700; 0.58 M messages; 30,000; 6.8%; 112,635 (×2); 43%; 860,610 ha; 98.3% / 7.7 ms; 19.67→19.74% OER; RM2.2 bn sensitivity; 10–12-day norm in Table 5 | **Unchanged.** Correct and consistent. |
| CHECK_V2 S-1 | "IBM, however, states that access to its connector is restricted and not publicly available" (body and Table 11) | **Resolved** |
| CHECK_V2 S-2 | IBM C6 cell no longer claims LIME/SHAP "across generative models" | **Resolved** |
| CHECK_V2 S-3 | "the regulators, MPOB and Malaysian Palm Oil Certification Council (MPOCC)" in Stakeholders | **Resolved.** The stakeholder list is also corrected (MSPO is a standard, MPOCC the body). |
| CHECK_V2 O-2 (D23 hardware) | Table 7 SKUs replaced with "Entry-level NVIDIA T4 GPU machine", "General-purpose server", "SageMaker hosting" | Improvement |
| CHECK_V2 M-1 (placeholders) | Cover, declaration (1 of 5 rows), TOC and Figure 1 image added; no "[ ]" placeholders, TBD or XX remain | Partly resolved. Declaration rows and the progress report are open: **M-1, M-2**. |
| CHECK_V2 M-2 (italics) | Reference titles and journals italicised | Partly resolved. Scientific names are open: **S-8**. |
| BLIND_MARK_2 #8 (sampling) | "<0.4%" dropped; now "cannot grade all of each load" / "samples only a small part of each load" | Improvement (the unreconciled figure is gone) |
| P1 harvest-round evidence | Jelani et al. (2018) → The Star (2020), "20 to 25" → "approximately 20" | **Regression (M-7)** |
| P1 RM1 bn | "In 2021" → "a year" / "annually" | **Error risk (S-3)** |
| P1 new facts | Minister, Parliament, 29 Oct 2026; Malaysian Employers Federation; "recruit and train a new migrant worker" | Unverified additions (S-4) |
| P2 Kwang | "64% to 84%" → "74% … overall 84%"; Table 6 risk 1 likewise | Unverified reinterpretation (S-5) |
| P2 spatial rule | "four-row root-contact zone" → mechanism explained ("roots growing into the first four planting rows…") | Fine |
| P2 ageing | Adds "unchanged for approximately 25 years, and mechanization requires wide gaps" | Plausible; verify (S-4) |
| P3 / EUDR | Adds "large and medium operators", EUDR cut-off 31 Dec 2020, MSPO cut-off 31 Dec 2019, "by April 2024 about 87%", the cut-off gap noted in the MSPO–EFI assessment, and "over the following 18-24 months" for the fertiliser yield penalty | These match the regulation and the MSPO/EFI report as I know them. Improvement, subject to S-6 (years). |
| Table 1 P1 | RM2.2 bn illustrative row text removed from the table (it stays in the prose) | Fine; this reduces the repetition noted in BLIND_MARK_2 #7 |
| Table 8 | "MSPO Trace (MSPO)" → "(MPOCC)"; page pinpoints dropped | Owner fix is an improvement; pinpoint loss is S-6 |
| 2.2.8 crew allocation | VRP alternative dropped | Fine (shorter, no loss of argument) |
| Exec Summary / Conclusion | Reworded; "(formerly Sime Darby Plantation)" added | Fine |
| Register | Contractions and conversational phrases added | Regression (S-7, S-10) |
| Spelling | British → mostly American, including two source titles and URLs | M-6 error; m-1 inconsistency |
| Structure | Heading numbers moved to Word auto-numbering (off by one, M-5). Appendix A (progress report) removed; Appendix B renamed A (in-text still says "Appendix B"). REPORT_FINAL drops References and the appendix. | **M-1, M-3, M-5** |

No other number or citation differs, by script: the only number-set differences are the items above plus heading numbers. Every docx citation key exists in the docx reference list, which has 64 entries in alphabetical order.

## Completeness

| Required part | REPORT_FINAL | Full version (ITS69404_GroupNo) |
|---|---|---|
| Cover with all names and IDs (brief p. 2) | n/a by design (D81) | Cover present (brief template, logo); declaration has **1 of 5 rows** filled (M-2) |
| Declaration form | n/a | Present on the cover. Each member's separate Assessment Submission Declaration Form is outside the report. |
| Table of contents | absent | Present but stale (S-1) |
| Executive summary, Introduction | ✔ | ✔ |
| Part 1 (1.1–1.3, Tables 1–2) | ✔ | ✔ |
| Part 2 (2.1–2.5, Figure 1, Tables 3–7) | ✔ | ✔ |
| Part 3 (3.1–3.2, Table 8) | ✔ | ✔ |
| Conclusion | ✔ | ✔ |
| Figure 1 as an image | ✔ (PNG, draw.io architecture; not Mermaid) | ✔ |
| Reference list (Harvard, ≥10) | **absent (M-3)** | ✔ 64 entries, titles italic |
| Progress report with each member's contribution | **absent (M-1)** | **absent (M-1)** |
| Score appendix (Table 11) | absent; text still points to it | ✔ (as "Appendix A"; text says "Appendix B") |
| Placeholders "[…]", TBD, TODO, XX | none | none |

## Rubric scorecard (as the docx stands, with no fixes applied)

| Criterion | Where addressed (rendered heading / quote) | Band | Estimate | vs BLIND_MARK_2 |
|---|---|---|---|---|
| **C1 Problem Identification (10)** | Organizations, Stakeholders, Current Situation ("three operating models: a settler scheme, a multinational estate group and a digitizing estate group"). Prioritization Criteria, the four criteria and Table 1. P1–P3 with quantified evidence and counter-evidence ("the EU takes only 6.8%"; "ageing is constrained by capital, not information"). Interaction ("The root priority is thus P1"). Capabilities per problem, plus Table 2 against conventional systems ("Conventional systems only store such data…"). | Outstanding (8–10): prioritised, credible sources, explains why cognitive computing beats conventional systems for each problem | **8.0** (7.5–8.5) | −0.5. The peer-reviewed harvest-round source was swapped for press (M-7). RM1 bn is now mis-stated as annual (S-3). Register is weaker. After M-7 and S-3 it returns to 8.5. |
| **C2 Technology Evaluation and Solution Proposal (15)** | Name, five functions mapped to P and O, six user groups. Figure 1 and per-layer justification. "Technology Choices Against Their Main Alternatives". Two-stage evaluation with Tables 3–4, two sensitivity rows, the honest "should therefore not be read as showing a capability gap in Azure's favor", and the conditional recommendation. Integration with SAP, mills, M365, LoRaWAN/edge, plus the PDPA split. Table 5 with go/no-go gates. Table 6 with L×I, residuals and owners. Table 7 cost as risk. | Outstanding (12–15): rigorous, evidenced, detailed and feasible plans, prioritised risks | **13.0** (12.5–13.5) | −0.5. 15 broken section cross-references (M-5) and the missing or mislabelled score appendix (M-3, "Appendix B") hurt traceability. BLIND_MARK_2 weaknesses #1, #2 and #4 are unchanged. Back to 13.5 after M-3 and M-5. |
| **C3 Creative Thinking (5)** | Table 8 against existing tools. Explain-to-Audit Evidence Log, with its limit stated. Counterfactual explanations, the screening cascade, decisions rather than detections, cross-country validation. Creating New Knowledge ("shared benchmark of AI-assisted agronomy … MPOB or MPOCC"). Extension to Other Sectors (rubber, cocoa). Evolution Path. | Outstanding (4–5): new knowledge, crosses boundaries, evolution path | **4.5** (4.0–4.5) | 0 |
| **Total** | | | **25.5 / 30** (24.5–26.5) | −1.0 from 26.5. **About 26.5 once M-3, M-5, M-7 and S-3 are applied.** |

Outside the rubric, two items carry procedural risk: the missing progress report (M-1) and the incomplete names and IDs (M-2). The brief makes both mandatory, and a marker may deduct for them or return the work.

## Format checklist (D76 and brief p. 2)

| Check | Result |
|---|---|
| Font: Times New Roman | ✔ Normal style uses Times New Roman. TOC styles use the theme font, and two table cells use Segoe UI Symbol (✔ glyphs). |
| Size 12 | ✘ **11 pt body (M-4).** Headings are 12 pt; table cells are 11 / 9.5 / 8 pt. |
| Line spacing 1.5 (`w:line="360" lineRule="auto"`) | ✔ Normal style. Body paragraphs have no overrides, except about 14 blank or page-break paragraphs at 259. Table cells are single (acceptable). Captions are 1.0. |
| Justified (`w:jc="both"`) | ✔ Normal style. 171 body paragraphs inherit it; only cover and blank lines are left-aligned. Captions are justified. |
| Headings | Heading 1–3 styles are used consistently (8 H1, 12 H2, 43 H3). Auto-numbering is off by one (M-5). They are not bold (m-4). Two empty Heading 4 paragraphs follow Tables 1 and 6 (delete them, or they may show in the navigation pane). |
| Page numbers | ✔ PAGE field in both footers. Cover and front matter are numbered too (m-5). |
| Margins / paper | 1 inch on all sides ✔; paper is US Letter (m-3) |
| Captions | ✔ Tables 1–8 and Figure 1 use SEQ fields, in order, and each is referenced in the text. Table 11 is plain text, and Tables 9–10 are missing (m-2). |
| Italics | ✔ Titles of reference works and journals. ✘ Scientific names in the body (S-8). |
| Tracked changes / comments / highlight / hidden text | ✔ none (`w:ins`, `w:del`, comment ranges, `w:highlight` and `w:vanish` are all absent, and there is no `comments.xml`) |
| Metadata | REPORT_FINAL author is blank ✔; description "Claude Docs docx-w19" (S-9) |
| Length | No limit (brief: "Report length: there is no word limit"; D76 lifts D35). Main body (Executive Summary to Conclusion) is about 8,400 words of prose plus 1,400 in tables. Word's page counts are 30 (REPORT_FINAL) and 47 (full version, including cover, rubric page, TOC, 64 references and the appendix). |
| Submission format | The brief requires a **PDF** on myTIMeS named "ITS69404+GroupNo", uploaded by the group leader. Export after M-5 and S-1 so the TOC and auto-numbers are final. |

## Stakeholder rules (D20, D23, D32, D40, D50, D51, D57, D67, D68)

| Rule | Result |
|---|---|
| D20 / D40 | ✔ No Kaggle, Colab, student, simulated, prototype or demo wording. "credit" occurs only in "MPOB credits the 2025 gains". Validation is framed as planned ("Prior to go live, models developed using public data from another producing country will be tested…"). |
| D23 | ✔ "Price is not used as a scoring criterion"; cost appears only as a risk (Indicative Pilot Cost). Hardware detail is reduced in Table 7 (improvement); the GPU family names stay for reproducibility. |
| D32 / D50 | ✔ Malaysia West / Southeast Asia split with s129 safeguards. Responsible AI covers tabular models only, and the image models use Grad-CAM. Ganoderma is "a screening and prioritization tool". No "uniquely". AWS is the documented fallback. |
| D51 | ✔ No own-model metric. 98.3% is the published Che Hassan et al. figure. |
| D57 | ✔ Event Grid MQTT broker. IoT Hub appears only as a contrast ("unlike IoT Hub, is listed for the Malaysia West region"). |
| D67 | ✔ "IOI worked with CelcomDigi to deploy more than 100 4G and LTE sites" (no "private") |
| D68 | ✔ "A survival model was selected for harvest timing, rather than using ordinary regression". F1/1.3 says "time-to-ripe model" without "survival", which is consistent with this. |
| D40 (112,635) | ✔ ×2, cited to New Straits Times (2019) |

## Consistency

- **Platform scores:** consistent across the Executive Summary, Table 3, the text, the Conclusion and Table 11 (85/83/72/57 and the sensitivity rows). Table 11's 28 cells equal Table 3.
- **Problems and functions:** problem order P1–P3 is the same everywhere. F1–F5 map to P1–P3 and O1–O4 as in v2.
- **Name:** "SawitSense" is spelt the same way throughout. "SawitSCAN" is a different MPOB tool, which is correct.
- **10–12-day norm:** the norm in the text and in Table 5 agree, but they now rest on The Star (2020) (M-7).
- **One inconsistency:** the RM1 bn wording ("annually" vs Table 1 "a year") is internally consistent but differs from v2 and the source (S-3).
- **Cross-document:** SPEC.md and the presentation sync items were listed in CHECK_V2 section 6. No new contradiction arises from the docx, except that any slide quoting "20 to 25 days (Jelani et al., 2018)" will disagree with the docx until M-7 is applied.
