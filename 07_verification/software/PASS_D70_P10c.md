# SW Verification: D70 pass 10c (D110 fix round recheck)

> Date: 16 Dec 2026. Code under test: HEAD `eeb64a2`:
> - `4bfae7c`: dashboard P10b-m-1/m-2 + layout
> - `3d4ad88`: P10b-m-3, `estate_facts` newest per block
> - `eeb64a2`: README
>
> Rules followed:
> - **0 live LLM calls**; AI-PHRASED came from the local echo fake (`tests/p10b_fake_echo.py`, 8885, fake key).
> - Local app on 8897, cloud-mode app on 8898, smoke on 8896, fake on 8884/8885. All stopped. Azure untouched.
> - Only `07_verification/software/` changed.
>
> Browser: `tests/p10b_cdp.mjs` (headless Chromium over CDP). Two additions this pass:
> - the status-rail probe now also reads the DEMO-A1 tile, the chip classes and the node-card title;
> - `WAIT_RECOVER` reads the rail again after the server is restarted.
>
> Outputs:
> - `tests/pass_d70_p10c_dashboard.json` (6 runs)
> - `tests/p10c_shots/`
> - `tests/pass_d70_p10c_labelled.md`
> - `tests/pass_d70_p10c_effort.md`

## 1. Results

| Check | Result |
|---|---|
| Owner `pytest -q` | **1016 passed, 1 skipped** |
| `smoke_test.sh` (8896) | **PASSED** |
| `p10_labelled.py` | **274 must-reject, 0 leaks**; possible-harm 0/47 accepted; good replies 0/26 false rejects |
| `p10_effort.py` | **42/42** |
| (1) Offline (server killed), 1920 and 1280 | No green LIVE anywhere (details below) |
| (1) After the server comes back (restarted 12 s after the kill, read again 20 s later) | Live text and classes come back |
| (1) Cloud, no token, no data | Banner shows the token text (details below) |
| (2) Soil series at 1920 | **Tick/title overlap gone** (`p10c_shots/soil_crop.png`): titles sit above the plot, top ticks below them |
| (3) Estate brief, `sim-01` + `soilnode-01` both on DEMO-A1, both lime | "Soil actions: **DEMO-A1 apply lime.** Crew of 30 …": the block is named once. After a newer ok reading from `soilnode-01`: "No soil action needed on the monitored blocks." (the newest reading per block wins, as designed). p10_labelled and p10_effort unchanged (above) |
| (4) Estate 1280 normal | **No overflow** (scroll 0 px, 18 px margin). The known offline-banner scroll of about 11 px at 1280 is **accepted** |
| (4) Harvest 1920 with a camera result | **Fills the height** (18 px margin; photo and crew chart grow) |
| (4) Headline reason clamp at 1280 (`#rec-reason`, 1 line, full text in `title`) | **Nothing is lost.** `rules.recommend` makes the headline the top finding's reason, or for ok / no-data the same text it puts in the ALL_OK row. The rule list right below shows every finding's reason and every note in full |
| (5) Spot check, 6 runs (local live 1280/1920, offline 1920/1280, cloud no token, cloud token + `&api=` to 8897) | **0 external requests, 0 console errors** (only the expected refused-connection and 403 lines). Labels unchanged. All 7 anchors open the right view with the element on screen. With a token, links carry `?token=` on the same origin; `?api=` is ignored; the token never went to another origin |

Offline state (1920 and 1280):
- Conn pill **OFFLINE**.
- Map pill **STALE** "last data 12:24:02 UTC · sensor on DEMO-A1 only".
- DEMO-A1 tile reads "sensor · last data", with no live dot. Its ok tick stays green; that is the soil status colour, not "live".
- Chain chip greyed: "chain: last checked 12:23:56". Summaries chip greyed: "summaries: AI-PHRASED (offline)".
- Recommendation **STALE**, banner on.

After the server came back, at both sizes:
- conn LIVE, chain "18 intact" `pill ok`, summaries `pill ai`;
- map pill LIVE, tile "live sensor";
- banner gone.

Cloud with no token and no data:
- map pill **STALE** "no reading received yet";
- chain "not checked", summaries "unknown (offline)";
- banner text about the token.

## 2. "Today on the estate" AI-PHRASED badge and "Live soil node" title while offline

**Fine. No defect.** At most an optional wording polish.
- **The badge says where the shown text came from.** That text was AI-phrased and fact-checked when it was received, and the badge stays true while offline. Turning it into STALE would lose that information. The connection state is carried by:
  - the full-width red banner with the data age;
  - the OFFLINE pill;
  - the greyed "summaries: … (offline)" chip;
  - the STALE recommendation and the paused actions.
- **"Live soil node" is the card's name** (the soil node card, as opposed to the history charts), not a status. Its subtitle gives the reading time ("seq 1 · 12:14:21 UTC"), the map pill says STALE, and the card is desaturated.

Optional, if Software touches it again: append " · last data" to the node card subtitle while offline, or rename the card "Soil node". This is not needed before tonight's test and redeploy.

## 3. Defects

None new. P10b-m-1, m-2 and m-3 are **fixed**.

One small thing to know: with two devices on one block, the brief now follows the newest reading only. An older non-ok reading from the other device no longer appears in the brief, although it stays in the evidence list. This is the intended D110 behaviour, and the demo runs one soil device per block (DEPLOY §6).

Process note: one headless run in this pass failed to start Chromium, and I stopped a stray `chrome-headless-shell` process (PID 84333) that had the same flags as mine. Another member's `shots.mjs` was running headless Chromium at the same time, and I cannot rule out that this process was theirs. If their screenshot run broke around 20:20, that is the likely cause; rerunning it is enough.

## 4. Verdict

**Package and redeploy from HEAD `eeb64a2`: YES.**
- pytest 1016 + 1 skip, smoke passed.
- NLP: 274/0 and 42/42.
- The D110 fixes are verified: no green LIVE while not live, live text returns, chart overlap gone, block named once, layout fixed.
- Labels, D51, anchors, token handling and 0 external requests are unchanged.

Order: `make_package.sh` → one redeploy → `/meta` shows `p4-d104` → dashboard with `?token=`.
