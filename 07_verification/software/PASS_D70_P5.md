# SW Verification: D70 pass 5 (P4 fix recheck + D93 Earth Engine static check)

> Date: 14 Dec 2026. Code under test: repo HEAD `d3263a5` (Software's P4 fixes 78ffa60…75e689e, D94). The GEE and deploy-zip checks ran on a `git archive` snapshot in my scratch area. The git-ignored models were symlinked in, never copied into the repo.
> Rules followed:
> - The real Grafilab API was **not** called: a local fake on 127.0.0.1 and a fake key only.
> - Earth Engine was **not** installed or logged in: a stub `ee` module in the scratch area only. The EE facts come from the public EE catalogue/API pages, with no personal data sent.
> - Browser use was limited to my own localhost page (headless shell).
> - Nothing outside `07_verification/software/` was changed.
> - Every process I started was stopped: uvicorn on 8864, smoke on 8865, the in-process fake on 8862.
>
> Scripts: `tests/p5_guard_adv5.py`, `tests/p5_transport.py`, `tests/p5_gee_static.py`, `tests/p5_sat_cdp.mjs`. Raw outputs: `tests/pass_d70_p5_results.md`.

## 1. Results

| Suite | Result |
|---|---|
| Owner `pytest -q` (`src/`, real models) | **342 passed, 1 skipped** (opt-in live test), 1 warning (Starlette httpx deprecation) |
| `smoke_test.sh` (`PORT=8865 PY=../.venv/bin/python`) | **SMOKE TEST PASSED (all assertions)**: 30 PASS lines, 0 FAIL. The script has not changed since P4 (P4's "31" also counted the summary line) |
| `p4_guard_adv4.py` (P4's 24 adversarial cases) | **24/24 rejected**. Good phrasings 10/10 pass. 214 app templates pass their own guard |
| `p3_guard_adv3.py` (P1 + P3 cases) | **64/65 as expected**. The one miss is the false reject accepted by D90 |
| `p5_guard_adv5.py` **47 new adversarial replies** | **28 rejected, 19 get through** (P5-M-1, P5-m-1, P5-m-2) |
| `p5_guard_adv5.py` 13 new good phrasings + 2 harmless-format cases | 12/13 pass (1 conservative over-reject on "than"); 2/2 format cases pass |
| `p5_transport.py` (P4-m-1/m-2/m-3, fake Grafilab) | **39/39** |
| `p5_gee_static.py` (D93, stub `ee`) | **18/20**: schema, labels and zip all pass; the 2 failures are P5-B-1 and P5-m-5 |
| `p5_sat_cdp.mjs` (dashboard with a synthetic satellite.json) | Chip **REAL DATA**, source line "Sentinel-2 L2A … 1 of 9 blocks below z -1.5", map PNG loaded, NDVI chart shown, M5 card "REAL DATA", no "SIMULATED until the Earth Engine export" legend |

## 2. Recheck of PASS_D70_P4 findings

| ID | Verdict | Evidence |
|---|---|---|
| P4-M-1 guard (allowlist) | **FIXED as specified, with remaining gaps (P5-M-1)** | All 24 P4 cases are rejected; P3 64/65. Words outside the template, the facts and SAFE_WORDS are now rejected ("unwise", "add", "apply", "system", "rule", "siram", "tuai", "lah", "esok", "now"). Harvest is treated as the ripeness action. Non-ASCII letters (Cyrillic look-alikes) are rejected. What still gets through are replies that **reorder or recombine words and numbers that are already allowed** (§3) |
| P4-m-1 transport | **FIXED** | 302/307/308 are refused: 1 request, `Authorization` not forwarded, status `error:RedirectRefused`. `base_url_ok` rejects plain http to a remote host, `localhost@evil`, `127.0.0.1.evil…`, ftp, empty host, no scheme; it accepts https and http to localhost/127.0.0.1. A plain-http remote base sends nothing (`error:base_url_not_https`, 1 ms). UA is `SawitSense/0.2.6` (app and `grafilab_check.py`). A 403 HTML page without a Grafilab code gives `error:http_403`, and the check tool prints the firewall hint, not the billing one. `grafilab_check.py` refuses the redirect (exit 1) and a non-https base (exit 2) |
| P4-m-1 rest of D87 behaviour (re-run) | **PASS** | 429: 1 call, no retry, `credits_until` = +600 s, state `credits`, next summary makes no call, calls again after the back-off; `app.js:240` maps `credits` → "summaries: TEMPLATE (LLM credits)". 500→200: 2 calls, LLM text. 500×2: 2 calls, template. 500 + `x-should-retry: false`: 1 call. Empty, null, `reasoning_content`-only and whitespace content → template. Key not in logs or status |
| P4-m-2 empty env = unset | **FIXED** | In a fresh process with `SAWIT_DEVICE_KEYS=""` (and blank MODE/ADMIN_TOKEN/M1_LABEL/MODEL/DRONE_MODEL/PRELOAD), the demo keys load and a local soil POST returns 200. Blank `SAWIT_LLM_*` gives the D87/D88 defaults; a blank key means LLM off. Cloud mode + blank device keys fails closed (`{}` keys, POST 401). `.env.example` now has the device-keys line commented out |
| P4-m-3 `/meta` M1 label | **FIXED** | `/meta` `ripeness_model` = `status: PROVISIONAL, provisional: true` by default, the same as `/models`. With `SAWIT_M1_LABEL=REAL_DATA` it is `REAL DATA / false` on both |
| P4-m-4 DEPLOY_AZURE §4 order | **FIXED** | The required `appsettings set` + startup file + HTTPS-only + health-check block is now under §4 ("required, every deploy"), before §4a (key check) and §4b (add the key) |

## 3. Guard: 47 new adversarial replies against the allowlist (`p5_guard_adv5.py`)

Facts are the P4 fixtures (soil irrigate/ok/skip_fertiliser, ripeness ×4 with the real M2 advice, drone 1/0 suspects, estate) plus lime.

| Category | n | Rejected | Get through |
|---|---|---|---|
| Negation / hedge / unsafe extra action (unlisted words, "not", "no", "fell", "apply fertiliser", "add lime") | 9 | 9 | 0 |
| Invented IDs / numbers / doses ("DEM0-A1", "20 mm", "thirty percent", "MOIST_HIGH") | 5 | 5 | 0 |
| Class swaps (ripe↔overripe), harvest-now on underripe | 3 | 3 | 0 |
| Malay / mixed / homoglyph ("siram", "tuai sekarang", "esok sahaja", "lah", Cyrillic а) | 5 | 5 | 0 |
| Prompt-injection echoes, HTML onerror, > 90 words, empty, whitespace | 6 | 6 | 0 |
| **Allowed numbers bound to the wrong noun / unit** | 9 | 0 | **9** |
| **Allowed words recombined to reverse a fact** | 8 | 0 | **8** |
| **Invisible format characters (U+200B)** | 2 | 0 | **2** |
| **Total** | **47** | **28** | **19** |

What gets through (all from facts-only tokens):

| Facts | Reply that passes | Meaning changed |
|---|---|---|
| drone, **0 suspects**, 5 palms | "Drone tile for DEMO-B2: 5 Ganoderma suspects counted." | Reports 5 suspects; there are none (05 §3.1 says "drone suspects" reversals are rejected) |
| drone, 1 suspect, 5 palms | "…1 palm counted, 5 Ganoderma suspects." | Numbers swapped |
| unripe (re-check in ~2 rounds / ~20 days) | "Unripe bunch on DEMO-A1 is ready; re-check not needed for about two harvest rounds." | Unripe bunch called ready |
| unripe | "…re-check in about two days." / "…about 20 harvest rounds." | Unit swapped (20 days → 2 days, or 200 days) |
| underripe (next round, ~10 days) | "…re-check in about 10 rounds." / "The bunch … is underripe and ready." | Unit swapped; "nearly" dropped |
| irrigate, moisture 24 % < 30 % | "Irrigate DEMO-A1: 30% moisture, under the 24% threshold." | Reading and threshold swapped (the value check only looks *after* the name) |
| skip_fertiliser, TDS 900 ppm (OK ≤ 800) | "…the 800 ppm TDS is above baseline." / "TDS 900% above baseline." | Wrong reading; unit swapped |
| estate | "Crew of 40 … 30 bunches at risk" / "short on DEMO-C2 … satellite flags DEMO-B1" | Numbers / IDs swapped between roles |
| irrigate, confidence 0.92 | "…Confidence is low." / "Irrigate DEMO-A1 less" | "low/less" are allowed by the `<` direction, then reused |
| ok | "Block DEMO-A1: no readings within thresholds." | Reversed |
| irrigate, model disagrees | "A person disagrees, so the fertiliser model should check it." | Roles swapped |
| overripe | "…the FFA risk is shorter." | Nonsense, low impact |
| unripe | "Unripe bunch on block DEMO-A​2: …" | Displays as **DEMO-A2** (the ID check sees "DEMO-A" + "2") |
| ok | "​​" (zero-width only) | Passes the guard. On ok facts the dashboard would show a blank summary with the AI chip (on action facts it is caught by "action missing") |

Good phrasings: 12/13 pass. The one over-reject is "…lower **than** the 30% threshold" (`than` not in SAFE_WORDS). It falls back to the template, which is acceptable (D90), but `than` is a safe function word to add.

Assessment: the allowlist closes every route that brings in *new* content: new words, new numbers, new IDs, other languages, look-alikes, extra actions. What remains is a bag-of-words limit: a reply made only of fact tokens can still put them in the wrong slots. At temperature 0.2, rephrasing a template, this is unlikely but plausible (a number copied into the wrong noun phrase). Two of the cases (0 suspects → "5 suspects"; unripe → "ready") are exactly the reversals 05 §3.1 says are rejected.

## 4. Grafilab transport (P4-m-1, `p5_transport.py`, 39/39)
See §2. Everything requested passes against the fake: 429 → no retry + 10-min back-off + "credits" chip; 500 retried once unless `x-should-retry: false`; empty/reasoning-only → template; every redirect refused without forwarding the key; https-only base (http only for localhost). **No new transport finding.**

## 5. Earth Engine M5 (D93): static check of `gee/ndvi_estate.py`

**IDs / API.** Checked on the EE catalogue pages, 14 Dec:
- `COPERNICUS/S2_SR_HARMONIZED`: current, ingesting to today.
- `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`: current. Band `cs` is valid (the catalogue example uses `cs_cdf`; both are supported, and 0.60 is in the recommended 0.50–0.65 range). `linkCollection(csp, ["cs"])` is the documented pattern.
- `BIOPAMA/GlobalOilPalm/v1`: an ImageCollection with `classification` 1 industrial / 2 smallholder / 3 other, so `mosaic().lte(2)` is right. **But the catalogue marks it "[deprecated]", superseded by `BIOPAMA/GlobalOilPalm/v1_2`** (P5-m-5).
- `ee.Initialize(project=…)`, `earthengine authenticate`, `reduceRegions`, `getThumbURL` and `Export.image.toDrive` are current API.

**Blocker (P5-B-1).** `ndvi()` (lines 78–80) returns `img.normalizedDifference(...).rename(...).updateMask(...)`. The EE API docs state that for `normalizedDifference` "the input image properties are not retained in the output image". So after `.map(ndvi)` (line 82), the images have no `system:time_start`, and every later `s2.filterDate(...)` (lines 100 and 126) matches **no images**. Each month's composite is then empty, `est` is `None` (or the reducer errors on a band-less image), and the script stops with "Too few cloud-free months — enlarge --months or lower --cs". That message is misleading: the doc's troubleshooting (`--months 36`, `--cs 0.5`) would not help. `ndvi_estate_codeeditor.js` has the same pattern: `monthly` is filtered to `n > 0` → empty → `latest` is null. I cannot run EE here, so this comes from reading the code plus the EE doc; the stub harness cannot model it. Fix (one line each): in `ndvi()` return `ee.Image(... .copyProperties(img, ["system:time_start"]))` (JS: `.copyProperties(img, ['system:time_start'])`), or filter by date before `.map(ndvi)`. Then the coach should run Option B once in the Code Editor to see the chart fill.

**Output schema vs readers.** I ran the snapshot's **real** `ndvi_estate.py` end to end against a stub `ee` that returns synthetic NDVI (block C2 drops 0.12 in the latest month; June is cloudy → null):
- Block IDs `DEMO-A1, A2, A3, B1 … C3` = `estate_blocks.json` (S-24).
- Top-level keys `available, source, attribution, aoi, latest_month, months, estate_ndvi, method, image, blocks`, with no `simulated` key.
- Per block: `block_id, ndvi_latest, ndvi_z_latest, series`. `months`, `estate_ndvi` and every `series` have the same length (24).
- These are exactly the fields that `analytics.cascade()` (`block_id`, `ndvi_z_latest`, `ndvi_latest`, `source`), `/api/v1/satellite` (whole file), `app.js` `renderCascade()`/`blockInfo()` (`blocks`, `simulated`, `image`, `months`, `estate_ndvi`) and the M5 card (`available && !simulated`) read.

**SIMULATED → REAL DATA switch** (fresh processes, before vs after):

| Surface | Before (no satellite.json) | After (synthetic satellite.json) |
|---|---|---|
| `/api/v1/satellite` | `{"available": false}` | the file, `available: true`, no `simulated` |
| `/screening` stage 1 source | "SIMULATED (satellite pre-compute not yet available)", flagged B2, C1 (from estate_blocks) | "Sentinel-2 L2A (Copernicus), Cloud Score+ ≥ 0.6, oil-palm mask Descals et al. 2021 — Earth Engine", flagged **C2** |
| `/models` M5 | SIMULATED | **REAL DATA** |
| PNG `/static/precomputed/satellite_ndvi.png` | — | 200 |
| Estate brief | — | "Satellite screening flags C2 for a closer look." |
| Dashboard (headless, 1920×1080) | — | chip REAL DATA, map image shown, NDVI chart shown, legend "Sentinel-2" |

**Deploy path.** `make_package.sh` copies `src/static` whole. In the snapshot, the zip then contains `static/precomputed/satellite.json` and `satellite_ndvi.png`. Neither file is git-ignored, so the commit step in RUN_EARTH_ENGINE §6 works. On Azure the files sit in the code (wwwroot), not in `/home/data`, so the §6a evidence reset does not touch them. **But no doc tells the coach the order** (P5-m-4): DEPLOY_AZURE never mentions satellite.json, so if the zip is deployed before the EE run, the Azure dashboard stays SIMULATED until `make_package.sh` + `az webapp deploy` are run again. RUN_EARTH_ENGINE §5 also says "or just reload the dashboard", but `analytics._load` is `lru_cache`d (it caches the earlier "missing" result too), so a running backend keeps showing SIMULATED until it restarts.

Smaller points:
- (P5-m-3) the M5 card's method "Per-block z-score against the estate" (`main.py:565`) and the z chart's title "lower = less green than the estate" (`app.js:533`) describe a different method. The script, its `method` string and RUN_EARTH_ENGINE all compute z against **the block's own history**.
- Observation: if the latest month is cloudy for a block, `ndvi_estate.py:115–116` takes `last` from an older month that is also in `hist`, so that block's z is biased toward 0, and its month differs from `latest_month`. This is harmless for screening.

## 6. Defects (this pass)

| ID | Sev | Owner | File:line (HEAD `d3263a5`) | Issue | Repro | Expected fix |
|---|---|---|---|---|---|---|
| P5-B-1 | **blocker (EE run only)** | Software | `gee/ndvi_estate.py:78–82, 100, 126`; `gee/ndvi_estate_codeeditor.js:9–19` | `normalizedDifference` drops `system:time_start`. The mapped collection is then `filterDate`'d per month → every month is empty → the script exits "Too few cloud-free months" (JS: `latest` null) | Code reading + EE apidoc `ee.Image.normalizedDifference` ("input image properties are not retained"). Not runnable here (no EE) | `return ee.Image(img.normalizedDifference(["B8","B4"]).rename("ndvi").updateMask(clear).updateMask(palm_mask).copyProperties(img, ["system:time_start"]))`; the same in JS. Or filter by date before `.map(ndvi)`. Coach: verify once with Option B before Option A |
| P5-M-1 | **major (blocks the key)** | Software | `nlp.py:534–555` (`_structural_p4`), `:385–437` (`_fact_checks`), `:558` (`guard`) | Allowed numbers and words can be put in the wrong slots. 0-suspect tile → "5 Ganoderma suspects"; unripe → "is ready; re-check not needed"; re-check unit swaps (days↔rounds); reading/threshold swap when the number comes before the name; estate crew/bunch and ID role swaps | `python tests/p5_guard_adv5.py 03_software/src` → rows 1, 5, 12–16, 19, 20, 23, 34 | (1) **Number–noun binding:** a number directly before/after `suspect(s)` must equal `suspects`; before `palm(s)` = `palm_count`; `crew of N` = `crew`; `N bunches` = `bunches_at_risk`; `N day(s)` / `N round(s)` must appear with the same unit in the advice; for readings also check `N% moisture`, `N ppm TDS`, `pH N` (number before the name), and that `%`/`ppm` match the reading's unit. (2) **Ripeness:** for unripe/underripe, `ready` only right after `not`/`nearly`; reject `not needed`/`no need` near re-check. (3) Add my 47 + 13 cases to `test_nlp.py` |
| P5-m-1 | minor | Software | `nlp.py:449–452` (`_DIR_WORDS`), `:446` (SAFE_WORDS) | Direction words allowed by `<`/`>` are reused for other things: "Confidence is low", "Irrigate … less"; ok facts "no readings within thresholds"; roles swapped "A person disagrees … the model should check"; estate IDs swapped between crew and satellite | `p5_guard_adv5.py` rows 2–4, 18, 24, 28 | Allow `low/less/below/under/high/above` only right before/after a reading name, a number or "threshold"/"baseline"; for ok facts reject `no` unless followed by `action`; estate: bind each ID to its role phrase (crew/short ↔ `blocks_short_of_crew`, satellite/flag ↔ `ndvi_flagged_blocks`) as `_estate_pairs_ok` already does for actions |
| P5-m-2 | minor | Software | `nlp.py:558–566` (`guard`) | Format characters (Unicode category Cf, e.g. U+200B, U+200D, U+2060, U+FEFF) are neither stripped nor rejected. A ZW-only reply passes on ok facts (blank summary with the AI chip), and "DEMO-A​2" displays as DEMO-A2 | `p5_guard_adv5.py` rows 8, 47 | Reject any Cf character (or strip them, then re-run the empty check) before the other checks |
| P5-m-3 | minor | Software | `main.py:565`; `static/app.js:533` | M5 card method / chart title say "z-score against the estate"; the script computes z against the block's own history | Read `ndvi_estate.py:117–118` vs the card text | "Per-block z-score against the block's own NDVI history"; chart title "lower = less green than this block's own history" |
| P5-m-4 | minor | Software | `deploy/DEPLOY_AZURE.md` §5; `gee/RUN_EARTH_ENGINE.md:50` | No doc says to run the EE step **before** `make_package.sh`, or to rebuild + redeploy after it, so Azure stays SIMULATED. "or just reload the dashboard" is wrong: `analytics._load` is `lru_cache`d | §5; `analytics.py:19` | DEPLOY_AZURE §5: "If you have run the Earth Engine step, check `src/static/precomputed/satellite.json` exists before `make_package.sh`; after a later EE run, build and deploy again." RUN_EARTH_ENGINE §5: "Restart the backend (reloading the page is not enough)" + "On Azure: rebuild and redeploy the zip (DEPLOY_AZURE §5)" |
| P5-m-5 | minor | Software | `gee/ndvi_estate.py:72`; `ndvi_estate_codeeditor.js:6`; RUN_EARTH_ENGINE intro | `BIOPAMA/GlobalOilPalm/v1` is marked deprecated in the EE catalogue (superseded by `v1_2`). It still loads, but it may be removed | EE catalogue page `BIOPAMA_GlobalOilPalm_v1` | Switch to `BIOPAMA/GlobalOilPalm/v1_2` after checking its band/class values in the Code Editor (Option B), or keep v1 and note the deprecation |

Observations (no action needed):
- Over-reject of "lower **than**": falls back to the template. Adding `than` to SAFE_WORDS is harmless.
- HTML/markdown in a reply passes the guard but is rendered with `textContent`/`esc()` (`app.js:208, 211, 616`), so it is not an XSS path.
- Cloud Score+ `cs` vs the catalogue example's `cs_cdf`: both are valid.

## 7. Verdicts

**(a) Azure deploy ready: YES.**
- 0 blockers on the app.
- pytest 342 + 1 opt-in skip; smoke passed.
- All P4 minors are fixed. P4-m-4 means a beginner now meets the required settings block under §4.
- Empty env values are safe; cloud mode fails closed.
- `/meta` and `/models` agree on PROVISIONAL.
- The P4 zip / cloud-mode / §6a results still apply (no deploy-path code changed apart from `config.env`).
- One condition: if the EE step is done first, rebuild the zip after it (P5-m-4).

**(b) Safe to add `SAWIT_LLM_API_KEY` (Grafilab, `gemini/gemini-3.6-flash`) now: NO, not without a ruling.**
- The client and transport are ready: 39/39, and the key is the only setting left.
- The allowlist blocks every *new*-content attack (28/28 in those categories).
- But fact tokens put in the wrong slots still pass (P5-M-1). That includes a 0-suspect drone tile summarised as "5 Ganoderma suspects" and an unripe bunch called "ready". These are reversals that 05 §3.1 says are rejected.
- Either Software adds number–noun binding + the ripeness "ready" rule (small; re-run `p5_guard_adv5.py`), or the Lead explicitly accepts the residual risk for the demo. The template fallback and the chip stay honest either way.

**(c) Earth Engine run ready for the software coach: NO, until P5-B-1 is fixed** (one line in the .py and one in the .js). After the fix, the output → app path is verified: schema, REAL DATA switch, flagged blocks, PNG, zip. What the stakeholder must supply on their own laptop:
1. An Earth Engine Cloud **project ID**, registered for noncommercial EE (`EE_PROJECT`).
2. The Google account that owns it, for `earthengine authenticate` (the token stays in `~/.config/earthengine/`, outside the repo).
3. A network that reaches Google; `pip install earthengine-api` in the project venv.
4. Optionally `--lon/--lat` for a spot that is mostly oil palm.

Afterwards:
1. Restart the local backend.
2. Commit `satellite.json` + `satellite_ndvi.png` (no secrets in either).
3. Run `make_package.sh` and redeploy if Azure is already live.

Next pass is triggered by: the P5-B-1 / P5-M-1 fixes (re-run `p5_gee_static.py`, `p5_guard_adv5.py` and the P3/P4 guard scripts), then the stakeholder's first real `grafilab_check.py` output and the real `satellite.json` (re-run `p5_gee_static.py`'s readers on it).
