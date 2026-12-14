import sys, os, json, time, threading, http.server, glob
src = sys.argv[1]; sys.path.insert(0, src); os.chdir(src)
class Stall(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0))); time.sleep(4)
        b = json.dumps({"choices": [{"message": {"content": "late"}}]}).encode()
        try: self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        except OSError: pass
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8836), Stall); threading.Thread(target=srv.serve_forever, daemon=True).start()
os.environ.update(SAWIT_LLM_BASE_URL="http://127.0.0.1:8836", SAWIT_LLM_MODEL="stub", SAWIT_LLM_API_KEY="x", SAWIT_LLM_TIMEOUT_S="1")
from app import nlp, main, evidence, config as C
f1 = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "ok"}
r1 = nlp.summarise({**f1, "x": 1}); r2 = nlp.summarise({**f1, "x": 2}); time.sleep(3.5); r3 = nlp.summarise({**f1, "x": 3})
print("m-2: first", r1["status"], "| second while first HTTP thread alive:", r2["status"], "| after it ended:", r3["status"])
# m-4: evidence.append raises -> no tmp files
from fastapi.testclient import TestClient
c = TestClient(main.app, raise_server_exceptions=False)
jpg = open(sys.argv[2], "rb").read()
orig = evidence.append
def boom(*a, **k): raise RuntimeError("disk full")
main.evidence.append = boom
r = c.post("/api/v1/infer/ripeness", content=jpg, headers={"X-Device-Id": "cam-01", "X-Device-Key": "demo-cam-key", "Content-Type": "image/jpeg"})
left = glob.glob(str(C.IMAGE_DIR / "tmp_*")) + glob.glob(str(C.HEATMAP_DIR / "tmp_*"))
print("m-4: append raises -> HTTP", r.status_code, "| tmp files left:", left)
main.evidence.append = orig
r = c.post("/api/v1/infer/ripeness", content=jpg, headers={"X-Device-Id": "cam-01", "X-Device-Key": "demo-cam-key", "Content-Type": "image/jpeg"}).json()
print("m-4: normal call heatmap_url:", r["heatmap_url"], "| exists:", os.path.exists(str(C.RUNTIME_DIR / "heatmaps" / os.path.basename(r["heatmap_url"] or "x"))))
srv.shutdown()
