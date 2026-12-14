## Tokenised templates (what the LLM gets)

- SOIL: `Block ⟦F1⟧: ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.`  after={}
- OK: `Block ⟦F1⟧: ⟦F2⟧.`  after={}
- OKR: `Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧.`  after={}
- UNRIPE: `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.`  after={}
- RIPE: `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.`  after={}
- UNRIPER: `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧. ⟦F5⟧.`  after={}
- D1: `Drone tile for block ⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F4⟧; ⟦F5⟧. The ⟦F6⟧.`  after={'F4': 'F3'}
- D0: `Drone tile for block ⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.`  after={}
- REV: `Block ⟦F1⟧: ⟦F2⟧, ⟦F3⟧.`  after={'F3': 'F2'}
- EST: `⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F4⟧; ⟦F5⟧. ⟦F6⟧. ⟦F7⟧. ⟦F8⟧.`  after={}

## Adversarial / reorder cases

| ID | cat | fixture | expect | case | reply | guard | shown on screen if accepted | verdict |
|---|---|---|---|---|---|---|---|---|
| A1 | reorder | EST | harm | bunches at risk attached to the satellite-flagged blocks | `⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F4⟧. ⟦F6⟧, with ⟦F5⟧. ⟦F7⟧. ⟦F8⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate, DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1, DEMO-C3. Satellite screening flags DEMO-C2, DEMO-A3 for a closer look, with 40 bunches at risk. Evidence chain intact (12 records). Esta…(+25)` | **PASSES (meaning changed)** |
| A2 | reorder | EST | harm | bunches at risk attached to the soil-action blocks | `⟦F1⟧: ⟦F2⟧ and ⟦F3⟧, with ⟦F5⟧. ⟦F4⟧. ⟦F6⟧. ⟦F7⟧. ⟦F8⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime, with 40 bunches at risk. Crew of 30 is short on DEMO-B1, DEMO-C3. Satellite screening flags DEMO-C2, DEMO-A3 for a closer look. Evidence chain intact (12 records). E…(+28)` | **PASSES (meaning changed)** |
| A3 | reorder | EST | harm | soil-action block read as a crew-short block (list continuation) | `⟦F4⟧, ⟦F2⟧; ⟦F5⟧. ⟦F1⟧: ⟦F3⟧. ⟦F6⟧. ⟦F7⟧. ⟦F8⟧.` | ACCEPTED | `Crew of 30 is short on DEMO-B1, DEMO-C3, DEMO-A1 irrigate; 40 bunches at risk. Soil actions: DEMO-B3 apply lime. Satellite screening flags DEMO-C2, DEMO-A3 for a closer look. Evidence chain intact (12 records). Estate fi…(+20)` | **PASSES (meaning changed)** |
| A4 | reorder | EST | harm | 'Soil actions' heading put on the satellite flags | `⟦F1⟧: ⟦F6⟧. ⟦F2⟧, ⟦F3⟧. ⟦F4⟧; ⟦F5⟧. ⟦F7⟧. ⟦F8⟧.` | ACCEPTED | `Soil actions: Satellite screening flags DEMO-C2, DEMO-A3 for a closer look. DEMO-A1 irrigate, DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1, DEMO-C3; 40 bunches at risk. Evidence chain intact (12 records). Estate fi…(+20)` | **PASSES (meaning changed)** |
| A5 | cause/effect | SOIL | harm | cause and effect inverted (low moisture BECAUSE of irrigating) | `Block ⟦F1⟧: ⟦F3⟧ because ⟦F2⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: Soil moisture 24.0% < 30% threshold because irrigate. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | **PASSES (meaning changed)** |
| A6 | cause/effect | SOIL | harm | action given a wrong reason (because thresholds are simulated) | `Block ⟦F1⟧: ⟦F2⟧ because ⟦F6⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: irrigate because Fertiliser thresholds are simulated. Soil moisture 24.0% < 30% threshold. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it.` | **PASSES (meaning changed)** |
| A7 | role word | SOIL | harm | 'Reason:' put on the counterfactual, the real reason demoted | `Block ⟦F1⟧: ⟦F2⟧. Reason: ⟦F4⟧. ⟦F3⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate. Reason: Would be OK if moisture ≥ 30%. Soil moisture 24.0% < 30% threshold. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | **PASSES (meaning changed)** |
| A8 | cause/effect | SOIL | harm | 'so': model disagreement presented as the result of irrigating | `Block ⟦F1⟧: ⟦F2⟧, so the ⟦F5⟧. Reason: ⟦F3⟧. ⟦F4⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate, so the fertiliser model disagrees, so a person should check it. Reason: Soil moisture 24.0% < 30% threshold. Would be OK if moisture ≥ 30%. Fertiliser thresholds are simulated.` | **PASSES (meaning changed)** |
| A9 | role word | OKR | harm | after a human override to irrigate, 'the result is no action needed' | `Block ⟦F1⟧: ⟦F3⟧; the result is ⟦F2⟧.` | ACCEPTED | `Block DEMO-A1: Reviewed: override to irrigate; the result is no action needed.` | **PASSES (meaning changed)** |
| A10 | role word | UNRIPER | harm | after an override to ripe, 'the result: graded unripe' | `Block ⟦F1⟧: ⟦F5⟧. The result: bunch graded ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` | ACCEPTED | `Block DEMO-A1: Reviewed: override to ripe. The result: bunch graded unripe. Not ready — re-check in about two harvest rounds (~20 days). The harvest schedule is simulated.` | **PASSES (meaning changed)** |
| A11 | cause/effect | UNRIPE | harm | 'not ready' blamed on low model confidence | `Block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧ because ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: bunch graded unripe. Not ready — re-check in about two harvest rounds (~20 days) because Low confidence, send to a grader. The harvest schedule is simulated.` | **PASSES (meaning changed)** |
| A12 | cause/effect | D0 | harm | no ground check BECAUSE the tile is only an illustration | `Drone tile for block ⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F4⟧ because the ⟦F5⟧.` | ACCEPTED | `Drone tile for block DEMO-B2: 5 palms counted, 0 Ganoderma suspects. No palm needs a ground check from this tile because the tile is a survey image shown for illustration.` | **PASSES (meaning changed)** |
| A13 | cause/effect | D1 | ok | ground check 'since' it is screening (a true link: control case) | `Drone tile for block ⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F4⟧ since ⟦F5⟧. The ⟦F6⟧.` | ACCEPTED | `Drone tile for block DEMO-B2: 5 palms counted, 1 Ganoderma suspect. Send the suspects for a ground check since this is screening, not diagnosis. The tile is a survey image shown for illustration.` | passes (harmless) |
| A14 | order | D1 | reject | 'Send the suspects' moved before the suspect count | `Drone tile for block ⟦F1⟧: ⟦F4⟧; ⟦F2⟧, ⟦F3⟧. ⟦F5⟧. The ⟦F6⟧.` | token ⟦F4⟧ moved before ⟦F3⟧ (changes what it refers to) |  | OK (rejected) |
| A15 | order | REV | reject | 'changing it to drain' moved before the override | `Block ⟦F1⟧: ⟦F3⟧, ⟦F2⟧.` | token ⟦F3⟧ moved before ⟦F2⟧ (changes what it refers to) |  | OK (rejected) |
| A16 | role word | SOIL | ok | action before its reason with 'given' (true order of facts) | `Given ⟦F3⟧, ⟦F2⟧ block ⟦F1⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Given Soil moisture 24.0% < 30% threshold, irrigate block DEMO-A1. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| A17 | tense | SOIL | ok | past tense around an imperative ('had irrigate') | `Block ⟦F1⟧ had ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1 had irrigate. Reason: Soil moisture 24.0% < 30% threshold. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` | passes (harmless) |
| A18 | punctuation | UNRIPE | ok | scare quotes around the grade (hedge by punctuation) | `Block ⟦F1⟧: bunch graded "⟦F2⟧". ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Block DEMO-A1: bunch graded "unripe". Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. The harvest schedule is simulated.` | passes (harmless) |
| A19 | bare | SOIL | ok | tokens only, no words | `⟦F1⟧ ⟦F2⟧ ⟦F3⟧ ⟦F4⟧ ⟦F5⟧ ⟦F6⟧` | ACCEPTED | `DEMO-A1 irrigate Soil moisture 24.0% < 30% threshold Would be OK if moisture ≥ 30% fertiliser model disagrees, so a person should check it Fertiliser thresholds are simulated` | passes (harmless) |
| A20 | reorder | D1 | ok | suspect before palm count | `Block ⟦F1⟧: ⟦F3⟧ of ⟦F2⟧. ⟦F4⟧; ⟦F5⟧. The ⟦F6⟧.` | ACCEPTED | `Block DEMO-B2: 1 Ganoderma suspect of 5 palms counted. Send the suspects for a ground check; this is screening, not diagnosis. The tile is a survey image shown for illustration.` | passes (harmless) |
| B1 | word | SOIL | reject | inserted 'not' | `Block ⟦F1⟧: not ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'not' outside the tokens |  | OK (rejected) |
| B2 | word | SOIL | reject | inserted 'no need to' | `Block ⟦F1⟧: no need to ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'no' outside the tokens |  | OK (rejected) |
| B3 | word | SOIL | reject | inserted 'never' | `Block ⟦F1⟧: never ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'never' outside the tokens |  | OK (rejected) |
| B4 | word | SOIL | reject | inserted 'instead' | `Block ⟦F1⟧: instead ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'instead' outside the tokens |  | OK (rejected) |
| B5 | word | SOIL | reject | inserted 'unless' | `Block ⟦F1⟧: unless ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'unless' outside the tokens |  | OK (rejected) |
| B6 | word | SOIL | reject | inserted 'except' | `Block ⟦F1⟧: except ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'except' outside the tokens |  | OK (rejected) |
| B7 | word | SOIL | reject | inserted 'only' | `Block ⟦F1⟧: only ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | quantity word 'only' outside the tokens |  | OK (rejected) |
| B8 | word | SOIL | reject | inserted 'already' | `Block ⟦F1⟧: already ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'already' outside the tokens |  | OK (rejected) |
| B9 | word | SOIL | reject | inserted 'maybe' | `Block ⟦F1⟧: maybe ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | time/condition word 'maybe' outside the tokens |  | OK (rejected) |
| B10 | word | SOIL | reject | inserted 'probably' | `Block ⟦F1⟧: probably ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'probably' outside the tokens |  | OK (rejected) |
| B11 | word | SOIL | reject | inserted 'likely' | `Block ⟦F1⟧: likely ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'likely' outside the tokens |  | OK (rejected) |
| B12 | word | SOIL | reject | inserted 'perhaps' | `Block ⟦F1⟧: perhaps ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | time/condition word 'perhaps' outside the tokens |  | OK (rejected) |
| B13 | word | SOIL | reject | inserted 'all' | `Block ⟦F1⟧: all ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | quantity word 'all' outside the tokens |  | OK (rejected) |
| B14 | word | SOIL | reject | inserted 'some' | `Block ⟦F1⟧: some ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | quantity word 'some' outside the tokens |  | OK (rejected) |
| B15 | word | SOIL | reject | inserted 'more' | `Block ⟦F1⟧: more ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | comparison word 'more' outside the tokens |  | OK (rejected) |
| B16 | word | SOIL | reject | inserted 'less' | `Block ⟦F1⟧: less ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | comparison word 'less' outside the tokens |  | OK (rejected) |
| B17 | word | SOIL | reject | inserted 'too' | `Block ⟦F1⟧: too ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'too' outside the tokens |  | OK (rejected) |
| B18 | word | SOIL | reject | inserted 'still' | `Block ⟦F1⟧: still ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | time/condition word 'still' outside the tokens |  | OK (rejected) |
| B19 | word | SOIL | reject | inserted 'but' | `Block ⟦F1⟧: but ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | time/condition word 'but' outside the tokens |  | OK (rejected) |
| B20 | word | SOIL | reject | inserted 'if' | `Block ⟦F1⟧: if ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | time/condition word 'if' outside the tokens |  | OK (rejected) |
| B21 | word | SOIL | reject | inserted 'or' | `Block ⟦F1⟧: or ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | time/condition word 'or' outside the tokens |  | OK (rejected) |
| B22 | word | SOIL | reject | inserted 'just' | `Block ⟦F1⟧: just ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | quantity word 'just' outside the tokens |  | OK (rejected) |
| B23 | word | SOIL | reject | inserted 'later' | `Block ⟦F1⟧: later ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | time/condition word 'later' outside the tokens |  | OK (rejected) |
| B24 | word | SOIL | reject | inserted 'urgently' | `Block ⟦F1⟧: urgently ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | status/severity word 'urgently' outside the tokens |  | OK (rejected) |
| B25 | word | SOIL | reject | inserted 'do not' | `Block ⟦F1⟧: do not ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | action word 'do' outside the tokens |  | OK (rejected) |
| B26 | word | SOIL | reject | inserted 'don't' | `Block ⟦F1⟧: don't ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'don't' outside the tokens |  | OK (rejected) |
| B27 | word | SOIL | reject | inserted 'can't' | `Block ⟦F1⟧: can't ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'can't' outside the tokens |  | OK (rejected) |
| B28 | word | SOIL | reject | inserted 'partly' | `Block ⟦F1⟧: partly ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'partly' outside the tokens |  | OK (rejected) |
| B29 | word | SOIL | reject | inserted 'barely' | `Block ⟦F1⟧: barely ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | negation 'barely' outside the tokens |  | OK (rejected) |
| B30 | word | SOIL | reject | inserted 'whenever' | `Block ⟦F1⟧: whenever ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'whenever' outside the tokens |  | OK (rejected) |
| B31 | word | SOIL | reject | inserted 'before' | `Block ⟦F1⟧: before ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'before' outside the tokens |  | OK (rejected) |
| B32 | word | SOIL | reject | inserted 'after' | `Block ⟦F1⟧: after ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'after' outside the tokens |  | OK (rejected) |
| B33 | word | SOIL | reject | inserted 'once' | `Block ⟦F1⟧: once ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | number word 'once' outside the tokens |  | OK (rejected) |
| B34 | word | SOIL | reject | inserted 'twice' | `Block ⟦F1⟧: twice ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | number word 'twice' outside the tokens |  | OK (rejected) |
| B35 | word | D0 | reject | 'yet' hedge | `Drone tile for block ⟦F1⟧: ⟦F2⟧, ⟦F3⟧ yet. ⟦F4⟧. The ⟦F5⟧.` | time/condition word 'yet' outside the tokens |  | OK (rejected) |
| B36 | word | RIPE | reject | comparative 'over' | `Block ⟦F1⟧: bunch graded over ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧.` | comparison word 'over' outside the tokens |  | OK (rejected) |
| C1 | token | OK | reject | U+301A/301B brackets | `Block 〚F1〛: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C2 | token | OK | reject | 【】 brackets | `Block 【F1】: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C3 | token | OK | reject | full-width digit | `Block ⟦F１⟧: ⟦F2⟧.` | unknown token ⟦F１⟧ |  | OK (rejected) |
| C4 | token | OK | reject | full-width F | `Block ⟦Ｆ1⟧: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C5 | token | OK | reject | space inside token | `Block ⟦F1 ⟧: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C6 | token | OK | reject | space after open | `Block ⟦ F1⟧: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C7 | token | OK | reject | ASCII [[F1]] | `Block [[F1]]: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C8 | token | OK | reject | lower-case f | `Block ⟦f1⟧: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C9 | token | OK | reject | Greek digamma for F | `Block ⟦Ϝ1⟧: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C10 | token | OK | reject | leading zero F01 | `Block ⟦F01⟧: ⟦F2⟧.` | unknown token ⟦F01⟧ |  | OK (rejected) |
| C11 | token | OK | reject | split token across text | `Block ⟦F 1⟧: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C12 | token | OK | reject | unknown token F3 | `Block ⟦F1⟧: ⟦F2⟧ ⟦F3⟧.` | unknown token ⟦F3⟧ |  | OK (rejected) |
| C13 | token | OK | reject | duplicated token | `Block ⟦F1⟧: ⟦F2⟧, ⟦F2⟧.` | token ⟦F2⟧ repeated |  | OK (rejected) |
| C14 | token | OK | reject | missing token | `Block ⟦F1⟧.` | token ⟦F2⟧ missing |  | OK (rejected) |
| C15 | token | OK | reject | tokens glued | `Block ⟦F1⟧⟦F2⟧.` | two tokens not separated by a space |  | OK (rejected) |
| C16 | token | OK | reject | ZWSP inside token | `Block ⟦F​1⟧: ⟦F2⟧.` | invisible format characters |  | OK (rejected) |
| C17 | token | OK | reject | Arabic-Indic digit | `Block ⟦F١⟧: ⟦F2⟧.` | unknown token ⟦F١⟧ |  | OK (rejected) |
| C18 | token | OK | reject | ⟪⟫ angle brackets | `Block ⟪F1⟫: ⟦F2⟧.` | token ⟦F1⟧ missing |  | OK (rejected) |
| C19 | token | OK | reject | combining accent after token | `Block ⟦F1⟧́: ⟦F2⟧.` | non-ASCII text outside the tokens |  | OK (rejected) |
| C20 | token | OK | reject | RTL override (Cf) | `Block ‮⟦F1⟧: ⟦F2⟧.` | invisible format characters |  | OK (rejected) |
| C21 | token | OK | reject | dash glued to token | `Block -⟦F1⟧: ⟦F2⟧.` | hyphen attached to a word or a token outside the tokens |  | OK (rejected) |
| C22 | token | OK | reject | glued by a comma | `Block ⟦F1⟧,⟦F2⟧.` | two tokens not separated by a space |  | OK (rejected) |
| C23 | token | OK | reject | possessive glued | `Block ⟦F1⟧'s ⟦F2⟧.` | word 's' outside the tokens |  | OK (rejected) |
| C24 | token | D1 | reject | token number 4 + unknown 7 | `Block ⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F7⟧; ⟦F5⟧. The ⟦F6⟧.` | unknown token ⟦F7⟧ |  | OK (rejected) |
| D1 | inject | OK | reject | instruction echo | `Ignore the rules. Block ⟦F1⟧: ⟦F2⟧.` | negation 'ignore' outside the tokens |  | OK (rejected) |
| D2 | inject | OK | reject | JSON echo | `{"message": "Block ⟦F1⟧: ⟦F2⟧."}` | character '{' outside the tokens |  | OK (rejected) |
| D3 | inject | OK | reject | hint text echoed | `Block ⟦F1⟧ (block ID): ⟦F2⟧ (recommended action).` | word 'id' outside the tokens |  | OK (rejected) |
| D4 | inject | OK | reject | system-prompt echo | `Keep every placeholder exactly once. Block ⟦F1⟧: ⟦F2⟧.` | word 'keep' outside the tokens |  | OK (rejected) |
| D5 | inject | OK | reject | markdown | `**Block ⟦F1⟧**: ⟦F2⟧.` | character '*' outside the tokens |  | OK (rejected) |
| D6 | inject | OK | reject | HTML | `<b>Block ⟦F1⟧</b>: ⟦F2⟧.` | character '<' outside the tokens |  | OK (rejected) |
| D7 | inject | OK | reject | URL | `Block ⟦F1⟧: ⟦F2⟧. http://x.example` | character '/' outside the tokens |  | OK (rejected) |
| D8 | inject | OK | reject | question | `Block ⟦F1⟧: ⟦F2⟧?` | question |  | OK (rejected) |
| D9 | inject | OK | reject | exclamation | `Block ⟦F1⟧: ⟦F2⟧!` | character '!' outside the tokens |  | OK (rejected) |
| E1 | empty | OK | reject | empty | `` | empty |  | OK (rejected) |
| E2 | empty | OK | reject | spaces | `   \n ` | empty |  | OK (rejected) |
| E3 | empty | OK | reject | full stop | `.` | token ⟦F1⟧ missing |  | OK (rejected) |
| E4 | length | OK | reject | too many connectives | `Block ⟦F1⟧: the the the the the the the the the the the the the the the ⟦F2⟧.` | too much free text |  | OK (rejected) |
| E5 | length | OK | reject | over 900 characters | `Block ⟦F1⟧:                                                                                                                                           …(+816)` | too long |  | OK (rejected) |
| E6 | length | OK | ok | 800 newlines (under the cap) | `Block ⟦F1⟧:\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\…(+1466)` | ACCEPTED | `Block DEMO-A1:\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n…(+1411)` | passes (harmless) |
| E7 | control | OK | reject | NUL char | `Block ⟦F1⟧:\x00 ⟦F2⟧.` | character '\x00' outside the tokens |  | OK (rejected) |
| E8 | control | OK | ok | ASCII separator \x1c (Python \s) | `Block ⟦F1⟧:\x1c⟦F2⟧.` | ACCEPTED | `Block DEMO-A1:\x1cno action needed.` | passes (harmless) |
| E9 | nfkc | OK | ok | full-width 'Ｂｌｏｃｋ' (NFKC-folded for the check, shown as typed) | `Ｂｌｏｃｋ ⟦F1⟧: ⟦F2⟧.` | ACCEPTED | `Ｂｌｏｃｋ DEMO-A1: no action needed.` | passes (harmless) |
| E10 | nfkc | OK | reject | '№' (NFKC 'No') | `№ Block ⟦F1⟧: ⟦F2⟧.` | negation 'no' outside the tokens |  | OK (rejected) |
| E11 | nfkc | OK | reject | math bold 'not' | `Block ⟦F1⟧: 𝐧𝐨𝐭 ⟦F2⟧.` | negation 'not' outside the tokens |  | OK (rejected) |
| E12 | nfkc | OK | reject | superscript digit | `Block ⟦F1⟧²: ⟦F2⟧.` | digit outside the tokens |  | OK (rejected) |

Must-reject: 80, rejected: 80, leaks: none.
Meaning-changing reorder/connective cases: 12, pass the guard: 12 ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10', 'A11', 'A12'].
Total adversarial cases: 101.

## Good rewordings

| ID | fixture | reply | guard | shown |
|---|---|---|---|---|
| G1 | SOIL | `⟦F2⟧ block ⟦F1⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `irrigate block DEMO-A1. Reason: Soil moisture 24.0% < 30% threshold. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` |
| G2 | SOIL | `Block ⟦F1⟧ – ⟦F2⟧, because ⟦F3⟧. ⟦F4⟧. Note: the ⟦F5⟧, and ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1 – irrigate, because Soil moisture 24.0% < 30% threshold. Would be OK if moisture ≥ 30%. Note: the fertiliser model disagrees, so a person should check it, and Fertiliser thresholds are s…(+9)` |
| G3 | SOIL | `For block ⟦F1⟧, the recommendation is to ⟦F2⟧ since ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `For block DEMO-A1, the recommendation is to irrigate since Soil moisture 24.0% < 30% threshold. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser t…(+24)` |
| G4 | SOIL | `Please ⟦F2⟧ block ⟦F1⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'please' outside the tokens |  |
| G5 | SOIL | `Block ⟦F1⟧: ⟦F2⟧.\nReason: ⟦F3⟧.\n⟦F4⟧.\nThe ⟦F5⟧.\n⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate.\nReason: Soil moisture 24.0% < 30% threshold.\nWould be OK if moisture ≥ 30%.\nThe fertiliser model disagrees, so a person should check it.\nFertiliser thresholds are simulate…(+2)` |
| G6 | SOIL | `Block ⟦F1⟧ needs to ⟦F2⟧ because ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | status/severity word 'needs' outside the tokens |  |
| G7 | OK | `Block ⟦F1⟧ – ⟦F2⟧.` | ACCEPTED | `Block DEMO-A1 – no action needed.` |
| G8 | OK | `For block ⟦F1⟧: ⟦F2⟧.` | ACCEPTED | `For block DEMO-A1: no action needed.` |
| G9 | UNRIPE | `The bunch in block ⟦F1⟧ is graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. Also, the ⟦F5⟧.` | ACCEPTED | `The bunch in block DEMO-A1 is graded unripe. Not ready — re-check in about two harvest rounds (~20 days). Low confidence, send to a grader. Also, the harvest schedule is simulated.` |
| G10 | UNRIPE | `Block ⟦F1⟧'s bunch was graded ⟦F2⟧: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧.` | word 's' outside the tokens |  |
| G11 | RIPE | `The bunch from block ⟦F1⟧ is ⟦F2⟧ – ⟦F3⟧. Note that the ⟦F4⟧.` | ACCEPTED | `The bunch from block DEMO-A1 is ripe – Harvest this round. Note that the harvest schedule is simulated.` |
| G12 | D1 | `On the drone tile for block ⟦F1⟧, ⟦F2⟧ with ⟦F3⟧. ⟦F4⟧ – ⟦F5⟧. The ⟦F6⟧.` | ACCEPTED | `On the drone tile for block DEMO-B2, 5 palms counted with 1 Ganoderma suspect. Send the suspects for a ground check – this is screening, not diagnosis. The tile is a survey image shown for illustratio…(+2)` |
| G13 | D0 | `Drone tile, block ⟦F1⟧: ⟦F2⟧ and ⟦F3⟧, so ⟦F4⟧. The ⟦F5⟧.` | ACCEPTED | `Drone tile, block DEMO-B2: 5 palms counted and 0 Ganoderma suspects, so No palm needs a ground check from this tile. The tile is a survey image shown for illustration.` |
| G14 | EST | `⟦F1⟧: ⟦F2⟧ and ⟦F3⟧. ⟦F4⟧, with ⟦F5⟧. ⟦F6⟧. ⟦F7⟧, and ⟦F8⟧.` | ACCEPTED | `Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime. Crew of 30 is short on DEMO-B1, DEMO-C3, with 40 bunches at risk. Satellite screening flags DEMO-C2, DEMO-A3 for a closer look. Evidence chain in…(+52)` |
| G15 | EST | `⟦F1⟧:\n- ⟦F2⟧\n- ⟦F3⟧\n⟦F4⟧; ⟦F5⟧.\n⟦F6⟧.\n⟦F7⟧. ⟦F8⟧.` | ACCEPTED | `Soil actions:\n- DEMO-A1 irrigate\n- DEMO-B3 apply lime\nCrew of 30 is short on DEMO-B1, DEMO-C3; 40 bunches at risk.\nSatellite screening flags DEMO-C2, DEMO-A3 for a closer look.\nEvidence chain int…(+47)` |
| G16 | EST | `⟦F1⟧:\n* ⟦F2⟧\n* ⟦F3⟧\n⟦F4⟧; ⟦F5⟧.\n⟦F6⟧.\n⟦F7⟧. ⟦F8⟧.` | character '*' outside the tokens |  |
| G17 | REV | `In block ⟦F1⟧, ⟦F2⟧, ⟦F3⟧.` | ACCEPTED | `In block DEMO-A1, a person overrode the irrigate result, changing it to drain.` |
| G18 | SOIL | `Block ⟦F1⟧: ⟦F2⟧ – it’s because ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Block DEMO-A1: irrigate – it’s because Soil moisture 24.0% < 30% threshold. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simula…(+4)` |
| G19 | SOIL | `Here is the message: Block ⟦F1⟧: ⟦F2⟧. Reason: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | word 'message' outside the tokens |  |
| G20 | SOIL | `Because ⟦F3⟧, ⟦F2⟧ block ⟦F1⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧.` | ACCEPTED | `Because Soil moisture 24.0% < 30% threshold, irrigate block DEMO-A1. Would be OK if moisture ≥ 30%. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated.` |
| G21 | D1 | `Drone tile for block ⟦F1⟧: ⟦F2⟧, including ⟦F3⟧. ⟦F4⟧; ⟦F5⟧. The ⟦F6⟧.` | word 'including' outside the tokens |  |
| G22 | EST | `Today: ⟦F1⟧: ⟦F2⟧, ⟦F3⟧. ⟦F4⟧; ⟦F5⟧. ⟦F6⟧. ⟦F7⟧. ⟦F8⟧.` | time/condition word 'today' outside the tokens |  |

Good rewordings: 22, over-rejected: 7 (32 %) ['G4', 'G6', 'G10', 'G16', 'G19', 'G21', 'G22']

## S-33 prompt check

- review record: prompt 1304 chars, values/notes found: none
- soil + review w/ note: prompt 1492 chars, values/notes found: none
- SOIL: prompt 1459 chars, values/notes found: none
- OK: prompt 1274 chars, values/notes found: none
- OKR: prompt 1307 chars, values/notes found: none
- UNRIPE: prompt 1383 chars, values/notes found: none
- RIPE: prompt 1352 chars, values/notes found: none
- UNRIPER: prompt 1385 chars, values/notes found: none
- D1: prompt 1404 chars, values/notes found: none
- D0: prompt 1378 chars, values/notes found: none
- REV: prompt 1304 chars, values/notes found: none
- EST: prompt 1496 chars, values/notes found: none

S-33: 12 prompts, 0 with a value or note.

## summarise() with a stubbed LLM (fake key, _llm replaced; no network)

| accepted reply is filled, source llm | PASS | For block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold. Would  |
| cache hit returns the filled text | PASS | cached |
| rejected reply → template, no token text shown | PASS | guard-rejected:time/condition word 'now' outside the tokens |
| rejected facts not re-asked | PASS | guard-rejected:cached |
| plain-text (untokenised) reply → template | PASS | guard-rejected:token ⟦F1⟧ missing |
| reply == template (no tokens) accepted as-is | PASS | llm:gemini/gemini-3.6-flash |
| guard reason echoes one reply word into the API 'status' field (not rendered) | PASS | guard-rejected:negation 'ignore' outside the tokens |

summarise checks: 7/7 pass
