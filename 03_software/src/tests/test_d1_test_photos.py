"""training/ripeness/d1_test_photos.py (D85): lists exactly train_m1's held-out D1 test split, never train/val."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pytest

pytest.importorskip("torchvision")
SW = Path(__file__).resolve().parents[2]   # 03_software
sys.path.insert(0, str(SW / "training" / "ripeness"))
import d1_test_photos as T  # noqa: E402
import train_m1  # noqa: E402

FOLDERS = {"Unripe": 20, "Underripe": 30, "Ripe": 40, "Overripe": 20}   # synthetic D1-like class folders


def fake_d1(root: Path) -> Path:
    for folder, n in FOLDERS.items():
        d = root / "FFB" / folder
        d.mkdir(parents=True)
        for i in range(n):
            (d / f"IMG_{i:04d}.jpg").write_bytes(b"x")   # scan() only reads names, never pixels
    return root


def test_lists_exactly_the_training_test_split(tmp_path, capsys):
    root = fake_d1(tmp_path / "d1")
    test = T.main([str(root)])
    ref = train_m1.stratified(train_m1.scan(root), 42)
    assert [p for p, _, _ in test] == [p for p, _, _ in ref["test"]]
    seen = {p for k in ("train", "val") for p, _, _ in ref[k]}
    assert not seen & {p for p, _, _ in test}
    assert len(test) == sum(int(n * 0.15) for n in FOLDERS.values())
    assert "stratified 70/15/15 (seed 42)" in capsys.readouterr().out


def test_zip_input_per_class_and_copy(tmp_path):
    src = fake_d1(tmp_path / "src")
    z = tmp_path / "d1.zip"
    with zipfile.ZipFile(z, "w") as f:
        for p in src.rglob("*.jpg"):
            f.write(p, p.relative_to(src))
    out = tmp_path / "demo"
    T.main([str(z), "--per-class", "2", "--copy-to", str(out)])
    assert sorted(d.name for d in out.iterdir()) == sorted(train_m1.CLASSES)
    assert all(len(list(d.iterdir())) == 2 for d in out.iterdir())
    full = {p.name for p, _, _ in T.d1_splits(tmp_path / "d1")[0]["test"]}
    assert {p.name for p in out.rglob("*.jpg")} <= full
