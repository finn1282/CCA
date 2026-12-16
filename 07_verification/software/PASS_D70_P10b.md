# SW Verification: D70 pass 10b (D104 Phase B dashboard + P10a minors recheck)

> Date: 16 Dec 2026. Code under test: repo HEAD `09b177c`:
> - Phase B dashboard `5ed7f63`
> - P10a minors `2f5326e`
> - README `09b177c`
>
> Rules followed:
> - Azure untouched. **0 live LLM calls**: the AI-PHRASED state came from a local echo fake on 8885 with a fake key.
> - Local app on 8897, cloud-mode app on 8898, fake LLM on 8884/8885, smoke on 8896. All servers and headless browsers were stopped.
> - Nothing outside `07_verification/software/` changed.
>
> Browser: Playwright MCP was not used. I drove headless Chromium (`~/.cache/ms-playwright/chromium_headless_shell-1255`) over CDP with `tests/p10b_cdp.mjs`. It records the network log, console errors, the status rail, layout per view, the seven anchors, the map hover cards, links, the M6 clamp and the offline state.
>
> New outputs:
> - `tests/pass_d70_p10b_effort.md`
> - `tests/pass_d70_p10b_labelled.md`
> - `tests/pass_d70_p10b_dashboard.json` (11 browser runs)
> - `tests/p10b_shots/` (6 screenshots)
> - `tests/p10b_fake_echo.py`

## 1. Results

| Suite | Result |
|---|---|
| Owner `pytest -q` (no key) | **1013 passed, 1 skipped** |
| `smoke_test.sh` (`PORT=8896`) | **SMOKE TEST PASSED** |
| `p10_labelled.py` rerun | **274 must-reject, 0 leaks.** Possible-harm: old 0/44, new 0/3 (F11/F11b/F11c, trailing "on the estate", now rejected → **P10a-m-1 fixed**). Good replies 0/26 false rejects. Case sweep 754 accepted, 0 violations. S-33 0. `summarise` 6/6 |
| `p10_effort.py` rerun (observation rows flipped to the fixed behaviour, 4 checks added) | **42/42** |
| `/models` → `nlp.reasoning_effort_sent` | `true` with a key; `false` once the provider refused the field, with `off`, or with no key. Key not in the body |
| Dashboard, 11 runs. Local: normal / lime / camera+drone at 1280×720 and 1920×1080, offline at both sizes. Cloud: with token, without token, with `&api=http://127.0.0.1:8897`. Harvester at 390×844, local and cloud | **0 external requests** (every request went to the page's own origin). **0 console errors or exceptions.** The only browser log lines are the expected `ERR_CONNECTION_REFUSED` (server stopped) and `403` (no token) |

## 2. P10a minors

- **m-1 fixed:** only punctuation is allowed after the last fact. F11, F11b, F11c and F12 are now rejected. "Block ⟦F1⟧: ⟦F2⟧ at the moment" (old G9) now falls back to the template, which is safe.
- **m-2 fixed:**
  - A 400 that does not name the field, with the retry also failing: the field stays on and is sent on the next call.
  - A 400 that names the field: dropped at once.
  - A 400 that does not name it, where the retry without it succeeds: dropped, and the reply is used.
  - `reasoning_effort_sent` is now in `status()` / `/models`.
- **m-3 fixed:** on a cut-off reply, `grafilab_check` prints "cut off: the app shows the template" and no longer says "accepted".

## 3. Dashboard checks

| Check | Result |
|---|---|
| Honesty labels | M1 **PROVISIONAL** in the model chips, on the camera card and on the Models card. M2 RULE-BASED. M3/M4/M5 REAL DATA (M5 Sentinel-2 real series). M6 SIMULATED, M7 KNOWLEDGE-BASED, F2 SIMULATED. Estate map "SIMULATED estate"; hover cards "SIMULATED estate". Drone "REAL DATA ILLUSTRATIVE" with the D4 note. MSPO KNOWLEDGE-BASED. NLP chip **TEMPLATE** with no key / **AI-PHRASED** with the (fake) key; the brief chip and the per-record chip show each summary's own source. Mode pill **LAPTOP offline backup** (local) / **CLOUD Azure** (cloud) |
| D51: no metric numbers | Scanned all text including hidden views, every `title`/`aria-label`, the 9 map hover cards and the Models view. **0 accuracy / recall / precision / mAP / F1 / AUC / IoU / MAE values.** The only percentages are rule confidence (87–92 %), class probabilities of the current photo, the heat-map opacity and over-ripe risk (simulated estate). The Models cards show method, data and version only. `/models` has no metric fields |
| Offline-safe | No request to any other origin in any run, including the fonts and chart vendor files (served from `/static/vendor`) |
| Seven anchors | `#mode` → Estate (status rail, visible), `#flow-card` → Decisions, `#rec-card` → Estate, `#cam-card` and `#harvest-card` → Harvest, `#cascade-card` → Screening, `#ev-card` → Evidence. The element is in the viewport in all 9 dashboard runs |
| `?token=` links | Cloud with token: harvester, MSPO export and every evidence-row link carry `?token=` on the same origin. Without a token: plain links. `&api=http://127.0.0.1:8897` is **ignored**: every request and the `X-Admin-Token` header went only to 8898. The token never went to another origin, neither in a header nor in a URL |
| 401/403 banner | No token: "▲ Admin token missing or wrong: open the dashboard with **?token=** (cloud mode protects reads) · no data received yet. Retrying every 2 s; actions are paused." The pill reads OFFLINE and the actions are greyed |
| Offline (server stopped) | Red banner "Backend not reachable · showing the last data received at … UTC (8 s ago). Retrying every 2 s; actions are paused." The pill reads **OFFLINE** and the Recommendation **STALE**; cards are desaturated and Approve/Override/Capture are paused (`pointer-events: none`). See §4 for the labels that do not change |
| Layout | 1920×1080: Estate **fills the height** (18 px bottom margin). Decisions, Screening, Evidence and Harvest do not scroll; Harvest leaves 250–390 px empty at the bottom (polish, as D106 notes). 1280×720: no horizontal overflow on any view. Estate overflows by 16 px in the normal state and not at all in the lime or camera state (trivial). Models scrolls by design |
| M6 line limit at 1280 | `#rec-ml` is clamped to **2 lines** (scrollHeight 55 → 37 px shown), and the full text is in its `title` |
| Harvester at 390×844 | No horizontal overflow; latest bunch check and ranked blocks are readable; "SIMULATED estate" label. Cloud with token loads |

## 4. Known gap: labels while OFFLINE (point 3)

While the server is stopped, three things keep their wording:
- the map's green **LIVE** pill ("sensor on DEMO-A1 only");
- `summaries: AI-PHRASED`;
- `chain: N intact`.

In cloud mode without a token the LIVE pill even shows when **no data was ever received** (`p10b_shots/cloudnotok_view_overview.png`).

**Ruling: minor (P10b-m-1). Not a blocker.**
- Nothing on screen gives a wrong value, and all the live-status carriers flip: the full-width red banner with the age of the data, the OFFLINE pill, the STALE recommendation, greyed cards and paused actions.
- But the word "LIVE" in a green pill on the main map contradicts the OFFLINE pill on the same screen. Someone glancing at the map during the offline demo could read it as live.

The two chips are less of a problem: "AI-PHRASED" names the source of the summary shown, and the chain was intact at the last check.

Fix: when `is-offline`, render the layer label as `STALE · last reading from DEMO-A1` (or hide it until the first `/latest`), and grey the summaries/chain chips or append "(last known)". This is a CSS/JS-only change.

## 5. Soil series axis overlap (point 4)

**Confirmed** in my own 1920×1080 run (`p10b_shots/normal1920_decisions_again.png`), and it matches the Lead's `decisions_ai_phrased_1920x1080.png`. The top y tick ("100", "8", "1,000", "28.0") sits on the chart's title line ("Soil moisture % · now 54.3"). At 1280×720 the ticks just clear the title.

**Severity: cosmetic (P10b-m-2).** Fix: give the chart canvas top padding (`options.layout.padding.top` ≈ the title line height), or place the title above the `.chart-wrap` instead of over it.

## 6. Defects (this pass)

| ID | Sev | Owner | File:line (`09b177c`) | Issue | Suggested fix |
|---|---|---|---|---|---|
| P10b-m-1 | minor | Software | `static/app.js:575–576` (`LAYER_LAB.soil`), `:337` (nlp chip), `setConn` `:788–806` | While OFFLINE, and in cloud mode with no token and no data at all, the map keeps a green **LIVE** pill ("sensor on DEMO-A1 only") next to the red OFFLINE pill. `summaries: AI-PHRASED` and `chain: N intact` keep their state too. No wrong value is shown, and the banner/STALE/paused actions carry the state | In `setConn(false)`, swap the layer label to STALE / "last reading", and grey the nlp/chain chips or append "(last known)"; restore them on the next good `/latest` |
| P10b-m-2 | cosmetic | Software | `static/app.js` soil chart options / `style.css` `.chart-box` | At 1920×1080 the top y tick of all four Soil series charts overlaps the title line | `layout.padding.top`, or the title outside the canvas |
| P10b-m-3 | minor (backend, not new in Phase B) | Software | `nlp.estate_facts` (`soil` list per device) | With two soil devices on one block (for example `soilnode-01` + the simulator's `sim-01`, both default DEMO-A1), the estate brief says "Soil actions: DEMO-A1 apply lime and DEMO-A1 apply lime". The values are true but repeated. Seen when the simulator's `--image` run also posted soil readings | Keep the newest recommendation per block in `estate_facts`, or in the demo run only one soil device per block (the simulator with `--device soilnode-01`, as DEPLOY §6 already does) |

Observations:
- Each summary carries its own source chip ("Selected decision TEMPLATE" while the header reads `summaries: AI-PHRASED`), which is honest.
- Estate at 1280×720 overflows by 16 px only in the normal state.
- The Harvest view has an empty strip at 1920×1080.

## 7. Verdict

- **(a) Build from HEAD `09b177c` ready to package and redeploy: YES.**
  - pytest 1013 + 1 skip, smoke passed.
  - NLP: 274 must-reject cases, 0 leaks, and P10a-m-1/m-2/m-3 are fixed.
  - Dashboard: honesty labels and D51 clean, 0 external requests, 0 console errors, all 7 anchors right, the token stays on its origin and `?api=` is ignored.
  - Only minor/cosmetic defects remain. P10b-m-1 (LIVE pill while offline) is the one worth fixing before the rehearsal if time allows. It is a JS-only change, and only the dashboard part of `p10b_cdp.mjs` would need rerunning.
- **Redeploy order (D104):** `make_package.sh` → one redeploy → `/meta` shows `p4-d104` → dashboard with `?token=`.
- **(b) Defects:** §6.
