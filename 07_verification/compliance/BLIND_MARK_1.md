# Blind mark 1: REPORT_SUBMISSION.md (f50d5b8), 2026-12-13

The marker was independent and saw only the assignment brief PDF and the report text. Formatting and placeholders were ignored.

**Result: 25.0 / 30 (83 %).** Plausible range 23.5–26.5.

| Criterion | Mark | Band |
|---|---|---|
| C1 Problem Identification | 8.5 / 10 | Outstanding |
| C2 Technology Evaluation and Solution Proposal | 12.5 / 15 | Outstanding (low end) |
| C3 Creative Thinking | 4.0 / 5 | Outstanding (low end) |

## Weaknesses, ranked by marks at stake

### W1. Stage 2 looks post hoc and the evidence is asymmetric (C2, about 0.5–1)
- Add a Table 4 column or paragraph, "what AWS would need to meet this":
  - R1: SAP BTP Integration Suite or AWS Glue SAP connector, plus the build effort.
  - R2: Greengrass local operation; its offline duration is unverified.
  - R3: open-source DiCE on SageMaker, self-managed.
- Argue that Azure wins on native, managed, lower-effort fit. Change "Partially met" to "Met with custom build" where that is accurate.
- State that R1–R3 were derived from Part 1 before any scoring was done.
- Verify the marker's finding that **SageMaker Clarify is closed to new customers (effective 30 July 2026, per the AWS docs)**. If it is true, note it in 2.3.2 and re-score AWS on C6, recomputing every total and sensitivity row.
- The marker also noted:
  - R3 counterfactuals can be produced with DiCE on any platform, and MSPO does not require counterfactuals as such.
  - On R1, SAP integration through vendor-neutral middleware is common.

### W2. Cost is excluded (C2, about 0.5)
Either add an indicative pilot-cost comparison, or justify the exclusion better. The case includes FELDA smallholders, where cost matters.

### W3. The 1–5 scores cannot be audited (C2, about 0.5)
Add score anchors (what 1, 3 and 5 mean for each criterion) and one cited evidence line per cell, for example in an appendix. The marker flags a tension: C2 "in-country hosting" scores Azure 4, yet Azure ML, OpenAI and the ledger run in Singapore.

### W4. Technology justifications in 2.2 are thin (C2, about 0.5)
For each choice, give a reason why it beats the alternative:
- LoRaWAN against 4G or NB-IoT, given IOI's LTE sites
- drone and multispectral sensors
- the survival model
- a greedy optimiser against an integer linear program (ILP) or vehicle routing problem (VRP)
- rough data volumes and latency

### W5. Novelty is not benchmarked (C3, about 0.5)
- Compare SawitSense with existing tools: MSPO Trace / RSPO PalmTrace, commercial satellite deforestation monitors, SawitSCAN, and published drone graders.
- Acknowledge the garbage-in limit: ledger anchoring proves records were not altered, not that they were true when entered.
- Drop "first sector-wide".

### W6. Placeholders
Figure 1, cover page, declarations and contributions. The stakeholder fills these in Word.

### W7. The P1 "RM2.2 bn per 0.5-point OER loss" is a hypothetical (C1, about 0.25–0.5)
The actual OER change in 2025 was +0.07 points. Either label the figure as an illustrative sensitivity, or lead with the sourced RM1 bn of unharvested fruit in 2021.

### W8. The source for the harvest-round claim is doubtful
The 7–13 and 20–25 day figures are cited to Ahmad et al. (2020), a magnetic frond-cutter study whose full text the marker could not open. Verify the claim (with a page number) or replace the source.

### W9. Precision fixes
- EU share: "6.8 % of Malaysia's **palm oil** exports".
- Google's platform: "Gemini platform (formerly Vertex AI)" should use the full current name.
- Add "in tested configurations" to the 45-days-offline claim, in 2.2.6 and wherever else it appears.
- "Google lists no Malaysian region": re-check it, because a Malaysian region has been announced.

### W10. Referencing
- Drop the "Accessed" dates from entries that have a DOI.
- Write "(indicative: Microsoft, 2026a)" as "(Microsoft, 2026a)" and move the caveat into the prose.
- Prefer the Azure products-by-region page as the availability source.
- Find the date for The Edge Malaysia (n.d.).
- Check the MSPO and EFI (2025) URL is the authoritative copy.
- For the IBM Watson IoT retirement, IBM's own notice is better than The Register.

### Other points
- Overstatements to soften: "explanations ready for audit" and "compliance becomes a by-product".
- P3 bundles MSPO compliance with fertiliser efficiency, and the fertiliser evidence rests on a single article.
- The urgency and addressability ratings are qualitative.
- The phased plan lacks go/no-go gates and resourcing.
- How FGV's ERP connects is unspecified.
- The risk register has no residual-risk column.
- The prose under Tables 5 and 6 repeats the tables.

## Spot-checks
- **Confirmed:**
  - MPOB 2025 figures
  - Khoo and Chong (2023)
  - IoT Operations 45 days ("in tested configurations")
  - Che Hassan et al. (2026)
  - Ramendran (2026)
  - the EUDR date
  - Clarify gives attributions, not counterfactuals
- **Unverified:** Ahmad et al. (2020).
