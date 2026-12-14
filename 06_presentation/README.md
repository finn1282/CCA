# 06_presentation — README

## Status (14 Dec 2026)
| Step | State |
|---|---|
| Step 1: storyboard | Approved with changes (D48); `STORYBOARD.md` v3 records the changes (D48, D51, D57, Audit 1) |
| Step 2: build | **Done**: interactive presentation, `SCRIPT.md`, `REHEARSAL.md` |
| D69 fix | **Done**: scene 2 IOI bullet now "100+ 4G/LTE sites built with CelcomDigi" (no "private"), per `07_verification/compliance/CHECK_D69.md` |
| D85 | **Done**: camera beat + camera-offline fallback use the checked D1 (Indonesian) test-split photo (REHEARSAL §3/§4, `config.js` `CAMERA_CMD`); Q&A line on the Indonesian training data / provisional label (no figures) |
| D70 build | **Done (14 Dec)**: demo scene walks the real D70 dashboard in the unchanged 2:45 slot (8 beats: model chips + map layers, decision flow to hash, water, PLAIN cup, camera on a D1 test-split photo, crew, drone tile -> suspects -> ground-check list, Verify + MSPO audit pack; cut rules at 8:35 / 9:15 / 9:50, hard stop 10:15). Hosting = Azure App Service primary, laptop offline backup, phone hotspot (`config.js`, REHEARSAL §2–§4). Q&A: chip labels, LLM guard -> template, TEMPLATE-on-the-day line, screening not diagnosis, Colab training, Azure + backup. Headless check of the demo scene at 1920×1080 against a local backend (beats 1, 2, 7): renders; flow strip and cascade need operator scrolling (REHEARSAL §3) |
| D89 issues 1/3/4 | **Done (14 Dec)**: M1 chip PROVISIONAL in all cues and Q&A; Azure §6a evidence-log reset in REHEARSAL; flow-strip Shift-scroll cues removed (strip wraps) |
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
1. ~~**M1 chip label vs D85.**~~ **Closed (D89/D90).** Software shows M1 as **PROVISIONAL** by default (`SAWIT_M1_LABEL` unset; DEPLOY_AZURE: do not set it for the demo). Deck aligned: STORYBOARD demo rows, SCRIPT (0:00 chip line, chip-label Q&A), `js/data.js` cues, REHEARSAL chip check (+ remove `SAWIT_M1_LABEL` if M1 shows REAL DATA) and must-know list.
2. ~~**Hardware demo plan vs the new demo.**~~ **Closed (D89):** `02_hardware/05_demo_plan.md` now has the PLAIN-cup-only sequence (D1 test photo, Azure primary), matching the deck.
3. ~~**Clean evidence log on Azure.**~~ **Closed (D89/D90).** Software added DEPLOY_AZURE §6a (manual reset: devices off, move `/home/data/sawitsense.db*`, `images`, `heatmaps`, restart, verify `checked:0`). REHEARSAL §3: drill it at the day-before rehearsal and run it at T−45 min on the day, then re-run the TDS calibration; Azure warm-up follows the reset.
4. ~~**Dashboard at 130 % zoom in the frame.**~~ **Closed (D89/D90).** Software made the decision-flow strip wrap (no Shift-scroll); deck cues updated (SCRIPT 0:25, `js/data.js` beat 2, REHEARSAL frame layout). The frame is about 1,000 CSS px wide, below the dashboard's 1,100 px cascade breakpoint, so beat 7 keeps its scroll-down cue (D89: "else scroll cues stay"). Not re-checked headless after the CSS change: confirm both beats at rehearsal.
5. **Spelling.** The submitted report uses US spelling (labor, fertilizer); the deck keeps British spelling. Content matches; not changed.
6. Azure not yet deployed (C5) and Grafilab not connected (C3) at the time of writing: the Q&A has honest lines for both (laptop-only day, TEMPLATE chip).
