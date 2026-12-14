| check | result | evidence |
|---|---|---|
| after 429 back-off: calls again, D98 reply accepted + normalised | PASS | ok, llm:gemini/gemini-3.6-flash, 'For block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% thresho' |
| 500 then 200: retried once | PASS | 2 calls, ok |
| request body: tokens + hints, no values | PASS | 1311 chars |
| key only in the Authorization header | PASS | ok |
| tokenised reply with a time word → template | PASS | guard-rejected:time/condition word 'then' outside the tokens |
| reordered reply → template | PASS | guard-rejected:token ⟦F4⟧ out of template order |
| content as a list of parts → template | PASS | empty:stop |
| app: non-JSON 200 → template, error recorded, no key in status | PASS | error:JSONDecodeError |
| grafilab_check: step 3 accepted (D98 reply, normalised) | PASS | exit 0, key in output False, values in step-3 body False, last line "   placeholder check: accepted; shown as: 'For block DEMO-A1: irrigate. Reason: Soil moisture 24.0% < 30% threshold. Would be OK if moisture" |
| grafilab_check: step 3 plain text rejected, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (token ⟦F1⟧ missing); the app would show the template (safe).' |
| grafilab_check: step 3 reordered tokens rejected, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (token ⟦F4⟧ out of template order); the app would show the template (safe).' |
| grafilab_check: step 3 HTTP 429, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 HTTP 500 no-retry, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 empty content, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 content list, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 3 non-JSON 200 (P7-m-2), exit 0, no traceback | PASS | exit 0, key in output False, values in step-3 body False, last line '3) app prompt: unexpected reply (HTTP 200 body is not JSON (20 bytes, X-Request-Id None)); the app would show the template (safe). Informati' |
| grafilab_check: step 3 JSON list 200, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '3) app prompt: unexpected reply (HTTP 200 body is JSON list, not an object (5 bytes, X-Request-Id None)); the app would show the template (s' |
| grafilab_check: step 3 JSON choices=null, exit 0 | PASS | exit 0, key in output False, values in step-3 body False, last line '   placeholder check: REJECTED (empty); the app would show the template (safe).' |
| grafilab_check: step 2 non-JSON 200 → exit 1, one line | PASS | exit 1, key in output False, values in step-3 body False, last line '2) POST /chat/completions: unexpected reply: HTTP 200 body is not JSON (19 bytes, X-Request-Id None). Not a Grafilab chat completion; check ' |
| grafilab_check: step 2 JSON list 200 → exit 1 | PASS | exit 1, key in output False, values in step-3 body False, last line '2) POST /chat/completions: unexpected reply: HTTP 200 body is JSON list, not an object (2 bytes, X-Request-Id None). Not a Grafilab chat com' |
| grafilab_check: step 2 truncated JSON 200 → exit 1 | PASS | exit 1, key in output False, values in step-3 body False, last line '2) POST /chat/completions: unexpected reply: HTTP 200 body is not JSON (13 bytes, X-Request-Id None). Not a Grafilab chat completion; check ' |
| grafilab_check: step 1 non-JSON 200 (captive portal) → exit 1 | PASS | exit 1, key in output False, values in step-3 body False, last line 'GET /models: unexpected reply: HTTP 200 body is not JSON (27 bytes, X-Request-Id None). A proxy / captive portal on this network, or a wrong' |
| grafilab_check: step 2 HTTP 401 → exit 1, step 3 not run | PASS | exit 1, key in output False, values in step-3 body False, last line '   hint: invalid key, or the key has an IP allowlist that blocks this network (turn it off, or add the App Service outbound IPs)' |

23/23 pass
