"""Capture fixture JSON for the design prototype from a LOCAL SawitSense app (never Azure).

Usage (app running locally, e.g. on a scratch SAWIT_RUNTIME_DIR, fed by simulator.py):
    python capture_fixtures.py http://127.0.0.1:8765 normal
Writes prototype/fixtures/<state>/*.json and copies referenced images to prototype/fixtures/assets/.
File name rule (same as api.js): path without "/api/v1/", "/" -> "~", "?" -> "@", then ".json".
Stdlib only.
"""
import json, pathlib, re, sys, urllib.request

BASE, STATE = sys.argv[1].rstrip("/"), sys.argv[2]
HERE = pathlib.Path(__file__).resolve().parent.parent / "fixtures"
OUT, ASSETS = HERE / STATE, HERE / "assets"
OUT.mkdir(parents=True, exist_ok=True); ASSETS.mkdir(parents=True, exist_ok=True)
assert re.match(r"^https?://(127\.0\.0\.1|localhost)(:\d+)?$", BASE), "local app only"


def name(path):
    return path.replace("/", "~").replace("?", "@").lstrip("~") + ".json"


def get(path):
    with urllib.request.urlopen(BASE + "/api/v1" + path, timeout=30) as r:
        data = json.load(r)
    (OUT / name(path)).write_text(json.dumps(data, indent=1, ensure_ascii=False))
    return data


def asset(url):
    if not url or not url.startswith("/"):
        return
    url = url.split("?")[0]
    dst = ASSETS / url.lstrip("/")
    if dst.exists():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(BASE + url, timeout=30) as r:
        dst.write_bytes(r.read())


latest = get("/latest")
get("/meta"); get("/models"); get("/evidence/verify"); get("/summary/estate?llm=false")
get("/screening"); sat = get("/satellite"); tiles = get("/drone/tiles")
asset(sat.get("image"))
for t in tiles.get("tiles", []):
    asset(t.get("url"))
for crew in range(5, 61, 5):
    plan = get(f"/harvest/plan?crew={crew}")
get("/compliance/coverage")
for b in plan.get("blocks", []):
    get(f"/compliance/coverage?block_id={b['block_id']}")
devs = {s["device_id"] for s in latest["soil"]}
for d in devs:
    get(f"/readings?device_id={d}&limit=60"); get(f"/devices/{d}/calibration")
evs = get("/evidence?limit=200")
for e in evs:
    get(f"/evidence/{e['evidence_id']}")
    asset((e.get("record") or {}).get("image"))
    asset(((e.get("record") or {}).get("output") or {}).get("heatmap_url"))
    if e["kind"] not in ("review", "calibration"):
        get(f"/summary/{e['evidence_id']}?llm=false")
r = latest.get("ripeness")
if r:
    asset(r.get("heatmap_url")); asset(r.get("image_url"))
print(f"{STATE}: {len(list(OUT.glob('*.json')))} files, {len(evs)} evidence records")
