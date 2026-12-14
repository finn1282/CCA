LLM summary failed (HTTP 429 insufficient_quota, X-Request-Id req-3); template used
| check | result | evidence |
|---|---|---|
| after back-off: calls again (tokenised reply) | PASS | ok, llm:gemini/gemini-3.6-flash, 'For block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 3' |
| 500 then 200: retried once (tokenised reply) | PASS | 2 calls, ok |
| request body carries tokens + hints, no values | PASS | 1508 chars |
| key only in Authorization header | PASS | ok |
| tokenised but bad word → template | PASS | guard-rejected:time/condition word 'now' outside the tokens |
| content as a list of parts → template | PASS | empty:stop |
| grafilab_check: step 3 accepted | PASS | exit 0, key in output False, values in step-3 body False, last line "   placeholder check: accepted; shown as: 'For block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold. Wou" |
| grafilab_check: step 3 plain text rejected, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (token ⟦F1⟧ missing); the app would show the template (safe).' |
| grafilab_check: step 3 HTTP 429, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 HTTP 500 x2, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 empty content, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 content list, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 non-JSON 200 | **FAIL** | exit 1, key in output False, values in step-3 body False, last line 'json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)' |
| grafilab_check: step 2 fails → step 3 not run, exit 1 | PASS | exit 1, key in output False, values in step-3 body False, last line '   hint: invalid key, or the key has an IP allowlist that blocks this network (turn it off, or add the App Service outbo' |

13/14 pass
