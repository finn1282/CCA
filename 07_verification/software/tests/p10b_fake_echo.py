# fake OpenAI-compatible server: replies with the tokenised template it was sent (= always accepted) -> AI-PHRASED
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
        msg = json.loads(b["messages"][1]["content"])["message"]
        out = json.dumps({"choices": [{"message": {"content": msg.replace(". The ", ". Also, the ", 1)}, "finish_reason": "stop"}]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
