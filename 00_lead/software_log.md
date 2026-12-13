# Software Log — SawitSense backend / cloud / AI (kept by the software coach, `briefs/software_coach.md`)

## Setup
- Laptop: Arch Linux; `03_software/.venv` exists (team build, 23 Nov 2026).
- Ripeness model: provisional (D2-only) in `03_software/models/` (git-ignored). Never quote its accuracy (D51).
- Hardware state: see `00_lead/build_log.md` (soil node wired + calibrated; camera `[cam] ok`, WiFi, `/preview`).

## Progress
| Step | Status | Date | Evidence |
|---|---|---|---|
| S0 Local tests (pytest + smoke) | ⏳ (team run 23 Nov: 35/35, smoke pass; re-run on the stakeholder's laptop) | | |
| S1 Backend + dashboard + simulator | ⏳ | | |
| S2 Soil node → laptop | ⏳ | | |
| S3 TDS baseline + 3 cups (B-09) | ⏳ | | |
| S4 Camera → laptop | ⏳ | | |
| S5 (old) Kaggle M1 → replaced by Colab M1 (D70), see brief S6 | — | | |
| S6 Earth Engine satellite | ⏳ optional | | |
| S7 Azure deploy / laptop-primary decision | ⏳ | | |
| S8 B-11 / B-17 / B-18 | ⏳ | | |
| S9 Demo setup + rehearsal (`config.js`) | ⏳ | | |
| S10 Hand to Lead for verification | ⏳ | | |

## Open issues
- Kaggle token was exposed earlier: generate a new one before S5.
- TDS reading jumped to 302 ppm after the pH step (build log). Fix the AO contact before S3.

## Next session
- ON HOLD (D71) until the report is submitted and the stakeholder says go: Software member writes D70 code (PLAN §7), then coach walks deploy. Sequence re-cut for D70 (D72): new S0–S12 in `briefs/software_coach.md` (Azure + devices first, Colab M1 parallel, Grafilab, M3/M4 last); the progress table above is the pre-D70 list — the coach rebuilds it from the brief at the first session.
