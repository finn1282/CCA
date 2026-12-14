"""m-1: real single-worker uvicorn.Server; 2 s ripeness + 2 s drone inference + stalled LLM (10 s, deadline 3 s);
soil POST latency measured meanwhile. argv[1] = snapshot src dir, argv[2] = port."""
import sys, os, json, time, threading, http.server, urllib.request, statistics
src, port = sys.argv[1], int(sys.argv[2]); sys.path.insert(0, src); os.chdir(src)
LLM_PORT = port + 1
class Stall(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0))); time.sleep(10)
        b = json.dumps({"choices": [{"message": {"content": "late"}}]}).encode()
        try:
            self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        except OSError: pass
    def log_message(self, *a): pass
llm = http.server.ThreadingHTTPServer(("127.0.0.1", LLM_PORT), Stall); threading.Thread(target=llm.serve_forever, daemon=True).start()
os.environ.update(SAWIT_LLM_BASE_URL=f"http://127.0.0.1:{LLM_PORT}", SAWIT_LLM_MODEL="stub", SAWIT_LLM_API_KEY="x", SAWIT_LLM_TIMEOUT_S="3")
import uvicorn
from app import main, inference, drone
_p, _t = inference.predict, drone.predict_tile
inference.predict = lambda *a, **k: (time.sleep(2), _p(*a, **k))[1]
drone.predict_tile = lambda *a, **k: (time.sleep(2), _t(*a, **k))[1]
srv = uvicorn.Server(uvicorn.Config(main.app, host="127.0.0.1", port=port, log_level="warning", workers=1))
th = threading.Thread(target=srv.run, daemon=True); th.start()
B = f"http://127.0.0.1:{port}/api/v1"
for _ in range(80):
    try: urllib.request.urlopen(B + "/health", timeout=1); break
    except Exception: time.sleep(0.1)
def req(path, data=None, headers=None, method=None):
    r = urllib.request.Request(B + path, data=data, headers=headers or {}, method=method)
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(r, timeout=30) as x: body = x.read(); code = x.status
    except urllib.error.HTTPError as e: body = e.read(); code = e.code
    return code, body, time.monotonic() - t0
SOIL = {"X-Device-Id": "soilnode-01", "X-Device-Key": "demo-soil-key", "Content-Type": "application/json"}
seq = [100]
def soil(m=40):
    seq[0] += 1
    return req("/readings", json.dumps({"device_id": "soilnode-01", "seq": seq[0], "soil_moisture_pct": m}).encode(), SOIL)
code, b, _ = soil(24); ev = json.loads(b)["evidence_id"]; soil(25)
jpg = open(os.path.join(sys.argv[3]), "rb").read()
out = {}
def run(name, *a, **k): out[name] = req(*a, **k)
ths = [threading.Thread(target=run, args=("ripeness", "/infer/ripeness", jpg, {"X-Device-Id": "cam-01", "X-Device-Key": "demo-cam-key", "Content-Type": "image/jpeg"})),
       threading.Thread(target=run, args=("drone", "/infer/drone", b'{"tile":"d4-test-01"}', {"Content-Type": "application/json"})),
       threading.Thread(target=run, args=("summary1", f"/summary/{ev}")),
       threading.Thread(target=run, args=("summary2", "/summary/estate"))]
t_start = time.monotonic()
for t in ths: t.start()
lat = []
while time.monotonic() - t_start < 3.5:
    c, _, dt = soil(30 + len(lat) % 40); lat.append(dt); assert c == 200
    time.sleep(0.1)
for t in ths: t.join()
print(f"soil POSTs during the window: n={len(lat)}, median {statistics.median(lat)*1000:.1f} ms, max {max(lat)*1000:.1f} ms")
for k, (c, b, dt) in out.items():
    j = json.loads(b); print(f"{k}: HTTP {c} in {dt:.2f} s; status={j.get('status')} label={j.get('label')} palms={j.get('palm_count')}")
srv.should_exit = True; th.join(5); llm.shutdown(); print("server stopped")
