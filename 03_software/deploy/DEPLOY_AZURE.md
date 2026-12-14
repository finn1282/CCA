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
   - the LLM settings for the plain-language summaries (optional; **TO CONFIRM by the stakeholder** from the provider console): base URL, model ID, API key. Without them the dashboard uses the English templates, which is fine for the demo.

## 1. Set variables (one terminal session)
```bash
cd CCA/03_software
export RG=sawitsense-rg
export LOC=malaysiawest          # if step 2 says "not allowed / not available", use: southeastasia
export APP=sawitsense-$RANDOM    # must be globally unique; note the final name
export PLAN=sawitsense-plan
export SOIL_KEY='paste-soil-node-key'
export CAM_KEY='paste-camera-key'
export ADMIN_TOKEN='paste-admin-token'
# Optional LLM (values TO CONFIRM from the provider console; leave empty to use templates)
export LLM_BASE_URL=''           # OpenAI-compatible base URL ending before /chat/completions, e.g. https://<host>/v1
export LLM_MODEL=''
export LLM_KEY=''                # never commit, never paste into a chat or a file in the repo
```
On Windows, use PowerShell `$env:NAME="value"`, or run these steps in Azure Cloud Shell (bash) from the portal.

## 2. Resource group, plan and web app
```bash
az group create -n $RG -l $LOC
az appservice plan create -g $RG -n $PLAN --is-linux --sku B1 -l $LOC
az webapp create -g $RG -p $PLAN -n $APP --runtime "PYTHON:3.12"
```
If `malaysiawest` is refused (student subscriptions restrict regions), run `az group delete -n $RG -y`, set `LOC=southeastasia` and repeat. This affects the demo only; the report keeps Malaysia West.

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
| `SAWIT_LLM_BASE_URL` | **TO CONFIRM** | OpenAI-compatible base URL (the app calls `<base>/chat/completions`) |
| `SAWIT_LLM_MODEL` | **TO CONFIRM** | Model ID from the provider console |
| `SAWIT_LLM_API_KEY` | **secret, TO CONFIRM** | Only here and in the local git-ignored `03_software/.env`; never logged |
| `SAWIT_LLM_TIMEOUT_S` | `6` (default) | Overall deadline per summary call; on timeout the template is shown |
| `SAWIT_HARVEST_ROUND_DAYS` | `10` (optional) | Harvest round assumption |

The LLM is used only when base URL, model and key are all set; otherwise every summary is the English template.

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
  SAWIT_LLM_BASE_URL="$LLM_BASE_URL" \
  SAWIT_LLM_MODEL="$LLM_MODEL" \
  SAWIT_LLM_API_KEY="$LLM_KEY" \
  SAWIT_LLM_TIMEOUT_S=6
az webapp config set -g $RG -n $APP --always-on true --http20-enabled true \
  --startup-file "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 --proxy-headers"
az webapp update -g $RG -n $APP --https-only true
az webapp config set -g $RG -n $APP --generic-configurations '{"healthCheckPath": "/api/v1/health"}'
```
The startup command runs **one** worker (SQLite + in-process lock).

## 5. Build and deploy the code
```bash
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
python simulator.py --base $URL --device soilnode-01 --key "$SOIL_KEY" --scenario acidic --count 3 --interval 1
```
Expect `-> lime red ...` on the last lines. Then open the dashboard **with the token**: `https://<app-name>.azurewebsites.net/?token=<ADMIN_TOKEN>`. Without it the panels show "offline" (403), which is intended.

LLM check (only if §4 LLM settings are set): the plain-language summary chip should read `AI-PHRASED`, and `curl -s "$URL/api/v1/summary/estate?token=$ADMIN_TOKEN"` should show `"source": "llm:<model>"`. Check this **on the Azure URL**: a laptop on a network with TLS inspection may fall back to `template`, which is acceptable by design.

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
