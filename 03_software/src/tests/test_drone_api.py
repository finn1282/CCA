"""API wiring of drone.py (D70 Phase 2): GET /drone/tiles, POST /infer/drone, screening reviews, /models card,
/screening note, and soil latency while drone inference runs (S-28, S-30, S-36).
Run from 03_software/src: ../.venv/bin/python -m pytest -q
"""
import threading
import time

import pytest
from fastapi.testclient import TestClient

from app import db, drone
from app.main import app

pytest.importorskip("onnx")
from test_drone import env, install_model, jpeg  # noqa: E402,F401  (env = drone fixture: temp model + tile dir)

SOIL = {"X-Device-Id": "soilnode-01", "X-Device-Key": "demo-soil-key"}


@pytest.fixture(autouse=True)
def fresh_db(tmp_path):
    db.reset_for_tests(tmp_path / "api.db")
    yield


@pytest.fixture
def client():
    return TestClient(app)


def _tile(env_root, name="d4-test-01"):
    (env_root / "drone" / f"{name}.jpg").write_bytes(jpeg())


def _reading(seq):
    return {"device_id": "soilnode-01", "seq": seq, "block_id": "DEMO-A1", "soil_moisture_pct": 50,
            "soil_ph": 5.0, "tds_ppm": 600, "soil_temp_c": 27.5}


def test_tiles_lists_whitelist_and_model_status(env, client):
    _tile(env)
    r = client.get("/api/v1/drone/tiles")
    assert r.status_code == 200
    j = r.json()
    assert [t["name"] for t in j["tiles"]] == ["d4-test-01"]
    assert j["model"]["available"] is False and j["model"]["status_label"] == "NOT AVAILABLE"


def test_infer_drone_absent_model_503_no_evidence(env, client):
    _tile(env)
    r = client.post("/api/v1/infer/drone", json={"tile": "d4-test-01"})
    assert r.status_code == 503 and r.json()["status"] == "not_yet_available"
    r = client.post("/api/v1/infer/drone", content=jpeg(), headers={"Content-Type": "image/jpeg"})
    assert r.status_code == 503
    assert client.get("/api/v1/evidence?kind=ganoderma_screening").json() == []


def test_infer_drone_tile_branch_appends_evidence(env, client):
    install_model(env)
    _tile(env)
    r = client.post("/api/v1/infer/drone", json={"tile": "d4-test-01"})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["available"] and j["palm_count"] == 2 and j["ganoderma_suspects"] == 1
    assert j["source"]["type"] == "bundled_tile" and j["block_id"] == "DEMO-A1"
    ev = client.get(f"/api/v1/evidence/{j['evidence_id']}").json()
    assert ev["kind"] == "ganoderma_screening" and "PEST_DISEASE" in ev["mspo"]
    out = ev["record"]["output"]
    assert out["palm_count"] == 2 and out["ganoderma_suspects"] == 1 and out["palms"][0]["flag"] == "ganoderma_suspect"
    assert client.get("/api/v1/evidence/verify").json()["ok"]
    # S-36(3): the cascade says what stage 3 ranks and shows the live record next to it
    s = client.get("/api/v1/screening").json()
    assert s["stage2_drone"]["latest_live"]["evidence_id"] == j["evidence_id"]
    assert "basis" in s["stage3_ground"]
    # plain-language summary of the drone record (template path)
    sm = client.get(f"/api/v1/summary/{j['evidence_id']}?llm=false").json()
    assert "2 palms" in sm["text"] and "not diagnosis" in sm["text"]


def test_infer_drone_jpeg_branch(env, client):
    install_model(env)
    r = client.post("/api/v1/infer/drone", content=jpeg(800, 600), headers={"Content-Type": "image/jpeg"})
    assert r.status_code == 200 and r.json()["source"]["type"] == "upload"


@pytest.mark.parametrize("body,code", [
    ({"tile": "../../etc/passwd"}, 400), ({"tile": "a/b"}, 400), ({"tile": 5}, 400), ({}, 400),
    ({"tile": "not-bundled"}, 404)])
def test_infer_drone_tile_name_validated(env, client, body, code):
    install_model(env)
    _tile(env)
    assert client.post("/api/v1/infer/drone", json=body).status_code == code


def test_infer_drone_bad_inputs(env, client):
    install_model(env)
    assert client.post("/api/v1/infer/drone", content=b"not json", headers={"Content-Type": "application/json"}).status_code == 400
    assert client.post("/api/v1/infer/drone", content=b"\xff\xd8junk", headers={"Content-Type": "image/jpeg"}).status_code == 400
    assert client.post("/api/v1/infer/drone", content=b"", headers={"Content-Type": "image/jpeg"}).status_code == 400
    big = b"\xff\xd8" + b"0" * (5 * 1024 * 1024)
    assert client.post("/api/v1/infer/drone", content=big, headers={"Content-Type": "image/jpeg"}).status_code == 413
    assert client.post("/api/v1/infer/drone", content=b"x", headers={"Content-Type": "text/plain"}).status_code == 415


def test_infer_drone_needs_admin_token(env, client, monkeypatch):
    from app import config as C
    monkeypatch.setattr(C, "ADMIN_TOKEN", "s3cret")
    install_model(env)
    _tile(env)
    assert client.post("/api/v1/infer/drone", json={"tile": "d4-test-01"}).status_code == 403
    r = client.post("/api/v1/infer/drone", json={"tile": "d4-test-01"}, headers={"X-Admin-Token": "s3cret"})
    assert r.status_code == 200


def test_screening_review_overrides(env, client):
    """S-30: a ganoderma_screening record accepts confirm_suspect | dismiss, not soil actions."""
    install_model(env)
    _tile(env)
    ev = client.post("/api/v1/infer/drone", json={"tile": "d4-test-01"}).json()["evidence_id"]
    url = f"/api/v1/evidence/{ev}/review"
    assert client.post(url, json={"decision": "override", "override_action": "irrigate"}).status_code == 422
    for act in ("confirm_suspect", "dismiss"):
        r = client.post(url, json={"decision": "override", "override_action": act})
        assert r.status_code == 200 and r.json()["output"]["action"] == act and r.json()["original"] == "screen"
    assert client.post(url, json={"decision": "approve"}).status_code == 200


def test_models_card_uses_drone_model_info(env, client):
    cards = {c["id"]: c for c in client.get("/api/v1/models").json()["models"]}
    assert cards["M3"]["status"] == "NOT AVAILABLE" and cards["M4"]["status"] == "NOT AVAILABLE"
    install_model(env)
    cards = {c["id"]: c for c in client.get("/api/v1/models?include_metrics=true").json()["models"]}
    assert cards["M3"]["status"] == "REAL DATA" and cards["M3"]["version"] == "test"
    assert cards["M3"]["metrics"] is None   # S-27: no metrics until SW Verification marks them reproduced


def test_soil_post_fast_while_drone_inference_runs(env, client, monkeypatch):
    """S-28: drone inference holds no DB lock; the soil node (4 s firmware timeout) is answered < 1 s."""
    install_model(env)
    _tile(env)
    real = drone.predict_tile

    def slow(name):
        time.sleep(2.0)
        return real(name)

    monkeypatch.setattr(drone, "predict_tile", slow)
    started, out = threading.Event(), {}

    def run():
        started.set()
        out["r"] = TestClient(app).post("/api/v1/infer/drone", json={"tile": "d4-test-01"})

    t = threading.Thread(target=run)
    t.start()
    started.wait()
    time.sleep(0.3)
    t0 = time.monotonic()
    r = TestClient(app).post("/api/v1/readings", json=_reading(1), headers=SOIL)
    soil_s = time.monotonic() - t0
    t.join()
    assert r.status_code == 200 and out["r"].status_code == 200
    assert soil_s < 1.0, f"soil POST took {soil_s:.2f}s during drone inference"
    assert out["r"].json()["evidence_id"] == "ev_000002"
