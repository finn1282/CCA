"""Tests for src/app/drone.py (M3/M4 post-processing, absent model, tile whitelist).

Run from 03_software/src: ../.venv/bin/python -m pytest -q
A tiny synthetic ONNX graph (constant YOLO-style output) stands in for the trained model.
"""
from __future__ import annotations

import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

SRC = Path(__file__).resolve().parents[1]   # 03_software/src
sys.path.insert(0, str(SRC))
from app import drone  # noqa: E402

onnx = pytest.importorskip("onnx")
from onnx import TensorProto, helper, numpy_helper  # noqa: E402

CLASSES = ["ganoderma", "normal"]


def make_model(path: Path, out: np.ndarray, size: int = 640) -> None:
    """ONNX graph: images[1,3,S,S] → output = const + 0 * mean(images)  (shape [1, 4+nc, N])."""
    const = numpy_helper.from_array(out.astype(np.float32), "const")
    zero = numpy_helper.from_array(np.array(0.0, np.float32), "zero")
    nodes = [
        helper.make_node("ReduceMean", ["images"], ["m"], keepdims=0),
        helper.make_node("Mul", ["m", "zero"], ["z"]),
        helper.make_node("Add", ["const", "z"], ["output0"]),
    ]
    g = helper.make_graph(nodes, "synthetic_yolo",
                          [helper.make_tensor_value_info("images", TensorProto.FLOAT, [1, 3, size, size])],
                          [helper.make_tensor_value_info("output0", TensorProto.FLOAT, list(out.shape))],
                          initializer=[const, zero])
    m = helper.make_model(g, opset_imports=[helper.make_opsetid("", 13)])
    m.ir_version = 8
    onnx.save(m, str(path))


def raw_output(anchors: list[tuple[float, float, float, float, float, float]]) -> np.ndarray:
    """anchors: (cx, cy, w, h, score_ganoderma, score_normal) → [1, 6, N]."""
    return np.asarray(anchors, np.float32).T[None]


ANCHORS = [
    (100, 100, 50, 50, 0.05, 0.90),   # A normal palm
    (102, 101, 50, 50, 0.04, 0.80),   # B duplicate of A → suppressed
    (300, 300, 60, 60, 0.60, 0.20),   # C Ganoderma suspect
    (500, 500, 40, 40, 0.10, 0.10),   # D background → dropped
    (500, 100, 40, 40, 0.12, 0.05),   # E weak Ganoderma (kept only if ganoderma_conf ≤ 0.12)
]
META = {"model": "m34_drone", "version": "test", "classes": CLASSES, "ganoderma_class": 0, "input_size": 640,
        "gsd_m": 0.04, "status_label": "REAL DATA",
        "thresholds": {"palm_conf": 0.25, "ganoderma_conf": 0.5, "nms_iou": 0.5, "match_iou": 0.5}}


@pytest.fixture()
def env(tmp_path, monkeypatch):
    """Point drone.py at a temp model + tile directory; reset the lazy singleton around each test."""
    mp = tmp_path / "models" / "m34_drone.onnx"
    tiles = tmp_path / "drone"
    tiles.mkdir()
    monkeypatch.setattr(drone, "MODEL_PATH", mp)
    monkeypatch.setattr(drone, "META_PATH", mp.with_suffix(".json"))
    monkeypatch.setattr(drone, "TILES_DIR", tiles)
    drone.reset()
    yield tmp_path
    drone.reset()


def install_model(root: Path, anchors=ANCHORS, meta=META) -> None:
    mp = root / "models" / "m34_drone.onnx"
    mp.parent.mkdir(exist_ok=True)
    make_model(mp, raw_output(anchors))
    mp.with_suffix(".json").write_text(json.dumps(meta))


def jpeg(w: int = 640, h: int = 640) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (w, h), (40, 120, 40)).save(buf, "JPEG")
    return buf.getvalue()


# ----------------------------------------------------------------------------- geometry
def test_letterbox_square_is_identity():
    img = np.random.default_rng(0).integers(0, 255, (640, 640, 3), dtype=np.uint8)
    out, r, pad = drone.letterbox(img, 640)
    assert r == 1.0 and pad == (0.0, 0.0) and np.array_equal(out, img)


def test_letterbox_wide_image_pads_top_and_bottom():
    img = np.zeros((640, 1280, 3), np.uint8)
    out, r, pad = drone.letterbox(img, 640)
    assert out.shape == (640, 640, 3) and r == 0.5 and pad == (0.0, 160.0)
    assert (out[:160] == 114).all() and (out[480:] == 114).all() and (out[160:480] == 0).all()


def test_letterbox_scale_back_round_trip():
    orig = np.array([[200.0, 100.0, 400.0, 300.0]])          # in a 1280×640 image
    _, r, pad = drone.letterbox(np.zeros((640, 1280, 3), np.uint8), 640)
    lb = orig * r + np.array([pad[0], pad[1], pad[0], pad[1]])
    np.testing.assert_allclose(drone.scale_back(lb, r, pad, (1280, 640)), orig, atol=1e-4)


def test_to_input_layout_and_range():
    x = drone.to_input(np.full((4, 4, 3), 255, np.uint8))
    assert x.shape == (1, 3, 4, 4) and x.dtype == np.float32 and x.max() == 1.0


def test_decode_both_layouts_and_bad_shape():
    raw = raw_output([(10, 20, 4, 6, 0.3, 0.7)])
    boxes, scores = drone.decode(raw, 2)
    np.testing.assert_allclose(boxes, [[8, 17, 12, 23]])
    np.testing.assert_allclose(scores, [[0.3, 0.7]], rtol=1e-6)
    b2, s2 = drone.decode(raw.transpose(0, 2, 1), 2)
    np.testing.assert_allclose(b2, boxes)
    with pytest.raises(ValueError):
        drone.decode(np.zeros((1, 9, 3)), 2)


def test_box_iou_known_values():
    a = np.array([[0, 0, 10, 10]])
    b = np.array([[0, 0, 10, 10], [5, 0, 15, 10], [20, 20, 30, 30]])
    np.testing.assert_allclose(drone.box_iou(a, b)[0], [1.0, 50 / 150, 0.0], rtol=1e-6)


def test_nms_classwise_vs_agnostic():
    boxes = np.array([[0, 0, 10, 10], [1, 0, 11, 10], [0, 0, 10, 10]], np.float32)
    scores = np.array([0.9, 0.8, 0.7])
    classes = np.array([0, 0, 1])
    assert drone.nms(boxes, scores, 0.5, classes).tolist() == [0, 2]      # class-wise: other class survives
    assert drone.nms(boxes, scores, 0.5).tolist() == [0]                  # agnostic: one box
    assert drone.nms(np.zeros((0, 4)), np.zeros(0), 0.5).size == 0


def test_detect_from_raw_multilabel_classwise():
    det = drone.detect_from_raw(raw_output(ANCHORS), 2, 1.0, (0.0, 0.0), (640, 640), conf=0.3, iou=0.5)
    pairs = sorted((int(c), round(float(s), 2)) for c, s in zip(det["classes"], det["scores"]))
    assert pairs == [(0, 0.6), (1, 0.9)]   # A (B suppressed), C; D/E below conf


def test_screen_from_raw_counts_and_ranks():
    palms = drone.screen_from_raw(raw_output(ANCHORS), META, 1.0, (0.0, 0.0), (640, 640))
    assert len(palms) == 2                                   # A + C; B suppressed, D/E dropped
    assert palms[0]["flag"] == "ganoderma_suspect" and palms[0]["rank"] == 1
    assert palms[0]["box"] == [270.0, 270.0, 330.0, 330.0]
    assert (palms[0]["x_m"], palms[0]["y_m"]) == (12.0, 12.0)   # 300 px × 0.04 m
    assert palms[1]["flag"] == "normal" and palms[1]["confirmed"] is False
    low = drone.screen_from_raw(raw_output(ANCHORS), META, 1.0, (0.0, 0.0), (640, 640), {"ganoderma_conf": 0.11})
    assert len(low) == 3 and sum(p["flag"] == "ganoderma_suspect" for p in low) == 2   # E becomes a suspect


# ----------------------------------------------------------------------------- model present
def test_predict_jpeg_end_to_end(env):
    install_model(env)
    res = drone.predict_jpeg(jpeg())
    assert res["available"] is True and res["evidence_kind"] == "ganoderma_screening"
    assert res["palm_count"] == 2 and res["ganoderma_suspects"] == 1
    assert res["palms"][0]["p_ganoderma"] == pytest.approx(0.6)
    assert res["model"]["version"] == "test" and res["source"] == {"type": "upload", "tile": None}
    assert set(res["latency_ms"]) == {"preprocess", "inference", "postprocess", "total"}
    json.dumps(res)                                           # plain, serialisable dict


def test_non_square_image_scaled_back(env):
    install_model(env)
    res = drone.predict_jpeg(jpeg(1280, 640))                 # r = 0.5, pad top 160
    top = res["palms"][0]
    assert top["box"] == [540.0, 220.0, 660.0, 340.0] and res["image_wh"] == [1280, 640]


def test_model_info_reads_meta_without_session(env):
    install_model(env)
    info = drone.model_info()
    assert info["available"] and info["status_label"] == "REAL DATA" and info["thresholds"]["ganoderma_conf"] == 0.5
    assert drone._model is None                               # card does not load the ONNX session


# ----------------------------------------------------------------------------- model absent
def test_absent_model_degrades_gracefully(env):
    assert drone.model_info()["status"] == "not_yet_available"
    res = drone.predict_jpeg(jpeg())
    assert res["available"] is False and res["status"] == "not_yet_available"
    assert res["evidence_kind"] == "ganoderma_screening" and res["palms"] == []
    with pytest.raises(drone.ModelUnavailable):
        drone.get_model()


def test_corrupt_model_reported_as_unavailable(env):
    mp = env / "models" / "m34_drone.onnx"
    mp.parent.mkdir()
    mp.write_bytes(b"not onnx")
    mp.with_suffix(".json").write_text(json.dumps(META))
    assert drone.predict_image(np.zeros((640, 640, 3), np.uint8))["status"] == "not_yet_available"


def test_model_appearing_later_is_picked_up(env):
    assert drone.predict_jpeg(jpeg())["available"] is False
    install_model(env)
    assert drone.predict_jpeg(jpeg())["available"] is True


# ----------------------------------------------------------------------------- tiles (S-36)
def add_tiles(env: Path):
    tiles = env / "drone"
    (tiles / "d4-test-01.jpg").write_bytes(jpeg())
    (tiles / "bad name.jpg").write_bytes(jpeg())               # not a valid name → not listed
    (tiles / "notes.txt").write_text("x")
    (env / "secret.jpg").write_bytes(jpeg())                   # outside the tile dir
    (tiles / "tiles.json").write_text(json.dumps({
        "attribution": "D4 CC BY 4.0", "tiles": [{"name": "d4-test-01", "caption": "Test tile 1", "file": "../x"}]}))


def test_list_tiles_only_bundled_valid_jpegs(env):
    add_tiles(env)
    lst = drone.list_tiles()
    assert [t["name"] for t in lst["tiles"]] == ["d4-test-01"]
    t = lst["tiles"][0]
    assert t["url"] == "/static/precomputed/drone/d4-test-01.jpg" and t["caption"] == "Test tile 1"
    assert lst["attribution"] == "D4 CC BY 4.0" and lst["model"]["available"] is False


@pytest.mark.parametrize("name", ["../secret", "..", "d4-test-01.jpg", "drone/d4-test-01", "/etc/passwd",
                                  "", None, 123, ["d4-test-01"], "D4-TEST-01", "d4-test-01\x00", "secret",
                                  "%2e%2e%2fsecret", "bad name", "a" * 65])
def test_tile_name_whitelist_rejects(env, name):
    add_tiles(env)
    with pytest.raises(drone.UnknownTile):
        drone.predict_tile(name)


def test_predict_tile_valid_name(env):
    add_tiles(env)
    res = drone.predict_tile("d4-test-01")
    assert res["status"] == "not_yet_available" and res["source"]["tile"] == "d4-test-01"
    install_model(env)
    res = drone.predict_tile("d4-test-01")
    assert res["available"] and res["palm_count"] == 2 and res["source"]["type"] == "bundled_tile"


def test_no_tile_dir_means_empty_list(env, monkeypatch):
    monkeypatch.setattr(drone, "TILES_DIR", env / "missing")
    assert drone.list_tiles()["tiles"] == []
    with pytest.raises(drone.UnknownTile):
        drone.resolve_tile("d4-test-01")


# ----------------------------------------------------------------------------- input checks / module rules
def test_bad_jpeg_inputs(env):
    install_model(env)
    for bad in (b"", b"not an image"):
        with pytest.raises(ValueError):
            drone.predict_jpeg(bad)
    with pytest.raises(ValueError):
        drone.decode_jpeg(b"\xff" * (drone.MAX_JPEG_BYTES + 1))


def test_module_has_no_db_access_and_correct_kind():
    src = Path(drone.__file__).read_text()
    assert "import db" not in src and "from . import db" not in src and "sqlite" not in src.lower()
    assert "import ultralytics" not in src and "import torch" not in src   # SW-P13: ONNX + numpy only
    assert drone.EVIDENCE_KIND == "ganoderma_screening"


def test_standalone_import_for_colab():
    spec = importlib.util.spec_from_file_location("drone_standalone", SRC / "app" / "drone.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.EVIDENCE_KIND == "ganoderma_screening" and callable(mod.DroneModel)
