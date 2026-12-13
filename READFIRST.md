# READ FIRST — SawitSense (ITS69404 Case #4)

> Last updated 13 Dec 2026 (D65). **Report deadline: 15 Dec 2026, 00:00** (end of 14 Dec). Presentation: Week 13, 15 min, all 5 members speak, Q&A on any part.

## 1. What to read

### Must read (what gets submitted or presented)
| File | What it is | Why you need it |
|---|---|---|
| `CCA Group Assignment.pdf` | The assignment brief (rubric p.9) | What is being marked |
| `05_report/REPORT.md` | **The final report** (≈4,560 words, 34 refs, content frozen D59) | You submit this after formatting (§2.1) |
| `06_presentation/SCRIPT.md` | Word-for-word talk, split by speaker | What each member says |
| `06_presentation/REHEARSAL.md` | How to run the slides, keys, visual checklist, Q&A bank, drills | Rehearsal and Q&A prep |
| `06_presentation/index.html` | The presentation itself (offline web page) | Run: `cd 06_presentation && python -m http.server 8080`, open http://localhost:8080 |

### Read to understand the whole project (Q&A prep)
| File | What it is |
|---|---|
| `04_technical/TECHNICAL_SUMMARY.md` | One-document explanation of the whole system: problems, AI models, cloud, hardware, demo |
| `03_software/01_solution_overview.md` | SawitSense in plain terms: problems → functions, users |
| `03_software/02_architecture.md`, `03_ai_models.md`, `04_cloud_design.md` | Architecture, the AI models (M1–M7), why Azure |
| `03_software/07_actual_build_vs_target.md` | **Internal, important for Q&A:** what the demo actually runs vs what the report describes (D20), with ready answers |
| `00_lead/DECISIONS.md` | Every decision and why (D1–D65). Skim it; search it when asked "why did you…?" |

### Read when building and running the demo
| File | What it is |
|---|---|
| `02_hardware/06_assembly_guide_beginner.md` | Hardware build step by step: software, breadboards, flashing, sensors 1–7, WiFi, camera |
| `02_hardware/sim3d/` | 3D viewer of every hole: `cd 02_hardware/sim3d && python3 -m http.server 8000` |
| `02_hardware/04_calibration.md` | Moisture / pH / TDS calibration + your calibration log |
| `02_hardware/05_demo_plan.md` | The 2–3 min live demo: roles, script, fallbacks, pre-show checklist |
| `03_software/06_implementation_guide_beginner.md` | Backend + dashboard: install, run, connect devices, demo-day checklist |
| `03_software/training/RUN_ON_KAGGLE.md`, `gee/RUN_EARTH_ENGINE.md`, `deploy/DEPLOY_AZURE.md` | Optional account steps (model training, satellite, cloud) |

### Progress logs (where you are)
| File | Tracks |
|---|---|
| `00_lead/build_log.md` | Hardware build progress and readings |
| `00_lead/software_log.md` | Backend / cloud setup progress |
| `00_lead/learning_log.md` | Your lessons with the educator (created on first use) |
| `00_lead/HANDOFF.md` §4 | Overall project state |

### You can ignore (internal team working files)
`00_lead/briefs/` (prompts for the AI team), every `PLAN.md`, `01_research/` (evidence behind the report; open it only to check a source), `07_verification/` (test reports), `05_report/OUTLINE.md` / `RUBRIC_MAP.md`, `06_presentation/STORYBOARD.md`, `components.md`, `initial_plan.md`.

## 2. Helper chats (open a new Claude Code chat in this folder and paste one line)
| Chat | Say | Use it for |
|---|---|---|
| **Project lead** | `claude --resume` (pick the lead chat), or: *"Read `00_lead/HANDOFF.md` and act as the Project Lead. Check `00_lead/build_log.md`, `00_lead/software_log.md` and the last rows of `00_lead/DECISIONS.md`."* | Decisions, changes to the report/presentation/layout, verification |
| **Build coach** | *"Read `00_lead/briefs/build_coach.md` and act as described. Continue from the build log."* | Wiring and testing the hardware |
| **Software coach** | *"Read `00_lead/briefs/software_coach.md` and act as described. Continue from the software log."* | Backend, dashboard, devices over WiFi, Kaggle / Earth Engine / Azure |
| **Educator** | *"Read `00_lead/briefs/educator.md` and act as described. Continue from the learning log."* | Learning the project, mock Q&A |

## 3. To-do (in priority order)

### 3.1 Report — submission blockers (do first)
- [ ] Fill **Appendix A** (each member's contribution) in `05_report/REPORT.md`
- [ ] Copy into Word/Google Docs; add the **cover page** (names, IDs), **table of contents**, **declaration forms**
- [ ] Export **Figure 1** (Mermaid diagram) as an image and insert it
- [ ] Format: Times New Roman 12, 1.5 spacing, justified; check 10–15 body pages
- [ ] Run **Turnitin**; submit before **15 Dec 00:00**
- Don't add body text (content frozen, D59)

### 3.2 Demo software (software coach)
- [ ] S0 local tests → S1 backend + dashboard → S2 soil node over WiFi → S3 TDS three cups → S4 camera inference
- [ ] S9 choose the primary backend (laptop or cloud, D39), set `06_presentation/config.js`, demo rehearsal
- [ ] *Optional if time allows:* S5 Kaggle model (**generate a new token first**), S6 Earth Engine satellite, S7 Azure deploy. Without them, the laptop backend, provisional model and SIMULATED satellite panel are fine if labelled honestly (D65)

### 3.3 Presentation
- [ ] Run the visual checklist (`REHEARSAL.md` §5)
- [ ] Fill the contribution lines; print the allowed FFB test photos (`03_software/06_implementation_guide_beginner.md` §9)
- [ ] Rehearse: 12:30 talk + Q&A; cross-training drill (§6); mock Q&A with the educator

### 3.4 Hardware loose ends (build coach)
- [ ] Solder a header on the TDS board's `AO` pin, then recheck TDS (it jumped from 66 to 302 ppm)
- [ ] Buy 220–330 Ω resistors for the LEDs (4.7k stand-ins are dim)
- [ ] Record ESP32 core/library versions + "Sketch uses…" lines in `04_calibration.md` §6
- [ ] Remaining bench tests after WiFi (B-09, B-11, B-15–B-18); B-03/B-04 only if you can borrow a multimeter
- [ ] Demo day: recalibrate pH and set the TDS baseline in the room (`04_calibration.md` §5)

### 3.5 Verification (project lead, after 3.2 and 3.4)
- [ ] HW verification pass 3 and SW verification pass 4 on your real results

## 4. Already done
- Research (119 sources), report (≈27/30 in audit, content frozen), presentation (built + audited), technical summary
- Backend + dashboard + AI (35/35 tests), provisional ripeness model, firmware v0.2.6
- 3D build viewer + Wokwi simulation for your exact boards (D60/D61)
- **Your hardware build (12 Dec):** both programs compile and run; all 7 soil sensors pass; moisture and pH calibrated; camera online with `/preview` (D64)

## 5. Rules worth remembering
- Never commit `secrets.h`, tokens, keys or passwords. Never paste them into a chat.
- Unplug USB before changing wires.
- In Q&A: the ripeness model is provisional (don't quote its accuracy, D51); fertiliser data is simulated; Ganoderma detection is screening, not diagnosis; the report describes the full Azure design, the demo runs a smaller build (D20).
