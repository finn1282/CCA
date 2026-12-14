"""Runtime configuration (environment variables, safe defaults for the local demo)."""
from __future__ import annotations

import os
from pathlib import Path


def env(name: str, default=None):
    """P4-m-2: an empty or blank value (e.g. `SAWIT_DEVICE_KEYS=` copied from .env.example) counts as unset."""
    v = os.getenv(name)
    return default if v is None or not v.strip() else v.strip()


APP_VERSION = "0.2.6"                                      # also the LLM client's User-Agent (P4-m-1)
SRC_DIR = Path(__file__).resolve().parent.parent          # 03_software/src
SW_DIR = SRC_DIR.parent                                    # 03_software
RUNTIME_DIR = Path(env("SAWIT_RUNTIME_DIR", SRC_DIR / "runtime"))
DB_PATH = Path(env("SAWIT_DB", RUNTIME_DIR / "sawitsense.db"))
HEATMAP_DIR = RUNTIME_DIR / "heatmaps"
IMAGE_DIR = RUNTIME_DIR / "images"
STATIC_DIR = SRC_DIR / "static"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
# Model: env var, else models/ next to app/ (deploy zip), else 03_software/models (repo checkout)
_pkg_model = SRC_DIR / "models" / "m1_ripeness.onnx"
MODEL_PATH = Path(env("SAWIT_MODEL", _pkg_model if _pkg_model.exists() else SW_DIR / "models" / "m1_ripeness.onnx"))
MODEL_META_PATH = MODEL_PATH.with_suffix(".json")
# M3/M4 drone model paths live in drone.py (SAWIT_DRONE_MODEL; metadata = same name with .json)

# Device credentials: "soilnode-01:key1,cam-01:key2". Default keys are for the local demo only.
# Where this server runs; shown on the dashboard ("cloud" on Azure, "local" on the laptop).
DEPLOYMENT_MODE = env("SAWIT_MODE", "local")
CLOUD = DEPLOYMENT_MODE == "cloud"
# Demo keys are active ONLY in local mode (D-12). In cloud mode keys must come from SAWIT_DEVICE_KEYS;
# if it is unset, every device request is rejected (fail closed).
_DEFAULT_KEYS = "" if CLOUD else "soilnode-01:demo-soil-key,cam-01:demo-cam-key,sim-01:demo-sim-key"
DEVICE_KEYS: dict[str, str] = dict(
    pair.split(":", 1) for pair in env("SAWIT_DEVICE_KEYS", _DEFAULT_KEYS).split(",") if ":" in pair
)
REQUIRE_DEVICE_KEY = CLOUD or env("SAWIT_REQUIRE_DEVICE_KEY", "1") == "1"
# Token for dashboard write actions (calibration, commands, reviews). Local: empty = open.
# Cloud: required — if unset, write actions are refused (fail closed).
ADMIN_TOKEN = env("SAWIT_ADMIN_TOKEN", "")

# Device → estate block mapping for devices that do not send block_id (camera).
DEVICE_BLOCKS = {"cam-01": "DEMO-A1"}

# INTERFACES v0.2 §4 — shared thresholds (D17 corrected, D25)
MOISTURE_LOW = 30.0
MOISTURE_HIGH = 80.0
PH_LIME = 4.0
PH_WATCH_TOP = 4.2
PH_TYPICAL_TOP = 5.5
PH_HIGH = 6.5
TDS_DEFAULT_MARGIN = 0.30

# Load ONNX models at start-up (Azure: first call on stage is fast)
PRELOAD_MODELS = env("SAWIT_PRELOAD_MODELS", "0") == "1"

# D89 (D85 honesty): the shipped M1 is trained on Indonesian D1 photos and grades Malaysian bunches poorly (domain
# shift), so its card / camera chip says PROVISIONAL on screen whatever the model JSON says. Set
# SAWIT_M1_LABEL=REAL_DATA only after a Malaysian re-export has been verified on the serving path.
M1_LABEL = "REAL DATA" if env("SAWIT_M1_LABEL", "PROVISIONAL").strip().upper().replace("_", " ") == "REAL DATA" \
    else "PROVISIONAL"

# Harvest round interval (days): recommended 7–13 [AHMAD2020], optimum 10–12 [MPOB-NEWS2020].
HARVEST_ROUND_DAYS = int(env("SAWIT_HARVEST_ROUND_DAYS", "10"))


def ensure_dirs() -> None:
    for d in (RUNTIME_DIR, HEATMAP_DIR, IMAGE_DIR):
        d.mkdir(parents=True, exist_ok=True)
