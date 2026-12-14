"""M3 Ganoderma screening + M4 palm count from UAV RGB tiles (ONNX Runtime CPU + numpy).

The model is YOLOv8n fine-tuned on D4 (Mimboro et al., 2026, CC BY 4.0) in Colab
(training/colab/m34_drone_yolo.ipynb) and exported to ONNX **without** NMS in the graph. Its output is
`[1, 4 + nc, N]`: cx, cy, w, h in letterboxed-input pixels, then per-class scores (already sigmoid).
Everything after the graph lives here, so the notebook evaluates the test split through exactly this
code (S-16 rule): letterbox → decode → class-wise NMS → scale back → palm count → Ganoderma ranking.

Rules this module keeps:
- No Ultralytics/torch at runtime (SW-P13); only numpy, onnxruntime and Pillow (image decode/resize).
- No database access: the caller runs inference OUTSIDE `db._lock` and takes the lock only for the
  evidence append (S-28). Evidence kind is `ganoderma_screening` (S-30).
- Tile names are looked up in a dict built from the bundled tile directory; user input is never joined
  into a path (S-36).
- If the model file is absent, functions return a plain "not_yet_available" status instead of raising,
  so cascade stage 2 degrades gracefully. `ModelUnavailable` is raised only by `get_model()`.
- Screening, not diagnosis: D4 labels come from field-survey records in Indonesia; the demo shows D4
  tiles against a demo block for illustration only (SW-P10). Metrics are "internal test".

Importable standalone (the Colab notebook loads this file without the `app` package).
"""
from __future__ import annotations

import io
import json
import os
import re
import threading
import time
from pathlib import Path

import numpy as np

try:  # inside the API package
    from . import config as _C
    _SRC_DIR, _SW_DIR, _STATIC_DIR = _C.SRC_DIR, _C.SW_DIR, _C.STATIC_DIR
except ImportError:  # standalone (Colab notebook, scripts)
    _SRC_DIR = Path(__file__).resolve().parent.parent
    _SW_DIR = _SRC_DIR.parent
    _STATIC_DIR = _SRC_DIR / "static"



def _env(name: str, default):
    v = os.getenv(name)
    return default if v is None or not v.strip() else v.strip()      # P4-m-2: empty value = unset


EVIDENCE_KIND = "ganoderma_screening"
_pkg_model = _SRC_DIR / "models" / "m34_drone.onnx"
MODEL_PATH = Path(_env("SAWIT_DRONE_MODEL", _pkg_model if _pkg_model.exists() else _SW_DIR / "models" / "m34_drone.onnx"))
META_PATH = MODEL_PATH.with_suffix(".json")
TILES_DIR = _STATIC_DIR / "precomputed" / "drone"
TILES_URL = "/static/precomputed/drone"
THREADS = int(_env("SAWIT_DRONE_THREADS", "1"))       # 1 vCPU on App Service B1

MAX_JPEG_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 25_000_000                                      # decompression-bomb guard (≈ 5000 × 5000)
TILE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")

DEFAULT_THRESHOLDS = {
    "palm_conf": 0.25,        # a box counts as a palm crown (M4) if its best class score ≥ this
    "ganoderma_conf": 0.25,   # a palm is a Ganoderma suspect (M3) if its Ganoderma score ≥ this (tuned on val)
    "nms_iou": 0.5,           # NMS IoU
    "match_iou": 0.5,         # IoU for matching a detection to a survey label (evaluation, screening.json)
}
CAVEAT = ("Screening, not diagnosis: suspects go to ground/GSM confirmation. Trained on D4 UAV tiles from "
          "Indonesia (field-survey labels); demo tiles are shown against a demo block for illustration only. "
          "Metrics are internal test results, not field results.")


class ModelUnavailable(RuntimeError):
    pass


class UnknownTile(ValueError):
    pass


# ----------------------------------------------------------------------------- geometry (pure numpy)
def letterbox(img: np.ndarray, size: int = 640, color: int = 114) -> tuple[np.ndarray, float, tuple[float, float]]:
    """Resize keeping aspect ratio and pad to size×size (Ultralytics convention: grey 114, centred).

    img: HxWx3 uint8 RGB. Returns (padded uint8 image, ratio r, (pad_left, pad_top)); original
    coordinates are recovered as (x - pad_left) / r, (y - pad_top) / r.
    """
    h, w = img.shape[:2]
    r = min(size / h, size / w)
    nw, nh = int(round(w * r)), int(round(h * r))
    if (nw, nh) != (w, h):
        from PIL import Image
        img = np.asarray(Image.fromarray(img).resize((nw, nh), Image.BILINEAR))
    dw, dh = (size - nw) / 2, (size - nh) / 2
    top, left = int(round(dh - 0.1)), int(round(dw - 0.1))
    out = np.full((size, size, 3), color, dtype=np.uint8)
    out[top:top + nh, left:left + nw] = img
    return out, r, (float(left), float(top))


def to_input(padded: np.ndarray) -> np.ndarray:
    """uint8 HWC RGB → float32 [1, 3, H, W] in [0, 1] (no mean/std, as in Ultralytics)."""
    return np.ascontiguousarray(padded.transpose(2, 0, 1)[None], dtype=np.float32) / 255.0


def decode(pred: np.ndarray, nc: int) -> tuple[np.ndarray, np.ndarray]:
    """Raw output [1, 4+nc, N] (or [1, N, 4+nc]) → (boxes xyxy [N, 4], scores [N, nc])."""
    p = np.asarray(pred, dtype=np.float32)
    if p.ndim == 3:
        p = p[0]
    if p.shape[0] != 4 + nc and p.shape[1] == 4 + nc:
        p = p.T
    elif p.shape[0] != 4 + nc:
        raise ValueError(f"unexpected output shape {pred.shape} for nc={nc}")
    cx, cy, w, h = p[0], p[1], p[2], p[3]
    boxes = np.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], axis=1)
    return boxes, p[4:4 + nc].T.copy()


def box_iou(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """IoU matrix between xyxy boxes a [N, 4] and b [M, 4]."""
    a = np.asarray(a, np.float32).reshape(-1, 4)
    b = np.asarray(b, np.float32).reshape(-1, 4)
    lt = np.maximum(a[:, None, :2], b[None, :, :2])
    rb = np.minimum(a[:, None, 2:], b[None, :, 2:])
    inter = np.prod(np.clip(rb - lt, 0, None), axis=2)
    area_a = np.prod(np.clip(a[:, 2:] - a[:, :2], 0, None), axis=1)
    area_b = np.prod(np.clip(b[:, 2:] - b[:, :2], 0, None), axis=1)
    return inter / np.maximum(area_a[:, None] + area_b[None, :] - inter, 1e-9)


def nms(boxes: np.ndarray, scores: np.ndarray, iou_thr: float, classes: np.ndarray | None = None,
        max_det: int = 300) -> np.ndarray:
    """Greedy NMS; with `classes`, boxes of different classes never suppress each other (class-wise).
    Returns kept indices sorted by descending score."""
    if len(boxes) == 0:
        return np.zeros(0, dtype=np.int64)
    b = np.asarray(boxes, np.float32)
    if classes is not None:  # offset trick: shift each class to its own coordinate region
        b = b + (np.asarray(classes, np.float32) * (float(np.abs(b).max()) + 1.0))[:, None]
    order = np.argsort(-np.asarray(scores), kind="stable")
    keep = []
    while order.size and len(keep) < max_det:
        i = order[0]
        keep.append(i)
        if order.size == 1:
            break
        iou = box_iou(b[i:i + 1], b[order[1:]])[0]
        order = order[1:][iou <= iou_thr]
    return np.asarray(keep, dtype=np.int64)


def scale_back(boxes: np.ndarray, r: float, pad: tuple[float, float], orig_wh: tuple[int, int]) -> np.ndarray:
    """Letterboxed-input xyxy → original-image xyxy, clipped to the image."""
    out = np.asarray(boxes, np.float32).copy()
    out[:, [0, 2]] = (out[:, [0, 2]] - pad[0]) / r
    out[:, [1, 3]] = (out[:, [1, 3]] - pad[1]) / r
    out[:, [0, 2]] = out[:, [0, 2]].clip(0, orig_wh[0])
    out[:, [1, 3]] = out[:, [1, 3]].clip(0, orig_wh[1])
    return out


# ----------------------------------------------------------------------------- post-processing
def detect_from_raw(pred: np.ndarray, nc: int, r: float, pad: tuple[float, float], orig_wh: tuple[int, int],
                    conf: float = 0.001, iou: float = 0.5, max_det: int = 300) -> dict:
    """Class-wise detections (multi-label, as in Ultralytics val) for mAP evaluation.
    Returns arrays: boxes xyxy (original px), scores, classes."""
    boxes, scores = decode(pred, nc)
    ai, ci = np.nonzero(scores >= conf)
    if ai.size == 0:
        return {"boxes": np.zeros((0, 4), np.float32), "scores": np.zeros(0, np.float32), "classes": np.zeros(0, np.int64)}
    b, s, c = boxes[ai], scores[ai, ci], ci.astype(np.int64)
    k = nms(b, s, iou, classes=c, max_det=max_det)
    return {"boxes": scale_back(b[k], r, pad, orig_wh), "scores": s[k], "classes": c[k]}


def screen_from_raw(pred: np.ndarray, meta: dict, r: float, pad: tuple[float, float], orig_wh: tuple[int, int],
                    thresholds: dict | None = None) -> list[dict]:
    """Served path (M4 count + M3 ranking). One box per palm crown: candidates whose best class score
    ≥ palm_conf, or whose Ganoderma score ≥ ganoderma_conf, go through class-agnostic NMS (a crown is one
    palm whatever its label). Each kept palm carries its Ganoderma score; suspects have p ≥ ganoderma_conf.
    Returned list is ranked by p_ganoderma (highest first)."""
    th = {**DEFAULT_THRESHOLDS, **(meta.get("thresholds") or {}), **(thresholds or {})}
    classes = meta["classes"]
    g = int(meta.get("ganoderma_class", 0))
    boxes, scores = decode(pred, len(classes))
    best = scores.max(axis=1)
    cand = np.nonzero((best >= th["palm_conf"]) | (scores[:, g] >= th["ganoderma_conf"]))[0]
    if cand.size == 0:
        return []
    k = cand[nms(boxes[cand], best[cand], th["nms_iou"])]
    xyxy = scale_back(boxes[k], r, pad, orig_wh)
    gsd = float(meta.get("gsd_m", 0.04))
    palms = []
    for j, (bx, i) in enumerate(zip(xyxy, k)):
        pg = float(scores[i, g])
        cxp, cyp = float((bx[0] + bx[2]) / 2), float((bx[1] + bx[3]) / 2)
        palms.append({
            "box": [round(float(v), 1) for v in bx],
            "centre_px": [round(cxp, 1), round(cyp, 1)],
            "x_m": round(cxp * gsd, 2), "y_m": round(cyp * gsd, 2),
            "p_ganoderma": round(pg, 4),
            "palm_score": round(float(best[i]), 4),
            "top_class": classes[int(scores[i].argmax())],
            "flag": "ganoderma_suspect" if pg >= th["ganoderma_conf"] else "normal",
            "confirmed": False,   # only a field-survey record confirms (screening.json), never the model
        })
    palms.sort(key=lambda p: p["p_ganoderma"], reverse=True)
    for n, p in enumerate(palms, 1):
        p["rank"] = n
        p["palm_id"] = f"p{n:03d}"
    return palms


# ----------------------------------------------------------------------------- model
class DroneModel:
    """ONNX session + metadata. Used by the API (lazy singleton below) and by the Colab evaluation."""

    def __init__(self, onnx_path: str | Path, meta: dict | str | Path, threads: int = THREADS):
        import onnxruntime as ort
        self.meta = json.loads(Path(meta).read_text()) if isinstance(meta, (str, Path)) else dict(meta)
        so = ort.SessionOptions()
        so.intra_op_num_threads = max(1, threads)
        so.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(onnx_path), sess_options=so, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.size = int(self.meta.get("input_size", 640))
        self.nc = len(self.meta["classes"])

    def infer(self, rgb: np.ndarray) -> dict:
        """Letterbox + forward pass. Returns the raw prediction and what is needed to scale back."""
        t0 = time.perf_counter()
        padded, r, pad = letterbox(rgb, self.size, int(self.meta.get("letterbox_color", 114)))
        x = to_input(padded)
        t1 = time.perf_counter()
        pred = self.session.run(None, {self.input_name: x})[0]
        t2 = time.perf_counter()
        return {"pred": pred, "r": r, "pad": pad, "orig_wh": (int(rgb.shape[1]), int(rgb.shape[0])),
                "ms_pre": (t1 - t0) * 1e3, "ms_infer": (t2 - t1) * 1e3}

    def detect(self, rgb: np.ndarray, conf: float = 0.001, iou: float | None = None) -> dict:
        raw = self.infer(rgb)
        iou = iou if iou is not None else self.meta.get("thresholds", {}).get("nms_iou", DEFAULT_THRESHOLDS["nms_iou"])
        return detect_from_raw(raw["pred"], self.nc, raw["r"], raw["pad"], raw["orig_wh"], conf, iou)

    def screen(self, rgb: np.ndarray, thresholds: dict | None = None) -> dict:
        t0 = time.perf_counter()
        raw = self.infer(rgb)
        t1 = time.perf_counter()
        palms = screen_from_raw(raw["pred"], self.meta, raw["r"], raw["pad"], raw["orig_wh"], thresholds)
        t2 = time.perf_counter()
        th = {**DEFAULT_THRESHOLDS, **(self.meta.get("thresholds") or {}), **(thresholds or {})}
        return {
            "available": True,
            "status": "ok",
            "evidence_kind": EVIDENCE_KIND,
            "model": _public_meta(self.meta),
            "image_wh": list(raw["orig_wh"]),
            "thresholds": th,
            "palm_count": len(palms),
            "ganoderma_suspects": sum(p["flag"] == "ganoderma_suspect" for p in palms),
            "palms": palms,
            "latency_ms": {"preprocess": round(raw["ms_pre"], 1), "inference": round(raw["ms_infer"], 1),
                           "postprocess": round((t2 - t1) * 1e3, 1), "total": round((t2 - t0) * 1e3, 1)},
            "caveat": CAVEAT,
        }


def _public_meta(meta: dict) -> dict:
    keep = ("model", "version", "architecture", "status_label", "metrics_label", "classes", "input_size",
            "licence", "dataset")
    return {k: meta[k] for k in keep if k in meta}


_model: DroneModel | None = None
_model_lock = threading.Lock()   # guards the lazy load only; never the DB lock


def get_model() -> DroneModel:
    """Lazy, thread-safe load. Raises ModelUnavailable if the ONNX file or its JSON is missing/broken.
    A missing model is not cached, so dropping the files in later works without a restart."""
    global _model
    if _model is not None:
        return _model
    with _model_lock:
        if _model is None:
            if not MODEL_PATH.exists() or not META_PATH.exists():
                raise ModelUnavailable(f"Drone model not found ({MODEL_PATH.name} + {META_PATH.name}); "
                                       "train it with training/colab/m34_drone_yolo.ipynb")
            try:
                _model = DroneModel(MODEL_PATH, META_PATH)
            except Exception as e:  # noqa: BLE001
                raise ModelUnavailable(f"Drone model failed to load: {e}") from e
    return _model


def reset() -> None:
    """Forget the loaded model (tests, or after replacing the files)."""
    global _model
    with _model_lock:
        _model = None


def not_available(reason: str) -> dict:
    return {"available": False, "status": "not_yet_available", "evidence_kind": EVIDENCE_KIND,
            "reason": reason, "palm_count": None, "ganoderma_suspects": None, "palms": [], "caveat": CAVEAT}


def model_info() -> dict:
    """Model card fields without loading the ONNX session (cheap; for /models and /health)."""
    if not MODEL_PATH.exists() or not META_PATH.exists():
        return {"available": False, "status": "not_yet_available", "status_label": "NOT AVAILABLE",
                "evidence_kind": EVIDENCE_KIND}
    try:
        meta = json.loads(META_PATH.read_text())
    except (OSError, ValueError) as e:
        return {"available": False, "status": "not_yet_available", "status_label": "NOT AVAILABLE",
                "evidence_kind": EVIDENCE_KIND, "reason": f"metadata unreadable: {e}"}
    return {"available": True, "status": "ok", "evidence_kind": EVIDENCE_KIND,
            "thresholds": {**DEFAULT_THRESHOLDS, **(meta.get("thresholds") or {})}, **_public_meta(meta)}


# ----------------------------------------------------------------------------- tiles (S-36)
def _tile_index() -> dict[str, Path]:
    """name → file, built from the bundled directory listing (never from user input)."""
    if not TILES_DIR.is_dir():
        return {}
    idx = {}
    for p in sorted(TILES_DIR.iterdir()):
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg") and TILE_NAME_RE.fullmatch(p.stem):
            idx[p.stem] = p
    return idx


def _manifest() -> dict:
    p = TILES_DIR / "tiles.json"
    try:
        return json.loads(p.read_text()) if p.exists() else {}
    except (OSError, ValueError):
        return {}


def list_tiles() -> dict:
    """Bundled demo tiles for GET /drone/tiles (metadata from tiles.json where present)."""
    idx = _tile_index()
    man = _manifest()
    info = {t.get("name"): t for t in man.get("tiles", []) if isinstance(t, dict)}
    tiles = []
    for name, p in idx.items():
        extra = {k: v for k, v in info.get(name, {}).items() if k not in ("name", "file", "url")}
        tiles.append({"name": name, "url": f"{TILES_URL}/{p.name}", **extra})
    return {"tiles": tiles, "attribution": man.get("attribution"), "note": man.get("note"),
            "model": model_info()}


def resolve_tile(name: object) -> Path:
    """Whitelist lookup. Raises UnknownTile for anything not in the bundled list."""
    if not isinstance(name, str) or not TILE_NAME_RE.fullmatch(name):
        raise UnknownTile("tile name must be one of GET /drone/tiles")
    p = _tile_index().get(name)
    if p is None:
        raise UnknownTile(f"unknown tile '{name}'; see GET /drone/tiles")
    return p


# ----------------------------------------------------------------------------- entry points (API)
def decode_jpeg(data: bytes) -> np.ndarray:
    from PIL import Image
    if not data:
        raise ValueError("empty image")
    if len(data) > MAX_JPEG_BYTES:
        raise ValueError(f"image larger than {MAX_JPEG_BYTES // (1024 * 1024)} MB")
    try:
        im = Image.open(io.BytesIO(data))
        if im.width * im.height > MAX_PIXELS:
            raise ValueError("image has too many pixels")
        return np.asarray(im.convert("RGB"))
    except ValueError:
        raise
    except Exception as e:  # noqa: BLE001
        raise ValueError(f"Not a decodable image: {e}") from e


def predict_image(rgb: np.ndarray, thresholds: dict | None = None) -> dict:
    try:
        m = get_model()
    except ModelUnavailable as e:
        return not_available(str(e))
    return m.screen(rgb, thresholds)


def predict_jpeg(data: bytes) -> dict:
    """POST /infer/drone with image/jpeg. Raises ValueError for bad images (→ 400)."""
    if not MODEL_PATH.exists() or not META_PATH.exists():
        return not_available("Drone model not yet available (M3/M4 Colab run pending)")
    res = predict_image(decode_jpeg(data))
    res["source"] = {"type": "upload", "tile": None}
    return res


def predict_tile(name: object) -> dict:
    """POST /infer/drone with {"tile": name}. Raises UnknownTile (→ 400/404) before touching the model."""
    p = resolve_tile(name)
    if not MODEL_PATH.exists() or not META_PATH.exists():
        res = not_available("Drone model not yet available (M3/M4 Colab run pending)")
    else:
        res = predict_image(decode_jpeg(p.read_bytes()))
    res["source"] = {"type": "bundled_tile", "tile": p.stem, "url": f"{TILES_URL}/{p.name}"}
    return res
