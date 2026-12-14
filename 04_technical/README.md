# 04_technical — README

## Status
**Refreshed for D58–D90 on 14 Dec 2026** (first written 23 Nov, accepted D45, refreshed for D46–D57 on 24 Nov). It is an internal document (D20) covering the target design and the actual build, each section labelled [TARGET], [BUILD] or [BOTH]. This refresh: target figures aligned with the submitted `05_report/REPORT_FINAL.docx` (D81–D83); [BUILD] rewritten for D60–D64 (real boards, 3D viewer + Wokwi, first real-hardware run and calibration), D70–D75 (one dashboard D0–D9, Colab T4 training of M1 + M3/M4, Grafilab NLP, Azure-only hosting with laptop offline backup), D85/D89 (M1 PROVISIONAL, D1 test photos, PLAIN-cup demo) and D86–D90 (PASS_D70_P3 fixes, Grafilab `gemini/gemini-3.6-flash`, 267 pytest + 1 opt-in skip). Azure, Grafilab and Earth Engine are shown as **not yet done** (stakeholder steps C5, C3, C4).
- **Length:** ≈ 4,700 words including tables and 2 Mermaid diagrams (prose ≈ 3,000).
- **Citations:** every bracketed key resolves in `01_research/sources.md`.
- **Checks re-run:** none (pytest figure taken from D90, the Lead's run).

## Outputs
| File | Content |
|---|---|
| `TECHNICAL_SUMMARY.md` | Nine sections, one per brief item: (1) overview; (2) target Azure architecture; (3) actual build (D70); (4) hardware demo; (5) interfaces v0.2.6 + D70 dashboard endpoints; (6) datasets & models; (7) verification status; (8) build & run order; (9) limitations & next steps |
| `README.md` | This file |

## Inputs used
- **00_lead:** SPEC, DECISIONS (D1–D90), INTERFACES v0.2.6, PROJECT_PLAN, `build_log.md`.
- **05_report:** submitted `REPORT_FINAL.docx` (read-only, text extracted) for target figures; `07_verification/compliance/FINAL_REFS.md`, `CHECK_V2.md` for its references.
- **06_presentation:** README (report-consistency row, a481a99).
- **01_research:** README, `00_baseline_brief.md`, `03_datasets.md` (D4 facts), `sources.md`.
- **02_hardware:** README, docs 01–06, both `.ino` files and `secrets.h.example`.
- **03_software:** README (Build progress), PLAN §7, docs 01–07, `models/README.md` + metrics, `metrics_m6.json`, `estate_blocks.json`, the RUN_ON_KAGGLE, DEPLOY_AZURE, ALTERNATIVES and RUN_EARTH_ENGINE guides, and the `main.py` route list.
- **07_verification:** hardware and software READMEs, TEST_PLANs (B-01…B-16, §H R-01…R-14), `PASS_D60.md`, `PASS_D70_P3.md`.

## Assumptions
- Azure (C5), Grafilab key (C3), Earth Engine (C4) and rehearsal (C6) are pending stakeholder steps; SW Verification pass 4 is pending.
- HW: H60-11 shown as "fix reported by Hardware (footprint keep-out, checker 233/233), re-check pending"; D-13…D-18 fixed in firmware 0.2.6, independent retest pending.
- Internal model metrics are quoted only where `07_actual_build_vs_target.md` §6 states them, labelled internal / not on screen (D51, S-27).

## Inconsistencies found (for the Lead)
**Items 1–9: status 24 Nov 2026,** ruled in D45. Items 1, 2, 4, 5, 6, 7, 8 and 9 are **resolved** (calibration GET every 5 min in INTERFACES v0.2.5+, version labels at v0.2.6, the [ESP32-DS]/[AZ-CA] keys confirmed present (D46), the REFERENCE cup used everywhere, F1–F6 accepted, scores superseded again by D50, and MSPO clauses aligned with S-26). Item 3 is **resolved for software** (pass 3 clean, D56); the hardware README still lists D-13…D-18 as open, pending retest. Items 10–14 are new in the D58–D90 refresh (14 Dec 2026). Item 10 is **resolved** (14 Dec 2026): Research added [STAR2020], [AWS2026B] and [AWS-CLARIFY-AVAIL] (a7f3493) and the summary now cites them; its footnotes are removed.
| # | Where | Inconsistency | Suggested fix |
|---|---|---|---|
| 1 | Calibration fetch interval | INTERFACES §5 and `03_software/05_api_spec.md` §2.2 / `06_…` §5 say the soil node fetches its TDS baseline **hourly**. The firmware (`CAL_FETCH_MS = 300000`) and `02_hardware/02_system_design.md` §2 use **every 5 min** | Harmless, but align the text: either INTERFACES says "boot + periodically (firmware: 5 min)", or the firmware changes to 1 h |
| 2 | Version labels | INTERFACES is **v0.2.4** (D42). However, `03_software/README.md` and `07_actual_build_vs_target.md` say v0.2.3, `05_api_spec.md` is titled **v0.2.2**, `APP_VERSION`/`rules_version` = 0.2.3 / "INTERFACES-v0.2.3", and `02_hardware/README.md` says v0.2.3 | Bump the doc headers to v0.2.4 (the content already implements the S-06 behaviour) |
| 3 | `07_verification/*/README.md` | Both still list all HW (D-xx) and SW (S-xx) defects as **open**, although D33, D39 and D42 and the owner READMEs record them as fixed | Expected until pass 2 runs. Add a status note ("fixed by owner, retest pending") so readers are not misled |
| 4 | `02_hardware/README.md` open issue 2 | Says [ESP32-DS] and [AZ-CA] are not yet in `sources.md`. **Both are now present** | Close the issue |
| 5 | `02_hardware/README.md` "Verification notes" | "Compile status: see the latest commit message", but per D43 no compile has run | State "not compiled (D43); compile on the builder's machine" |
| 6 | Function numbering | The technical-summary brief names **F1–F5**. `03_software/01_solution_overview.md` defines **F1–F6** (F6 = analytics) | Confirm which list the report/presentation use. The summary shows F1–F5 plus F6 |
| 7 | Platform scores in research files | `01_research/README.md` key finding 9 and `00_baseline_brief.md` still quote **83/78/68/49**. D15's row says 83/100. D32d supersedes these with **88/79/67/49** | Add a "superseded by D32d" note in those two places (the README's wave-2 section already gives 88/79/67/49) |
| 8 | TDS baseline wording | `03_software/06_…` §5 step 2 says set the baseline from the "normal" soil-water slurry. The hardware demo plan (D-01, D33) uses the **REFERENCE cup** | Reword 06 §5 to "REFERENCE cup" so the three-cup beat works |
| 9 | MSPO clause list | D32f lists 4.1.3, 4.1.3.4, 4.2.2, 4.5.4, 4.5.5. `03_ai_models.md` M7 and `compliance.py` also use **4.1.3.1** and **4.1.3.5** (sub-clauses of 4.1.3) | An extension, not a contradiction. Confirm the report uses the same clause numbers as the code's audit pack |
| 10 | `01_research/sources.md` vs submitted report | The report cites **The Star (2020)** (10–12-day round norm, ~20-day rounds) and **Amazon Web Services (2026b)/(n.d.b)** (Clarify/Model Monitor closed to new customers from 30 Jul 2026); neither has a `sources.md` key (both verified in FINAL_REFS/CHECK_V2) | Research adds keys (e.g. [STAR-HARV2020], [AWS-CLARIFY-CLOSE2026]); the summary then swaps its footnoted Harvard citations for keys. **Closed 14 Dec 2026:** keys are [STAR2020], [AWS2026B] and [AWS-CLARIFY-AVAIL]; footnotes removed |
| 11 | `03_software/07_actual_build_vs_target.md` | Header still says "SW Verification (Phase 3) has not yet re-checked this build" (PASS_D70_P3 done, D86); §3 Q&A says "Grafilab planned … once its endpoint is confirmed" (confirmed D87/D88) | Software refreshes the header and that Q&A line |
| 12 | `06_presentation/README.md` open issues 1, 3, 4 | Still list M1 chip = REAL DATA, no Azure reset step and flow-strip overflow; all resolved by D89/D90 (PROVISIONAL label, DEPLOY_AZURE §6a, wrap) | Presentation closes them and aligns the one-word M1 chip line |
| 13 | `03_software/README.md` Status table / `src/static/precomputed/estate_blocks.json` | Status table still says 148 pytest (now 267 + 1 skip, D90); `round_days` note quotes "recommended 7–13 [AHMAD2020]", the wording the report replaced with the 10–12-day norm | Internal only; update when convenient |
| 14 | `02_hardware/README.md` vs `07_verification/hardware/README.md` | Hardware README reports a footprint keep-out check (233/233) but does not name H60-11 as fixed; Verification still lists H60-11 as open | Hardware states H60-11 fixed (or not); HW Verification re-checks |

None of items 1–14 affects the system design or the decisions; items 11–12 are the ones worth fixing before rehearsal.

## Open issues for Lead
- Update §3, §7 and §9 once the stakeholder deploys Azure (C5), adds the Grafilab key (C3) or runs Earth Engine (C4), and when SW Verification pass 4 and the next HW passes report.
- Inconsistency 10 (missing `sources.md` keys for two report citations) needs a Research action; this folder cannot edit `sources.md`.

## New sources used
None. Every key comes from `01_research/sources.md`.
