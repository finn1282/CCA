"""M3/M4 (D4 UAV Ganoderma) helpers for the Colab notebook, plus the notebook builder.

Data:   inspect_dataset, coco_to_yolo, oversample_train, write_data_yaml
Eval:   average_precision, evaluate (served path: src/app/drone.py), tune_thresholds, latency
Demo:   export_demo (screening.json for cascade stage 2/3, demo tiles + tiles.json)
Build:  python training/colab/m34_tools.py   → writes m34_drone_yolo.ipynb next to this file
        (drone.py and this file are embedded with %%writefile, so Colab runs exactly the reviewed code)

D4: Mimboro, Soeparno, Soewito & Budiharto (2026) "UAV RGB Image Dataset for Object Detection of
Ganoderma-Affected Oil Palm Trees", Mendeley Data v2, doi:10.17632/s23jvbpnr3.2, CC BY 4.0.
The provided geographic split is kept (no reshuffling: spatial leakage).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

IMG_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}
CLASSES = ["ganoderma", "normal"]          # YOLO ids 0, 1
GANO_KEYS = ("gano", "bsr", "infect", "positive", "diseas", "sick", "affected")
SPLIT_KEYS = {"train": ("train", "training"), "val": ("val", "valid", "validation"), "test": ("test", "testing")}
EXPECTED = {"train": 1128, "val": 106, "test": 118}
D4_CITATION = ("Mimboro, P., Soeparno, H., Soewito, B. and Budiharto, W. (2026) UAV RGB Image Dataset for Object "
               "Detection of Ganoderma-Affected Oil Palm Trees. Mendeley Data, v2. doi:10.17632/s23jvbpnr3.2 "
               "(CC BY 4.0)")


# ============================================================================= dataset
def _split_of(path: Path, root: Path) -> str | None:
    """Split from folder or file name tokens (e.g. train/_annotations.coco.json, instances_val.json)."""
    rel = path.relative_to(root) if path.is_relative_to(root) else path
    tokens = [t for part in rel.parts for t in re.split(r"[^a-z0-9]+", part.lower()) if t]
    found = {s for s, keys in SPLIT_KEYS.items() if any(t in keys for t in tokens)}
    return found.pop() if len(found) == 1 else None


def _load_json(p: Path):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def find_coco(root: str | Path) -> list[tuple[Path, dict]]:
    root = Path(root)
    out = []
    for p in sorted(root.rglob("*.json")):
        if p.stat().st_size > 400 * 1024 * 1024:
            continue
        d = _load_json(p)
        if isinstance(d, dict) and isinstance(d.get("images"), list) and isinstance(d.get("annotations"), list):
            out.append((p, d))
    return out


def inspect_dataset(root: str | Path, max_lines: int = 40) -> dict:
    """Print what is actually in the download (run once before converting)."""
    root = Path(root)
    exts = Counter(p.suffix.lower() for p in root.rglob("*") if p.is_file())
    dirs = sorted({str(p.parent.relative_to(root)) for p in root.rglob("*") if p.is_file()})
    print("file types:", dict(exts.most_common()))
    print(f"{len(dirs)} folders with files:")
    for d in dirs[:max_lines]:
        print("  ", d)
    summary = {"exts": dict(exts), "coco": []}
    for p, d in find_coco(root):
        cats = [(c.get("id"), c.get("name")) for c in d.get("categories", [])]
        per_cat = Counter(a.get("category_id") for a in d["annotations"])
        info = {"file": str(p.relative_to(root)), "split": _split_of(p, root), "images": len(d["images"]),
                "annotations": len(d["annotations"]), "categories": cats, "per_category": dict(per_cat),
                "image_keys": sorted(d["images"][0]) if d["images"] else [],
                "ann_keys": sorted(d["annotations"][0]) if d["annotations"] else []}
        summary["coco"].append(info)
        print(json.dumps(info, default=str))
    if not summary["coco"]:
        print("No COCO JSON found. Other annotation files:",
              [str(p.relative_to(root)) for p in root.rglob("*") if p.suffix.lower() in (".txt", ".xml", ".csv")][:20])
    return summary


def category_map(categories: list[dict], override: dict | None = None) -> dict[int, int]:
    """COCO category id → YOLO id (0 ganoderma, 1 normal). Names containing a Ganoderma keyword map to 0;
    'survey-negative-normal' etc. map to 1. Pass override {name: 0|1} if the names differ."""
    m = {}
    for c in categories:
        name = str(c.get("name", "")).lower()
        if override and c.get("name") in override:
            m[c["id"]] = int(override[c["name"]])
        else:
            m[c["id"]] = 0 if any(k in name for k in GANO_KEYS) and "negative" not in name else 1
    return m


def _bbox(ann: dict) -> list[float] | None:
    b = ann.get("bbox")
    if b and len(b) == 4:
        return [float(v) for v in b]
    seg = ann.get("segmentation")
    if isinstance(seg, list) and seg and isinstance(seg[0], list):
        pts = np.asarray([v for poly in seg for v in poly], float).reshape(-1, 2)
        x0, y0 = pts.min(0)
        x1, y1 = pts.max(0)
        return [x0, y0, x1 - x0, y1 - y0]
    return None


def coco_to_yolo(root: str | Path, out: str | Path, override: dict | None = None) -> dict[str, list[dict]]:
    """Convert every COCO JSON under root to YOLO txt, keeping the provided split.

    Writes out/images/<split>/<name>.<ext> (symlinks) and out/labels/<split>/<name>.txt.
    Returns records {split: [{"name", "image", "w", "h", "boxes" xyxy px, "classes"}]} for evaluation.
    """
    root, out = Path(root), Path(out)
    cocos = find_coco(root)
    if not cocos:
        raise RuntimeError("No COCO JSON found under the D4 folder — run inspect_dataset() and adapt.")
    by_base = defaultdict(list)
    for p in root.rglob("*"):
        if p.suffix.lower() in IMG_EXT and p.is_file():
            by_base[p.name.lower()].append(p)
    records: dict[str, list[dict]] = {"train": [], "val": [], "test": []}
    seen: dict[str, set] = defaultdict(set)
    used_names: set[str] = set()
    cats_seen = {}
    for jp, d in cocos:
        split = _split_of(jp, root)
        if split is None:
            splits_in_images = {im.get("split") for im in d["images"]} - {None}
            if not splits_in_images:
                print(f"SKIP {jp.relative_to(root)}: split not found in its path (no reshuffling)")
                continue
        cmap = category_map(d.get("categories", []), override)
        cats_seen.update({c.get("name"): cmap[c["id"]] for c in d.get("categories", [])})
        anns = defaultdict(list)
        for a in d["annotations"]:
            anns[a["image_id"]].append(a)
        for im in d["images"]:
            sp = split or _norm_split(im.get("split"))
            if sp is None:
                continue
            fn = str(im["file_name"])
            base = Path(fn).name.lower()
            if base in seen[sp]:
                continue                                  # same image listed by two JSONs
            cand = [jp.parent / fn, root / fn] + sorted(by_base.get(base, []),
                                                        key=lambda q: _split_of(q, root) != sp)
            img = next((c for c in cand if c.is_file()), None)
            if img is None:
                print(f"missing image for {fn}")
                continue
            seen[sp].add(base)
            w, h = im.get("width"), im.get("height")
            if not w or not h:
                from PIL import Image
                with Image.open(img) as pi:
                    w, h = pi.size
            boxes, classes = [], []
            for a in anns.get(im["id"], []):
                b = _bbox(a)
                if b is None or a.get("category_id") not in cmap:
                    continue
                x, y, bw, bh = b
                x0, y0, x1, y1 = max(0.0, x), max(0.0, y), min(float(w), x + bw), min(float(h), y + bh)
                if x1 - x0 < 1 or y1 - y0 < 1:
                    continue
                boxes.append([x0, y0, x1, y1])
                classes.append(cmap[a["category_id"]])
            name = re.sub(r"[^A-Za-z0-9_-]+", "_", Path(fn).stem)
            while name in used_names:
                name += "_x"
            used_names.add(name)
            (out / "images" / sp).mkdir(parents=True, exist_ok=True)
            (out / "labels" / sp).mkdir(parents=True, exist_ok=True)
            link = out / "images" / sp / f"{name}{img.suffix.lower()}"
            if not link.exists():
                os.symlink(img.resolve(), link)
            (out / "labels" / sp / f"{name}.txt").write_text("".join(
                f"{c} {(b[0] + b[2]) / 2 / w:.6f} {(b[1] + b[3]) / 2 / h:.6f} {(b[2] - b[0]) / w:.6f} {(b[3] - b[1]) / h:.6f}\n"
                for b, c in zip(boxes, classes)))
            records[sp].append({"name": name, "image": str(link), "w": int(w), "h": int(h),
                                "boxes": boxes, "classes": classes})
    print("category mapping (name → YOLO id):", cats_seen)
    if 0 not in cats_seen.values():
        raise RuntimeError("No category mapped to 'ganoderma' — pass override={'<name>': 0, ...}")
    for sp, recs in records.items():
        cls = Counter(c for r in recs for c in r["classes"])
        print(f"{sp:5s}: {len(recs):5d} tiles (expected {EXPECTED[sp]}), ganoderma {cls[0]}, normal {cls[1]}, "
              f"tiles with ganoderma {sum(0 in r['classes'] for r in recs)}")
        if len(recs) != EXPECTED[sp]:
            print(f"  WARNING: {sp} count differs from the dataset description — check inspect_dataset() output")
    (out / "records.json").write_text(json.dumps(records))
    return records


def _norm_split(v) -> str | None:
    v = str(v or "").lower()
    return next((s for s, keys in SPLIT_KEYS.items() if v in keys), None)


def oversample_train(out: str | Path, records: dict, factor: int = 3) -> int:
    """Class imbalance (≈1:12): train tiles containing a Ganoderma crown appear `factor` times.
    Duplicates are separate symlinks + label copies (robust to any de-duplication of file lists).
    Train only; val/test untouched. Returns the number of extra copies."""
    out = Path(out)
    n = 0
    for r in records["train"]:
        if 0 not in r["classes"]:
            continue
        src_img, src_lbl = Path(r["image"]), out / "labels" / "train" / f"{r['name']}.txt"
        for k in range(1, factor):
            dst = src_img.with_name(f"{r['name']}__os{k}{src_img.suffix}")
            if not dst.exists():
                os.symlink(os.readlink(src_img), dst)
            shutil.copyfile(src_lbl, src_lbl.with_name(f"{r['name']}__os{k}.txt"))
            n += 1
    return n


def write_data_yaml(out: str | Path) -> Path:
    out = Path(out)
    p = out / "data.yaml"
    p.write_text(f"path: {out}\ntrain: images/train\nval: images/val\ntest: images/test\n"
                 f"names:\n  0: {CLASSES[0]}\n  1: {CLASSES[1]}\n")
    return p


# ============================================================================= evaluation (served path)
def average_precision(tp: np.ndarray, conf: np.ndarray, n_gt: int) -> float:
    """101-point interpolated AP (same method as Ultralytics/COCO) for one class."""
    if n_gt == 0:
        return float("nan")
    if len(tp) == 0:
        return 0.0
    order = np.argsort(-conf, kind="stable")
    tpc = np.cumsum(tp[order])
    fpc = np.cumsum(1 - tp[order])
    recall = tpc / n_gt
    precision = tpc / np.maximum(tpc + fpc, 1e-9)
    mrec = np.concatenate([[0.0], recall, [1.0]])
    mpre = np.concatenate([[1.0], precision, [0.0]])
    mpre = np.flip(np.maximum.accumulate(np.flip(mpre)))
    x = np.linspace(0, 1, 101)
    return float(np.trapezoid(np.interp(x, mrec, mpre), x)) if hasattr(np, "trapezoid") else \
        float(np.trapz(np.interp(x, mrec, mpre), x))


def match(pred: np.ndarray, gt: np.ndarray, iou_thr: float, box_iou) -> np.ndarray:
    """Greedy one-to-one matching, predictions assumed sorted by score. Returns bool TP per prediction."""
    tp = np.zeros(len(pred), bool)
    if len(pred) == 0 or len(gt) == 0:
        return tp
    iou = box_iou(pred, gt)
    used = np.zeros(len(gt), bool)
    for i in range(len(pred)):
        cand = np.where(~used & (iou[i] >= iou_thr))[0]
        if cand.size:
            j = cand[np.argmax(iou[i, cand])]
            used[j] = tp[i] = True
    return tp


def run_raw(model, recs: list[dict]) -> list[dict]:
    """One forward pass per tile through drone.DroneModel.infer (raw output kept for threshold sweeps)."""
    from PIL import Image
    out = []
    for r in recs:
        rgb = np.asarray(Image.open(r["image"]).convert("RGB"))
        out.append(model.infer(rgb))
    return out


def evaluate(drone, model, recs: list[dict], raws: list[dict], thresholds: dict | None = None) -> dict:
    """Metrics through the served code: mAP@0.5 (class-wise, conf 0.001), Ganoderma recall/precision and
    palm-count error at the operating thresholds (drone.screen_from_raw)."""
    th = {**drone.DEFAULT_THRESHOLDS, **(model.meta.get("thresholds") or {}), **(thresholds or {})}
    nc = model.nc
    per_cls = {c: {"tp": [], "conf": [], "n_gt": 0} for c in range(nc)}
    g_tp = g_pred = g_gt = 0
    count_err, palm_tp, palm_pred, palm_gt = [], 0, 0, 0
    for r, raw in zip(recs, raws):
        gtb = np.asarray(r["boxes"], np.float32).reshape(-1, 4)
        gtc = np.asarray(r["classes"], np.int64)
        det = drone.detect_from_raw(raw["pred"], nc, raw["r"], raw["pad"], raw["orig_wh"], conf=0.001, iou=th["nms_iou"])
        for c in range(nc):
            m = det["classes"] == c
            per_cls[c]["tp"].append(match(det["boxes"][m], gtb[gtc == c], th["match_iou"], drone.box_iou))
            per_cls[c]["conf"].append(det["scores"][m])
            per_cls[c]["n_gt"] += int((gtc == c).sum())
        palms = drone.screen_from_raw(raw["pred"], model.meta, raw["r"], raw["pad"], raw["orig_wh"], th)
        pb = np.asarray([p["box"] for p in palms], np.float32).reshape(-1, 4)
        sus = np.asarray([p["flag"] == "ganoderma_suspect" for p in palms], bool)
        g_tp += int(match(pb[sus], gtb[gtc == 0], th["match_iou"], drone.box_iou).sum())
        g_pred += int(sus.sum())
        g_gt += int((gtc == 0).sum())
        palm_tp += int(match(pb, gtb, th["match_iou"], drone.box_iou).sum())
        palm_pred += len(pb)
        palm_gt += len(gtb)
        count_err.append(len(palms) - len(gtb))
    ap = {}
    for c in range(nc):
        d = per_cls[c]
        ap[CLASSES[c] if c < len(CLASSES) else str(c)] = average_precision(
            np.concatenate(d["tp"]) if d["tp"] else np.zeros(0), np.concatenate(d["conf"]) if d["conf"] else np.zeros(0),
            d["n_gt"])
    ce = np.asarray(count_err, float)
    gt_counts = np.asarray([len(r["boxes"]) for r in recs], float)
    return {
        "tiles": len(recs),
        "map50": float(np.nanmean(list(ap.values()))),
        "ap50_per_class": ap,
        "ganoderma": {"recall": g_tp / g_gt if g_gt else None, "precision": g_tp / g_pred if g_pred else None,
                      "gt": g_gt, "suspects": g_pred, "true_positives": g_tp},
        "palm_detection": {"recall": palm_tp / palm_gt if palm_gt else None,
                           "precision": palm_tp / palm_pred if palm_pred else None},
        "palm_count": {"mae_per_tile": float(np.abs(ce).mean()) if len(ce) else None,
                       "mean_signed_error": float(ce.mean()) if len(ce) else None,
                       "mape_percent": float((np.abs(ce)[gt_counts > 0] / gt_counts[gt_counts > 0]).mean() * 100)
                       if (gt_counts > 0).any() else None,
                       "total_predicted": int(palm_pred), "total_gt": int(palm_gt)},
        "thresholds": th,
    }


def tune_thresholds(drone, model, val_recs, val_raws, target_recall: float = 0.80) -> dict:
    """Pick palm_conf (min count MAE) then ganoderma_conf: the highest threshold whose val Ganoderma recall
    ≥ target (best precision under the recall constraint); if none reaches it, the best F2."""
    grid_p = [0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5]
    rows_p = [(p, evaluate(drone, model, val_recs, val_raws, {"palm_conf": p, "ganoderma_conf": 0.99})
               ["palm_count"]["mae_per_tile"]) for p in grid_p]
    palm_conf = min(rows_p, key=lambda t: t[1])[0]
    rows = []
    for g in [round(x, 2) for x in np.arange(0.05, 0.71, 0.05)]:
        m = evaluate(drone, model, val_recs, val_raws, {"palm_conf": palm_conf, "ganoderma_conf": g})["ganoderma"]
        rec, pre = m["recall"] or 0.0, m["precision"] or 0.0
        f2 = 5 * pre * rec / max(4 * pre + rec, 1e-9)
        rows.append({"ganoderma_conf": g, "recall": rec, "precision": pre, "f2": f2})
    ok = [r for r in rows if r["recall"] >= target_recall]
    pick = max(ok, key=lambda r: r["ganoderma_conf"]) if ok else max(rows, key=lambda r: r["f2"])
    for r in rows:
        print(f"  ganoderma_conf={r['ganoderma_conf']:.2f}  val recall={r['recall']:.3f}  precision={r['precision']:.3f}")
    print("palm_conf sweep (val count MAE):", rows_p)
    return {"palm_conf": palm_conf, "ganoderma_conf": pick["ganoderma_conf"],
            "rule": (f"highest ganoderma_conf with val recall ≥ {target_recall}" if ok
                     else f"no threshold reached val recall {target_recall}; best F2 chosen"),
            "val_sweep": rows, "palm_conf_sweep": [{"palm_conf": p, "count_mae": e} for p, e in rows_p]}


def latency(drone, onnx_path, meta_path, recs: list[dict], n: int = 30, threads: int = 1) -> dict:
    """CPU latency per tile through the full served path (decode JPEG → screen). Colab CPU ≠ App Service B1."""
    import onnxruntime as ort
    m = drone.DroneModel(onnx_path, meta_path, threads=threads)
    m.session.set_providers(["CPUExecutionProvider"])
    data = [Path(r["image"]).read_bytes() for r in recs[:n]]
    m.screen(drone.decode_jpeg(data[0]))                       # warm-up
    ts = []
    for b in data:
        t0 = time.perf_counter()
        m.screen(drone.decode_jpeg(b))
        ts.append((time.perf_counter() - t0) * 1e3)
    ts.sort()
    return {"tiles": len(ts), "threads": threads, "median_ms": round(statistics.median(ts), 1),
            "p95_ms": round(ts[min(len(ts) - 1, int(0.95 * len(ts)))], 1), "cpu_count": os.cpu_count(),
            "onnxruntime": ort.__version__, "note": "Colab CPU; App Service B1 (1 vCPU) will differ"}


# ============================================================================= demo outputs
def _save_jpeg(src: str, dst: Path, max_bytes: int = 200_000) -> None:
    from PIL import Image
    im = Image.open(src).convert("RGB")
    for q in (88, 80, 72, 64, 56, 48):
        im.save(dst, "JPEG", quality=q, optimize=True)
        if dst.stat().st_size <= max_bytes:
            return
    im.thumbnail((512, 512))
    im.save(dst, "JPEG", quality=70, optimize=True)


def export_demo(drone, model, test_recs, test_raws, out_static: str | Path, metrics: dict,
                block_id: str = "DEMO-A1", n_tiles: int = 5) -> dict:
    """screening.json (cascade stage 2/3) + n demo tiles from the TEST split + drone/tiles.json.

    Primary tile = test tile with the most survey-recorded Ganoderma crowns. `confirmed` = a detected palm
    matching a D4 field-survey Ganoderma label (IoU ≥ match_iou), labelled "survey-recorded case".
    Coordinates are tile-local metres (GSD ≈ 4 cm); the tile is shown against a demo block for illustration.
    """
    out_static = Path(out_static)
    tiles_dir = out_static / "precomputed" / "drone"
    tiles_dir.mkdir(parents=True, exist_ok=True)
    th = model.meta["thresholds"]
    order = sorted(range(len(test_recs)), key=lambda i: (-test_recs[i]["classes"].count(0), -len(test_recs[i]["boxes"])))
    gano = [i for i in order if 0 in test_recs[i]["classes"]]
    clean = [i for i in order if 0 not in test_recs[i]["classes"] and test_recs[i]["boxes"]]
    pick = (gano[: max(1, n_tiles - 2)] + clean[:2])[:n_tiles]
    tiles, primary = [], None
    for k, i in enumerate(pick, 1):
        r, raw = test_recs[i], test_raws[i]
        name = f"d4-test-{k:02d}"
        _save_jpeg(r["image"], tiles_dir / f"{name}.jpg")
        palms = drone.screen_from_raw(raw["pred"], model.meta, raw["r"], raw["pad"], raw["orig_wh"])
        gtb = np.asarray(r["boxes"], np.float32).reshape(-1, 4)
        gg = gtb[np.asarray(r["classes"]) == 0]
        if len(palms) and len(gg):
            iou = drone.box_iou(np.asarray([p["box"] for p in palms]), gg)
            for p, row in zip(palms, iou):
                if row.max() >= th["match_iou"]:
                    p["confirmed"], p["label"] = True, "survey-recorded case"
        tiles.append({"name": name, "caption": f"D4 test tile {k} (Indonesia, field-survey labels)",
                      "dataset_file": Path(r["image"]).name, "split": "test",
                      "gt_palms": len(r["boxes"]), "gt_ganoderma": r["classes"].count(0),
                      "pred_palms": len(palms), "pred_suspects": sum(p["flag"] == "ganoderma_suspect" for p in palms)})
        if primary is None:
            primary = (name, palms)
    (tiles_dir / "tiles.json").write_text(json.dumps({
        "attribution": D4_CITATION,
        "note": "D4 tiles are Indonesian survey tiles shown against a demo block for illustration (SW-P10). "
                "Screening, not diagnosis.",
        "tiles": tiles}, indent=1))
    name, palms = primary
    screening = {
        "source": "M3 YOLOv8n (D4 test tiles)",
        "model_version": model.meta.get("version"),
        "block_id": block_id,
        "block_mapping": f"illustrative: D4 test tile '{name}' (Indonesia) displayed against demo block {block_id}",
        "image": f"/static/precomputed/drone/{name}.jpg",
        "gsd_m": model.meta.get("gsd_m", 0.04),
        "spread_scale_m": 20.0,
        "thresholds": th,
        "metrics": {"label": metrics.get("label"), "ganoderma_recall": metrics["test"]["ganoderma"]["recall"],
                    "map50": metrics["test"]["map50"], "palm_count_mae": metrics["test"]["palm_count"]["mae_per_tile"]},
        "palms": [{"palm_id": p["palm_id"], "x_m": p["x_m"], "y_m": p["y_m"], "p_ganoderma": p["p_ganoderma"],
                   "confirmed": p["confirmed"], "flag": p["flag"], "box_px": p["box"],
                   **({"label": p["label"]} if "label" in p else {})} for p in palms],
        "tiles": tiles,
        "attribution": D4_CITATION,
        "caveat": drone.CAVEAT,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (out_static / "precomputed" / "screening.json").write_text(json.dumps(screening, indent=1))
    return screening


# ============================================================================= notebook builder
D4_URL = ("https://data.mendeley.com/public-files/datasets/s23jvbpnr3/files/"
          "2ea0895d-8b88-453d-8e53-9d7608ed41f6/file_downloaded")
D4_BYTES = 1_119_535_606
D4_SHA256 = "650c5f62ccd96c19844ad65367e349cce4753d345a27bbf78a26cb248e3fbe11"
ULTRALYTICS_PIN = "8.3.253"
REPO_URL = "https://github.com/finn1282/CCA"


def _md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t}


def _code(t):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t}


def notebook_cells(drone_src: str, tools_src: str) -> list[dict]:
    sub = {"@D4_URL@": D4_URL, "@D4_BYTES@": str(D4_BYTES), "@D4_SHA256@": D4_SHA256, "@PIN@": ULTRALYTICS_PIN, "@REPO@": REPO_URL}

    def c(t):
        for k, v in sub.items():
            t = t.replace(k, v)
        return _code(t)

    return [
        _md("# SawitSense — M3 Ganoderma screening + M4 palm count (YOLOv8n on D4, Google Colab)\n"
            "Generated by `training/colab/m34_tools.py` — edit that file, not this notebook.\n\n"
            "**Runtime → Change runtime type → T4 GPU.** Run all cells top to bottom. After a disconnect, run "
            "all cells again: data is re-prepared in `/content` (a few minutes) and training **resumes** from the "
            "last checkpoint on Drive.\n\n"
            "- Data: **D4** Mimboro et al. (2026), Mendeley Data v2, doi:10.17632/s23jvbpnr3.2, **CC BY 4.0** — "
            "Indonesian UAV RGB tiles, field-survey labels; provided geographic split kept (no reshuffling).\n"
            "- Model: **YOLOv8n (Ultralytics, AGPL-3.0)**; fine-tuned weights are distributed under AGPL-3.0; "
            "source: project repository (@REPO@). Ultralytics is used **only here**; the API runs the ONNX with "
            "`src/app/drone.py` (numpy + onnxruntime).\n"
            "- All metrics are **internal test** results on the D4 test split, not field results. The demo shows "
            "D4 tiles against a demo block for illustration only (SW-P10). Screening, not diagnosis.\n\n"
            "Outputs (Drive `MyDrive/sawitsense/outputs/m34/m34_outputs.zip`, unzip into `03_software/`): "
            "`models/m34_drone.onnx`, `models/m34_drone.json`, `models/m34_metrics.json`, "
            "`training/ganoderma/m34_metrics_colab.json`, `src/static/precomputed/screening.json`, "
            "`src/static/precomputed/drone/*.jpg` + `tiles.json`.".replace("@REPO@", REPO_URL)),
        c("# 0. GPU required (D74: training runs on a Colab T4 GPU only; no CPU fallback)\n"
          "import torch\n"
          "if not torch.cuda.is_available():\n"
          "    raise SystemExit('STOP: no GPU. Runtime > Change runtime type > T4 GPU, then Runtime > Restart and run all. '\n"
          "                     'This notebook does not train on CPU.')\n"
          "print('GPU:', torch.cuda.get_device_name(0))"),
        c("# 1. Pinned packages (Ultralytics pinned for reproducibility)\n"
          "!nvidia-smi -L\n"
          "!pip -q install ultralytics==@PIN@ onnx onnxslim onnxruntime\n"
          "import ultralytics, onnxruntime, numpy; print('ultralytics', ultralytics.__version__, '| onnxruntime', "
          "onnxruntime.__version__, '| numpy', numpy.__version__)"),
        c("# 2. Drive (checkpoints + outputs only) and parameters\n"
          "import os, json, pathlib, shutil, subprocess, sys, time, zipfile\n"
          "from google.colab import drive\n"
          "drive.mount('/content/drive')\n"
          "DRIVE = pathlib.Path('/content/drive/MyDrive/sawitsense')\n"
          "RUNS = DRIVE / 'runs'                    # YOLO checkpoints (resume after disconnect)\n"
          "OUT = DRIVE / 'outputs' / 'm34'          # final files\n"
          "RAW = pathlib.Path('/content/d4raw')     # dataset lives on the local disk, not Drive\n"
          "ZIP = pathlib.Path('/content/d4.zip')\n"
          "YOLO_DIR = pathlib.Path('/content/d4yolo')\n"
          "PKG = pathlib.Path('/content/m34_out')   # mirrors 03_software/\n"
          "D4_URL = '@D4_URL@'\n"
          "D4_BYTES = @D4_BYTES@\n"
          "D4_SHA256 = '@D4_SHA256@'\n"
          "EPOCHS, PATIENCE, BATCH, IMGSZ = 60, 15, 16, 640\n"
          "OVERSAMPLE = 3            # train tiles with a Ganoderma crown appear 3x (imbalance ~1:12)\n"
          "TARGET_RECALL = 0.80      # Ganoderma recall target when choosing the threshold on VAL\n"
          "DEMO_BLOCK = 'DEMO-A1'    # demo estate block the D4 tile is shown against (illustration)\n"
          "VERSION = 'm34-yolov8n-0.1-colab'\n"
          "CATEGORY_OVERRIDE = None  # e.g. {'<category name>': 0 (ganoderma) or 1 (normal)} if cell 5 says so\n"
          "CACHE_ZIP_ON_DRIVE = False  # True keeps a 1.1 GB copy in Drive to skip re-downloading\n"
          "for p in (RUNS, OUT): p.mkdir(parents=True, exist_ok=True)\n"
          "os.makedirs('/content/code', exist_ok=True)"),
        _md("### 3. Shared code\n`drone.py` is the **same file the API serves with** (`03_software/src/app/drone.py`); "
            "`m34_tools.py` holds conversion and evaluation. Both are embedded verbatim by the builder."),
        _code("%%writefile /content/code/drone.py\n" + drone_src),
        _code("%%writefile /content/code/m34_tools.py\n" + tools_src),
        c("import importlib\n"
          "sys.path.insert(0, '/content/code')\n"
          "import drone, m34_tools as T\n"
          "importlib.reload(drone); importlib.reload(T)\n"
          "print('drone.py evidence kind:', drone.EVIDENCE_KIND)"),
        c("# 4. Download D4 (Mendeley v2 main zip, ~1.12 GB) to /content and extract\n"
          "cached = DRIVE / 'data' / 'd4.zip'\n"
          "if not ZIP.exists() or ZIP.stat().st_size != D4_BYTES:\n"
          "    if cached.exists():\n"
          "        print('copying cached zip from Drive'); shutil.copy(cached, ZIP)\n"
          "    else:\n"
          "        r = subprocess.run(['curl', '-L', '--fail', '--retry', '5', '-C', '-', '-o', str(ZIP), D4_URL])\n"
          "        if r.returncode != 0:\n"
          "            raise SystemExit(f'D4 download failed (curl exit {r.returncode}; Mendeley answers HTTP 403 to scripts). '\n"
          "                             'Download the zip in a browser from https://data.mendeley.com/datasets/s23jvbpnr3/2, '\n"
          "                             'upload it to MyDrive/sawitsense/data/d4.zip and run this cell again.')\n"
          "size = ZIP.stat().st_size\n"
          "print(f'zip size {size:,} B (expected {D4_BYTES:,})')\n"
          "if size != D4_BYTES: print('WARNING: size differs — re-run this cell, or upload the zip to MyDrive/sawitsense/data/d4.zip')\n"
          "import hashlib\n"
          "h = hashlib.sha256()\n"
          "with open(ZIP, 'rb') as f:\n"
          "    for b in iter(lambda: f.read(1 << 20), b''): h.update(b)\n"
          "print('sha256 ok' if h.hexdigest() == D4_SHA256 else f'WARNING: sha256 {h.hexdigest()} differs from {D4_SHA256}')\n"
          "if CACHE_ZIP_ON_DRIVE and not cached.exists():\n"
          "    cached.parent.mkdir(parents=True, exist_ok=True); shutil.copy(ZIP, cached)\n"
          "if not (RAW / '.done').exists():\n"
          "    shutil.rmtree(RAW, ignore_errors=True); RAW.mkdir()\n"
          "    subprocess.run(['unzip', '-q', '-o', str(ZIP), '-d', str(RAW)], check=True)\n"
          "    for inner in sorted(RAW.rglob('*.zip')):   # nested archives, if any\n"
          "        subprocess.run(['unzip', '-q', '-o', str(inner), '-d', str(inner.with_suffix(''))], check=True)\n"
          "    (RAW / '.done').touch()\n"
          "!du -sh /content/d4raw; df -h /content | tail -1"),
        _md("### 5. Inspect the real annotation format first\nCheck the printed COCO files, split detected per file "
            "(must be train/val/test), category names and counts (expect ≈ 1,128 / 106 / 118 tiles and ≈ 1:12 "
            "Ganoderma : normal). If the category names do not contain a Ganoderma keyword, set `CATEGORY_OVERRIDE` "
            "in cell 2 and re-run. If no COCO JSON is found, stop and adapt `m34_tools.coco_to_yolo`."),
        c("summary = T.inspect_dataset(RAW)"),
        c("# 6. COCO -> YOLO (provided split kept) + oversampling of Ganoderma tiles (train only)\n"
          "shutil.rmtree(YOLO_DIR, ignore_errors=True)\n"
          "recs = T.coco_to_yolo(RAW, YOLO_DIR, CATEGORY_OVERRIDE)\n"
          "print('extra oversampled train copies:', T.oversample_train(YOLO_DIR, recs, OVERSAMPLE))\n"
          "DATA = T.write_data_yaml(YOLO_DIR); print(DATA.read_text())"),
        _md("### 7. Train YOLOv8n (checkpoints on Drive, resume)\nClass imbalance: Ultralytics 8.3 detection loss has no "
            "class-weight option, so imbalance is handled by **oversampling** Ganoderma tiles ×3 (train list only) "
            "and by choosing the **Ganoderma threshold on val** for recall ≥ 0.80 (cell 10). `last.pt` is saved to "
            "Drive every epoch (`save_period=5` keeps extra snapshots). After a disconnect: re-run all cells; this "
            "cell resumes."),
        c("import torch\n"
          "from ultralytics import YOLO\n"
          "run_dir = RUNS / 'm34'; last = run_dir / 'weights' / 'last.pt'; best = run_dir / 'weights' / 'best.pt'\n"
          "def finished(p):\n"
          "    ck = torch.load(p, map_location='cpu', weights_only=False)\n"
          "    return ck.get('optimizer') is None or ck.get('epoch', -1) == -1\n"
          "assert torch.cuda.is_available(), 'STOP: no GPU (D74) - switch the runtime to T4 GPU'\n"
          "t0 = time.time()\n"
          "if last.exists() and not finished(last):\n"
          "    print('Resuming from', last)\n"
          "    YOLO(str(last)).train(resume=True)\n"
          "elif last.exists() and best.exists():\n"
          "    print('Training already finished - skipping (delete', run_dir, 'to retrain)')\n"
          "else:\n"
          "    YOLO('yolov8n.pt').train(data=str(DATA), imgsz=IMGSZ, epochs=EPOCHS, patience=PATIENCE, batch=BATCH,\n"
          "                             project=str(RUNS), name='m34', exist_ok=True, save_period=5, seed=0,\n"
          "                             workers=2, plots=True, device=0)\n"
          "print(f'train cell {(time.time() - t0) / 60:.1f} min'); assert best.exists()"),
        c("# 8. Reference only: Ultralytics' own test-split validation (conf 0.001, its own pipeline)\n"
          "ref = YOLO(str(best)).val(data=str(DATA), split='test', imgsz=IMGSZ, batch=16, conf=0.001, iou=0.6, plots=False)\n"
          "names = ref.names\n"
          "ultra_ref = {'map50': float(ref.box.map50), 'map50_95': float(ref.box.map),\n"
          "             'note': 'Ultralytics val pipeline (PyTorch); the served-path numbers below are the ones reported'}\n"
          "try:\n"
          "    ultra_ref['ap50_per_class'] = {names[int(i)]: float(v) for i, v in zip(ref.box.ap_class_index, ref.box.ap50)}\n"
          "except Exception as e:\n"
          "    print('per-class AP not available in this Ultralytics version:', e)\n"
          "print(ultra_ref)"),
        c("# 9. ONNX export: fixed opset, static 640x640, NO NMS in the graph (drone.py does NMS)\n"
          "onnx_file = YOLO(str(best)).export(format='onnx', imgsz=IMGSZ, opset=12, simplify=True, nms=False,\n"
          "                                   dynamic=False, half=False)\n"
          "import onnx\n"
          "g = onnx.load(onnx_file).graph\n"
          "print('inputs', [(i.name, [d.dim_value for d in i.type.tensor_type.shape.dim]) for i in g.input])\n"
          "print('outputs', [(o.name, [d.dim_value for d in o.type.tensor_type.shape.dim]) for o in g.output])\n"
          "shutil.rmtree(PKG, ignore_errors=True)\n"
          "(PKG / 'models').mkdir(parents=True); (PKG / 'training' / 'ganoderma').mkdir(parents=True)\n"
          "ONNX = PKG / 'models' / 'm34_drone.onnx'; META = ONNX.with_suffix('.json')\n"
          "shutil.copy(onnx_file, ONNX); print(f'{ONNX.stat().st_size / 1e6:.1f} MB')"),
        c("# 10. Model card JSON (S-35 licence notice) + threshold choice on VAL through drone.py\n"
          "meta = {\n"
          "  'model': 'm34_drone', 'version': VERSION, 'architecture': 'YOLOv8n', 'task': 'detect',\n"
          "  'purpose': 'M3 Ganoderma (BSR) screening + M4 palm crown count from UAV RGB tiles',\n"
          "  'classes': T.CLASSES, 'ganoderma_class': 0, 'input_size': IMGSZ, 'input_name': 'images',\n"
          "  'output_layout': '[1, 4+nc, N]: cx, cy, w, h (letterboxed px) + sigmoid class scores; no NMS in graph',\n"
          "  'letterbox_color': 114, 'normalise': 'RGB / 255, no mean/std', 'opset': 12, 'gsd_m': 0.04,\n"
          "  'thresholds': dict(drone.DEFAULT_THRESHOLDS),\n"
          "  'status_label': 'REAL DATA',\n"
          "  'metrics_label': 'internal test (D4 test split), not a field result',\n"
          "  'licence': {\n"
          "    'model': 'YOLOv8n (Ultralytics, AGPL-3.0); fine-tuned weights distributed under AGPL-3.0; source: project repository',\n"
          "    'source_url': '@REPO@', 'upstream': 'https://github.com/ultralytics/ultralytics',\n"
          "    'runtime': 'served with onnxruntime + numpy (src/app/drone.py); Ultralytics used only for training/export'},\n"
          "  'dataset': {'id': 'D4', 'citation': T.D4_CITATION, 'licence': 'CC BY 4.0',\n"
          "              'note': 'Indonesian UAV tiles, field-survey labels; provided geographic split kept; shown against a demo block for illustration'},\n"
          "  'training': {'ultralytics': ultralytics.__version__, 'torch': torch.__version__, 'epochs_max': EPOCHS,\n"
          "               'patience': PATIENCE, 'batch': BATCH, 'imgsz': IMGSZ, 'oversample_ganoderma_tiles': OVERSAMPLE,\n"
          "               'base_weights': 'yolov8n.pt (COCO)'},\n"
          "}\n"
          "META.write_text(json.dumps(meta, indent=1))\n"
          "model = drone.DroneModel(ONNX, META, threads=os.cpu_count())\n"
          "val_raws = T.run_raw(model, recs['val'])\n"
          "tuning = T.tune_thresholds(drone, model, recs['val'], val_raws, TARGET_RECALL)\n"
          "meta['thresholds'].update(palm_conf=tuning['palm_conf'], ganoderma_conf=tuning['ganoderma_conf'])\n"
          "meta['threshold_rule'] = tuning['rule']\n"
          "META.write_text(json.dumps(meta, indent=1)); model.meta = meta\n"
          "print('chosen thresholds:', meta['thresholds'], '|', tuning['rule'])"),
        c("# 11. TEST evaluation through drone.py (the served path) + CPU latency\n"
          "test_raws = T.run_raw(model, recs['test'])\n"
          "test = T.evaluate(drone, model, recs['test'], test_raws)\n"
          "val = T.evaluate(drone, model, recs['val'], val_raws)\n"
          "lat = T.latency(drone, ONNX, META, recs['test'], n=30, threads=1)\n"
          "metrics = {\n"
          "  'model_version': VERSION, 'status_label': 'REAL DATA',\n"
          "  'label': f\"internal test (D4 test split, n = {test['tiles']} tiles), not a field result\",\n"
          "  'evaluated_with': 'src/app/drone.py (letterbox, decode, class-wise NMS) on the exported ONNX',\n"
          "  'test': test, 'val': val, 'threshold_tuning': tuning, 'latency_cpu': lat,\n"
          "  'ultralytics_reference_test': ultra_ref, 'dataset': T.D4_CITATION,\n"
          "}\n"
          "(PKG / 'models' / 'm34_metrics.json').write_text(json.dumps(metrics, indent=1))\n"
          "shutil.copy(PKG / 'models' / 'm34_metrics.json', PKG / 'training' / 'ganoderma' / 'm34_metrics_colab.json')\n"
          "g = test['ganoderma']; pc = test['palm_count']\n"
          "print(f\"TEST (internal): mAP50 {test['map50']:.3f} | Ganoderma recall {g['recall']} precision {g['precision']} \"\n"
          "      f\"(gt {g['gt']}) | palm-count MAE/tile {pc['mae_per_tile']:.2f} (MAPE {pc['mape_percent']}) | \"\n"
          "      f\"CPU 1 thread median {lat['median_ms']} ms, p95 {lat['p95_ms']} ms\")"),
        c("# 12. Parity check: PyTorch Ultralytics predict vs drone.py on 5 test tiles (counts should be close)\n"
          "from PIL import Image\n"
          "import numpy as np\n"
          "pt = YOLO(str(best))\n"
          "for r in recs['test'][:5]:\n"
          "    rgb = np.asarray(Image.open(r['image']).convert('RGB'))\n"
          "    u = pt.predict(r['image'], imgsz=IMGSZ, conf=0.25, iou=meta['thresholds']['nms_iou'], verbose=False)[0]\n"
          "    d = model.detect(rgb, conf=0.25)\n"
          "    print(r['name'], 'ultralytics', len(u.boxes), '| drone.py', len(d['boxes']), '| gt', len(r['boxes']))"),
        c("# 13. Dashboard files: screening.json (cascade stage 2/3) + demo tiles, then package\n"
          "scr = T.export_demo(drone, model, recs['test'], test_raws, PKG / 'src' / 'static', metrics, DEMO_BLOCK)\n"
          "print(scr['block_mapping']); print('palms', len(scr['palms']), '| confirmed', sum(p['confirmed'] for p in scr['palms']))\n"
          "zip_path = shutil.make_archive('/content/m34_outputs', 'zip', PKG)\n"
          "shutil.copy(zip_path, OUT / 'm34_outputs.zip')\n"
          "!cd /content/m34_out && find . -type f | xargs ls -la\n"
          "try:\n"
          "    from google.colab import files; files.download(zip_path)\n"
          "except Exception as e:\n"
          "    print('download from Drive instead:', OUT / 'm34_outputs.zip', e)"),
        _md("### Next\nUnzip `m34_outputs.zip` into `03_software/` (see `training/colab/RUN_M34_ON_COLAB.md`). "
            "`models/` is git-ignored (ship the ONNX in the deploy zip); commit `src/static/precomputed/screening.json`, "
            "`src/static/precomputed/drone/` and `training/ganoderma/m34_metrics_colab.json`. Quote metrics only as "
            "**internal test**, collapsed on the dashboard (S-27)."),
    ]


def build_notebook(dst: Path | None = None) -> Path:
    here = Path(__file__).resolve().parent
    drone_src = (here.parents[1] / "src" / "app" / "drone.py").read_text()
    tools_src = Path(__file__).read_text()
    dst = dst or here / "m34_drone_yolo.ipynb"
    nb = {"nbformat": 4, "nbformat_minor": 5,
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                       "language_info": {"name": "python"}, "accelerator": "GPU",
                       "colab": {"provenance": [], "gpuType": "T4"}},
          "cells": notebook_cells(drone_src, tools_src)}
    dst.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
    return dst


if __name__ == "__main__":
    print("wrote", build_notebook())
