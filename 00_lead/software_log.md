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
| S5 Kaggle M1 (new token first) | ⏳ optional | | |
| S6 Earth Engine satellite | ⏳ optional | | |
| S7 Azure deploy / laptop-primary decision | ⏳ | | |
| S8 B-11 / B-17 / B-18 | ⏳ | | |
| S9 Demo setup + rehearsal (`config.js`) | ⏳ | | |
| S10 Hand to Lead for verification | ⏳ | | |

## Open issues
- Kaggle token was exposed earlier: generate a new one before S5.
- TDS reading jumped to 302 ppm after the pH step (build log). Fix the AO contact before S3.

## Next session
- ON HOLD (D71) until the report is submitted and the stakeholder says go: Software member writes D70 code (PLAN §7), then coach walks deploy. Sequence S0–S10 to be re-cut for D70 (SW-P13).
