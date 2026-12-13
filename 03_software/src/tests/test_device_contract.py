"""Frozen device contract (INTERFACES v0.2.6, firmware 0.2.6; D61, SW-P9, S-28).

Every device-facing response must stay byte-identical while the dashboard side grows (D70).
The golden file was recorded with the code as it was before the D70 changes
(regenerate only on a deliberate contract change: SAWIT_WRITE_GOLDEN=1 python -m pytest tests/test_device_contract.py).
Time is frozen so received_at/captured_at are stable; ripeness inference is replaced by a deterministic fake
so the test does not depend on the git-ignored ONNX model.
"""
import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import config as C, db, inference
from app.main import app

GOLDEN = Path(__file__).resolve().parent / "golden" / "device_responses.json"
SOIL = {"X-Device-Id": "soilnode-01", "X-Device-Key": "demo-soil-key"}
CAM = {"X-Device-Id": "cam-01", "X-Device-Key": "demo-cam-key"}
FIXED = "2026-12-13T08:00:00Z"


def _reading(seq, **kw):
    base = {"device_id": "soilnode-01", "seq": seq, "ts": None, "buffered": False, "block_id": "DEMO-A1",
            "soil_moisture_pct": 50, "soil_ph": 5.0, "tds_ppm": 600, "ec_us_cm": None, "soil_temp_c": 27.5,
            "air_temp_c": 30, "air_rh_pct": 78, "rssi_dbm": -60, "cal_id": "2026-12-09", "fw_version": "0.2.6"}
    base.update(kw)
    return base


def fake_predict(jpeg, heatmap_name=None):
    if heatmap_name:
        (C.HEATMAP_DIR / f"{heatmap_name}.png").write_bytes(b"png")
    return {"label": "ripe", "confidence": 0.912, "probs": {"overripe": 0.05, "ripe": 0.912, "unripe": 0.038},
            "harvest_advice": inference.harvest_advice("ripe"), "explanation": "fake",
            "heatmap_url": f"/static/heatmaps/{heatmap_name}.png" if heatmap_name else None,
            "model_version": "fake-0", "needs_review": False,
            "attention": {"region": "centre", "colour": "red", "hot_fraction": 0.2}}


@pytest.fixture(autouse=True)
def fresh_db(tmp_path, monkeypatch):
    db.reset_for_tests(tmp_path / "t.db")
    monkeypatch.setattr(db, "now", lambda: FIXED)
    monkeypatch.setattr(inference, "predict", fake_predict)
    yield


def _exchange(c: TestClient) -> list[list]:
    out = []

    def rec(name, r):
        out.append([name, r.status_code, r.content.decode()])

    rec("dry", c.post("/api/v1/readings", json=_reading(1, soil_moisture_pct=24), headers=SOIL))
    rec("dry-replay", c.post("/api/v1/readings", json=_reading(1, soil_moisture_pct=24), headers=SOIL))
    rec("acidic", c.post("/api/v1/readings", json=_reading(2, soil_ph=3.8), headers=SOIL))
    rec("ok-ts", c.post("/api/v1/readings", json=_reading(3, ts="2026-12-13T07:59:30Z"), headers=SOIL))
    rec("buffered", c.post("/api/v1/readings", json=_reading(4, buffered=True, age_s=120, soil_moisture_pct=85),
                           headers=SOIL))
    rec("null-ph", c.post("/api/v1/readings", json=_reading(5, soil_ph=None), headers=SOIL))
    rec("seq-reuse", c.post("/api/v1/readings", json=_reading(1, soil_moisture_pct=55), headers=SOIL))
    rec("cal-get", c.get("/api/v1/devices/soilnode-01/calibration", headers=SOIL))
    rec("tds-low", c.post("/api/v1/readings", json=_reading(6, tds_ppm=300), headers=SOIL))
    rec("tds-low-replay", c.post("/api/v1/readings", json=_reading(6, tds_ppm=300), headers=SOIL))
    rec("poll-none", c.get("/api/v1/devices/cam-01/commands", headers=CAM))
    c.post("/api/v1/devices/cam-01/commands", json={"cmd": "capture"})
    rec("poll-capture", c.get("/api/v1/devices/cam-01/commands", headers=CAM))
    rec("ripeness", c.post("/api/v1/infer/ripeness", content=b"\xff\xd8fakejpeg",
                           headers={**CAM, "Content-Type": "image/jpeg"}))
    rec("after-ripeness", c.post("/api/v1/readings", json=_reading(7), headers=SOIL))
    rec("bad-key", c.post("/api/v1/readings", json=_reading(8), headers={**SOIL, "X-Device-Key": "x"}))
    return out


def test_device_responses_byte_identical():
    got = _exchange(TestClient(app))
    if os.getenv("SAWIT_WRITE_GOLDEN") == "1":
        GOLDEN.parent.mkdir(exist_ok=True)
        GOLDEN.write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n")
    want = json.loads(GOLDEN.read_text())
    assert [g[0] for g in got] == [w[0] for w in want]
    for g, w in zip(got, want):
        assert g == w, f"device response changed for {g[0]}"


def test_soil_post_not_blocked_by_slow_inference(monkeypatch):
    """S-28: a slow image inference must not hold the DB lock / event loop for the soil node (firmware timeout 4 s)."""
    import threading
    import time

    def slow_predict(jpeg, heatmap_name=None):
        time.sleep(2.0)
        return fake_predict(jpeg, heatmap_name)

    monkeypatch.setattr(inference, "predict", slow_predict)
    started = threading.Event()
    result = {}

    def cam():
        started.set()
        result["cam"] = TestClient(app).post("/api/v1/infer/ripeness", content=b"\xff\xd8x",
                                             headers={**CAM, "Content-Type": "image/jpeg"})

    t = threading.Thread(target=cam)
    t.start()
    started.wait()
    time.sleep(0.3)   # inference is now running
    t0 = time.monotonic()
    r = TestClient(app).post("/api/v1/readings", json=_reading(1), headers=SOIL)
    soil_s = time.monotonic() - t0
    t.join()
    assert r.status_code == 200 and result["cam"].status_code == 200
    assert soil_s < 1.0, f"soil POST took {soil_s:.2f}s while inference ran"
    # the camera record got the next id after the soil record and its files carry that id
    cam_body = result["cam"].json()
    assert cam_body["evidence_id"] == "ev_000002"
    assert cam_body["heatmap_url"] == "/static/heatmaps/ev_000002.png"
    assert (C.HEATMAP_DIR / "ev_000002.png").exists() and (C.IMAGE_DIR / "ev_000002.jpg").exists()
