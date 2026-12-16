// SawitSense presentation: demo configuration (edit at the rehearsal).
// Hosting (D70d, supersedes the D39 laptop-primary option): the PRIMARY is the Azure App Service URL;
// the laptop is only the OFFLINE BACKUP (key F). One backend at a time still applies (D39 S-05).
// The admin token for the Azure dashboard goes ONLY in the git-ignored config.local.js:
//   window.SAWIT_LOCAL = { token: "..." };
window.SAWIT_CONFIG = {
  // PRIMARY = Azure App Service, e.g. "https://<app-name>.azurewebsites.net" (03_software/deploy/DEPLOY_AZURE.md).
  // SET THIS ON THE DAY. The localhost default is only for rehearsing without Azure (or use ?dash=<url>).
  DASHBOARD_URL: "https://sawitsense-16696.azurewebsites.net",
  // OFFLINE BACKUP = the laptop backend (key F), used only if Azure or the venue internet fails.
  // Same code, models and SAWIT_DEVICE_KEYS as Azure (S-02); templates if no LLM key on the laptop.
  FALLBACK_URL: "http://localhost:8000",
  // Shown by key S (simulator mode). {BASE} is replaced with the backend URL that is active at the time.
  // Against Azure (cloud mode), add: --device <id> --key <key> using a key from SAWIT_DEVICE_KEYS.
  SIMULATOR_CMD: "cd 03_software/src && ../.venv/bin/python simulator.py --scenario cycle --interval 2 --base {BASE}",
  // Shown by key S too. If the laptop BACKUP is active (after F) and its backend crashes, F has nowhere else to go:
  // restart it with this command (same SAWIT_RUNTIME_DIR keeps the evidence log), then press U.
  // Add SAWIT_DEVICE_KEYS=... if the devices use real keys.
  RESTART_CMD: "cd 03_software/src && SAWIT_RUNTIME_DIR=<demo runtime dir> ../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000",
  // Camera offline: post the prepared D1 test-split photo once (cam-01; the original file of the A5 print, checked through /infer, D85/D86),
  // so the camera panel still shows a grade + heat-map. Against Azure, add --cam-key <cam-01 key from SAWIT_DEVICE_KEYS>.
  CAMERA_CMD: "cd 03_software/src && ../.venv/bin/python simulator.py --image <D1 test photo .jpg> --count 1 --base {BASE}",
  // Dashboard zoom inside the demo frame. 1 = 100 % (D109 check, 16 Dec: every D106 view fits the ~1,520 x 960 CSS px frame
  // without scrolling: Estate, Decisions, Harvest, Screening with all three cascade columns, Evidence). If the back row
  // cannot read it on the real projector, try 1.15 (Estate brief and Screening ground-check list then need scrolling).
  FRAME_ZOOM: 1,
  // How often the demo scene checks GET /api/v1/health (ms).
  HEALTH_INTERVAL_MS: 5000
};
