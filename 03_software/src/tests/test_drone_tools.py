"""Tests for training/colab/m34_tools.py: COCO→YOLO (split kept), oversampling, served-path evaluation,
screening.json compatible with analytics.cascade, and the notebook builder staying in sync."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

SW = Path(__file__).resolve().parents[2]   # 03_software
sys.path.insert(0, str(SW / "src"))
sys.path.insert(0, str(SW / "training" / "colab"))
from app import analytics, drone  # noqa: E402
import m34_tools as T  # noqa: E402

pytest.importorskip("onnx")
from test_drone import make_model, raw_output  # noqa: E402

GT = [  # one tile layout used for every split: (x, y, w, h, category_id) in a 640×640 tile
    (75, 75, 50, 50, 2),     # normal palm, centre (100, 100)
    (270, 270, 60, 60, 1),   # Ganoderma palm, centre (300, 300)
]
ANCHORS = [(100, 100, 50, 50, 0.05, 0.90), (300, 300, 60, 60, 0.72, 0.20), (500, 500, 40, 40, 0.02, 0.03)]


def fake_d4(root: Path, n: dict) -> Path:
    """Roboflow-like layout: <split>/_annotations.coco.json + images. Tile i of each split has the GT above
    except odd tiles, which have only the normal palm."""
    for split, folder in (("train", "train"), ("val", "valid"), ("test", "test")):
        d = root / "Ganoderma_v2" / folder
        d.mkdir(parents=True)
        images, anns = [], []
        for i in range(n[split]):
            fn = f"{split}_{i:03d}.jpg"
            Image.new("RGB", (640, 640), (30, 110 + i, 30)).save(d / fn, "JPEG")
            images.append({"id": i, "file_name": fn, "width": 640, "height": 640})
            for k, (x, y, w, h, c) in enumerate(GT if i % 2 == 0 else GT[:1]):
                anns.append({"id": len(anns), "image_id": i, "category_id": c, "bbox": [x, y, w, h], "iscrowd": 0})
        (d / "_annotations.coco.json").write_text(json.dumps({
            "images": images, "annotations": anns,
            "categories": [{"id": 1, "name": "Ganoderma"}, {"id": 2, "name": "survey-negative-normal"}]}))
    return root


@pytest.fixture()
def data(tmp_path):
    raw = fake_d4(tmp_path / "raw", {"train": 4, "val": 2, "test": 2})
    recs = T.coco_to_yolo(raw, tmp_path / "yolo")
    return tmp_path, recs


def test_category_map_and_split_tokens(tmp_path):
    m = T.category_map([{"id": 1, "name": "Ganoderma"}, {"id": 2, "name": "survey-negative-normal"},
                        {"id": 3, "name": "BSR-positive"}, {"id": 4, "name": "healthy"}])
    assert m == {1: 0, 2: 1, 3: 0, 4: 1}
    assert T.category_map([{"id": 7, "name": "x"}], {"x": 0}) == {7: 0}
    assert T._split_of(tmp_path / "ann" / "instances_val.json", tmp_path) == "val"
    assert T._split_of(tmp_path / "valid" / "_annotations.coco.json", tmp_path) == "val"
    assert T._split_of(tmp_path / "all.json", tmp_path) is None


def test_coco_to_yolo_keeps_split_and_writes_labels(data):
    tmp, recs = data
    assert {k: len(v) for k, v in recs.items()} == {"train": 4, "val": 2, "test": 2}
    lines = (tmp / "yolo" / "labels" / "train" / "train_000.txt").read_text().splitlines()
    assert lines == ["1 0.156250 0.156250 0.078125 0.078125", "0 0.468750 0.468750 0.093750 0.093750"]
    r = recs["test"][0]
    assert r["classes"] == [1, 0] and r["boxes"][1] == [270.0, 270.0, 330.0, 330.0]
    assert (tmp / "yolo" / "images" / "val" / "val_001.jpg").is_symlink()


def test_oversample_train_only(data):
    tmp, recs = data
    assert T.oversample_train(tmp / "yolo", recs, 3) == 4        # 2 Ganoderma train tiles × 2 extra copies
    imgs = sorted(p.name for p in (tmp / "yolo" / "images" / "train").iterdir())
    assert "train_000__os2.jpg" in imgs and len(imgs) == 8
    assert len(list((tmp / "yolo" / "images" / "val").iterdir())) == 2
    assert "train: images/train" in T.write_data_yaml(tmp / "yolo").read_text()


def test_average_precision():
    assert T.average_precision(np.array([1, 1.0]), np.array([0.9, 0.8]), 2) == pytest.approx(1.0, abs=0.01)  # 0.995, as Ultralytics
    assert T.average_precision(np.zeros(0), np.zeros(0), 3) == 0.0
    assert np.isnan(T.average_precision(np.zeros(0), np.zeros(0), 0))
    assert 0.4 < T.average_precision(np.array([0, 1.0]), np.array([0.9, 0.8]), 1) < 0.6


def test_evaluate_tune_and_export_demo(data, monkeypatch):
    tmp, recs = data
    onnx_p = tmp / "m34_drone.onnx"
    make_model(onnx_p, raw_output(ANCHORS))
    meta = {"model": "m34_drone", "version": "t", "classes": T.CLASSES, "ganoderma_class": 0, "input_size": 640,
            "gsd_m": 0.04, "thresholds": dict(drone.DEFAULT_THRESHOLDS)}
    onnx_p.with_suffix(".json").write_text(json.dumps(meta))
    model = drone.DroneModel(onnx_p, onnx_p.with_suffix(".json"))
    test_raws = T.run_raw(model, recs["test"])
    m = T.evaluate(drone, model, recs["test"], test_raws)
    assert m["ganoderma"]["recall"] == 1.0 and m["ganoderma"]["precision"] == 0.5   # tile 1 has no Ganoderma GT
    assert m["palm_count"]["mae_per_tile"] == 0.5 and m["ap50_per_class"]["normal"] == pytest.approx(1.0, abs=0.01)
    tuning = T.tune_thresholds(drone, model, recs["val"], T.run_raw(model, recs["val"]), 0.8)
    assert tuning["ganoderma_conf"] == 0.7 and tuning["rule"].startswith("highest")
    lat = T.latency(drone, onnx_p, onnx_p.with_suffix(".json"), recs["test"], n=2)
    assert lat["tiles"] == 2 and lat["median_ms"] >= 0

    metrics = {"label": "internal test (n = 2)", "test": m}
    scr = T.export_demo(drone, model, recs["test"], test_raws, tmp / "static", metrics, "DEMO-A1", n_tiles=2)
    assert scr["source"] == "M3 YOLOv8n (D4 test tiles)" and scr["block_id"] == "DEMO-A1"
    assert [p["confirmed"] for p in scr["palms"]] == [True, False]
    tiles = json.loads((tmp / "static" / "precomputed" / "drone" / "tiles.json").read_text())
    assert [t["name"] for t in tiles["tiles"]] == ["d4-test-01", "d4-test-02"] and "CC BY 4.0" in tiles["attribution"]
    assert (tmp / "static" / "precomputed" / "drone" / "d4-test-01.jpg").stat().st_size <= 200_000

    # the produced screening.json drives analytics.cascade (stage 2 lights up) without code changes there
    pre = tmp / "static" / "precomputed"
    monkeypatch.setattr(analytics, "PRE", pre)
    (pre / "estate_blocks.json").write_text(json.dumps({"blocks": [{"block_id": "DEMO-A1", "ndvi_z": -2.0}]}))
    analytics._load.cache_clear()
    try:
        c = analytics.cascade(p_threshold=0.01)
        assert c["stage2_drone"]["source"] == "M3 YOLOv8n (D4 test tiles)" and c["stage2_drone"]["palms_scored"] == 2
        assert c["stage3_ground"]["ranked"][0]["dist_to_confirmed_m"] is not None
    finally:
        analytics._load.cache_clear()

    # tiles exported by the notebook are accepted by the API whitelist
    monkeypatch.setattr(drone, "TILES_DIR", pre / "drone")
    assert [t["name"] for t in drone.list_tiles()["tiles"]] == ["d4-test-01", "d4-test-02"]


def test_committed_notebook_matches_builder(tmp_path):
    built = json.loads(T.build_notebook(tmp_path / "nb.ipynb").read_text())
    committed = SW / "training" / "colab" / "m34_drone_yolo.ipynb"
    src = "".join("".join(c["source"]) for c in built["cells"])
    assert f"ultralytics=={T.ULTRALYTICS_PIN}" in src and "opset=12" in src and "nms=False" in src
    assert "EVIDENCE_KIND = \"ganoderma_screening\"" in src and "AGPL-3.0" in src
    if committed.exists():
        assert json.loads(committed.read_text())["cells"] == built["cells"], \
            "notebook out of date: run python training/colab/m34_tools.py"


def test_notebook_static_checks():
    """D74: validated statically only (no training on the laptop). Every code cell compiles once IPython
    magics/shell lines are removed, and the first code cell stops when no GPU is present."""
    nb = json.loads((SW / "training" / "colab" / "m34_drone_yolo.ipynb").read_text())
    assert nb["nbformat"] == 4 and all(c["cell_type"] in ("markdown", "code") for c in nb["cells"])
    code = [c["source"] for c in nb["cells"] if c["cell_type"] == "code"]
    for i, src in enumerate(code):
        lines = src.splitlines()
        if lines[0].startswith("%%writefile"):
            lines = lines[1:]                                   # body is the written Python file
        py = "\n".join("pass" if l.lstrip().startswith("!") else l for l in lines)
        compile(py, f"cell{i}", "exec")
    assert "torch.cuda.is_available()" in code[0] and "raise SystemExit" in code[0]
    train = next(s for s in code if ".train(" in s)
    assert "device=0" in train and "assert torch.cuda.is_available()" in train
