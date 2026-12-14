"""PASS_D70_P4 live checks against a running server (uvicorn), black box over HTTP.

    python p4_live.py <base url> <phase> [admin token]
phase "populate": soil readings (simulator-like), one ripeness photo, one drone run.
phase "leak":     GET every GET route from /openapi.json (+ the dashboard pages) with default parameters and look for
                  metric keys / metric-like numbers (S-27, D51); M1 PROVISIONAL label; NLP card.
phase "key":      like "leak" but also asserts the key (argv[4]) appears in no response.
"""
import json
import re
import sys
import urllib.error
import urllib.request

base, phase = sys.argv[1].rstrip("/"), sys.argv[2]
TOKEN = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
KEY = sys.argv[4] if len(sys.argv) > 4 else None
SOIL = {"X-Device-Id": "soilnode-01", "X-Device-Key": "demo-soil-key", "Content-Type": "application/json"}


def req(method, path, body=None, headers=None):
    h = dict(headers or {})
    if TOKEN:
        h["X-Admin-Token"] = TOKEN
    url = base + path
    if TOKEN and method == "GET":
        url += ("&" if "?" in url else "?") + "token=" + TOKEN
    r = urllib.request.Request(url, data=body, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


METRIC_KEY = re.compile(r"metric|accuracy|recall|precision|map50|map_|mae|rmse|f1|auc|iou|top1|score_test|"
                        r"test_n|val_|eval", re.I)
PER_PRED = re.compile(r"confidence|prob|score$|^p$|lat|lon|ndvi|^x|^y|^w|^h|cx|cy|bbox|pct|ph|tds|temp|margin|"
                      r"threshold|baseline|rssi|z|value|weight|limit|min|max|risk|rate|ratio|area|cam|share", re.I)


def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, path + [str(k)], out)
    elif isinstance(o, list):
        for i, v in enumerate(o[:200]):
            walk(v, path + ["[]"], out)
    else:
        out.append((path, o))
    return out


if phase == "populate":
    import datetime as dt
    seq = 900
    for m, p, t in ((24, 5.0, 400), (55, 5.5, 450), (85, 5.0, 400), (50, 3.9, 400), (None, None, None), (60, 6.0, 1400)):
        seq += 1
        b = {"device_id": "soilnode-01", "block_id": "DEMO-A1", "fw_version": "0.2.6", "seq": seq,
             "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "soil_moisture_pct": m,
             "soil_ph": p, "tds_ppm": t, "soil_temp_c": 27.5, "buffered": False}
        st, body = req("POST", "/api/v1/readings", json.dumps(b).encode(), SOIL)
        print("reading", st, json.loads(body).get("action"))
    jpg = open(sys.argv[4] if len(sys.argv) > 4 else "photo.jpg", "rb").read()
    st, body = req("POST", "/api/v1/infer/ripeness", jpg, {"Content-Type": "image/jpeg", "X-Device-Id": "cam-01", "X-Device-Key": "demo-cam-key"})
    print("ripeness", st, body[:160])
    st, body = req("POST", "/api/v1/infer/drone", b'{"tile":"d4-test-01"}', {"Content-Type": "application/json"})
    print("drone", st, body[:160])
    sys.exit(0)

st, raw = req("GET", "/openapi.json")
spec = json.loads(raw)
gets = sorted(p for p, ops in spec["paths"].items() if "get" in ops)
st, ev = req("GET", "/api/v1/evidence?limit=1")
eid = json.loads(ev)[0]["evidence_id"]
fills = {"{evidence_id}": eid, "{device_id}": "soilnode-01"}
rows, bad, texts = [], [], {}
for p in gets + ["/", "/harvester", "/static/app.js"]:
    path = p
    for k, v in fills.items():
        path = path.replace(k, v)
    st, body = req("GET", path)
    texts[path] = body.decode(errors="replace")
    hits = []
    try:
        j = json.loads(body)
        for kp, v in walk(j, [], []):
            keyname = kp[-1] if kp and kp[-1] != "[]" else (kp[-2] if len(kp) > 1 else "")
            if any(METRIC_KEY.search(k) for k in kp if k != "[]") and not re.search(r"metrics_policy", "/".join(kp)):
                hits.append(f"{'/'.join(kp)}={v!r}"[:90])
            elif isinstance(v, float) and 0.5 < v < 1 and len(repr(v)) >= 5 and not PER_PRED.search(keyname):
                hits.append(f"?{'/'.join(kp)}={v!r}"[:90])
    except ValueError:
        for m in re.finditer(r"(?i)(accuracy|recall|precision|mAP|MAE|F1)[^\n]{0,40}?\d\.\d{2,}", texts[path]):
            hits.append(m.group()[:90])
    if KEY and (KEY in texts[path] or KEY[12:30] in texts[path]):
        hits.append("API KEY PRESENT")
    rows.append((path, st, len(body), hits))
print("| GET | HTTP | bytes | metric keys / metric-like numbers |\n|---|---|---|---|")
for path, st, n, hits in rows:
    print(f"| `{path}` | {st} | {n} | {'; '.join(hits[:6]) or 'none'}{' …' if len(hits) > 6 else ''} |")
st, m = req("GET", "/api/v1/models")
mj = json.loads(m)
cards = {c["id"]: c for c in mj["models"]}
print(f"\nM1 card: status={cards['M1'].get('status')!r} label={cards['M1'].get('label')!r} "
      f"caveat={str(cards['M1'].get('caveat'))[:220]!r}")
print("card statuses:", {k: v.get("status") for k, v in cards.items()})
print("nlp:", json.dumps(mj.get("nlp")))
st, s = req("GET", "/api/v1/summary/estate")
print("summary/estate:", st, s[:400].decode(errors="replace"))
st, s = req("GET", f"/api/v1/summary/{eid}")
print(f"summary/{eid}:", st, s[:300].decode(errors="replace"))
st, lr = req("GET", "/api/v1/latest")
print("latest ripeness:", json.dumps((json.loads(lr).get("ripeness") or {}))[:300])
