"""P3-m-3 (PASS_D70_P1 m-1): soil-POST latency against a REAL single-worker uvicorn server (real event loop and
thread pool), while a slow ripeness inference, a slow drone inference and two stalled LLM summaries run at once.
Modelled on the verifier's 07_verification/software/tests/p3_live_p3.py.

Optional, so `pytest -q` stays fast: run with
    SAWIT_LIVE_TESTS=1 ../.venv/bin/python -m pytest -q tests/test_live_latency.py
Needs no trained model: inference is stubbed to sleep, then calls the real function (200 with models, 503 without).
"""
import http.server
import io
import json
import os
import socket
import statistics
import threading
import time
import urllib.error
import urllib.request

import pytest

pytestmark = pytest.mark.skipif(os.getenv("SAWIT_LIVE_TESTS") != "1",
                                reason="live uvicorn test; set SAWIT_LIVE_TESTS=1 to run")

SLOW_S = 2.0
LLM_DEADLINE_S = 3.0


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class _Stall(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        time.sleep(10)
        b = json.dumps({"choices": [{"message": {"content": "late"}}]}).encode()
        try:
            self.send_response(200)
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        except OSError:
            pass

    def log_message(self, *a):
        pass


def _jpeg() -> bytes:
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (320, 240), (150, 60, 30)).save(buf, "JPEG", quality=85)
    return buf.getvalue()


def test_soil_post_fast_on_real_uvicorn(tmp_path, monkeypatch):
    import uvicorn

    from app import db, drone, inference, main

    llm = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Stall)
    threading.Thread(target=llm.serve_forever, daemon=True).start()
    monkeypatch.setenv("SAWIT_LLM_BASE_URL", f"http://127.0.0.1:{llm.server_address[1]}/v1")
    monkeypatch.setenv("SAWIT_LLM_MODEL", "stub")
    monkeypatch.setenv("SAWIT_LLM_API_KEY", "x")
    monkeypatch.setenv("SAWIT_LLM_TIMEOUT_S", str(LLM_DEADLINE_S))
    db.reset_for_tests(tmp_path / "live.db")
    p, j = inference.predict, drone.predict_jpeg
    monkeypatch.setattr(inference, "predict", lambda *a, **k: (time.sleep(SLOW_S), p(*a, **k))[1])
    monkeypatch.setattr(drone, "predict_jpeg", lambda *a, **k: (time.sleep(SLOW_S), j(*a, **k))[1])

    port = _free_port()
    srv = uvicorn.Server(uvicorn.Config(main.app, host="127.0.0.1", port=port, log_level="warning", workers=1))
    th = threading.Thread(target=srv.run, daemon=True)
    th.start()
    base = f"http://127.0.0.1:{port}/api/v1"
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(base + "/health", timeout=1)
                break
            except Exception:  # noqa: BLE001
                time.sleep(0.1)

        def req(path, data=None, headers=None):
            r = urllib.request.Request(base + path, data=data, headers=headers or {})
            t0 = time.monotonic()
            try:
                with urllib.request.urlopen(r, timeout=30) as x:
                    body, code = x.read(), x.status
            except urllib.error.HTTPError as e:
                body, code = e.read(), e.code
            return code, body, time.monotonic() - t0

        soil_h = {"X-Device-Id": "soilnode-01", "X-Device-Key": "demo-soil-key", "Content-Type": "application/json"}
        seq = [100]

        def soil(m=40):
            seq[0] += 1
            return req("/readings", json.dumps({"device_id": "soilnode-01", "seq": seq[0], "block_id": "DEMO-A1",
                                                "soil_moisture_pct": m}).encode(), soil_h)

        code, b, _ = soil(24)
        assert code == 200
        ev = json.loads(b)["evidence_id"]
        jpg = _jpeg()
        out = {}

        def run(name, *a):
            out[name] = req(*a)

        ths = [threading.Thread(target=run, args=("ripeness", "/infer/ripeness", jpg,
                                                  {"X-Device-Id": "cam-01", "X-Device-Key": "demo-cam-key",
                                                   "Content-Type": "image/jpeg"})),
               threading.Thread(target=run, args=("drone", "/infer/drone", jpg, {"Content-Type": "image/jpeg"})),
               threading.Thread(target=run, args=("summary1", f"/summary/{ev}")),
               threading.Thread(target=run, args=("summary2", "/summary/estate"))]
        t0 = time.monotonic()
        for t in ths:
            t.start()
        time.sleep(0.1)
        lat = []
        while time.monotonic() - t0 < LLM_DEADLINE_S + 0.5:
            c, _, dt = soil(30 + len(lat) % 40)
            assert c == 200
            lat.append(dt)
            time.sleep(0.1)
        for t in ths:
            t.join(30)
        print(f"soil POSTs n={len(lat)} median {statistics.median(lat) * 1e3:.1f} ms max {max(lat) * 1e3:.1f} ms")
        assert len(lat) >= 10
        assert statistics.median(lat) < 0.25 and max(lat) < 1.0          # never waits for inference or the LLM
        assert out["ripeness"][0] in (200, 503) and out["drone"][0] in (200, 503)
        assert out["ripeness"][2] >= SLOW_S and out["drone"][2] >= SLOW_S  # the stubs really were slow
        sums = [json.loads(out[k][1]) for k in ("summary1", "summary2")]
        assert all(s["source"] == "template" for s in sums)
        assert {s["status"] for s in sums} <= {"timeout", "busy"}
        assert max(out[k][2] for k in ("summary1", "summary2")) < LLM_DEADLINE_S + 1.0
    finally:
        srv.should_exit = True
        th.join(5)
        llm.shutdown()
