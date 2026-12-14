"""List the D1 (Kamal et al., 2024) photos in the M1 held-out TEST split, for the live camera demo (D85).

The shipped M1 `m1-effb0-0.2-colab` was trained with train_m1.py: D1 is split 70/15/15 per class with
seed 42 (m1_metrics_colab.json: "stratified 70/15/15 (seed 42)", 707 test images). The split depends
only on the file names, so it can be rebuilt from d1.zip. This script reuses train_m1.scan + stratified,
so it picks exactly the same test images and never a training or validation image.

  python d1_test_photos.py ~/Downloads/d1.zip                       # extract next to the zip, list the test split
  python d1_test_photos.py /path/to/d1 --per-class 3 --copy-to demo_photos   # extracted folder; copy 3 per class

Run it on Linux, macOS or Colab (Windows orders file names differently, which would change the split).
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from train_m1 import CLASSES, scan, stratified  # noqa: E402

METRICS = HERE / "m1_metrics_colab.json"


def extract(zip_path: Path, out: Path) -> Path:
    """Extract d1.zip exactly like the Colab notebook (cell 4): outer zip, then nested zips next to themselves."""
    if not out.exists():
        zipfile.ZipFile(zip_path).extractall(out)
    for inner in out.rglob("*.zip"):
        if not inner.with_suffix("").exists():
            zipfile.ZipFile(inner).extractall(inner.with_suffix(""))
    return out


def d1_splits(root: Path, seed: int = 42) -> tuple[dict, str]:
    """Same split decision as train_m1.main for D1 (dataset-provided split if every file has one, else stratified)."""
    d1 = scan(root)
    if not d1:
        raise SystemExit(f"No D1 images found under {root}")
    if all(s for _, _, s in d1):
        return {k: [it for it in d1 if it[2] == k] for k in ("train", "val", "test")}, "dataset-provided split"
    return stratified(d1, seed), f"stratified 70/15/15 (seed {seed})"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("d1", type=Path, help="d1.zip (as downloaded from Mendeley) or the folder it was extracted to")
    ap.add_argument("--extract-to", type=Path, help="where to extract d1.zip (default: <zip folder>/d1)")
    ap.add_argument("--seed", type=int, default=42, help="must stay 42 for the shipped M1")
    ap.add_argument("--per-class", type=int, default=0, help="list only the first N test photos per class (0 = all)")
    ap.add_argument("--copy-to", type=Path, help="copy the listed photos to this folder as <class>/<file>")
    a = ap.parse_args(argv)

    root = a.d1
    if root.suffix.lower() == ".zip":
        root = extract(root, a.extract_to or root.with_suffix(""))
    sp, how = d1_splits(root, a.seed)
    test = sp["test"]
    counts = Counter(CLASSES[c] for _, c, _ in test)
    print(f"D1 split: {how}; test images: {len(test)} {dict(counts)}")
    if METRICS.exists():
        ref = json.loads(METRICS.read_text()).get("d1_test", {})
        want = {k: v["n"] for k, v in ref.get("per_class", {}).items()}
        if want and want != dict(counts):
            print(f"WARNING: these counts differ from the shipped model's test split {want} "
                  "(different d1.zip, extraction or OS?). Do not use these photos for the demo.")
        elif want:
            print("OK: counts match the shipped model's test split (m1_metrics_colab.json)")
    for ci, name in enumerate(CLASSES):
        files = [p for p, c, _ in test if c == ci]
        if a.per_class:
            files = files[:a.per_class]
        print(f"\n[{name}] {len(files)} test photo(s)")
        for p in files:
            print("  ", p.relative_to(root))
            if a.copy_to:
                dst = a.copy_to / name / p.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)
    if a.copy_to:
        print(f"\nCopied to {a.copy_to}")
    return test


if __name__ == "__main__":
    main()
