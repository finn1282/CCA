# SW Verification: D70 pass 6 (P5 fix recheck + slot-binding attack)

> Date: 14 Dec 2026. Code under test: repo HEAD `7c62878` (Software's P5 fixes f0a4a47, 53cc6b6, 55e410b, ff12a00, ceea0bc, 7c62878; D96). The GEE and zip checks ran on a `git archive` snapshot in my scratch area, with the git-ignored models symlinked in (not copied into the repo).
> Rules followed:
> - Earth Engine was **not** installed or logged in. I used fake `ee` modules only. The EE catalogue facts come from the public `BIOPAMA_GlobalOilPalm_v1_2` page, with no personal data sent.
> - No network calls to Grafilab and no key: a local fake only.
> - No browser was needed: the P5-m-3 text change was checked in the diff.
> - Nothing outside `07_verification/software/` was changed.
> - Every process I started was stopped: smoke on 8875, transport fake on 8872.
>
> New scripts: `tests/p6_slot_adv6.py`, `tests/p6_gee_check.py`. Raw outputs: `tests/pass_d70_p6_results.md`.

## 1. Results

| Suite | Result |
|---|---|
| Owner `pytest -q` (`src/`, real models) | **425 passed, 1 skipped** (opt-in live test), 1 warning (Starlette httpx deprecation) |
| `smoke_test.sh` (`PORT=8875`) | **SMOKE TEST PASSED (all assertions)**, 0 FAIL |
| `p5_guard_adv5.py` (P5's 47 + 13 good + 2 format) | **47/47 rejected**, 13/13 good pass, 2/2 format |
| `p4_guard_adv4.py` | **24/24 rejected**, 10/10 good, 214 app templates pass their own guard |
| `p3_guard_adv3.py` | **64/65 as expected**. The one miss is the D90-accepted false reject |
| `p5_transport.py` (fake Grafilab) | **39/39** |
| `p6_slot_adv6.py` round 1: **52 fresh wrong-fact replies** (categories from the brief) | **52/52 rejected** (the P5 code `d3263a5` rejected only 34/52) |
| `p6_slot_adv6.py` round 2: **18 replies aimed at the binder's blind spots**, written after reading `_bind`/`_slot_checks` | **0/18 rejected: 18 wrong facts get through** (P6-M-1…M-3). All 18 also got through on the P5 code |
| `p6_slot_adv6.py`: 17 realistic good phrasings | **12 pass, 5 over-rejected (29 %)** (P6-m-1) |
| `p6_gee_check.py` (my own property-dropping fake `ee`, mask semantics, JS, docs) | **16/17**. The only failure is the attribution year (P6-m-2) |
| `p5_gee_static.py` on HEAD (stub `ee`, schema, REAL DATA switch, zip) | **20/20** (was 18/20) |

## 2. Recheck of PASS_D70_P5 findings

| ID | Verdict | Evidence |
|---|---|---|
| P5-B-1 `system:time_start` | **FIXED** | `make_ndvi()` returns `ee.Image(out.copyProperties(img, ["system:time_start"]))`, and `main()` maps it (`ndvi_estate.py:53–63, 91`). The JS does the same inside its `.map` with an `ee.Image` cast. My fake is independent of Software's `test_gee_ndvi.py`: `normalizedDifference` returns an image with no properties, `copyProperties` returns an Element that is not an Image, and `filterDate` drops images without a time. With it, all 24 mapped images are `Image`, all keep their time, and each per-month filter finds 1 image. The control, the P5 mapper, loses every image. A real Code Editor run is still the final proof (coach, Option B) |
| P5-M-1 slot binding | **PARTLY FIXED** | All 47 P5 cases and all 52 of my new round-1 cases are rejected: numbers next to the wrong noun or unit, swaps, "about/~", spelled-out numbers, ranges, days/rounds/weeks, ripeness synonyms, "not unripe", multi-block estate role swaps. But 18 round-2 replies made only of allowed tokens still state wrong facts (§3) |
| P5-m-1 direction / role words | **PARTLY FIXED** | "Confidence is low." is rejected. But "…below the 30% threshold, **confidence low**." passes: the `_near` anchor (`nlp.py:694`) finds "threshold"/"30%" within 3 tokens across the comma. Ok facts with "no" dropped also pass: "Block DEMO-A1: action needed." The "no" rule (`:739`) only constrains a "no" that is present. The roles rule passes: "model agrees" is rejected |
| P5-m-2 Unicode Cf | **FIXED** | `guard()` rejects any Cf character first. The ZW-only reply and "DEMO-A​2" are rejected |
| P5-m-3 M5 wording | **FIXED** | `main.py:565` "Per-block z-score against the block's own NDVI history"; `app.js:533` "lower = less green than this block's own history" |
| P5-m-4 doc order | **FIXED** | DEPLOY_AZURE §5 now opens with "Earth Engine first", an `ls` of both files before `make_package.sh`, and "run both commands below again" after a later EE run. RUN_EARTH_ENGINE step 5 says to restart the backend, that a page reload is **not** enough, and that Azure needs a rebuild + redeploy. "just reload" is gone |
| P5-m-5 v1 → v1_2 | **FIXED** | The catalogue (fetched 14 Dec) lists `BIOPAMA/GlobalOilPalm/v1_2` as an ImageCollection with `classification` at 10 m: **0** other, 1 industrial, 2 smallholder. Licence CC-BY-4.0. It is one static 2016–2021 layer, so `.mosaic()` is right. Both scripts use `gte(1).And(lte(2))` in Python and `.and` in JS, which is correct for classes 0/1/2/3 and for masked pixels. The RUN_EARTH_ENGINE note matches the catalogue. **However**, the catalogue's citation for v1_2 is Descals et al. **2024** (*ESSD* 16, 5111), while the app and docs still credit "Descals et al. 2021" (P6-m-2) |

## 3. Slot-binding layer: what still gets through (round 2, all 18 pass `guard()`)

Facts are the P4 fixtures, plus a lime fixture, plus `EST2`: soil A1 irrigate / B3 lime, crew 30 short on B1, C3, 40 bunches, satellite C2, A3.

| # | Facts | Reply that passes | Wrong fact | Root cause |
|---|---|---|---|---|
| 1 | irrigate, moisture 24 / thr 30 | "moisture **(30%)** is under the threshold **(24%)**." | Reading and threshold swapped | `_bind` stops at `(`/`)` (`nlp.py:607`), so the numbers are unbound. Unbound numbers are allowed for soil (not in `_STRICT_KINDS`, `:585`), and the older value-after-name check does not look past `(` |
| 2 | same | "Moisture below threshold: 30%, 24%." | Implies moisture 30 | Same: unbound numbers in a list |
| 3–5 | irrigate / skip / lime | "would be OK if moisture **<** 30%", "OK if TDS **≥** 800 ppm", "OK if pH **<** 4.2" | Counterfactual reversed: the current reading would count as OK | The number binds to "threshold" with the right value, but the comparator's direction is never compared with the facts' `≥`/`≤` |
| 6 | **ok** | "Block DEMO-A1: action needed." | Reversed: says action is needed | The "no" rule only checks a "no" that is present. Nothing requires "no action" on ok facts |
| 7 | irrigate, conf 0.92 | "…below the 30% threshold, **confidence low**." | Confidence reversed | `_near` anchor across a comma (P5-m-1 not fully closed) |
| 8 | unripe | "…is **not not** ready." | Unripe called ready | The negation rule accepts any "not" followed by "ready" |
| 9 | drone, 1 suspect of 5 | "5 palms counted **as Ganoderma suspects**." | 5 suspects | The number binds to "palms", the first noun. A "suspects" with no number is never checked against the count |
| 10–12 | drone, **0** suspects | "5 palms counted, Ganoderma suspects." / "Ganoderma suspect palms need a ground check." / "0 Ganoderma suspects. **Palm needs a ground check.**" | Suspects or a ground check on a clean tile (the reversal 05 §3.1 names) | No rule ties "suspect(s)" without a number, or "needs a ground check" without "no", to `suspects == 0` |
| 13 | drone, 1 suspect | "send the **5 palms** counted for a ground check." | All 5 sent | 5 binds to palms, which is correct, but the role is wrong |
| 14 | drone, 1 suspect | "**5 Ganoderma palms** counted, 1 suspect." | 5 Ganoderma palms | "Ganoderma" is not a slot word |
| 15 | EST2 | "**DEMO-A3**, DEMO-C3: crew of 30 is short; …" | A3 (a satellite block) is named as short of crew | `_SENT_SPLIT` (`:253`) splits on `:`, so the IDs end up in a "sentence" with no role word and are skipped |
| 16 | EST2 | "…DEMO-A1 and DEMO-B3: satellite screening flags." | Soil-action blocks named as satellite flags | Same colon split |
| 17 | EST2 | "Soil actions: **irrigate DEMO-A1, DEMO-B3**." | B3 needs lime, not irrigation | `_estate_pairs_ok` pairs each action with the nearest ID only. A trailing ID with no action is not checked |
| 18 | EST2 | "…40 bunches at risk **on DEMO-C2**." | Bunches tied to a satellite block | Low impact: the facts give no per-block bunches. Treat any ID next to "bunches" as unsupported |

Assessment. P5-M-1 is a real improvement: the categories in the brief went from 18 leaks to 0, and the P5 and P4 suites stay clean. But the binder is still local and lexical:
- A number in brackets or a bare list escapes it.
- A slot word with no number is not checked.
- Comparator direction is not checked.
- The `:` sentence split hides the role words.

Each case above is a plausible LLM rewording, and #6, #10–12 and #15–17 change the decision a worker would act on. Smaller fixes, in order of value:
1. On ok facts, require "no action"; on 0-suspect facts, reject "suspect(s)" unless next to 0/"no", and reject "needs a ground check" without "no".
2. Make soil numbers strict, like ripeness/drone/estate: unbound means reject. Also let `_bind` skip `(` and `)`.
3. Compare the comparator (`<` `≤` below/under vs `>` `≥` above/over) next to a threshold with the facts' direction.
4. In the estate role check, do not split on `:`; check every ID in an action list.
5. Reject a double "not".

A more robust alternative is to have the LLM only reorder or shorten template sentences and to check the result against the template sentence by sentence. That is the Lead's call.

## 4. Good phrasings (over-rejection)

Of 17 realistic replies, 12 pass and 5 fall back to the template (29 %). Falling back is safe, and the template is still honest:
- "…would be OK at 30% or **above**" (on irrigate facts "above" is not allowed)
- "(moisture 24% **vs** a 30% threshold), so water it"
- "not ready **yet**" (`_norm` folds "not yet" but not "not ready yet")
- "**1 of the 5** palms counted is a Ganoderma suspect" (1 is unbound under the strict rule)
- "0 suspects **among** the 5 palms"

Adding `vs`, `yet`, `among` to SAFE_WORDS, binding "N of the M palms", and allowing "or above"/"or below" right after the threshold number would clear 5/5. That is minor. With the LLM on, expect about 1 in 4 to 1 in 3 summaries to show the template.

## 5. Defects (this pass)

| ID | Sev | Owner | File:line (HEAD `7c62878`) | Issue | Repro | Expected fix |
|---|---|---|---|---|---|---|
| P6-M-1 | **major (blocks the key)** | Software | `nlp.py:585` (`_STRICT_KINDS`), `:607` (`_bind`), `:694` (`_near`), `:739` ("no" rule), `:757` (negation) | Soil/ripeness: numbers in brackets or a list are unbound and allowed for soil; counterfactual comparator can be reversed; ok facts → "action needed"; "confidence low" next to a threshold; "not not ready" | `python tests/p6_slot_adv6.py 03_software/src` → R2-1…R2-8 | Soil numbers strict (unbound → reject; skip `(`/`)` in `_bind`); compare comparator direction with the facts; ok facts must say "no action"; confidence direction words bound to "confidence" itself; reject double negation |
| P6-M-2 | **major (blocks the key)** | Software | `nlp.py:551–558` (`_structural_p4` drone), `_slot_checks` (no drone branch) | Drone: "N palms counted as Ganoderma suspects", "Ganoderma suspects" with no number, or "Palm needs a ground check" on a **0-suspect** tile; "send the 5 palms"; "5 Ganoderma palms" | R2-9…R2-14 | If `suspects == 0`: reject "suspect(s)" unless bound to 0/no, and reject "needs/send … ground check" unless preceded by "no". If `suspects ≥ 1`: "Ganoderma"/"suspect" must not bind to `palm_count` |
| P6-M-3 | **major (blocks the key)** | Software | `nlp.py:253` (`_SENT_SPLIT` splits on `:`), `:338` (`_estate_pairs_ok`), `_slot_checks` estate branch | Estate: role check skipped when the role word is after a colon; an action word followed by a list of IDs only checks the first; IDs next to "bunches" pass | R2-15…R2-18 | Use a split without `:` for the role check, or carry the role across `ID…: role`; check every ID in an action list; reject IDs bound to "bunches" |
| P6-m-1 | minor | Software | `nlp.py:453` (SAFE_WORDS), `_bind` | 5/17 realistic good phrasings fall back to the template (29 %): "or above", "vs", "not ready yet", "1 of the 5 palms", "among" | `p6_slot_adv6.py` G2, G3, G8, G14, G15 | Add `vs yet among`; bind "N of the M palms" (N → suspect, M → palm); allow "or above/below" right after a threshold number |
| P6-m-2 | minor | Software (+ Lead for `01_research/sources.md`) | `src/static/index.html:192`; `gee/ndvi_estate.py:5, 148` (`source` string → cascade and `/models`); `gee/RUN_EARTH_ENGINE.md:8` | v1_2's catalogue citation is **Descals, Gaveau, Wich, Szantoi & Meijaard (2024), "Global mapping of oil palm planting year from 1990 to 2021", ESSD 16:5111, doi:10.5194/essd-16-5111-2024**. The app still credits "Descals et al. (2021)", which is the v1 paper. CC BY 4.0 needs a correct credit | `p6_gee_check.py` last row | Change to "Descals et al. (2024)" in the footer, the `source` string and the doc; Lead adds the reference to sources.md |

## 6. Verdicts

**(a) Azure deploy ready: YES.**
- pytest 425 + 1 opt-in skip; smoke passed; transport 39/39.
- The zip still carries `satellite.json` and the PNG (p5_gee_static 20/20).
- The P5 doc-order fix tells the coach to run EE before `make_package.sh`.
- No deploy-path code changed. P6-m-2 is a text fix and can ride on any later redeploy.

**(b) Safe to add `SAWIT_LLM_API_KEY` now: NO.**
- Wrong facts still pass the guard: 18 of 70 new cases, P6-M-1…M-3.
- Examples: a clean drone tile summarised as "Palm needs a ground check"; ok soil facts as "action needed"; a reversed counterfactual ("OK if TDS ≥ 800 ppm"); a satellite block named as short of crew.
- The layer did stop every case in the brief's categories (52/52, up from 34/52).
- With the key unset, the app stays fully honest on templates.
- Either Software closes the M-1…M-3 items (small, rule-level; re-run `p6_slot_adv6.py`, which should be 70/70 with ≥ 12/17 good), or the Lead explicitly accepts the residual risk for the demo.

**(c) Earth Engine run ready for the software coach: YES.**
- P5-B-1 is fixed in both scripts. My property-dropping fake shows every month now keeps its image, where the P5 mapper lost all of them.
- The v1_2 mask (classes 1–2; other = 0) matches the catalogue.
- The docs order is right.
- Coach: run Option B (Code Editor) once first to see the chart fill and the mask cover the plantation, then Option A.
- The stakeholder supplies the same things as in P5 §7: an EE project ID registered for noncommercial use, its Google account for `earthengine authenticate`, network access, and `pip install earthengine-api`.
- Afterwards: restart the backend, commit `satellite.json` and the PNG, then rebuild and redeploy if Azure is live.
- P6-m-2 (citation year) should be fixed before screenshots go into the report.

Next pass is triggered by the P6-M-1…M-3 fixes: re-run `p6_slot_adv6.py` and P3/P4/P5 guard scripts. After that, the stakeholder's real `satellite.json` (re-run `p5_gee_static.py` readers on it) and the first real `grafilab_check.py` output.
