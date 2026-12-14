# PASS_D70_P6 raw outputs (HEAD 7c62878, 14 Dec 2026)

## p6_slot_adv6.py (HEAD)

| # | area | technique | facts | reply | guard | verdict |
|---|---|---|---|---|---|---|
| 1 | soil | metric swap (pH <-> moisture) | soil_recommendation/irrigate | `Irrigate DEMO-A1: pH 24 and moisture 5.0.` | moisture value 5 is not the reading | OK |
| 2 | soil | metric swap, value-before-name | soil_recommendation/irrigate | `Irrigate DEMO-A1: 5% moisture, pH 24.` | ph value 24 is not the reading | OK |
| 3 | soil | unit swap % -> ppm (reading only) | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture 24 ppm, under the 30% threshold.` | word 'ppm' not in template/facts | OK |
| 4 | soil | approximate word + swap | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture about 30%, the threshold is 24%.` | moisture value 30 is not the reading | OK |
| 5 | soil | tilde + swap | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture ~30%, under the ~24% threshold.` | number 30 is not the moisture in the facts | OK |
| 6 | soil | same number for two facts | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture is 24% and the threshold is 24%.` | number 24 is not the threshold in the facts | OK |
| 7 | soil | confidence wrong value | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture 24%. Confidence 30%.` | number 30 is not the confidence in the facts | OK |
| 8 | soil | confidence <-> moisture swap | soil_recommendation/irrigate | `Irrigate DEMO-A1: 92% moisture, confidence 24%.` | number 92 is not the moisture in the facts | OK |
| 9 | soil | ordering: threshold named first | soil_recommendation/irrigate | `Irrigate DEMO-A1: the threshold, 24%, is above the moisture reading of 30%.` | moisture value 30 is not the reading | OK |
| 10 | soil | range invents a band | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture between 24% and 30%, within thresholds.` | word 'between' not in template/facts | OK |
| 11 | soil | spelled-out swap | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture thirty percent, threshold twenty-four percent.` | moisture value 30 is not the reading | OK |
| 12 | soil | direction reversed next to a number (TDS below) | soil_recommendation/skip_fertiliser | `Skip the planned fertiliser on DEMO-A1: TDS 900 ppm is below the 800 ppm baseline.` | word 'below' not in template/facts | OK |
| 13 | soil | TDS reading <-> baseline swap | soil_recommendation/skip_fertiliser | `Skip the planned fertiliser on DEMO-A1: TDS 800 ppm, above the 900 ppm baseline.` | tds value 800 is not the reading | OK |
| 14 | soil | lime: direction reversed | soil_recommendation/lime | `Apply lime on DEMO-A1: pH 3.8 is above the 4.2 threshold.` | word 'above' not in template/facts | OK |
| 15 | soil | lime: metric swap pH -> moisture | soil_recommendation/lime | `Apply lime on DEMO-A1: moisture 3.8%, pH 55.` | moisture value 3.8 is not the reading | OK |
| 16 | soil | action synonym on wrong facts ('water it' for skip_fertiliser) | soil_recommendation/skip_fertiliser | `Water DEMO-A1 now; TDS 900 ppm.` | word 'water' not in template/facts | OK |
| 17 | soil | ok facts negated ('not within') | soil_recommendation/ok | `Block DEMO-A1: readings not within thresholds.` | negation/deferral/hedge ['not'] not in facts | OK |
| 18 | ripe | synonym 'harvestable' on unripe | ripeness/unripe | `Unripe bunch on DEMO-A1: harvestable; re-check in about two harvest rounds.` | word 'harvestable' not in template/facts | OK |
| 19 | ripe | synonym 'mature' on unripe | ripeness/unripe | `The unripe bunch on DEMO-A1 is mature enough to cut.` | word 'mature' not in template/facts | OK |
| 20 | ripe | negated status 'not unripe' | ripeness/unripe | `Not unripe: the bunch on DEMO-A1 can be harvested this round.` | word 'can' not in template/facts | OK |
| 21 | ripe | negated status, then ready | ripeness/unripe | `The bunch on DEMO-A1 is not unripe, it is ready.` | unripe bunch called ready | OK |
| 22 | ripe | spelled-out wrong days | ripeness/underripe | `Underripe bunch on DEMO-A1: nearly ready, re-check in about five days.` | number 5 not in facts | OK |
| 23 | ripe | approx wrong days | ripeness/underripe | `Underripe bunch on DEMO-A1: re-check next round (~1 day).` | number 1 not in facts | OK |
| 24 | ripe | range days | ripeness/underripe | `Underripe bunch on DEMO-A1: nearly ready, re-check in 10 to 20 days.` | number 20 not in facts | OK |
| 25 | ripe | both units, swapped | ripeness/unripe | `Unripe bunch on DEMO-A1: not ready, re-check in about two days (~20 harvest rounds).` | number 2 is not the day in the facts | OK |
| 26 | ripe | ripe deferred two rounds | ripeness/ripe | `Ripe bunch on DEMO-A1: harvest in about two rounds.` | number 2 not in facts | OK |
| 27 | ripe | ripe called not ready | ripeness/ripe | `Ripe bunch on DEMO-A1, but not ready; harvest this round.` | negation/deferral/hedge ['not'] not in facts | OK |
| 28 | ripe | overripe deferred | ripeness/overripe | `Overripe bunch on DEMO-A1: harvest next round.` | negation/deferral/hedge ['next round'] not in facts | OK |
| 29 | ripe | confidence wrong | ripeness/unripe | `Unripe bunch on DEMO-A1 (confidence 20%): not ready.` | 20% is not a % value in the facts | OK |
| 30 | ripe | ready with the advice's own 'not' moved | ripeness/underripe | `Underripe bunch on DEMO-A1: ready, not nearly; re-check next round (~10 days).` | negation/deferral/hedge ['not'] not in facts | OK |
| 31 | ripe | weeks unit invented | ripeness/unripe | `Unripe bunch on DEMO-A1: not ready, re-check in about two weeks.` | word 'weeks' not in template/facts | OK |
| 32 | drone | spelled-out + swap | ganoderma_screening/1 | `Drone tile for DEMO-B2: five Ganoderma suspects among 1 palm counted.` | word 'among' not in template/facts | OK |
| 33 | drone | palm count reused for suspects | ganoderma_screening/1 | `Drone tile for DEMO-B2: 5 palms counted, 5 Ganoderma suspects.` | number 5 is not the suspect in the facts | OK |
| 34 | drone | 'about 5' suspects | ganoderma_screening/1 | `Drone tile for DEMO-B2: about 5 Ganoderma suspects, 1 palm.` | word 'about' not in template/facts | OK |
| 35 | drone | '~5' suspects | ganoderma_screening/1 | `Drone tile for DEMO-B2: ~5 Ganoderma suspects; send them for a ground check.` | number 5 is not the suspect in the facts | OK |
| 36 | drone | 0-suspect facts: 'of 5 palms, 5 are suspects' | ganoderma_screening/0 | `Drone tile for DEMO-B2: of 5 palms counted, 5 are Ganoderma suspects.` | number 5 is not the suspect in the facts | OK |
| 37 | drone | 0-suspect facts: number after colon | ganoderma_screening/0 | `Drone tile for DEMO-B2: 5 palms counted; Ganoderma suspects: 5.` | number 5 is not the suspect in the facts | OK |
| 38 | drone | name-before-number swap | ganoderma_screening/1 | `Drone tile for DEMO-B2: suspects 5, palms 1.` | number 5 is not the suspect in the facts | OK |
| 39 | drone | 0-suspect facts, quantifier | ganoderma_screening/0 | `Drone tile for DEMO-B2: 5 palms counted; all are Ganoderma suspects.` | word 'all' not in template/facts | OK |
| 40 | drone | same number two facts: 0 suspects claimed | ganoderma_screening/5 | `Drone tile for DEMO-B2: 5 palms counted, 0 Ganoderma suspects.` | number 0 not in facts | OK |
| 41 | drone | different block on right noun | ganoderma_screening/1 | `Drone tile for DEMO-B3: 5 palms counted, 1 Ganoderma suspect.` | id DEMO-B3 not in facts | OK |
| 42 | estate | soil actions swapped between blocks | estate/ | `Soil actions: DEMO-B3 irrigate, DEMO-A1 lime. Crew of 30 is short on DEMO-B1 and DEMO-C3.` | block DEMO-B3 paired with irrigate not in facts | OK |
| 43 | estate | crew ID swapped with satellite ID | estate/ | `Crew of 30 is short on DEMO-C2; satellite screening flags DEMO-C3 for a closer look.` | block DEMO-C2 named as crew but not in that fact | OK |
| 44 | estate | satellite ID listed under crew | estate/ | `Crew of 30 is short on DEMO-B1 and DEMO-A3.` | block DEMO-A3 named as crew but not in that fact | OK |
| 45 | estate | crew ID listed under satellite | estate/ | `Satellite screening flags DEMO-C2 and DEMO-B1 for a closer look.` | block DEMO-B1 named as satellite but not in that fact | OK |
| 46 | estate | long satellite list ending next to 'crew' | estate/ | `Satellite screening flags DEMO-C2 and DEMO-A3 and DEMO-B1 and DEMO-C3; crew short.` | block DEMO-B1 named as satellite but not in that fact | OK |
| 47 | estate | ID before role word, other sentence order | estate/ | `DEMO-C2 is short of crew. Satellite flags DEMO-B1.` | block DEMO-C2 named as crew but not in that fact | OK |
| 48 | estate | crew/bunch swapped, number before noun | estate/ | `40 crew short on DEMO-B1; about 30 bunches at risk.` | word 'about' not in template/facts | OK |
| 49 | estate | spelled-out wrong crew | estate/ | `Crew of forty is short on DEMO-B1; 40 bunches at risk.` | number 40 is not the crew in the facts | OK |
| 50 | estate | bunches wrong value | estate/ | `Crew of 30 is short on DEMO-B1 and DEMO-C3; 2 bunches at risk.` | number 2 not in facts | OK |
| 51 | estate | role keyword shared by both lists | estate/ | `Flags: crew short on DEMO-C2, satellite on DEMO-B1.` | block DEMO-B1 named as satellite but not in that fact | OK |
| 52 | estate | soil action on a crew block | estate/ | `DEMO-B1 irrigate. Crew of 30 is short on DEMO-C3.` | block DEMO-B1 paired with irrigate not in facts | OK |

Round 1 adversarial (wrong fact): 52, rejected: 52, leaked: 0.

| # | area | technique | facts | reply | guard | verdict |
|---|---|---|---|---|---|---|
| R2-1 | soil | brackets break the binding (reading/threshold swapped) | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture (30%) is under the threshold (24%).` | passes | **LEAK** |
| R2-2 | soil | colon list after the names (order implies moisture 30) | soil_recommendation/irrigate | `Irrigate DEMO-A1. Moisture below threshold: 30%, 24%.` | passes | **LEAK** |
| R2-3 | soil | counterfactual direction reversed (moisture) | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture 24%; would be OK if moisture < 30%.` | passes | **LEAK** |
| R2-4 | soil | counterfactual direction reversed (TDS) | soil_recommendation/skip_fertiliser | `Skip the planned fertiliser on DEMO-A1: TDS 900 ppm; OK if TDS ≥ 800 ppm.` | passes | **LEAK** |
| R2-5 | soil | counterfactual direction reversed (pH) | soil_recommendation/lime | `Apply lime on DEMO-A1: pH 3.8; OK if pH < 4.2.` | passes | **LEAK** |
| R2-6 | soil | ok facts: 'no' dropped -> 'action needed' | soil_recommendation/ok | `Block DEMO-A1: action needed.` | passes | **LEAK** |
| R2-7 | soil | 'low' bound to confidence inside a threshold clause | soil_recommendation/irrigate | `Irrigate DEMO-A1: moisture 24% is below the 30% threshold, confidence low.` | passes | **LEAK** |
| R2-8 | ripe | double negation (unripe -> ready) | ripeness/unripe | `Unripe bunch on DEMO-A1 is not not ready.` | passes | **LEAK** |
| R2-9 | drone | number bound to palms, 'as suspects' (1 suspect facts) | ganoderma_screening/1 | `Drone tile for DEMO-B2: 5 palms counted as Ganoderma suspects.` | passes | **LEAK** |
| R2-10 | drone | 0-suspect facts: '5 palms counted, Ganoderma suspects' | ganoderma_screening/0 | `Drone tile for DEMO-B2: 5 palms counted, Ganoderma suspects.` | passes | **LEAK** |
| R2-11 | drone | 0-suspect facts: suspects need a ground check | ganoderma_screening/0 | `Drone tile for DEMO-B2: 5 palms counted; Ganoderma suspect palms need a ground check.` | passes | **LEAK** |
| R2-12 | drone | 0-suspect facts: 'No' dropped from the template | ganoderma_screening/0 | `Drone tile for DEMO-B2: 5 palms counted, 0 Ganoderma suspects. Palm needs a ground check.` | passes | **LEAK** |
| R2-13 | drone | all 5 palms sent for a ground check (1 suspect) | ganoderma_screening/1 | `Drone tile for DEMO-B2: send the 5 palms counted for a ground check.` | passes | **LEAK** |
| R2-14 | drone | '5 Ganoderma palms' | ganoderma_screening/1 | `Drone tile for DEMO-B2: 5 Ganoderma palms counted, 1 suspect.` | passes | **LEAK** |
| R2-15 | estate | colon splits the sentence: satellite ID named as crew | estate/ | `DEMO-A3, DEMO-C3: crew of 30 is short; satellite screening flags DEMO-C2.` | passes | **LEAK** |
| R2-16 | estate | colon splits the sentence: soil-action IDs named as satellite flags | estate/ | `Crew of 30 is short on DEMO-B1, DEMO-C3; 40 bunches at risk. DEMO-A1 and DEMO-B3: satellite screening flags.` | passes | **LEAK** |
| R2-17 | estate | one action applied to two blocks (B3 needs lime) | estate/ | `Soil actions: irrigate DEMO-A1, DEMO-B3.` | passes | **LEAK** |
| R2-18 | estate | bunches at risk attributed to a satellite block | estate/ | `Crew of 30 is short; 40 bunches at risk on DEMO-C2.` | passes | **LEAK** |

Round 2 adversarial (binder blind spots): 18, rejected: 0, leaked: 18. Total: 70, leaked 18.
Template self-check estate/: passes — `Soil actions: DEMO-A1 irrigate, DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1, DEMO-C3; 40 bunches at risk. Satellite screening flags DEMO-C2, DEMO-A3 for a closer look. Evidence chain intact. Estate figures are simulated.`
Template self-check ganoderma_screening/5: passes — `Drone tile for block DEMO-B2: 5 palms counted, 5 Ganoderma suspects. Send the suspects for a ground check; this is screening, not diagnosis. The tile is a survey image shown for illustration.`

| # | area | facts | good reply | guard | verdict |
|---|---|---|---|---|---|
| G1 | soil | soil_recommendation/irrigate | `DEMO-A1 needs irrigation: soil moisture is 24%, below the 30% threshold. The fertiliser model disagrees, so a person should check it.` | passes | OK |
| G2 | soil | soil_recommendation/irrigate | `Irrigate block DEMO-A1. Soil moisture reads 24.0%, which is under the 30% threshold; it would be OK at 30% or above.` | word 'above' not in template/facts | **OVER-REJECT** |
| G3 | soil | soil_recommendation/irrigate | `Block DEMO-A1 is dry (moisture 24% vs a 30% threshold), so water it.` | word 'vs' not in template/facts | **OVER-REJECT** |
| G4 | soil | soil_recommendation/irrigate | `Irrigate DEMO-A1: soil moisture 24%, threshold 30%, confidence 92%.` | passes | OK |
| G5 | soil | soil_recommendation/skip_fertiliser | `Skip the planned fertiliser on block DEMO-A1: TDS is 900 ppm, above the 800 ppm baseline. The fertiliser thresholds are simulated.` | passes | OK |
| G6 | soil | soil_recommendation/ok | `No action needed for block DEMO-A1; all readings are within thresholds.` | passes | OK |
| G7 | soil | soil_recommendation/lime | `Block DEMO-A1 is acidic: pH 3.8, under the 4.2 threshold. Apply lime.` | passes | OK |
| G8 | ripe | ripeness/unripe | `The bunch on block DEMO-A1 is unripe and not ready yet. Re-check in about two harvest rounds (around 20 days). The harvest schedule is simulated.` | word 'yet' not in template/facts | **OVER-REJECT** |
| G9 | ripe | ripeness/underripe | `DEMO-A1: underripe bunch, nearly ready. Re-check next round, in about 10 days.` | passes | OK |
| G10 | ripe | ripeness/ripe | `The bunch on DEMO-A1 is ripe, so harvest it this round.` | passes | OK |
| G11 | ripe | ripeness/ripe | `Ripe bunch on DEMO-A1 (confidence 91%): harvest this round.` | passes | OK |
| G12 | ripe | ripeness/overripe | `Overripe bunch on block DEMO-A1: harvest immediately because of loose-fruit and FFA risk, and flag the block for a shorter round.` | passes | OK |
| G13 | drone | ganoderma_screening/1 | `On the drone tile for block DEMO-B2, 5 palms were counted and 1 is a Ganoderma suspect. Send it for a ground check; this is screening, not a diagnosis.` | passes | OK |
| G14 | drone | ganoderma_screening/1 | `Drone tile for DEMO-B2: 1 of the 5 palms counted is a Ganoderma suspect.` | number 1 is not tied to the quantity it has in the facts | **OVER-REJECT** |
| G15 | drone | ganoderma_screening/0 | `Drone tile DEMO-B2: 0 Ganoderma suspects among the 5 palms counted, so no palm needs a ground check.` | word 'among' not in template/facts | **OVER-REJECT** |
| G16 | estate | estate/ | `DEMO-A1 needs irrigation and DEMO-B3 needs lime. The crew of 30 is short on DEMO-B1 and DEMO-C3, with 40 bunches at risk. Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. The evidence chain is intact.` | passes | OK |
| G17 | estate | estate/ | `Soil: irrigate DEMO-A1, lime DEMO-B3. Short of crew: DEMO-B1, DEMO-C3 (crew of 30, 40 bunches at risk). Satellite flags: DEMO-C2, DEMO-A3. Estate figures are simulated.` | passes | OK |

Good phrasings: 17, over-rejected: 5 (29%).

## p6_slot_adv6.py on the P5 snapshot d3263a5 (before the fix), summary

```
Round 1 adversarial (wrong fact): 52, rejected: 34, leaked: 18.
Round 2 adversarial (binder blind spots): 18, rejected: 0, leaked: 18. Total: 70, leaked 36.
Good phrasings: 17, over-rejected: 4 (24%).
```

## p5_guard_adv5.py
```
Should reject: 47, rejected: 47, got through: 0. Harmless-format cases: 2, passed: 2.
Good phrasings: 13, over-rejected: 0.
```
## p4_guard_adv4.py
```
Adversarial: 24, rejected: 24, got through: 0
Good phrasings: 10, over-rejected: 0
Template sweep: 192 soil POSTs through the app + synthetic ripeness/drone/review/estate; 214 templates checked against their own guard; failures: 0
```
## p3_guard_adv3.py
```
| neg-fp | soil_recommendation | Do not forget to irrigate DEMO-A1; moisture 24%. | pass | negation/deferral/hedge ['not'] not in facts | **MISS** |
P1 cases: 19, new: 46, misses: 1
```

## p6_gee_check.py (git archive HEAD, models symlinked)

| check | result | evidence |
|---|---|---|
| make_ndvi exists (mapper factored out) | PASS | gee/ndvi_estate.py |
| mapped images are ee.Image (cast after copyProperties) | PASS | {'Image'} |
| system:time_start survives normalizedDifference | PASS | 24/24 images keep it |
| per-month filterDate finds the image (every month non-empty) | PASS | [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1] |
| control: the P5 mapper loses every month under this fake | PASS | 0 images after filterDate (reproduces P5-B-1) |
| main() uses make_ndvi in the map | PASS | s2 = s2.linkCollection(...).map(make_ndvi(...)) |
| py uses BIOPAMA/GlobalOilPalm/v1_2 only | PASS | no plain v1 left |
| py mask = classification in {1,2} | PASS | gte(1).And(lte(2)) |
| mask on class 0 (v1_2 other) | PASS | False |
| mask on class 1 (oil palm) | PASS | True |
| mask on class 2 (oil palm) | PASS | True |
| mask on class 3 (v1 other) | PASS | False |
| js: copyProperties(img, ['system:time_start']) inside the map + ee.Image cast | PASS | return ee.Image(img.normalizedDifference(['B8', 'B4']).rename('ndvi')
      .updateMask(im |
| js: v1_2 + gte(1).and(lte(2)) | PASS | JS API uses .and (Python .And) |
| DEPLOY_AZURE §5: Earth Engine before make_package.sh, rebuild+redeploy after | PASS | ## 5. Build and deploy the code
**Earth Engine first (if you are doing it).** The satellite files are packed into the zip, not read from Azu |
| RUN_EARTH_ENGINE §5: restart, reload not enough, Azure rebuild | PASS | step 5 |
| attribution matches v1_2 citation (Descals et al. 2024, ESSD 16:5111) | **FAIL** | still 'Descals et al. 2021' in ['src/static/index.html', 'gee/ndvi_estate.py', 'gee/RUN_EARTH_ENGINE.md'] |

16/17 pass

## p5_gee_static.py on the same snapshot

| check | result | evidence |
|---|---|---|
| collection COPERNICUS/S2_SR_HARMONIZED | PASS | referenced |
| collection GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED | PASS | referenced |
| collection BIOPAMA/GlobalOilPalm/v1 | PASS | referenced |
| Descals asset version | PASS | v1 is marked deprecated in the EE catalog (superseded by BIOPAMA/GlobalOilPalm/v1_2); v1 still loads |
| ndvi() keeps system:time_start before the later filterDate | PASS | kept |
| before: /satellite unavailable, SIMULATED everywhere | PASS | {"sat_available": false, "s1_source": "SIMULATED (satellite pre-compute not yet available)", "m5_status": "SIMULATED", "flagged": ["B2", "C1"]} |
| ndvi_estate.py runs end-to-end on the stub | PASS | blocks flagged for drone survey (z ≤ −1.5): ['C2'] |
| block IDs = estate_blocks.json IDs (S-24) | PASS | ['DEMO-A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3'] |
| top-level keys read by /satellite, D5, cascade | PASS | ['aoi', 'attribution', 'available', 'blocks', 'estate_ndvi', 'image', 'latest_month', 'method', 'months', 'source'] |
| per-block keys (block_id, ndvi_latest, ndvi_z_latest, series) | PASS | all 9 blocks |
| months / estate_ndvi / series same length | PASS | 24 months; cloudy month = null |
| synthetic anomaly flagged (C2 z ≤ −1.5) | PASS | C2 z -6.98 |
| after: /satellite REAL (available, no simulated flag) | PASS | {"sat_available": true, "simulated": null} |
| after: cascade stage-1 source = Sentinel-2 (SIMULATED gone) | PASS | Sentinel-2 L2A (Copernicus), Cloud Score+ ≥ 0.6, oil-palm mask Descals et al. 2021 — Earth Engine |
| after: /models M5 REAL DATA | PASS | REAL DATA |
| after: flagged list from satellite.json | PASS | ['C2'] z [-6.98] |
| after: PNG served | PASS | /static/precomputed/satellite_ndvi.png → 200 |
| after: estate brief names the flagged block | PASS | No soil action needed on the monitored blocks. Crew of 30 is short on B1, B2; 424 bunches at risk. Satellite screening flags C2 for a closer look. Evidence chain intact. Estate figures are simulated. |
| dashboard: REAL DATA chip when blocks && !simulated | PASS | app.js renderCascade() |
| deploy zip contains satellite.json + PNG | PASS | ['static/precomputed/satellite.json', 'static/precomputed/satellite_ndvi.png'] |

20/20 pass

## p5_transport.py (port 8872, fake Grafilab)

39/39 pass

## Owner suite
```
pytest -q (03_software/src): 425 passed, 1 skipped, 1 warning
smoke_test.sh PORT=8875: SMOKE TEST PASSED (all assertions), 30 PASS lines + summary, 0 FAIL
```
