"""PASS_D70_P5 (D93): offline check of gee/ndvi_estate.py output vs the app, with NO Earth Engine login.

    python p5_gee_static.py <snapshot of 03_software (git archive)>

1. Static: collection IDs / API calls in ndvi_estate.py.
2. Runs the snapshot's real ndvi_estate.py with a STUB `ee` module (in a temp dir on sys.path; earthengine-api is not
   installed) that returns synthetic NDVI (block C2 drops in the latest month, one cloudy month). The stub does NOT
   model EE semantics (e.g. property loss in band math) — that part is a static/doc finding.
3. Before/after: /api/v1/satellite, /screening, /models M5, estate summary facts via TestClient in fresh processes.
4. make_package.sh in the snapshot → satellite.json + PNG inside the zip.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile

sw = os.path.abspath(sys.argv[1])
src = os.path.join(sw, "src")
PY = sys.executable
rows = []


def chk(name, cond, ev):
    rows.append((name, "PASS" if cond else "**FAIL**", str(ev).replace("|", "/")))


code = open(os.path.join(sw, "gee", "ndvi_estate.py"), encoding="utf-8").read()
for cid in ("COPERNICUS/S2_SR_HARMONIZED", "GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED", "BIOPAMA/GlobalOilPalm/v1"):
    chk(f"collection {cid}", cid in code, "referenced")
chk("Descals asset version", "GlobalOilPalm/v1_2" in code, "v1 is marked deprecated in the EE catalog (superseded by "
    "BIOPAMA/GlobalOilPalm/v1_2); v1 still loads")
m = re.search(r"def ndvi\(img\):\n(.*?)\n\n", code, re.S)
body = m.group(1) if m else ""
keeps_time = "copyProperties" in body or "system:time_start" in body or "set(" in body
chk("ndvi() keeps system:time_start before the later filterDate", keeps_time,
    "normalizedDifference drops input properties (EE apidocs); the mapped collection is filterDate'd per month "
    "afterwards (lines 82, 100, 126)" if not keeps_time else "kept")

STUB = r'''
import math
_MONTH = {}
class _O:
    def __init__(self, **kw): self.__dict__.update(kw)
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        return lambda *a, **k: _O(**{**self.__dict__})
class Date(_O):
    def __init__(self, s): self.s = s
    def advance(self, *a): return self
class Geometry: Rectangle = staticmethod(lambda c: _O(c=c))
class Feature:
    def __init__(self, g, p): self.p = p
class FeatureCollection:
    def __init__(self, f): self.f = f
    def getInfo(self): return {"features": [{"properties": x.p} for x in self.f]}
class Reducer:
    mean = median = stdDev = staticmethod(lambda: _O())
class _Num:
    def __init__(self, v): self.v = v
    def getInfo(self): return self.v
def _val(month, bid):
    if month.endswith("-06-01"): return None                           # cloudy month: no clear pixels
    i = int(month[2:4]) * 12 + int(month[5:7])
    v = 0.78 + 0.02 * math.sin(i + sum(map(ord, bid)) % 7)
    return v - 0.12 if (bid == "C2" and _MONTH.get("last") == month) else v
class Image(_O):
    def __init__(self, *a, **kw): self.__dict__.update(kw)
    def clip(self, *a): return self
    def reduceRegions(self, collection=None, **k):
        m = self.__dict__.get("month")
        return _O(getInfo=lambda: {"features": [{"properties": {**x.p, **({"mean": _val(m, x.p["block_id"])}
                  if _val(m, x.p["block_id"]) is not None else {})}} for x in collection.f]})
    def reduceRegion(self, *a, **k):
        m = self.__dict__.get("month")
        v = _val(m, "est")
        return _O(get=lambda b: _Num(v))
    def getThumbURL(self, *a): return "stub://thumb.png"
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        return lambda *a, **k: type(self)(**self.__dict__)
class ImageCollection(Image):
    def filterDate(self, start, end): return ImageCollection(month=start.s)
    def median(self): return Image(**self.__dict__)
class batch: Export = _O()
def Initialize(project=None): pass
'''
stub_dir = tempfile.mkdtemp(prefix="p5ee_", dir=os.path.dirname(sw))
open(os.path.join(stub_dir, "ee.py"), "w").write(STUB)
runner = f'''
import sys, runpy, urllib.request
sys.path.insert(0, {stub_dir!r})
import ee, gee_months
urllib.request.urlretrieve = lambda u, p: open(p, "wb").write(b"\\x89PNG\\r\\n\\x1a\\n stub")
ms = gee_months.month_starts(24); ee._MONTH["last"] = ms[-1]
sys.argv = ["ndvi_estate.py"]
runpy.run_path({os.path.join(sw, "gee", "ndvi_estate.py")!r}, run_name="__main__")
'''
open(os.path.join(stub_dir, "gee_months.py"), "w").write(
    "import importlib.util,sys\nsys.path.insert(0, %r)\n" % stub_dir +
    "s=importlib.util.spec_from_file_location('n', %r)\n" % os.path.join(sw, "gee", "ndvi_estate.py") +
    "m=importlib.util.module_from_spec(s); s.loader.exec_module(m); month_starts=m.month_starts\n")

probe = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from fastapi.testclient import TestClient
from app.main import app
from app import nlp
c = TestClient(app)
sat = c.get("/api/v1/satellite").json()
scr = c.get("/api/v1/screening").json()
m5 = [x for x in c.get("/api/v1/models").json()["models"] if x["id"] == "M5"][0]
est = c.get("/api/v1/summary/estate?llm=false").json()
print(json.dumps({"sat_keys": sorted(sat), "sat_available": sat.get("available"), "simulated": sat.get("simulated"),
  "s1_source": scr["stage1_satellite"]["source"], "flagged": [b["block_id"] for b in scr["stage1_satellite"]["flagged"]],
  "flag_z": [b["ndvi_z"] for b in scr["stage1_satellite"]["flagged"]], "m5_status": m5["status"], "m5_data": m5["data"],
  "estate_text": est.get("text"), "img": sat.get("image"),
  "png": c.get(sat["image"]).status_code if sat.get("image") else None}))
'''


def run_probe():
    env = {k: v for k, v in os.environ.items() if not k.startswith("SAWIT_")}
    env["SAWIT_RUNTIME_DIR"] = tempfile.mkdtemp(prefix="p5sat_rt_")
    p = subprocess.run([PY, "-c", probe, src], env=env, capture_output=True, text=True, timeout=180, cwd=src)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return {"error": (p.stdout + p.stderr)[-600:]}


pre = os.path.join(src, "static", "precomputed")
before = run_probe()
chk("before: /satellite unavailable, SIMULATED everywhere", before.get("sat_available") is False and
    before.get("s1_source", "").startswith("SIMULATED") and before.get("m5_status") == "SIMULATED",
    json.dumps({k: before.get(k) for k in ("sat_available", "s1_source", "m5_status", "flagged")}))

env = {k: v for k, v in os.environ.items()}
env["EE_PROJECT"] = "stub-project"
p = subprocess.run([PY, "-c", runner], env=env, capture_output=True, text=True, timeout=120, cwd=sw)
chk("ndvi_estate.py runs end-to-end on the stub", p.returncode == 0 and os.path.exists(os.path.join(pre, "satellite.json")),
    (p.stdout.strip().splitlines() or [""])[-1][:120] + (p.stderr[-300:] if p.returncode else ""))
sat = json.load(open(os.path.join(pre, "satellite.json"))) if os.path.exists(os.path.join(pre, "satellite.json")) else {}
ids = [b["block_id"] for b in sat.get("blocks", [])]
est_ids = [b["block_id"] for b in json.load(open(os.path.join(pre, "estate_blocks.json")))["blocks"]]
chk("block IDs = estate_blocks.json IDs (S-24)", sorted(ids) == sorted(est_ids), ids)
need = {"available", "source", "attribution", "months", "estate_ndvi", "image", "blocks", "latest_month"}
chk("top-level keys read by /satellite, D5, cascade", need <= set(sat) and "simulated" not in sat, sorted(sat))
chk("per-block keys (block_id, ndvi_latest, ndvi_z_latest, series)", all({"block_id", "ndvi_latest", "ndvi_z_latest",
    "series"} <= set(b) for b in sat.get("blocks", [])), "all 9 blocks")
chk("months / estate_ndvi / series same length", bool(sat) and all(len(b["series"]) == len(sat["months"]) for b in sat["blocks"])
    and len(sat["estate_ndvi"]) == len(sat["months"]), f"{len(sat.get('months', []))} months; cloudy month = null")
c2 = next((b for b in sat.get("blocks", []) if b["block_id"] == "C2"), {})
chk("synthetic anomaly flagged (C2 z ≤ −1.5)", (c2.get("ndvi_z_latest") or 0) <= -1.5, f"C2 z {c2.get('ndvi_z_latest')}")

after = run_probe()
chk("after: /satellite REAL (available, no simulated flag)", after.get("sat_available") is True and
    not after.get("simulated"), json.dumps({k: after.get(k) for k in ("sat_available", "simulated")}))
chk("after: cascade stage-1 source = Sentinel-2 (SIMULATED gone)", "SIMULATED" not in after.get("s1_source", "SIM")
    and "Sentinel-2" in after.get("s1_source", ""), after.get("s1_source"))
chk("after: /models M5 REAL DATA", after.get("m5_status") == "REAL DATA", after.get("m5_status"))
chk("after: flagged list from satellite.json", after.get("flagged") == ["C2"], f"{after.get('flagged')} z {after.get('flag_z')}")
chk("after: PNG served", after.get("png") == 200, f"{after.get('img')} → {after.get('png')}")
chk("after: estate brief names the flagged block", "C2" in (after.get("estate_text") or ""), after.get("estate_text"))

js = open(os.path.join(src, "static", "app.js"), encoding="utf-8").read()
chk("dashboard: REAL DATA chip when blocks && !simulated", 'const real = satData && satData.blocks && !satData.simulated'
    in js and 'lab(real ? "REAL DATA" : "SIMULATED")' in js, "app.js renderCascade()")

p = subprocess.run(["bash", "deploy/make_package.sh"], cwd=sw, capture_output=True, text=True, timeout=300)
zp = os.path.join(sw, "deploy", "sawitsense.zip")
names = zipfile.ZipFile(zp).namelist() if os.path.exists(zp) else []
chk("deploy zip contains satellite.json + PNG", "static/precomputed/satellite.json" in names and
    "static/precomputed/satellite_ndvi.png" in names, [n for n in names if "satellite" in n])

print("| check | result | evidence |\n|---|---|---|")
for n_, v, e in rows:
    print(f"| {n_} | {v} | {e} |")
print(f"\n{sum(v == 'PASS' for _, v, _ in rows)}/{len(rows)} pass")
