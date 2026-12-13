# Compliance check: D69 (D67 + D68 applied in commit 8dba7cd), 13 Dec 2026

This was a narrow check of the two sentence changes in `05_report/REPORT.md`, not a full audit. REPORT.md was not edited (it is frozen, D59).

| # | Check | Verdict | Evidence |
|---|---|---|---|
| 1 | §1.1 claim matches cited source | **PASS** | I fetched both pages on 13 Dec 2026. The cited reference (REPORT.md:333 = sources.md [IOI2026]) is the IOI media release "IOI Accelerates Digital Transformation Across Our Plantations With Estate-wide High-speed Connectivity", dated 15 Jan 2026 (`/media-releases/...`). It says the deployment was "Delivered in collaboration with CelcomDigi Berhad" and that "more than 100 4G and 4G LTE network sites have been deployed across over 100 IOI plantation estates", and it names "IoT-driven asset and fleet management, and future data-led use cases". The companion page (`/news/celcomdigi-powers-...`, Digital News Asia, same date) says "CelcomDigi has deployed over 100 4G and 4G LTE network sites across more than 100 IOI estates". Neither page uses the word "private", so removing it was correct. Note that the reference URL is the IOI release, not the `/news/` CelcomDigi page; the two agree. |
| 2 | The following sentence still follows | **PASS (minor optional note)** | "Estate connectivity is therefore something producers must engineer themselves and cannot assume…" still follows: IOI had to commission a dedicated estate-wide rollout and could not rely on existing coverage. With an operator now named as the builder, "engineer themselves" is slightly strong. A possible tweak (0 words, only if the report is ever reopened) is "…something producers must arrange deliberately and cannot assume…". REPORT.md:208 ("Estates must build their own connectivity") has the same mild tension. No change is required. |
| 3 | "survival model" consistent; no "regression" for M2 | **PASS** | REPORT.md:97 reads "time-to-ripe survival model". Table 2 (line 116, "time-to-ripe forecasting") and F1 (line 130, "a time-to-ripe model forecasts…") are generic and compatible. The report contains no "regression" (grep returned 0 hits). `03_software/03_ai_models.md:63` reads "survival or time-to-ripe model", which is consistent. The rule baseline is kept, and "no public dataset" does not appear in the report (D20/D68). |
| 4 | Harvard format, D20 wording, word count | **PASS** | The in-text "(IOI Corporation Berhad, 2026)" and the reference entry are unchanged and in valid Harvard form. The new text contains none of Kaggle, Colab, student, prototype or simulated. Word delta: §1.1 goes from 8 to 9 words ("had to build … private" → "partnered with CelcomDigi to build"), so +1. §1.3 is a 0-word swap. Net change is +1, within ±5. |
| 5 | Presentation and tech-summary consistency | **FAIL (1 line)** | See below. |

## Lines that now contradict the report (proposed wording only)

1. `06_presentation/index.html:59`. Current: `<li>Built 100+ private 4G/LTE sites: connectivity must be engineered</li>`. Proposed: `<li>100+ 4G/LTE sites built with CelcomDigi: connectivity must be engineered</li>`. This slide still uses the "private" wording that D67 removed.

Optional, not contradictions:
- `04_technical/TECHNICAL_SUMMARY.md:343` "a learned time-to-ripe model for M2" could become "a learned time-to-ripe (survival) model for M2" to mirror the report.
- `06_presentation/SCRIPT.md:21` ("4G across more than a hundred estates") and `:97` ("IOI's estate-wide 4G") are consistent. If asked, use the D67 Q&A line: "IOI partnered with CelcomDigi for over 100 4G sites."
- `06_presentation/REHEARSAL.md` has no lines that mention IOI 4G or M2 regression.
