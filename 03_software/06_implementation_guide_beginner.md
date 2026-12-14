# 06 — SawitSense Implementation Guide (beginner)

> Internal build doc (D20). It assumes no prior experience: follow the steps in order and copy each command exactly.
> - You need a laptop running Windows, macOS or Linux, with Python 3.11 or newer and git.
> - **Steps that need an account (Google Colab, Earth Engine, Azure, the LLM provider) are run by the stakeholder (D31).** They are linked here, not repeated.

## Contents
1. Get the code
2. Install
3. Run backend + dashboard + simulator (no hardware needed)
4. Connect the real devices (soil node + camera)
5. Calibrate on the day
6. Get the trained models (Colab: M1 ripeness, M3/M4 drone)
7. Satellite panel (Earth Engine)
8. Deploy to the cloud (Azure) and the fallbacks
9. Demo-day checklist
10. Troubleshooting

---

## 1. Get the code
```bash
git clone https://github.com/finn1282/CCA.git
cd CCA/03_software
```

## 2. Install (one time)
**Linux / macOS:**
```bash
python3 -m venv .venv
.venv/bin/pip install -r src/requirements.txt
```
**Windows (PowerShell):**
```powershell
py -m venv .venv
.venv\Scripts\pip install -r src\requirements.txt
```
On Windows, replace `.venv/bin/python` with `.venv\Scripts\python` in every later command.

Check that everything works. You should see about `148 passed` (the number grows as tests are added), then a list of `PASS …` lines ending in `SMOKE TEST PASSED (all assertions)`:
```bash
cd src
../.venv/bin/python -m pytest -q
PY=../.venv/bin/python ./smoke_test.sh
```
`smoke_test.sh` needs bash. On Windows, run it in Git Bash, or skip it; the pytest suite covers the same ground.

All tests live in `src/tests/`, so this one `pytest -q` (run from `src/`) collects every suite: API and rules, the frozen device contract (`test_device_contract.py`), the NLP client (`test_nlp.py`) and the drone detector (`test_drone*.py`, which use a tiny synthetic ONNX model, so they pass without the real drone model). The smoke test also calls `/models`, `/summary/estate`, `/summary/{id}`, `/drone/tiles` and `/infer/drone`; with no drone model in `models/` it expects the 503 "not yet available" answer instead of detections.

## 3. Run backend + dashboard + simulator (no hardware)
1. **Terminal 1, the backend.** Run from `03_software/src`:
   ```bash
   ../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
   Leave it running. `--host 0.0.0.0` lets the devices on the same Wi-Fi reach it.
2. **Browser:** open http://localhost:8000. The dashboard's top bar shows **LOCAL** and **live**.
3. **Terminal 2, the simulator.** It plays the role of the soil node:
   ```bash
   ../.venv/bin/python simulator.py --scenario cycle --interval 2
   ```
   The tiles and chart update. The recommendation card walks through OK → IRRIGATE → LIME → … with reasons and counterfactuals.
4. In the **TDS calibration** card, choose `sim-01` and click **Use current reading**. The fertilise / skip-fertiliser rules (SIMULATED agronomy) now become active.
5. Try **Approve / Override**, **Verify chain** and **MSPO audit pack ↗** in the evidence card.
6. Optional: send a bunch photo, once the model exists (§6). Use a D1 test-split photo (how to pick one: §9):
   ```bash
   ../.venv/bin/python simulator.py --count 1 --image path/to/ffb.jpg
   ```
   The simulator shrinks the photo to ≤ 1600 px before upload, because the API accepts at most 5 MB (S-23). If you upload some other way, use files under 5 MB.
7. Mobile harvester view: http://localhost:8000/harvester. You can open it on a phone using the laptop's IP address.
8. **Drone panel (D5).** If `models/m34_drone.onnx` + `.json` are present (§6), pick a tile and click **Run detector**. Boxes appear on the tile; the two sliders change the palm-count and Ganoderma thresholds in the browser. Without the model the panel says **NOT AVAILABLE**.

**Dashboard endpoints added in the D70 build** (all under `/api/v1`, full detail in `05_api_spec.md`; locally they are open, in cloud mode they need the admin token):
| Endpoint | What it gives |
|---|---|
| `GET /models` | One card per model (M1–M7, F2 crew allocation, NLP) with its status label (e.g. PROVISIONAL, SIMULATED). No metric numbers by default (S-27) |
| `GET /summary/estate` | Plain-language estate brief: English template, or LLM phrasing once `SAWIT_LLM_API_KEY` is set (base URL and model default to Grafilab `gemini/gemini-3.6-flash`) |
| `GET /summary/{evidence_id}` | Plain-language summary of one decision record |
| `GET /drone/tiles` | The bundled D4 drone tiles the detector can run on |
| `POST /infer/drone` | **Admin action** (sends `X-Admin-Token` when `SAWIT_ADMIN_TOKEN` is set). Body `{"tile": "<name from /drone/tiles>"}` or a JPEG ≤ 5 MB. Answers 503 with `not_yet_available` when no drone model is loaded |

Quick check from a terminal (local, no token set):
```bash
curl -s localhost:8000/api/v1/models | head -c 300; echo
curl -s localhost:8000/api/v1/drone/tiles
curl -s -X POST localhost:8000/api/v1/infer/drone -H 'Content-Type: application/json' -d '{"tile":"<name from /drone/tiles>"}' | head -c 300; echo
```

Stop the servers with **Ctrl+C**. The data is kept in `src/runtime/sawitsense.db`. Delete that file to start fresh before a rehearsal.

## 4. Connect the real devices
Hardware assembly and flashing are in `02_hardware/` (assembly guide + firmware).

1. Find the laptop's IP address on the Wi-Fi:
   - Linux: `ip addr`
   - macOS: `ipconfig getifaddr en0`
   - Windows: `ipconfig`, then look for "IPv4 Address"
2. In each device's `secrets.h`, which is git-ignored (start from `secrets.h.example`):
   - `API_BASE_LOCAL = "http://<laptop-ip>:8000"`
   - `API_BASE = "https://<app>.azurewebsites.net"` (cloud; optional)
   - `DEVICE_ID`: `soilnode-01` for the soil node, `cam-01` for the camera
   - `DEVICE_KEY`: the key for that device
3. **Keys must match on the laptop (S-02).** Each device has **one** key, which it sends to the cloud and to the laptop.
   - If you flashed the demo keys (`demo-soil-key`, `demo-cam-key`), the laptop accepts them with no extra step.
   - If you flashed **real** keys (the same ones set on Azure), start the laptop backend with the same keys:
     ```bash
     export SAWIT_DEVICE_KEYS="soilnode-01:<soil key>,cam-01:<cam key>"     # PowerShell: $env:SAWIT_DEVICE_KEYS="..."
     ../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
     ```
     Otherwise the laptop answers 401 and the fallback silently fails.
4. Power the soil node. Within about 10 s the dashboard shows `soilnode-01`. The OLED shows the action, tagged **LAN** (laptop) or **CLOUD**.
5. **Camera:** click **Capture** on the dashboard. The camera polls every 2–3 s, takes a photo, and the result plus heat-map appear in the camera card. Repeated clicks are merged, and a capture older than 60 s expires.
6. **One backend at a time (D39).** The laptop and the cloud keep **separate** databases and command queues. Point both devices *and* the dashboard at the same backend, and check that the dashboard's pill (LOCAL/CLOUD) matches the OLED tag.

## 5. Calibrate on the day (5 minutes)
1. **pH:** two-point calibration with the 4.01 and 6.86 buffers, following `02_hardware/` (firmware calibration mode).
2. **TDS baseline (three-cup demo, D33):** put the probe in the **REFERENCE cup**, wait for 2–3 readings, then click **TDS calibration → Use current reading** for `soilnode-01`. Keep the margin at 0.30. Always set the baseline from the reference cup, never from the plain or the nutrient cup.
3. The node fetches its baseline at boot and every 5 minutes (`GET /devices/{id}/calibration`, INTERFACES v0.2.5) for LOCAL mode. To pass it on immediately, press the node's reset button.
4. Demo beats: nutrient cup (extra NPK) → **SKIP FERTILISER**; plain-water cup → **FERTILISE**; dry soil → **IRRIGATE**.

## 6. Get the trained models
Full training runs only on a **Google Colab T4 GPU** (D74/D75); the notebooks stop if there is no GPU. The laptop only runs the exported ONNX files.

| Model | Colab guide | Files to copy into `03_software/models/` (git-ignored, never commit them) |
|---|---|---|
| M1 ripeness (camera) | `training/RUN_ON_COLAB.md` | `m1_ripeness.onnx`, `m1_ripeness.json` (optionally `m1_metrics.json`) |
| M3/M4 drone (Ganoderma screening + palm count) | `training/colab/RUN_M34_ON_COLAB.md` | `m34_drone.onnx`, `m34_drone.json` (optionally `m34_metrics.json`) |

Download the files from your Drive (`MyDrive/sawitsense/…`, as the notebook prints at the end), put them in `models/`, then restart the backend. `curl localhost:8000/api/v1/health` shows the `ripeness_model` version, and `GET /api/v1/models` shows both model cards. The metric files stay internal; the dashboard does not show the numbers (S-27).

Older paths, kept as alternatives:
- **Kaggle GPU (M1 only):** `training/RUN_ON_KAGGLE.md`.
- **CPU fallback for M1 (PROVISIONAL model, D2 only; small runs only on a weak laptop, D75):**
  ```bash
  .venv/bin/pip install -r training/requirements.txt
  .venv/bin/python training/ripeness/train_m1.py --d1 data/raw/d1 --d2 data/raw/d2 --workers 2
  ```
  Without D1, run with `--d2 data/raw/d2` only. That produces a **PROVISIONAL** model trained on D2 alone; the `-provisional` suffix in the model version shows this.
  - Get D2 images with `python scripts/fetch_d2_github.py data/raw/d2`.
  - Get D1 from https://data.mendeley.com/datasets/424y96m6sw/1 and unzip it into `data/raw/d1`.

## 7. Satellite panel (stakeholder, Earth Engine)
Follow `gee/RUN_EARTH_ENGINE.md`. Afterwards, commit `src/static/precomputed/satellite.json` and `satellite_ndvi.png`; they are small. Until then, the panel shows a labelled SIMULATED placeholder.

## 8. Deploy to the cloud
- Azure App Service (stakeholder): `deploy/DEPLOY_AZURE.md`. `deploy/make_package.sh` puts both models from `models/` into the zip; check that it prints `model: m1_ripeness included` and `model: m34_drone included`.
- **LLM summaries (optional, stakeholder, D87/D88):** the app already defaults to Grafilab (`https://llm.grafilab.ai/v1`, model `gemini/gemini-3.6-flash`); the only step is the key.
  1. Create a key at app.grafilab.ai/api (looks like `sk-grafilab-…`). Set the profile country/currency in the console (otherwise every call is refused), and leave the key's IP allowlist off (or add the App Service outbound IPs).
  2. Check it on a **phone hotspot** (the campus network blocks grafilab.ai): `cd src && export SAWIT_LLM_API_KEY='sk-grafilab-…' && ../.venv/bin/python tools/grafilab_check.py`. It lists the model IDs, sends one tiny request and prints status, `X-Request-Id`, latency and the reply (never the key). Exit 0 = OK.
  3. Azure portal → App Service → **Settings → Environment variables** → add `SAWIT_LLM_API_KEY` → **Apply** → restart (DEPLOY_AZURE §4b). Locally, put the same line in the git-ignored `03_software/.env` and start uvicorn with `--env-file ../.env`. Never commit the key.
  4. The header chip turns to `summaries: AI-PHRASED`. `TEMPLATE (LLM credits)` means the prepaid balance ran out (HTTP 429); the app then uses templates, which is fine for the demo.
- If Azure is not available, see `deploy/ALTERNATIVES.md`. The laptop-local setup (§3–4) is the first-class fallback.

## 9. Demo-day checklist
- [ ] `git pull`, then `pytest` and `smoke_test.sh` pass on the presenting laptop.
- [ ] The model files (M1 and M3/M4) are in `models/`; `/api/v1/health` shows `ripeness_model`, and a drone tile run on the dashboard draws boxes.
- [ ] `src/runtime/sawitsense.db` has been deleted for a clean evidence log. Optionally pre-load a short history by running the simulator for 2 minutes.
- [ ] **One backend chosen (D39)**, either the laptop or the cloud. Devices, dashboard and keys all point at it.
- [ ] Phone hotspot ready as Wi-Fi plan B.
- [ ] TDS baseline set and pH calibrated.
- [ ] Printed FFB photos ready for the camera, plus the same files on the laptop as the camera-offline fallback (`python simulator.py --count 1 --image <file>`). Use only **D1 (Indonesia) photos from the model's held-out test split** (D85), never training or validation photos. The shipped M1 grades Malaysian D2 photos poorly, so do not use D2 FFBtest images. To pick them (Linux, macOS or Colab; d1.zip from https://data.mendeley.com/datasets/424y96m6sw/1):
  ```bash
  cd training/ripeness
  ../../.venv/bin/python d1_test_photos.py ~/Downloads/d1.zip --per-class 4 --copy-to ~/demo_photos
  ```
  The script rebuilds the training split (seed 42, 70/15/15) and must print `OK: counts match the shipped model's test split`. If it prints a WARNING instead, do not use those photos. From `~/demo_photos/<class>/`, choose **1–2 photos per class** (unripe, underripe, ripe, overripe). Print each in colour, about A5 (15 × 20 cm), with the bunch filling most of the page, so that the ESP32-CAM can frame it from about 30–40 cm. **Before demo day**, hold each print to the camera once and check the grade that `/infer` returns on the dashboard. Keep only the prints that are graded correctly, and use the same files for the fallback.
- [ ] For cloud, the dashboard is opened as `https://…/?token=<admin token>`.
- [ ] The simulator is ready in a terminal, in case the soil node fails: `python simulator.py --scenario acidic --interval 3`.

## 10. Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| Dashboard pill "offline" | Backend not running / wrong URL, or (cloud) missing `?token=` | Start uvicorn; open with `?token=` |
| Node OLED "LOCAL" only | Laptop unreachable (firewall, different Wi-Fi) | Allow port 8000 in the firewall; put laptop and node on the same hotspot |
| `401` in the backend log | Key mismatch between `secrets.h` and `SAWIT_DEVICE_KEYS` | See §4.3 |
| Ripeness card says model unavailable (503) | No `models/m1_ripeness.onnx` | §6 |
| Drone panel says NOT AVAILABLE / `/infer/drone` 503 | No `models/m34_drone.onnx` + `.json` | §6, then restart the backend |
| `/infer/drone` 403 | `SAWIT_ADMIN_TOKEN` set but the dashboard was opened without `?token=` | Open with `?token=<admin token>` |
| No fertilise / skip advice | TDS baseline not set | §5.2 |
| Capture does nothing | Camera on a different backend, or offline > 60 s | §4.6; press Capture again |
| `Address already in use` | Another backend is already running | Stop it (one backend at a time) or use `--port 8001` |
