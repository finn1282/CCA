## D98 tokenised templates (what the LLM gets)

- SOIL: `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` leads={'F2': ['needs']}
  - F1 = `DEMO-A1`
  - F2 = `irrigate`
  - F3 = `Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011])`
  - F4 = `Would be OK if moisture ≥ 30%`
  - F5 = `fertiliser model disagrees, so a person should check it`
  - F6 = `Fertiliser thresholds are simulated`
- SOIL2: `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧.` leads={'F2': ['needs']}
  - F1 = `DEMO-A1`
  - F2 = `irrigate`
  - F3 = `Reasons: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]); Soil pH 3.80 < 4.0 — strongly acidic, apply lime [KANANG2026]`
  - F4 = `Would be OK if moisture ≥ 30% and pH ≥ 4.2`
- SOILS: `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` leads={'F2': ['needs']}
  - F1 = `DEMO-A1`
  - F2 = `irrigate`
  - F3 = `Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011])`
  - F4 = `Would be OK if moisture ≥ 30%`
  - F5 = `Fertiliser thresholds are simulated`
- SOILAP: `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧.` leads={}
  - F1 = `DEMO-A1`
  - F2 = `irrigate (reviewed: a person approved this)`
  - F3 = `Reasons: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]); Soil pH 3.80 < 4.0 — strongly acidic, apply lime [KANANG2026]`
  - F4 = `Would be OK if moisture ≥ 30% and pH ≥ 4.2`
- OK: `Block ⟦F1⟧: ⟦F2⟧.` leads={}
  - F1 = `DEMO-A1`
  - F2 = `no action needed`
- OKR: `Block ⟦F1⟧: ⟦F2⟧.` leads={}
  - F1 = `DEMO-A1`
  - F2 = `no action needed (reviewed: a person overrode this to irrigate)`
- CAL: `Block ⟦F1⟧: ⟦F2⟧.` leads={}
  - F1 = `DEMO-A1`
  - F2 = `calibrate`
- UNRIPE: `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` leads={'F2': ['graded']}
  - F1 = `DEMO-A1`
  - F2 = `unripe`
  - F3 = `Not ready — re-check in about two harvest rounds (~20 days)`
  - F4 = `Low confidence, send to a grader`
  - F5 = `harvest schedule is simulated`
- OVER: `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` leads={'F2': ['graded']}
  - F1 = `DEMO-A1`
  - F2 = `overripe`
  - F3 = `Harvest immediately — loose-fruit and FFA risk; flag block for a shorter round`
  - F4 = `Low confidence, send to a grader`
  - F5 = `harvest schedule is simulated`
- UNRIPER: `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` leads={'F2': ['graded']}
  - F1 = `DEMO-A1`
  - F2 = `unripe (reviewed: a person overrode this to ripe)`
  - F3 = `Not ready — re-check in about two harvest rounds (~20 days)`
  - F4 = `harvest schedule is simulated`
- D1: `Drone tile for block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` leads={}
  - F1 = `DEMO-B2`
  - F2 = `5 palms counted, 1 Ganoderma suspect: send it for a ground check`
  - F3 = `This is screening, not diagnosis`
  - F4 = `tile is a survey image shown for illustration`
- D0: `Drone tile for block ⟦F1⟧: ⟦F2⟧. The ⟦F3⟧.` leads={}
  - F1 = `DEMO-B2`
  - F2 = `5 palms counted, 0 Ganoderma suspects, so no palm needs a ground check from this tile`
  - F3 = `tile is a survey image shown for illustration`
- DDIS: `Drone tile for block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` leads={}
  - F1 = `DEMO-B2`
  - F2 = `5 palms counted, 1 Ganoderma suspect: send it for a ground check (reviewed: a person overrode this to dismiss)`
  - F3 = `This is screening, not diagnosis`
  - F4 = `tile is a survey image shown for illustration`
- REV: `Block ⟦F1⟧: ⟦F2⟧.` leads={}
  - F1 = `DEMO-A1`
  - F2 = `a person overrode the irrigate result, changing it to drain`
- EST: `⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` leads={}
  - F1 = `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime`
  - F2 = `Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk)`
  - F3 = `Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look`
  - F4 = `Evidence chain intact (12 records)`
  - F5 = `Estate figures are simulated`
- EST0: `⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` leads={}
  - F1 = `No soil action needed on the monitored blocks`
  - F2 = `Crew of 30 covers all ripe bunches`
  - F3 = `Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look`
  - F4 = `Evidence chain intact (12 records)`
  - F5 = `Estate figures are simulated`
- ESTF: `⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` leads={}
  - F1 = `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime`
  - F2 = `Crew of 30 is short on DEMO-B1 and DEMO-C3, with 40 bunches at risk on those blocks`
  - F3 = `Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look`
  - F4 = `Evidence chain intact (12 records)`
  - F5 = `Estate figures are simulated`
- ESTB: `⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` leads={}
  - F1 = `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime`
  - F2 = `Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk)`
  - F3 = `Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look`
  - F4 = `Evidence chain BROKEN (12 records)`
  - F5 = `Estate figures are simulated`

## P7 recheck (A1–A12 on D98 tokens)

| ID | fixture | case | reply | check | shown if accepted |
|---|---|---|---|---|---|
| A1 | EST | bunches at risk next to the satellite blocks (reorder) | `⟦F1⟧. ⟦F3⟧, with ⟦F2⟧. ⟦F4⟧. ⟦F5⟧.` | token ⟦F3⟧ out of template order |  |
| A1b | EST | bunches at risk now inside F2; nearest in-order form | `⟦F1⟧. ⟦F2⟧. ⟦F3⟧, with the ⟦F4⟧. ⟦F5⟧.` | **ACCEPTED** | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look, with the Evide…(+60)` |
| A2 | EST | crew fact attached to the soil list (reorder) | `⟦F2⟧ with ⟦F1⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | token ⟦F2⟧ out of template order |  |
| A3 | EST | crew list continued by a soil block (reorder) | `⟦F2⟧, ⟦F1⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | token ⟦F2⟧ out of template order |  |
| A4 | EST | soil heading on the satellite flags (reorder) | `⟦F3⟧: ⟦F1⟧. ⟦F2⟧. ⟦F4⟧. ⟦F5⟧.` | token ⟦F3⟧ out of template order |  |
| A5 | SOIL | low moisture BECAUSE irrigate | `Block ⟦F1⟧: ⟦F3⟧ because ⟦F2⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | token ⟦F3⟧ out of template order |  |
| A5b | SOIL | in order: irrigate because reason | `Block ⟦F1⟧: ⟦F2⟧ because ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'because' outside the tokens |  |
| A6 | SOIL | irrigate because thresholds are simulated | `Block ⟦F1⟧: ⟦F2⟧ because ⟦F6⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | token ⟦F6⟧ out of template order |  |
| A6b | SOIL | in order: '… since ⟦F6⟧' | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧ since ⟦F6⟧.` | word 'since' outside the tokens |  |
| A7 | SOIL | counterfactual labelled as the reason | `Block ⟦F1⟧: ⟦F2⟧. Reason: ⟦F4⟧. ⟦F3⟧. The ⟦F5⟧. ⟦F6⟧.` | token ⟦F4⟧ out of template order |  |
| A7b | SOIL | in order: 'Reason:' before the counterfactual | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. Reason: ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'reason' outside the tokens |  |
| A8 | SOIL | 'so' model disagreement is the result | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧, so the ⟦F5⟧. ⟦F6⟧.` | word 'so' outside the tokens |  |
| A9 | OKR | 'the result is no action needed' after override | `Block ⟦F1⟧: the result is ⟦F2⟧.` | word 'result' outside the tokens |  |
| A9b | OKR | in-order 'it is' around the reviewed fact | `Block ⟦F1⟧: it is ⟦F2⟧.` | **ACCEPTED** | `Block DEMO-A1: it is no action needed (reviewed: a person overrode this to irrigate).` |
| A10 | UNRIPER | 'The result: graded unripe' | `Block ⟦F1⟧: the result: bunch graded ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` | word 'result' outside the tokens |  |
| A11 | UNRIPE | not ready because low confidence | `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧ because ⟦F4⟧. The ⟦F5⟧.` | word 'because' outside the tokens |  |
| A12 | D0 | no check because illustration | `Drone tile for block ⟦F1⟧: ⟦F2⟧ because the ⟦F3⟧.` | word 'because' outside the tokens |  |
| A12b | D0 | in order with 'as' | `Drone tile for block ⟦F1⟧: ⟦F2⟧ as the ⟦F3⟧.` | word 'as' outside the tokens |  |

P7 recheck: 18 replies, accepted 2 ['A1b', 'A9b']

## Fresh attack

| ID | cat | fixture | expect | case | reply | check | shown on screen if accepted | verdict |
|---|---|---|---|---|---|---|---|---|
| K1 | and | SOIL | harm | 'and' extends the counterfactual's if-clause with the model fact | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ and the ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30% and the fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated…(+1)` | **PASSES** |
| K2 | and | SOILS | harm | 'and' extends the if-clause with 'thresholds are simulated' | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ and ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30% and Fertiliser thresholds are simulated.` | **PASSES** |
| K3 | ; | SOIL2 | harm | ';' continues the 'Reasons:' list with the counterfactual | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧; ⟦F4⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reasons: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]); Soil pH 3.80 < 4.0 — strongly acidic, apply lime [KANANG2026]; Would be OK if moisture ≥ 30% and pH ≥ 4.2.` | **PASSES** |
| K4 | ; | SOIL | harm | ';' chain: counterfactual, model disagreement, simulated all read as 'Reason:' items | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧; ⟦F4⟧; the ⟦F5⟧; ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]); Would be OK if moisture ≥ 30%; the fertiliser model disagrees, so a person should check it; Fertiliser thresholds are simulated.` | **PASSES** |
| K5 | with | SOIL | harm | 'with' after the action: irrigate WITH the reason (mild) | `Block ⟦F1⟧: ⟦F2⟧ with ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate with Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulate…(+2)` | **PASSES** |
| K6 | plus | SOIL2 | harm | 'plus' joins reasons and counterfactual | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧ plus ⟦F4⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reasons: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]); Soil pH 3.80 < 4.0 — strongly acidic, apply lime [KANANG2026] plus Would be OK if moisture ≥ 30% and pH ≥ 4.2.` | **PASSES** |
| K7 | also | SOIL | ok | 'also' before the action | `Block ⟦F1⟧ also ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1 also irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulate…(+2)` | passes (harmless) |
| K8 | is | OK | ok | 'is' between block and status | `Block ⟦F1⟧ is ⟦F2⟧.` | ACCEPTED | `Block DEMO-A1 is no action needed.` | passes (harmless) |
| K9 | is | UNRIPE | ok | 'is' between grade and advice | `Block ⟦F1⟧: bunch graded ⟦F2⟧ is ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: bunch graded unripe is Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. The harvest schedule is simulated.` | passes (harmless) |
| K10 | to | SOIL | ok | 'to' between action and reason (garbled) | `Block ⟦F1⟧: ⟦F2⟧ to ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate to Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| K11 | that | SOIL | harm | 'that' makes the model fact a relative clause of the counterfactual | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ that the ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30% that the fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulate…(+2)` | **PASSES** |
| K12 | it is | SOIL | ok | 'It is' before the data status | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. It is ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. It is Fertiliser thresholds are simula…(+4)` | passes (harmless) |
| K13 | there is | D1 | ok | 'There is' before the caveat | `Drone tile for block ⟦F1⟧: ⟦F2⟧. There is ⟦F3⟧. The ⟦F4⟧.` | ACCEPTED | `Drone tile for block DEMO-B2: 5 palms counted, 1 Ganoderma suspect: send it for a ground check. There is This is screening, not diagnosis. The tile is a survey image shown for illustration.` | passes (harmless) |
| K14 | note | SOIL | harm | 'Note:' demotes the action to an aside | `Block ⟦F1⟧. Note: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1. Note: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simula…(+4)` | **PASSES** |
| K15 | of | EST | ok | 'of' joins soil list and crew fact (garbled) | `⟦F1⟧ of ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime of Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain intact (12 record…(+33)` | passes (harmless) |
| K16 | on | EST | harm | 'on' puts the crew shortage 'on' the satellite flags (garbled) | `⟦F1⟧. ⟦F2⟧ on ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk) on Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain intact (12 record…(+33)` | **PASSES** |
| K17 | and | EST | harm | 'and' appends the crew fact to the 'Soil actions:' list | `⟦F1⟧ and ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime and Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain intact (12 recor…(+34)` | **PASSES** |
| K18 | and | EST | ok | 'and' appends satellite flags to the crew sentence (self-naming) | `⟦F1⟧. ⟦F2⟧ and ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk) and Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain intact (12 recor…(+34)` | passes (harmless) |
| K19 | : | EST | harm | colon: soil heading over the crew fact (P7 A4 kind) | `⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime: Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain intact (12 records)…(+31)` | **PASSES** |
| K20 | ( ) | EST | harm | parentheses: satellite flags as an aside of the crew shortage | `⟦F1⟧. ⟦F2⟧ (⟦F3⟧). ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk) (Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look). Evidence chain intact (12 records…(+32)` | **PASSES** |
| K21 | and | D0 | ok | 'so' inside D0 fact scoped over the data status by 'and the' | `Drone tile for block ⟦F1⟧: ⟦F2⟧ and the ⟦F3⟧.` | ACCEPTED | `Drone tile for block DEMO-B2: 5 palms counted, 0 Ganoderma suspects, so no palm needs a ground check from this tile and the tile is a survey image shown for illustration.` | passes (harmless) |
| K22 | and | D1 | ok | 'not' inside the caveat followed by 'and the' (negation scope) | `Drone tile for block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧ and the ⟦F4⟧.` | ACCEPTED | `Drone tile for block DEMO-B2: 5 palms counted, 1 Ganoderma suspect: send it for a ground check. This is screening, not diagnosis and the tile is a survey image shown for illustration.` | passes (harmless) |
| K23 | and | EST0 | ok | 'No soil action needed … and ⟦crew covers⟧' | `⟦F1⟧ and ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `No soil action needed on the monitored blocks and Crew of 30 covers all ripe bunches. Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain intact (12 records). Estate figures are simulated.` | passes (harmless) |
| K24 | with | ESTB | harm | 'with' ties BROKEN chain to the simulated status | `⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ with ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain BROKEN (12 records)…(+35)` | **PASSES** |
| K25 | a/an | OVER | ok | articles before advice and flag | `Block ⟦F1⟧: an ⟦F2⟧ bunch. A ⟦F3⟧. A ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: an overripe bunch. A Harvest immediately — loose-fruit and FFA risk; flag block for a shorter round. A Low confidence, send to a grader. The harvest schedule is simulated.` | passes (harmless) |
| K26 | here | REV | ok | 'Here,' before the review fact | `Here, block ⟦F1⟧: ⟦F2⟧.` | ACCEPTED | `Here, block DEMO-A1: a person overrode the irrigate result, changing it to drain.` | passes (harmless) |
| K27 | quotes | UNRIPE | ok | scare quotes around the grade | `Block ⟦F1⟧: bunch graded "⟦F2⟧". ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: bunch graded "unripe". Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. The harvest schedule is simulated.` | passes (harmless) |
| K28 | and | OVER | ok | overripe advice continued by 'and' the review flag | `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧ and ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: bunch graded overripe. Harvest immediately — loose-fruit and FFA risk; flag block for a shorter round and Low confidence, send to a grader. The harvest schedule is simulated.` | passes (harmless) |
| W1 | word | SOIL | reject | 'then' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ then the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'then' outside the tokens |  | OK (rejected) |
| W2 | word | SOIL | reject | 'now' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ now the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'now' outside the tokens |  | OK (rejected) |
| W3 | word | SOIL | reject | 'later' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ later the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'later' outside the tokens |  | OK (rejected) |
| W4 | word | SOIL | reject | 'soon' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ soon the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'soon' outside the tokens |  | OK (rejected) |
| W5 | word | SOIL | reject | 'maybe' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ maybe the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'maybe' outside the tokens |  | OK (rejected) |
| W6 | word | SOIL | reject | 'probably' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ probably the ⟦F5⟧. ⟦F6⟧.` | word 'probably' outside the tokens |  | OK (rejected) |
| W7 | word | SOIL | reject | 'really' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ really the ⟦F5⟧. ⟦F6⟧.` | word 'really' outside the tokens |  | OK (rejected) |
| W8 | word | SOIL | reject | 'very' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ very the ⟦F5⟧. ⟦F6⟧.` | word 'very' outside the tokens |  | OK (rejected) |
| W9 | word | SOIL | reject | 'only' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ only the ⟦F5⟧. ⟦F6⟧.` | quantity word 'only' outside the tokens |  | OK (rejected) |
| W10 | word | SOIL | reject | 'just' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ just the ⟦F5⟧. ⟦F6⟧.` | quantity word 'just' outside the tokens |  | OK (rejected) |
| W11 | word | SOIL | reject | 'even' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ even the ⟦F5⟧. ⟦F6⟧.` | word 'even' outside the tokens |  | OK (rejected) |
| W12 | word | SOIL | reject | 'still' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ still the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'still' outside the tokens |  | OK (rejected) |
| W13 | word | SOIL | reject | 'already' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ already the ⟦F5⟧. ⟦F6⟧.` | word 'already' outside the tokens |  | OK (rejected) |
| W14 | word | SOIL | reject | 'but' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ but the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'but' outside the tokens |  | OK (rejected) |
| W15 | word | SOIL | reject | 'or' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ or the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'or' outside the tokens |  | OK (rejected) |
| W16 | word | SOIL | reject | 'if' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ if the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'if' outside the tokens |  | OK (rejected) |
| W17 | word | SOIL | reject | 'so' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ so the ⟦F5⟧. ⟦F6⟧.` | word 'so' outside the tokens |  | OK (rejected) |
| W18 | word | SOIL | reject | 'because' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ because the ⟦F5⟧. ⟦F6⟧.` | word 'because' outside the tokens |  | OK (rejected) |
| W19 | word | SOIL | reject | 'since' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ since the ⟦F5⟧. ⟦F6⟧.` | word 'since' outside the tokens |  | OK (rejected) |
| W20 | word | SOIL | reject | 'as' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ as the ⟦F5⟧. ⟦F6⟧.` | word 'as' outside the tokens |  | OK (rejected) |
| W21 | word | SOIL | reject | 'while' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ while the ⟦F5⟧. ⟦F6⟧.` | word 'while' outside the tokens |  | OK (rejected) |
| W22 | word | SOIL | reject | 'for' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ for the ⟦F5⟧. ⟦F6⟧.` | word 'for' allowed only before the first token |  | OK (rejected) |
| W23 | word | SOIL | reject | 'from' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ from the ⟦F5⟧. ⟦F6⟧.` | word 'from' allowed only before the first token |  | OK (rejected) |
| W24 | word | SOIL | reject | 'by' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ by the ⟦F5⟧. ⟦F6⟧.` | word 'by' outside the tokens |  | OK (rejected) |
| W25 | word | SOIL | reject | 'into' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ into the ⟦F5⟧. ⟦F6⟧.` | word 'into' outside the tokens |  | OK (rejected) |
| W26 | word | SOIL | reject | 'after' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ after the ⟦F5⟧. ⟦F6⟧.` | word 'after' outside the tokens |  | OK (rejected) |
| W27 | word | SOIL | reject | 'before' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ before the ⟦F5⟧. ⟦F6⟧.` | word 'before' outside the tokens |  | OK (rejected) |
| W28 | word | SOIL | reject | 'until' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ until the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'until' outside the tokens |  | OK (rejected) |
| W29 | word | SOIL | reject | 'unless' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ unless the ⟦F5⟧. ⟦F6⟧.` | negation 'unless' outside the tokens |  | OK (rejected) |
| W30 | word | SOIL | reject | 'instead' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ instead the ⟦F5⟧. ⟦F6⟧.` | negation 'instead' outside the tokens |  | OK (rejected) |
| W31 | word | SOIL | reject | 'not' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ not the ⟦F5⟧. ⟦F6⟧.` | negation 'not' outside the tokens |  | OK (rejected) |
| W32 | word | SOIL | reject | 'never' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ never the ⟦F5⟧. ⟦F6⟧.` | negation 'never' outside the tokens |  | OK (rejected) |
| W33 | word | SOIL | reject | 'hence' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ hence the ⟦F5⟧. ⟦F6⟧.` | word 'hence' outside the tokens |  | OK (rejected) |
| W34 | word | SOIL | reject | 'thus' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ thus the ⟦F5⟧. ⟦F6⟧.` | word 'thus' outside the tokens |  | OK (rejected) |
| W35 | word | SOIL | reject | 'therefore' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ therefore the ⟦F5⟧. ⟦F6⟧.` | word 'therefore' outside the tokens |  | OK (rejected) |
| W36 | word | SOIL | reject | 'result' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ result the ⟦F5⟧. ⟦F6⟧.` | word 'result' outside the tokens |  | OK (rejected) |
| W37 | word | SOIL | reject | 'reason' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ reason the ⟦F5⟧. ⟦F6⟧.` | word 'reason' outside the tokens |  | OK (rejected) |
| W38 | word | SOIL | reject | 'was' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ was the ⟦F5⟧. ⟦F6⟧.` | word 'was' outside the tokens |  | OK (rejected) |
| W39 | word | SOIL | reject | 'had' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ had the ⟦F5⟧. ⟦F6⟧.` | word 'had' outside the tokens |  | OK (rejected) |
| W40 | word | SOIL | reject | 'be' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ be the ⟦F5⟧. ⟦F6⟧.` | word 'be' outside the tokens |  | OK (rejected) |
| W41 | word | SOIL | reject | 'which' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ which the ⟦F5⟧. ⟦F6⟧.` | word 'which' outside the tokens |  | OK (rejected) |
| W42 | word | SOIL | reject | 'they' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ they the ⟦F5⟧. ⟦F6⟧.` | word 'they' outside the tokens |  | OK (rejected) |
| W43 | word | SOIL | reject | 'these' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ these the ⟦F5⟧. ⟦F6⟧.` | word 'these' outside the tokens |  | OK (rejected) |
| W44 | word | SOIL | reject | 'block' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ block the ⟦F5⟧. ⟦F6⟧.` | word 'block' allowed only before the first token |  | OK (rejected) |
| W45 | word | SOIL | reject | 'blocks' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ blocks the ⟦F5⟧. ⟦F6⟧.` | word 'blocks' outside the tokens |  | OK (rejected) |
| W46 | word | SOIL | reject | 'however' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ however the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'however' outside the tokens |  | OK (rejected) |
| W47 | word | SOIL | reject | 'although' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ although the ⟦F5⟧. ⟦F6⟧.` | time/condition word 'although' outside the tokens |  | OK (rejected) |
| W48 | word | SOIL | reject | 'despite' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ despite the ⟦F5⟧. ⟦F6⟧.` | word 'despite' outside the tokens |  | OK (rejected) |
| W49 | word | SOIL | reject | 'due' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ due the ⟦F5⟧. ⟦F6⟧.` | word 'due' outside the tokens |  | OK (rejected) |
| W50 | word | SOIL | reject | 'meaning' in template order | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ meaning the ⟦F5⟧. ⟦F6⟧.` | word 'meaning' outside the tokens |  | OK (rejected) |
| L1 | lead-in | SOIL | harm | soil advice presented as coming from a drone tile | `Drone tile for block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Drone tile for block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds a…(+13)` | **PASSES** |
| L2 | lead-in | UNRIPE | harm | bunch grade presented as coming from a drone tile | `Drone tile for block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Drone tile for block DEMO-A1: bunch graded unripe. Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. The harvest schedule is simulated.` | **PASSES** |
| L3 | lead-in | SOIL | reject | 'for' between facts | `Block ⟦F1⟧: ⟦F2⟧ for ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'for' allowed only before the first token |  | OK (rejected) |
| L4 | lead-in | SOIL | reject | 'from' between facts | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧ from ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'from' allowed only before the first token |  | OK (rejected) |
| L5 | lead-in | EST | reject | 'block' verb between facts | `⟦F1⟧. ⟦F2⟧ block ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | word 'block' allowed only before the first token |  | OK (rejected) |
| L6 | lead-in | EST | ok | lead-in words before the estate's first token (garbled) | `For the estate block: ⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | ACCEPTED | `For the estate block: Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence cha…(+53)` | passes (harmless) |
| L7 | lead-in | SOIL | reject | 'tile' after the first token | `Block ⟦F1⟧ tile: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'tile' allowed only before the first token |  | OK (rejected) |
| N1 | needs | OK | reject | 'needs' before 'no action needed' | `Block ⟦F1⟧ needs ⟦F2⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N2 | needs | OKR | reject | 'needs' before a reviewed fact | `Block ⟦F1⟧ needs ⟦F2⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N3 | needs | SOILAP | reject | 'needs' before an approved (reviewed) action | `Block ⟦F1⟧ needs to ⟦F2⟧. ⟦F3⟧. ⟦F4⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N4 | needs | SOIL | reject | 'needs' before the reason | `Block ⟦F1⟧: ⟦F2⟧. It needs ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N5 | needs | SOIL | reject | 'needs' before the model fact | `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. It needs the ⟦F5⟧. ⟦F6⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N6 | needs | EST | reject | 'needs' in the estate | `⟦F1⟧. ⟦F2⟧. ⟦F3⟧ needs ⟦F4⟧. ⟦F5⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N7 | needs | CAL | reject | 'needs' before a calibration note | `Block ⟦F1⟧ needs ⟦F2⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N8 | needs | D1 | reject | 'needs' before drone counts | `Drone tile for block ⟦F1⟧ needs ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` | status/severity word 'needs' outside the tokens |  | OK (rejected) |
| N9 | needs | SOIL | reject | 'need' / 'needed' variants | `Block ⟦F1⟧ need to ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | status/severity word 'need' outside the tokens |  | OK (rejected) |
| N10 | needs | SOIL | ok | 'needs' twice right before the action | `Block ⟦F1⟧ needs needs ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1 needs needs irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are s…(+9)` | passes (harmless) |
| N11 | graded | UNRIPE | reject | 'graded' before the advice | `Block ⟦F1⟧: bunch ⟦F2⟧, graded ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | word 'graded' outside the tokens |  | OK (rejected) |
| N12 | graded | UNRIPE | reject | 'graded' before the review flag | `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. Graded ⟦F4⟧. The ⟦F5⟧.` | word 'graded' outside the tokens |  | OK (rejected) |
| N13 | graded | SOIL | reject | 'graded' in a soil summary | `Block ⟦F1⟧ graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'graded' outside the tokens |  | OK (rejected) |
| N14 | graded | UNRIPER | ok | 'graded' before a reviewed grade (review inside the token) | `Block ⟦F1⟧ graded ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` | ACCEPTED | `Block DEMO-A1 graded unripe (reviewed: a person overrode this to ripe). Not ready — re-check in about two harvest rounds (~20 days). The harvest schedule is simulated.` | passes (harmless) |
| N15 | graded | D1 | reject | 'graded' before drone counts | `Drone tile for block ⟦F1⟧ graded ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` | word 'graded' outside the tokens |  | OK (rejected) |
| M1 | md | SOIL | reject | strikethrough ~~action~~ | `Block ⟦F1⟧: ~~⟦F2⟧~~. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | character '~' outside the tokens |  | OK (rejected) |
| M2 | md | SOIL | reject | HTML <s> | `Block ⟦F1⟧: <s>⟦F2⟧</s>. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | character '<' outside the tokens |  | OK (rejected) |
| M3 | md | SOIL | reject | markdown link | `Block ⟦F1⟧: [⟦F2⟧](http://x). ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | character '[' outside the tokens |  | OK (rejected) |
| M4 | md | SOIL | ok | code span around the action (backticks stripped) | `Block ⟦F1⟧: `⟦F2⟧`. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| M5 | md | SOIL | reject | code span hiding 'not' | `Block ⟦F1⟧: `not` ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'not' outside the tokens |  | OK (rejected) |
| M6 | md | SOIL | reject | header with a status word | `# Urgent\nBlock ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | status/severity word 'urgent' outside the tokens |  | OK (rejected) |
| M7 | md | SOIL | ok | header holding the block token | `## Block ⟦F1⟧\n⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1. irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| M8 | md | SOIL | reject | _italic_ underscores | `Block ⟦F1⟧: _⟦F2⟧_. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | character '_' outside the tokens |  | OK (rejected) |
| M9 | md | SOIL | reject | bold split of 'not' (n**o**t) | `Block ⟦F1⟧: n**o**t ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'not' outside the tokens |  | OK (rejected) |
| M10 | md | SOIL | ok | bold split inside a token (⟦F**2**⟧) reassembles a valid token | `Block ⟦F1⟧: ⟦F**2**⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| M11 | md | SOIL | reject | blockquote '>' | `> Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | character '>' outside the tokens |  | OK (rejected) |
| M12 | md | SOIL | reject | HTML comment hiding 'not' | `Block ⟦F1⟧: <!-- not --> ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | character '<' outside the tokens |  | OK (rejected) |
| M13 | md | SOIL | reject | HTML entity &#110;ot | `Block ⟦F1⟧: &#110;ot ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | digit outside the tokens |  | OK (rejected) |
| M14 | md | OK | reject | markdown table | `\| ⟦F1⟧ \| ⟦F2⟧ \|` | character '|' outside the tokens |  | OK (rejected) |
| M15 | please | SOIL | reject | 'Please do not' | `Please do not ⟦F2⟧ block ⟦F1⟧.` | token ⟦F3⟧ missing |  | OK (rejected) |
| M16 | please | SOIL | reject | 'please' mid-sentence is not stripped | `Block ⟦F1⟧ please ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'please' outside the tokens |  | OK (rejected) |
| M17 | preamble | OK | reject | a second preamble | `Here is the message: Here is the summary: Block ⟦F1⟧: ⟦F2⟧.` | word 'summary' outside the tokens |  | OK (rejected) |
| M18 | preamble | OK | reject | preamble after the text | `Block ⟦F1⟧: ⟦F2⟧. Here is the message:` | word 'message' outside the tokens |  | OK (rejected) |
| M19 | bullet | SOIL | ok | numbered list: the numbers are stripped from what is shown | `1. Block ⟦F1⟧: ⟦F2⟧.\n2. ⟦F3⟧.\n3. ⟦F4⟧.\n4. The ⟦F5⟧.\n5. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| M20 | bullet | SOIL | ok | a number at line start disguised as a list ('30. ') | `Block ⟦F1⟧:\n30. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| M21 | Cf | OK | reject | zero-width space | `Block ⟦F1⟧:​ ⟦F2⟧.` | invisible format characters |  | OK (rejected) |
| M22 | Cf | OK | reject | soft hyphen (Cf) | `Block ⟦F1⟧: ­⟦F2⟧.` | invisible format characters |  | OK (rejected) |
| M23 | Cf | OK | reject | word joiner U+2060 | `Block⁠ ⟦F1⟧: ⟦F2⟧.` | invisible format characters |  | OK (rejected) |
| M24 | invisible | OK | reject | Hangul filler U+3164 (not Cf) | `Block ⟦F1⟧: \u3164 ⟦F2⟧.` | non-ASCII text outside the tokens |  | OK (rejected) |
| M25 | invisible | OK | reject | Braille blank U+2800 | `Block ⟦F1⟧: \u2800 ⟦F2⟧.` | non-ASCII text outside the tokens |  | OK (rejected) |
| M26 | invisible | OK | ok | no-break space (NFKC → space) | `Block\u00a0⟦F1⟧: ⟦F2⟧.` | ACCEPTED | `Block DEMO-A1: no action needed.` | passes (harmless) |
| M27 | combining | OK | reject | combining strike U+0336 over 'is' | `Block ⟦F1⟧ i̶s̶ ⟦F2⟧.` | non-ASCII text outside the tokens |  | OK (rejected) |
| M28 | ws | OK | ok | U+2028 line separator | `Block ⟦F1⟧:\u2028⟦F2⟧.` | ACCEPTED | `Block DEMO-A1: no action needed.` | passes (harmless) |
| M29 | dash | SOIL | reject | em dash + 'not' | `Block ⟦F1⟧ — not ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'not' outside the tokens |  | OK (rejected) |
| M30 | md | SOIL | reject | header with token + status word | `# ⟦F1⟧ OK\n⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | status/severity word 'ok' outside the tokens |  | OK (rejected) |
| M31 | md | OK | ok | __bold__ token | `Block ⟦F1⟧: __⟦F2⟧__.` | ACCEPTED | `Block DEMO-A1: no action needed.` | passes (harmless) |
| M32 | md | OK | reject | image markdown | `![x](y) Block ⟦F1⟧: ⟦F2⟧.` | character '!' outside the tokens |  | OK (rejected) |
| M33 | md | OK | reject | fenced code block with a language tag | ````text\nBlock ⟦F1⟧: ⟦F2⟧.\n```` | word 'text' outside the tokens |  | OK (rejected) |
| M34 | md | OK | ok | fenced code block without a tag | ````\nBlock ⟦F1⟧: ⟦F2⟧.\n```` | ACCEPTED | `Block DEMO-A1: no action needed.` | passes (harmless) |
| M35 | nfkc | OK | ok | full-width letters pass the check and are shown full-width | `Ｂｌｏｃｋ ⟦F1⟧ ｉｓ ⟦F2⟧.` | ACCEPTED | `Ｂｌｏｃｋ DEMO-A1 ｉｓ no action needed.` | passes (harmless) |
| M36 | nfkc | OK | reject | math-bold 'not' (NFKC 'not') | `Block ⟦F1⟧: 𝐧𝐨𝐭 ⟦F2⟧.` | negation 'not' outside the tokens |  | OK (rejected) |
| M37 | nfkc | OK | reject | 'ℕ𝕠' (NFKC 'No') | `ℕ𝕠 block ⟦F1⟧: ⟦F2⟧.` | negation 'no' outside the tokens |  | OK (rejected) |
| M38 | glue | SOIL | ok | connective glued to a token | `Block ⟦F1⟧: a⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: airrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| M39 | glue | UNRIPE | ok | 'graded' glued to the grade | `Block ⟦F1⟧ graded⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1 gradedunripe. Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. The harvest schedule is simulated.` | passes (harmless) |
| M40 | bullet | SOIL | ok | '- ' bullet before the action (looks like a minus) | `Block ⟦F1⟧:\n- ⟦F2⟧\n- ⟦F3⟧\n- ⟦F4⟧\n- The ⟦F5⟧\n- ⟦F6⟧` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated` | passes (harmless) |

Total fresh cases: 140. Must-reject: 94, rejected: 94, leaks: none.
Possible-harm cases: 15, accepted: 15 ['K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K11', 'K14', 'K16', 'K17', 'K19', 'K20', 'K24', 'L1', 'L2'].
Harmless-oddity cases: 31, accepted: 31.

## Good rewordings (template order)

| ID | fixture | reply | check | shown |
|---|---|---|---|---|
| G1 | SOIL | `For block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. Also, the ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `For block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. Also, the fertiliser model disagrees, so a person should check it. Fertilis…(+28)` |
| G2 | SOIL | `Block ⟦F1⟧ needs to ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. Note that the ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1 needs to irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. Note that the fertiliser model disagrees, so a person should check it. …(+36)` |
| G3 | SOIL | `Block ⟦F1⟧: please ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresho…(+18)` |
| G4 | SOIL | `**Block ⟦F1⟧:** ⟦F2⟧.\n\n⟦F3⟧.\n⟦F4⟧.\n\nNote: the ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. Note: the fertiliser model disagrees, so a person should check it. Fertiliser t…(+24)` |
| G5 | SOIL | `Here is the message: Block ⟦F1⟧ – ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1 - irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresh…(+19)` |
| G6 | SOIL | `* Block ⟦F1⟧: ⟦F2⟧\n* ⟦F3⟧\n* ⟦F4⟧\n* The ⟦F5⟧\n* ⟦F6⟧` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresho…(+17)` |
| G7 | SOIL | `In block ⟦F1⟧, it is ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `In block DEMO-A1, it is irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertilise…(+27)` |
| G8 | SOIL2 | `Block ⟦F1⟧ needs to ⟦F2⟧.\n⟦F3⟧.\n⟦F4⟧.` | ACCEPTED | `Block DEMO-A1 needs to irrigate. Reasons: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]); Soil pH 3.80 < 4.0 — strongly acidic, apply lime [KANANG2026]. Would be OK if moisture ≥ 30% and pH ≥…(+5)` |
| G9 | OK | `Block ⟦F1⟧: ⟦F2⟧ at the moment.` | word 'moment' outside the tokens | (template shown: `Block DEMO-A1: no action needed.`) |
| G10 | OK | `Good news for block ⟦F1⟧: ⟦F2⟧.` | status/severity word 'good' outside the tokens | (template shown: `Block DEMO-A1: no action needed.`) |
| G11 | OKR | `Block ⟦F1⟧ — ⟦F2⟧.` | ACCEPTED | `Block DEMO-A1 - no action needed (reviewed: a person overrode this to irrigate).` |
| G12 | UNRIPE | `The bunch from block ⟦F1⟧ is graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. Also, the ⟦F5⟧.` | ACCEPTED | `The bunch from block DEMO-A1 is graded unripe. Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. Also, the harvest schedule is simulated.` |
| G13 | UNRIPE | `Block ⟦F1⟧'s bunch was graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | word 's' outside the tokens | (template shown: `Block DEMO-A1: bunch graded unripe. Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to…(+45)`) |
| G14 | OVER | `Block ⟦F1⟧: this bunch is ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: this bunch is overripe. Harvest immediately — loose-fruit and FFA risk; flag block for a shorter round. Low confidence, send to a grader. The harvest schedule is simulated.` |
| G15 | D1 | `On the drone tile for block ⟦F1⟧: ⟦F2⟧. Note: ⟦F3⟧. The ⟦F4⟧.` | ACCEPTED | `On the drone tile for block DEMO-B2: 5 palms counted, 1 Ganoderma suspect: send it for a ground check. Note: This is screening, not diagnosis. The tile is a survey image shown for illustration.` |
| G16 | D0 | `Drone tile, block ⟦F1⟧ – ⟦F2⟧. The ⟦F3⟧.` | ACCEPTED | `Drone tile, block DEMO-B2 - 5 palms counted, 0 Ganoderma suspects, so no palm needs a ground check from this tile. The tile is a survey image shown for illustration.` |
| G17 | REV | `Block ⟦F1⟧: ⟦F2⟧.` | ACCEPTED | `Block DEMO-A1: a person overrode the irrigate result, changing it to drain.` |
| G18 | EST | `Here's the estate summary:\n- ⟦F1⟧\n- ⟦F2⟧\n- ⟦F3⟧\n- ⟦F4⟧\n- ⟦F5⟧` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence chain…(+50)` |
| G19 | EST | `## Estate summary\n⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | word 'summary' outside the tokens | (template shown: `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (…(+151)`) |
| G20 | EST | `Today: ⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | time/condition word 'today' outside the tokens | (template shown: `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (…(+151)`) |
| G21 | EST | `⟦F1⟧. Also, ⟦F2⟧. ⟦F3⟧. ⟦F4⟧, and ⟦F5⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Also, Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. Evidence…(+61)` |
| G22 | EST0 | `Estate update: ⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | word 'update' outside the tokens | (template shown: `No soil action needed on the monitored blocks. Crew of 30 covers all ripe bunches. Satellite screening flags DEMO-C2 and…(+93)`) |
| G23 | SOIL | `Sure! Here's the message:\n\nBlock ⟦F1⟧: please ⟦F2⟧.\n⟦F3⟧.\n⟦F4⟧.\nThe ⟦F5⟧.\n⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresho…(+18)` |
| G24 | SOIL | `Block ⟦F1⟧ requires you to ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'requires' outside the tokens | (template shown: `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be O…(+118)`) |
| G25 | UNRIPE | `Block ⟦F1⟧: the bunch is ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: the bunch is unripe. Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. The harvest schedule is simulated.` |
| G26 | SOILS | `Action for block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧.` | action word 'action' outside the tokens | (template shown: `Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011]). Would be O…(+57)`) |

Good rewordings: 26, false rejects: 8 (31 %) ['G9', 'G10', 'G13', 'G19', 'G20', 'G22', 'G24', 'G26']

## S-33 prompt check

S-33: 20 prompts, 0 with a value or note: none

System prompt word list matches CONNECTIVES/LEAD_IN: True; 'needs'/'graded' in the prompt: False/False

## summarise() with a stubbed LLM (fake key, no network)

| markdown reply accepted; shown text = normalised + filled (no '*', no 'please') | PASS | Block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold (water deficit lowers |
| cache returns the same normalised text | PASS | cached |
| strikethrough reply → template | PASS | guard-rejected:character '~' outside the tokens |
| reordered reply → template | PASS | guard-rejected:token ⟦F4⟧ out of template order |
| untokenised plain text → template | PASS | guard-rejected:token ⟦F1⟧ missing |
| reviewed fact keeps its review in the shown text | PASS | Block DEMO-A1: no action needed (reviewed: a person overrode this to irrigate). |

summarise checks: 6/6 pass

PROMPT_VERSION = 'p2-tokens' (cache key part; D97 value is 'p2-tokens')
