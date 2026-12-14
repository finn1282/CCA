# 06_presentation — README

## Status (14 Dec 2026)
| Step | State |
|---|---|
| Step 1: storyboard | Approved with changes (D48); `STORYBOARD.md` v3 records the changes (D48, D51, D57, Audit 1) |
| Step 2: build | **Done**: interactive presentation, `SCRIPT.md`, `REHEARSAL.md` |
| D69 fix | **Done**: scene 2 IOI bullet now "100+ 4G/LTE sites built with CelcomDigi" (no "private"), per `07_verification/compliance/CHECK_D69.md` |
| D85 | **Done**: camera beat + camera-offline fallback use the checked D1 (Indonesian) test-split photo (REHEARSAL §3/§4, `config.js` `CAMERA_CMD`); Q&A line on the Indonesian training data / provisional label (no figures) |
| D70 build | **Done (14 Dec)**: demo scene walks the real D70 dashboard in the unchanged 2:45 slot (8 beats: model chips + map layers, decision flow to hash, water, PLAIN cup, camera on a D1 test-split photo, crew, drone tile -> suspects -> ground-check list, Verify + MSPO audit pack; cut rules at 8:35 / 9:15 / 9:50, hard stop 10:15). Hosting = Azure App Service primary, laptop offline backup, phone hotspot (`config.js`, REHEARSAL §2–§4). Q&A: chip labels, LLM guard -> template, TEMPLATE-on-the-day line, screening not diagnosis, Colab training, Azure + backup. Headless check of the demo scene at 1920×1080 against a local backend (beats 1, 2, 7): renders; flow strip and cascade need operator scrolling (REHEARSAL §3) |
| Report consistency | **Done (14 Dec)**: slides, cues, script and Q&A checked against the submitted `05_report/REPORT_FINAL.docx` (D81/D83): Azure 85 / AWS 83 (89–85 only as the pre-Clarify counterfactual), 10–12-day round norm (The Star, 2020), Kwang 74 % early / 84 % overall, 4.5.4 GHG reporting, Table 1 scale of loss, Tables 5/6, citation years, risks 1/4/6, P3 name "MSPO compliance & fertiliser efficiency" |

## What this is
The 15-minute group presentation for SawitSense (Case #4): a **12:30 interactive, animated web story** plus 2:30 of Q&A. It runs **offline** in Chrome, uses a palm-plantation theme, and has a live-demo scene that embeds the SawitSense dashboard. The demo runs on the Azure App Service URL; fallbacks: laptop offline backup (F), new tab (O) and simulator (S).

## How to run
```bash
cd 06_presentation && python -m http.server 8080      # open http://localhost:8080/  (file:// also works)
```
- Set the demo backend in `config.js`: `DASHBOARD_URL` = the **Azure App Service URL** (primary, D70d; supersedes D39 laptop-primary), `FALLBACK_URL` = the laptop (`http://localhost:8000`, offline backup only). The committed default is localhost for rehearsing without Azure.
- For rehearsals you can override the primary with `http://localhost:8080/?dash=http://localhost:8000`.
- The Azure admin token goes only in the git-ignored `config.local.js` (`window.SAWIT_LOCAL = { token: "…" };`).
- Keys: → / Space next, ← back, `P` presenter window, `T` daylight theme, `B` black screen, `1`–`9`/`0`/`-` jump to a scene. Full list in `REHEARSAL.md` §3.

## Files
| Path | Content |
|---|---|
| `index.html` | 11 scenes (markup) |
| `presenter.html` | Presenter view: cues per step, talk clock vs plan, scene timer, time left in the slot |
| `config.js` | Dashboard URLs, simulator command, health-check interval |
| `css/style.css` | Plantation theme (estate greens, FFB orange/red, soil browns, frond motif) + daylight variant |
| `js/data.js` | Scene timings, speakers, cues, the 8 demo beats (dashboard panel per beat), report figures (risks = report Table 6, estate blocks, evidence records) |
| `js/main.js` | Scene engine, keyboard, estate map, architecture, risks, demo embed + fallbacks, evidence chain, presenter sync |
| `js/sha256.js` | Own SHA-256 implementation (self-tested at load) |
| `STORYBOARD.md` | Approved storyboard v2 + changelog |
| `SCRIPT.md` | Word-for-word script for 5 speakers with timings + Q&A bank |
| `REHEARSAL.md` | Run-of-show, hosting (Azure primary, laptop backup, one backend at a time), setup checklist, fallback drill, visual check list |

No third-party libraries, no CDN, no web fonts. The only network calls go to the configured dashboard (iframe + `/api/v1/health`). The folder is well under 1 MB.

## Rules followed
D19 problem order · figures as in the submitted REPORT_FINAL.docx · Azure as the chosen platform with no comparison on slides (D48; scores only in Q&A, report wording) · D57 residency wording (Event Grid MQTT, no IoT Hub) · no ripeness-model accuracy figure and no metric numbers from our models (D51, S-27) · no Kaggle/student/price talk (D20/D23) · hardware only in the demo · Harvard in-text citations on every scene (D11) · no large downloads (D43) · browser checks limited to our own localhost pages (D52/D53).

## Open issues for Lead
1. **M1 chip label vs D85.** D85 says the M1 model card "keeps the PROVISIONAL label", but the shipped `m1-effb0-0.2-colab` metadata has `provisional: false`, so the dashboard shows M1 **REAL DATA** (seen headless 14 Dec; also PASS_D70_P3 RI-11). The script follows the screen (chip = REAL DATA, "provisional for Malaysian bunches" is spoken). If the Lead wants PROVISIONAL on screen, Software changes the metadata/label and the script/STORYBOARD line on M1 needs one word changed.
2. **Hardware demo plan vs the new demo.** The D70 demo uses the PLAIN cup only (NUTRIENT cup dropped to fit the dashboard beats). `02_hardware/05_demo_plan.md` (three-cup sequence) is not mine to edit; Hardware may want to note it.
3. **Clean evidence log on Azure.** DEPLOY_AZURE has no "reset the demo DB" step; REHEARSAL now only resets the laptop backup and warms Azure up. If a clean Azure chain is wanted on the day, Software should add the step.
4. **Dashboard at 130 % zoom in the frame:** the decision-flow strip overflows horizontally (summary/review/hash need Shift-scroll) and the cascade is one column. Handled by operator scrolling (REHEARSAL §3); a wrap option in `03_software/src/static/style.css` would remove it (Software's call).
5. **Spelling.** The submitted report uses US spelling (labor, fertilizer); the deck keeps British spelling. Content matches; not changed.
6. Azure not yet deployed (C5) and Grafilab not connected (C3) at the time of writing: the Q&A has honest lines for both (laptop-only day, TEMPLATE chip).
