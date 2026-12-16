# Deploy SawitSense to Azure App Service (stakeholder step with the software coach; D31, D70d, SW-P12)

> Internal build doc (D20). This is the **demonstration** deployment on Azure for Students.
> - The report describes the full production design (`04_cloud_design.md`); `07_actual_build_vs_target.md` maps one to the other.
> - **Azure is the primary host (D70d, SW-P12).** The laptop is only an **offline backup** for the presentation day (§8). This retires the D39 laptop-primary option.
> - Takes about 45–60 minutes the first time. Only the App Service **B1 plan** bills continuously (≈ US$0.017–0.018 per hour, about US$12–13 per month, from the student credit). See §10 to stop the billing.
> - If Azure sign-up fails entirely, use `ALTERNATIVES.md`.

**Result:**
- A public HTTPS URL, `https://<app-name>.azurewebsites.net`, for the dashboard and API.
- **App Service B1, Linux, Python 3.12**, one worker. Not F1: F1 gives 60 CPU-minutes a day, 1 GB storage and no Always On, which would stall a live demo.
- **SQLite on `/home/data`** (persistent App Service storage) holds readings, evidence, images, heat-maps and the summary cache. No Azure SQL or Cosmos DB.
- **Models ship inside the deploy zip** (S-18): `m1_ripeness.onnx/.json` and, once trained, `m34_drone.onnx/.json`. No Blob or SAS on the critical path.
- Device keys, the admin token and the LLM key are App Service settings, never in the repo.

## 0. Before you start
1. An Azure for Students subscription (portal.azure.com shows "Azure for Students").
2. Install the **Azure CLI** (https://learn.microsoft.com/cli/azure/install-azure-cli), then:
   ```bash
   az login
   az account show --query name     # should print "Azure for Students"
   ```
3. Model files in `03_software/models/` (git-ignored):
   - `m1_ripeness.onnx` + `m1_ripeness.json` (required for the camera; from `training/RUN_ON_COLAB.md`, or the provisional CPU model);
   - `m34_drone.onnx` + `m34_drone.json` (M3/M4 drone model from `training/colab/RUN_M34_ON_COLAB.md`, about 12 MB). `make_package.sh` copies both into the zip's `models/` when they exist and prints `model: m34_drone included`; if they are missing it prints a warning and the drone panel shows "not available" (`POST /infer/drone` answers 503).
4. **Choose secrets now** and keep them in a password manager, not in the repo:
   - one key per device, e.g. `python -c "import secrets;print(secrets.token_urlsafe(24))"`;
   - one admin token for the dashboard;
   - the **Grafilab API key** for the plain-language summaries (optional; D87/D88). Base URL (`https://llm.grafilab.ai/v1`) and model (`gemini/gemini-3.6-flash`) are already the app's defaults, so the key is the only LLM setting. Create it at app.grafilab.ai/api (it looks like `sk-grafilab-…`). Before using it, run the key check in §4a. Without a key the dashboard uses the English templates, which is fine for the demo.

## 1. Set variables (one terminal session)
```bash
cd CCA/03_software
export RG=sawitsense-rg
export LOC=malaysiawest          # Azure for Students may refuse it: check the allowed regions first (§2, D101)
export APP=sawitsense-$RANDOM    # must be globally unique; note the final name
export PLAN=sawitsense-plan
export SOIL_KEY='paste-soil-node-key'
export CAM_KEY='paste-camera-key'
export ADMIN_TOKEN='paste-admin-token'
# Optional LLM: only the Grafilab key (base URL and model are the app's defaults, D88); leave EMPTY on a first deploy (§4b adds it after the HEAD build is confirmed, D99)
export LLM_KEY=''                # sk-grafilab-…; never commit, never paste into a chat or a file in the repo
```
On Windows, use PowerShell `$env:NAME="value"`, or run these steps in Azure Cloud Shell (bash) from the portal.

## 2. Resource group, plan and web app
```bash
az group create -n $RG -l $LOC
az appservice plan create -g $RG -n $PLAN --is-linux --sku B1 -l $LOC
az webapp create -g $RG -p $PLAN -n $APP --runtime "PYTHON:3.12"
```
**Allowed regions (D101).** An Azure for Students subscription carries the policy "Allowed resource deployment regions"; on 16 Dec 2026 it allowed only `japaneast`, `uaenorth`, `koreacentral`, `indiasouthcentral`, `australiaeast`, and refused both `malaysiawest` and `southeastasia` (`RequestDisallowedByAzure`). Check before step 2:
```bash
az policy assignment list --query "[?contains(displayName, 'region') || contains(displayName, 'location')].{name:displayName, params:parameters}" -o json
```
If `malaysiawest` is not in the list (or step 2 is refused), run `az group delete -n $RG -y`, set `LOC=japaneast` (the demo app runs there, D101) or another listed region, and repeat. This affects the demo only; the report's target design keeps Malaysia West (D57). Q&A: the subscription only allows these regions and the demo data is simulated or public.

**Never scale out to 2 instances.** SQLite and the in-process lock assume one process on one instance.

## 3. (Optional) Blob Storage for an after-demo backup
Not needed to run. Only to copy the evidence database off the app after the presentation:
```bash
export ST=sawitsense$RANDOM      # lowercase letters/digits only
az storage account create -g $RG -n $ST -l $LOC --sku Standard_LRS --allow-blob-public-access false
az storage container create --account-name $ST -n backups --auth-mode login
```
If you ever host a model in Blob instead of the zip, a user-delegation SAS (`--as-user`) lasts at most 7 days; use ≤ 6 days (`SAWIT_MODEL_URL` / `SAWIT_MODEL_META_URL`).

## 4. App settings (secrets live only here)
Full list:

| Setting | Value | Notes |
|---|---|---|
| `SAWIT_MODE` | `cloud` | Fail-closed: demo keys off, admin token required for reads and writes (D-12, S-08) |
| `SAWIT_DEVICE_KEYS` | `soilnode-01:<key>,cam-01:<key>` | Same keys as in each device's `secrets.h` |
| `SAWIT_ADMIN_TOKEN` | `<token>` | Dashboard `?token=` |
| `SAWIT_RUNTIME_DIR` | `/home/data` | Persistent; SQLite uses `journal_mode=DELETE` here (S-19) |
| `SCM_DO_BUILD_DURING_DEPLOYMENT` | `true` | Installs `requirements.txt` on deploy |
| `WEBSITES_ENABLE_APP_SERVICE_STORAGE` | `true` | Keeps `/home` mounted |
| `SAWIT_PRELOAD_MODELS` | `1` | Loads M1 and, if present, M3/M4 at start-up so the first call on stage is fast |
| `SAWIT_DRONE_THREADS` | `1` (default) | ONNX Runtime threads for the M3/M4 drone detector; keep 1 on B1 (1 vCPU) so device POSTs stay fast |
| `SAWIT_DRONE_MODEL` | unset (default) | Optional path override. By default the app uses `models/m34_drone.onnx` from the zip, with `m34_drone.json` beside it (same name) |
| `SAWIT_MODEL` | unset (default) | Optional path override for M1 (`models/m1_ripeness.onnx` + `.json` from the zip) |
| `SAWIT_LLM_API_KEY` | **secret** (`sk-grafilab-…`) | **The only LLM setting to add** (D88). Only here and in the local git-ignored `03_software/.env`; never logged, never committed |
| `SAWIT_LLM_BASE_URL` | `https://llm.grafilab.ai/v1` (default) | Confirmed from docs.grafilab.ai (D87); the app calls `<base>/chat/completions`, non-streaming |
| `SAWIT_LLM_MODEL` | `gemini/gemini-3.6-flash` (default) | Stakeholder's console sample (D88). Override only with an ID that `grafilab_check.py` lists (`GET /v1/models`; the catalogue depends on the account currency) |
| `SAWIT_LLM_TEMPERATURE` / `SAWIT_LLM_TOP_P` | `0.2` / `0.95` (defaults) | Lower than the console sample's 1.0 on purpose: the model only rewords the connecting words between locked fact placeholders, and any changed placeholder falls back to the template, so a creative temperature would only raise the template fallback rate |
| `SAWIT_LLM_MAX_TOKENS` | `1500` (default, D102) | Room for a Gemini flash model's hidden reasoning before the 1–3 sentence answer (it reasons up to ≈ max_tokens − 30; at 400 every reply was cut off, `finish_reason` `length`); an empty or cut-off reply falls back to the template |
| `SAWIT_LLM_TIMEOUT_S` | `12` (default, D102) | Overall deadline per summary call (3.6-flash took 6–11 s at 1200–2500 tokens); on timeout the template is shown. The dashboard shows the template first and swaps in the reply, off the DB lock |
| `SAWIT_LLM_REASONING_EFFORT` | `minimal` (default, D104) | Hidden reasoning budget. Live test 16 Dec: with the field unset gemini-3.6-flash used ~1,400 reasoning tokens per summary (one cut off at 1500 → template, the cause of the estate brief's "⟦F3⟧ missing"); with `minimal` ~30 tokens and 1–3 s. `off` = not sent. If Grafilab ever answers HTTP 400 to it, the app retries once without it and stops sending it |
| `SAWIT_HARVEST_ROUND_DAYS` | `10` (optional) | Harvest round assumption |
| `SAWIT_M1_LABEL` | unset = `PROVISIONAL` (default) | D89: the M1 card and camera chip say PROVISIONAL (Indonesian training photos, domain shift on Malaysian bunches). Do not set it for the demo |

Apply the settings, the start command, HTTPS-only and the health check (**required**, every deploy):

```bash
az webapp config appsettings set -g $RG -n $APP --settings \
  SAWIT_MODE=cloud \
  SAWIT_DEVICE_KEYS="soilnode-01:$SOIL_KEY,cam-01:$CAM_KEY" \
  SAWIT_ADMIN_TOKEN="$ADMIN_TOKEN" \
  SAWIT_RUNTIME_DIR=/home/data \
  SCM_DO_BUILD_DURING_DEPLOYMENT=true \
  WEBSITES_ENABLE_APP_SERVICE_STORAGE=true \
  SAWIT_PRELOAD_MODELS=1 \
  SAWIT_DRONE_THREADS=1 \
  SAWIT_LLM_BASE_URL=https://llm.grafilab.ai/v1 \
  SAWIT_LLM_MODEL=gemini/gemini-3.6-flash \
  SAWIT_LLM_TIMEOUT_S=12 \
  SAWIT_LLM_MAX_TOKENS=1500
# LLM key: do NOT set it here on a first deploy. Add it in §4b, after the HEAD build is deployed and its prompt
# version is confirmed (D99). Only for a redeploy of an app already confirmed on p4-d104 may it be set here.
[ -n "$LLM_KEY" ] && az webapp config appsettings set -g $RG -n $APP --settings SAWIT_LLM_API_KEY="$LLM_KEY"
az webapp config set -g $RG -n $APP --always-on true --http20-enabled true \
  --startup-file "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 --proxy-headers"
az webapp update -g $RG -n $APP --https-only true
az webapp config set -g $RG -n $APP --generic-configurations '{"healthCheckPath": "/api/v1/health"}'
```
The startup command runs **one** worker (SQLite + in-process lock).

The LLM is used as soon as `SAWIT_LLM_API_KEY` is set; without it every summary is the English template. Grafilab error behaviour (D87): 401 (bad key, or a per-key **IP allowlist** that blocks Azure: leave the allowlist off, or add the App Service outbound IPs from `az webapp show -g $RG -n $APP --query outboundIpAddresses`), 403 (profile country/currency not set in the Grafilab console: set it, or every call is refused), 404 (model not in this account's catalogue) → template; **429 = out of prepaid balance**: no retry, the app stops calling for 10 minutes and the header chip reads "TEMPLATE (LLM credits)"; 500 → one retry inside the deadline. The `X-Request-Id` of a failed call is in `az webapp log tail` (never the key). A 403 **without** Grafilab's `billing_currency_unset` code (e.g. a firewall page) is reported as `http_403`, not as billing. The client never follows a redirect (the key is not forwarded) and only calls an `https://` base URL.

### 4a. Grafilab key check (stakeholder, before adding the key)
The campus network blocks grafilab.ai, so run this on a **phone hotspot** (Azure itself calls Grafilab server-side, so the deployed app is not affected):
```bash
cd CCA/03_software/src
export SAWIT_LLM_API_KEY='sk-grafilab-…'          # typed in this terminal only
../.venv/bin/python tools/grafilab_check.py      # or: --env-file ../.env
```
It lists the text/chat model IDs (`*` marks the configured one), then sends one tiny chat completion and prints HTTP status, `X-Request-Id`, latency and the reply; it never prints the key. Exit code 0 = key, model and endpoint work. If it reports 404 or the model is not listed, set `SAWIT_LLM_MODEL` to a listed ID as an extra app setting.

### 4b. Add the key (the only stakeholder step for the LLM)
Cleared by SW Verification pass 8 (D99) **only for an app built from current HEAD**. An app (or a `deploy/sawitsense.zip`) built before D98/D99 still has the older, weaker summary check, so do these steps **in this order** (D99, P8-m-2):

1. **Rebuild and redeploy from HEAD first, without the key.** `git pull` (or check that `git log -1` is the commit you were told to deploy), then run §5: `bash deploy/make_package.sh` (it deletes and rebuilds `deploy/sawitsense.zip`; never reuse an older zip) and `az webapp deploy … --src-path deploy/sawitsense.zip`. `make_package.sh` prints `summary prompt version in this zip: p4-d104 (git <commit>)`; anything else (`p1`, `p2-tokens`, `p3-d99`) means the zip is stale: stop.
2. **Confirm the running app has the current prompt version** (needs no LLM key; the admin token stays in the shell variable and is not printed):
   ```bash
   URL=https://$APP.azurewebsites.net
   curl -s -H "X-Admin-Token: $ADMIN_TOKEN" "$URL/api/v1/models" | python3 -c "import sys,json; n=json.load(sys.stdin)['nlp']; print(n['prompt_version'], n['label'])"
   # expect: p4-d104 TEMPLATE        (also in /api/v1/meta → "summary_prompt_version")
   ```
   If it prints another version, the old code is still running: redeploy (step 1) and restart the app; do **not** add the key.
3. Run the key check (§4a) on a phone hotspot. Step 3 of `grafilab_check.py` shows whether the configured model keeps the placeholders; a rejection there is safe (the app shows the template).
4. **Only then add the key:** Azure portal → **App Service** `<app-name>` → **Settings → Environment variables** → **App settings** → **+ Add**: name `SAWIT_LLM_API_KEY`, value the key → **Apply** → **Confirm** (the app restarts; if not, **Overview → Restart**). CLI equivalent: `az webapp config appsettings set -g $RG -n $APP --settings SAWIT_LLM_API_KEY="$LLM_KEY"` (never echo the variable). The key takes effect only once the **new container is up**, about 1–2 minutes after the restart (16 Dec: the first checks still showed `TEMPLATE`); wait, then run the step-2 command again (expect `p4-d104 AI-PHRASED`) and the §6 LLM check. A slot setting is not needed (one slot).

If you deploy again later (e.g. after Earth Engine), always rebuild the zip with `make_package.sh` from HEAD and repeat step 2; the key in App Settings stays set across deploys, so an old zip would run the old check with the key.

## 5. Build and deploy the code
**Earth Engine first (if you are doing it).** The satellite files are packed into the zip, not read from Azure storage. So run the Earth Engine step (`gee/RUN_EARTH_ENGINE.md`, Option A) **before** `make_package.sh`, and check that `src/static/precomputed/satellite.json` and `satellite_ndvi.png` exist. If you run Earth Engine **after** a deploy, run both commands below again (build + deploy); until then the Azure dashboard keeps showing the satellite panel as SIMULATED. The §6a evidence reset does not touch these files.
```bash
ls src/static/precomputed/satellite.json src/static/precomputed/satellite_ndvi.png   # only if you ran Earth Engine
bash deploy/make_package.sh       # prints which models went into the zip
az webapp deploy -g $RG -n $APP --src-path deploy/sawitsense.zip --type zip
```
The first deploy installs the requirements on the server (3–6 minutes). A healthy start in `az webapp log tail -g $RG -n $APP` ends with:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

## 6. Smoke-check the URL
```bash
URL=https://$APP.azurewebsites.net
curl -s $URL/api/v1/health
```
Expect `{"status":"ok","version":"0.2.6","mode":"cloud","ripeness_model":"m1-…",...}`.

One simulated reading with the **real** key:
```bash
cd src
python simulator.py --base $URL --device soilnode-01 --key "$SOIL_KEY" --scenario acidic --count 6 --interval 1
```
Expect `-> lime red ...` on the last lines. The simulator drifts from pH 5.0 towards the scenario value step by step, so the first readings are `ok`/`watch` and lime appears from reading 4–5 (that is why `--count 6`, not 3). Then open the dashboard **with the token**: `https://<app-name>.azurewebsites.net/?token=<ADMIN_TOKEN>`. Without it the panels show "offline" (403), which is intended.

LLM check (only once the key is set, §4b): the header chip should read `summaries: AI-PHRASED` (hover: the model ID), the NLP model card names `gemini/gemini-3.6-flash`, and `curl -s -H "X-Admin-Token: $ADMIN_TOKEN" "$URL/api/v1/summary/estate"` should show `"source": "llm:gemini/gemini-3.6-flash"`. If it shows `"status": "error:…"` or `"credits"`, see §4 and `curl -s -H "X-Admin-Token: $ADMIN_TOKEN" "$URL/api/v1/models"` → `nlp.last_error`. Check this **on the Azure URL**: a laptop on a network with TLS inspection may fall back to `template`, which is acceptable by design.

### 6a. Clean evidence log for the day (reset; D89)
The evidence chain lives in one SQLite file, `/home/data/sawitsense.db` (plus `images/` and `heatmaps/` beside it). There is deliberately **no reset endpoint**: a reset is a manual, logged-in step. Do it once, before the rehearsal or the presentation, with the devices and the simulator **switched off**:
```bash
az webapp ssh -g $RG -n $APP          # opens a shell in the running app container (or: portal → App Service → Development Tools → SSH → Go)
```
In that shell:
```bash
cd /home/data
TS=$(date +%Y%m%d-%H%M%S)
mkdir -p old-$TS && mv sawitsense.db* images heatmaps old-$TS/ 2>/dev/null; ls -la
exit
```
Then restart at once so the app opens a new, empty file (until the restart it may still hold the moved one):
```bash
az webapp restart -g $RG -n $APP
curl -s -H "X-Admin-Token: $ADMIN_TOKEN" "$URL/api/v1/evidence/verify"     # expect "checked":0 (or a small number once devices post)
```
Alternative without the CLI: `https://<app-name>.scm.azurewebsites.net` (Kudu, same Azure login) → **Bash** or **File manager** → `/home/data`, rename the same files, then portal → **Overview → Restart**. The old log stays in `old-<time>/` for the after-demo backup (§3); delete it afterwards if not needed. Re-run the TDS calibration (06 §5) after a reset, because the baseline lives in the same database. **Wait until `/evidence/verify` shows `"checked":0` before re-calibrating:** the old container keeps writing to the moved file for ~2 min after `az webapp restart` (17 Dec reset). To keep a baseline you already set, read it first with `GET /api/v1/devices/<id>/calibration` and POST the same `tds_baseline_ppm` / `tds_margin` / `cal_id` back once the new log is empty.

## 7. Point the devices at the cloud (S-29: prove this end-to-end first)
In each `secrets.h` (git-ignored; see `02_hardware/firmware/*/secrets.h.example`):
- `API_BASE` = `https://<app-name>.azurewebsites.net` (primary)
- `API_BASE_LOCAL` = `http://<laptop-LAN-IP>:8000` (offline backup)
- `DEVICE_KEY` = the matching key from step 1

**Network:** put both devices and the laptop on **the phone hotspot** you control (avoids venue Wi-Fi client isolation and captive portals).

**TLS root pin:** both nodes pin DigiCert Global Root G2 (+ Microsoft RSA Root CA 2017), verified against the live chain 13 Dec 2026; check the flashed `secrets.h` at rehearsal. At rehearsal, confirm on the serial monitor that the soil POST and the camera capture succeed over HTTPS to the Azure URL (no TLS handshake error).

**End-to-end checklist (rehearsal):**
1. Soil node POST over pinned TLS with the cloud key → reading appears on the dashboard; OLED shows the action.
2. Dashboard *Capture* → camera polls the command → image + class + heat-map appear.
3. Evidence chain *Verify* is green.
4. Laptop failover drill (§8).

**One key per device, used everywhere (S-02).** The same `DEVICE_KEY` goes to the cloud *and* to the laptop backup, so the laptop must run with the same `SAWIT_DEVICE_KEYS`, or it answers 401.

## 8. Laptop = offline backup only
Use only if the venue internet fails on the day.
```bash
cd CCA/03_software/src
export SAWIT_DEVICE_KEYS="soilnode-01:<soil key>,cam-01:<cam key>"
../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --env-file ../.env   # .env optional (LLM); templates otherwise
```
Open `http://localhost:8000`. The devices fail over to `API_BASE_LOCAL` by themselves (INTERFACES v0.2.2). **One backend at a time (D39):** the cloud and the laptop keep separate databases and command queues, so point the dashboard at whichever backend the devices are using; check that the mode pill (CLOUD/LOCAL) matches the OLED.

## 9. Security notes (demo scope)
- Reads and writes need the admin token in cloud mode. `/api/v1/health` stays public for monitoring.
- Heat-map and image URLs (`/static/heatmaps/…`, `/media/images/…`) are evidence-ID paths without a token. Acceptable for a demo; the production design uses Entra ID (`04_cloud_design.md`).
- The LLM receives only block IDs, readings and rule/model outputs (no names, keys, tokens or review notes).
- Rotate keys after the presentation (`az webapp config appsettings set …`).

## 10. Cost control (S-34)
- `az webapp stop` does **not** stop billing: a B1 plan bills per instance-hour whether the app runs or not.
- When idle for days, **scale the plan to F1** (free) and back to B1 before rehearsal:
  ```bash
  az webapp config set -g $RG -n $APP --always-on false   # F1 refuses Always On
  az appservice plan update -g $RG -n $PLAN --sku F1        # idle
  az appservice plan update -g $RG -n $PLAN --sku B1        # before rehearsal / presentation
  az webapp config set -g $RG -n $APP --always-on true
  ```
- After the presentation, **delete the resource group** (stops all spending):
  ```bash
  az group delete -n $RG -y
  ```
- Check spending under portal → Subscriptions → Azure for Students → Cost analysis.
