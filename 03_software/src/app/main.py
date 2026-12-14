"""SawitSense backend (FastAPI) — actual build of the ingestion, cognitive and application layers.

Run locally:  uvicorn app.main:app --host 0.0.0.0 --port 8000   (from 03_software/src)
Contract:     00_lead/INTERFACES.md v0.2.6, full spec in 03_software/05_api_spec.md
"""
from __future__ import annotations

import json
import logging
import re
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, field_validator

from . import analytics, config as C, db, drone, evidence, inference, nlp, recommender

APP_VERSION = C.APP_VERSION
log = logging.getLogger("sawitsense")


@asynccontextmanager
async def _lifespan(_app):
    if C.PRELOAD_MODELS:   # SAWIT_PRELOAD_MODELS=1 on Azure: the first call on stage is fast
        try:
            inference._load()
            log.info("M1 model preloaded")
        except inference.ModelUnavailable as e:
            log.warning("M1 preload skipped: %s", e)
        try:
            drone.get_model()
            log.info("M3/M4 drone model preloaded")
        except drone.ModelUnavailable as e:
            log.warning("M3/M4 preload skipped: %s", e)
    yield


app = FastAPI(title="SawitSense API", version=APP_VERSION, lifespan=_lifespan,
              description="Smart palm oil plantation decision support — explain-to-audit build")
# The presentation embeds the dashboard/API from another origin (06_presentation).
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
C.ensure_dirs()


COMMAND_TTL_S = 60

# ---------------------------------------------------------------- auth
def device_auth(x_device_id: str | None = Header(None), x_device_key: str | None = Header(None)) -> str:
    if not x_device_id:
        raise HTTPException(401, "Missing X-Device-Id header")
    if C.REQUIRE_DEVICE_KEY and C.DEVICE_KEYS.get(x_device_id) != x_device_key:
        raise HTTPException(401, "Unknown device or wrong X-Device-Key")
    return x_device_id


def admin_auth(request: Request, x_admin_token: str | None = Header(None)) -> None:
    """Dashboard write actions. Open when SAWIT_ADMIN_TOKEN is unset in local mode; refused in cloud mode."""
    if C.CLOUD and not C.ADMIN_TOKEN:
        raise HTTPException(403, "Server misconfigured: SAWIT_ADMIN_TOKEN must be set in cloud mode")
    if C.ADMIN_TOKEN and (x_admin_token or request.query_params.get("token")) != C.ADMIN_TOKEN:
        raise HTTPException(403, "Admin token required")


def read_auth(request: Request, x_admin_token: str | None = Header(None)) -> None:
    """Dashboard reads: open locally; in cloud mode they need the admin token too (S-08)."""
    if C.CLOUD:
        admin_auth(request, x_admin_token)


def device_or_admin(request: Request, device_id: str, x_device_id: str | None = Header(None),
                    x_device_key: str | None = Header(None), x_admin_token: str | None = Header(None)) -> None:
    if x_device_id:
        if x_device_id != device_id or (C.REQUIRE_DEVICE_KEY and C.DEVICE_KEYS.get(x_device_id) != x_device_key):
            raise HTTPException(401, "Unknown device or wrong X-Device-Key")
        return
    admin_auth(request, x_admin_token)


# ---------------------------------------------------------------- models
class SoilReading(BaseModel):
    device_id: str
    seq: int | None = None
    ts: str | None = None
    buffered: bool = False
    block_id: str | None = "DEMO-A1"
    soil_moisture_pct: float | None = Field(None, ge=0, le=100)
    soil_ph: float | None = Field(None, ge=0, le=14)
    tds_ppm: float | None = Field(None, ge=0)
    ec_us_cm: float | None = None
    soil_temp_c: float | None = None
    air_temp_c: float | None = None
    air_rh_pct: float | None = None
    rssi_dbm: int | None = None
    age_s: int | None = Field(None, ge=0)     # v0.2.2: seconds between capture and send
    cal_id: str | None = None
    fw_version: str | None = None

    @field_validator("ts", mode="before")
    @classmethod
    def _iso_utc(cls, v):
        """v0.2.3: ts must be ISO-8601 UTC; anything unparseable (or >24 h in the future) becomes null."""
        if v in (None, ""):
            return None
        try:
            t = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
            if t.tzinfo is None:
                raise ValueError("no timezone")
            t = t.astimezone(timezone.utc)
            if t > datetime.now(timezone.utc) + timedelta(hours=24):
                raise ValueError("in the future")
            return t.isoformat(timespec="seconds").replace("+00:00", "Z")
        except (ValueError, TypeError) as e:
            log.warning("ignoring invalid ts %r: %s", v, e)
            return None


class Calibration(BaseModel):
    tds_baseline_ppm: float | None = Field(None, gt=0)
    tds_margin: float = Field(C.TDS_DEFAULT_MARGIN, gt=0, lt=1)
    use_latest: bool = False          # dashboard: "use current TDS reading as baseline"
    cal_id: str | None = None


class Command(BaseModel):
    cmd: Literal["capture"] = "capture"


SOIL_ACTIONS = ("ok", "irrigate", "drain", "lime", "fertilise", "skip_fertiliser", "watch")
RIPENESS_CLASSES = ("unripe", "underripe", "ripe", "overripe")
SCREENING_DECISIONS = ("confirm_suspect", "dismiss")   # S-30: ganoderma_screening reviews


class Review(BaseModel):
    decision: Literal["approve", "override"]
    by: str = Field("agronomist", max_length=64)
    note: str = Field("", max_length=500)
    override_action: str | None = None
    # S-33: which summary the reviewer saw (source + SHA-256 only; the LLM text itself is never hashed in)
    summary_source: str | None = Field(None, pattern=r"^(template|llm:[\w.\-/:@]{1,100})$")
    summary_sha256: str | None = Field(None, pattern=r"^[0-9a-f]{64}$")


# ---------------------------------------------------------------- ingestion: soil node
@app.post("/api/v1/readings")
def post_reading(r: SoilReading, device: str = Depends(device_auth)) -> dict:
    if r.device_id != device:
        raise HTTPException(400, "device_id in body does not match X-Device-Id")
    with db._lock:   # serialise so a retry racing the original cannot double-insert
        return _ingest(r, device)


def _ingest(r: SoilReading, device: str) -> dict:
    payload = r.model_dump()
    # v0.2.3 / S-06: a repeat POST of the same (device_id, seq) returns the original response, no new evidence.
    # The sensor values must match too, so a device whose seq restarted after a reboot is not silenced.
    if r.seq is not None:
        dup = db.q("SELECT payload, response FROM readings WHERE device_id=? AND seq=? ORDER BY id DESC LIMIT 1",
                   (device, r.seq))
        if dup and dup[0]["response"]:
            old = json.loads(dup[0]["payload"])
            keys = ("soil_moisture_pct", "soil_ph", "tds_ppm", "soil_temp_c")
            if all(old.get(k) == payload.get(k) for k in keys):
                return {**json.loads(dup[0]["response"]), "duplicate": True}
            log.warning("seq %s reused by %s with different values (device restart?) — stored as new", r.seq, device)
    ec_derived = payload["ec_us_cm"] is None and payload["tds_ppm"] is not None
    if ec_derived:
        payload["ec_us_cm"] = round(payload["tds_ppm"] / 0.5, 1)   # approximation (DFR-SEN0244)
    payload["ec_derived"] = ec_derived
    received = db.now()
    # v0.2.2: capture time = device ts if given, else received_at − age_s (else received_at)
    captured = r.ts or db.shift(received, -(r.age_s or 0))
    payload["captured_at"] = captured
    dev = db.get_device(device)
    rec = recommender.recommend(payload, dev.get("tds_baseline"), dev.get("tds_margin"))
    record = {
        "input": payload, "received_at": received, "captured_at": captured,
        "calibration": {"device_cal_id": r.cal_id, "tds_baseline_ppm": dev.get("tds_baseline"),
                        "tds_margin": dev.get("tds_margin"), "tds_cal_id": dev.get("cal_id")},
        "output": rec, "rules_version": "INTERFACES-v0.2.6",
    }
    ev = evidence.append("soil_recommendation", record, device, r.block_id)
    out = {k: rec[k] for k in ("action", "reason", "confidence", "actions", "counterfactual", "simulated")}
    out.update(evidence_id=ev, oled=rec["oled"], led=rec["led"], received_at=received, captured_at=captured)
    db.x("INSERT INTO readings(device_id, block_id, seq, ts, received_at, captured_at, buffered, payload, recommendation,"
         " evidence_id, response) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
         (device, r.block_id, r.seq, r.ts, received, captured, int(r.buffered), db.dumps(payload), db.dumps(rec), ev,
          db.dumps(out)))
    db.touch_device(device, r.rssi_dbm, r.fw_version)
    return out


@app.get("/api/v1/readings")
def list_readings(device_id: str | None = None, limit: int = Query(120, le=2000), _=Depends(read_auth)) -> list[dict]:
    sql, args = "SELECT * FROM readings", []
    if device_id:
        sql += " WHERE device_id=?"; args.append(device_id)
    # Order by capture time so buffered replays fall into their true place on the chart.
    rows = db.q(sql + " ORDER BY captured_at DESC, id DESC LIMIT ?", (*args, limit))
    return [{"id": x["id"], "device_id": x["device_id"], "received_at": x["received_at"], "seq": x["seq"],
             "captured_at": x["captured_at"],
             "buffered": bool(x["buffered"]), "evidence_id": x["evidence_id"], **json.loads(x["payload"]),
             "action": json.loads(x["recommendation"])["action"]} for x in reversed(rows)]


# ---------------------------------------------------------------- devices: calibration + commands
def _cal_body(device_id: str) -> dict:
    d = db.get_device(device_id)
    return {"tds_baseline_ppm": d.get("tds_baseline"),
            "tds_margin": d.get("tds_margin") if d.get("tds_margin") is not None else C.TDS_DEFAULT_MARGIN,
            "updated_at": d.get("updated_at"), "cal_id": d.get("cal_id")}


@app.get("/api/v1/devices/{device_id}/calibration")
def get_calibration(device_id: str, _=Depends(device_or_admin)) -> dict:
    return _cal_body(device_id)


@app.post("/api/v1/devices/{device_id}/calibration")
def set_calibration(device_id: str, c: Calibration, _=Depends(admin_auth)) -> dict:
    baseline = c.tds_baseline_ppm
    if c.use_latest:
        rows = db.q("SELECT payload FROM readings WHERE device_id=? ORDER BY id DESC LIMIT 1", (device_id,))
        tds = json.loads(rows[0]["payload"]).get("tds_ppm") if rows else None
        if tds is None:
            raise HTTPException(409, "No recent TDS reading for this device")
        baseline = float(tds)
    if baseline is None:
        raise HTTPException(422, "Provide tds_baseline_ppm or use_latest=true")
    cal_id = c.cal_id or db.now()[:10]
    db.set_calibration(device_id, baseline, c.tds_margin, cal_id)
    last = db.q("SELECT block_id FROM readings WHERE device_id=? ORDER BY id DESC LIMIT 1", (device_id,))
    evidence.append("calibration", {"output": {"action": "calibrate",
                                               "reason": f"TDS baseline {baseline:.0f} ppm ±{c.tds_margin:.0%}"},
                                    "tds_baseline_ppm": baseline, "tds_margin": c.tds_margin, "cal_id": cal_id},
                    device_id, last[0]["block_id"] if last else None)
    return _cal_body(device_id)


@app.post("/api/v1/devices/{device_id}/commands")
def queue_command(device_id: str, c: Command, _=Depends(admin_auth)) -> dict:
    pending = db.q("SELECT id FROM commands WHERE device_id=? AND cmd=? AND consumed_at IS NULL AND created_at>=?",
                   (device_id, c.cmd, db.shift(db.now(), -COMMAND_TTL_S)))
    if pending:   # S-07: coalesce repeated clicks into the one pending command
        return {"queued": True, "id": pending[0]["id"], "cmd": c.cmd, "coalesced": True}
    cid = db.x("INSERT INTO commands(device_id, cmd, created_at) VALUES(?,?,?)", (device_id, c.cmd, db.now()))
    return {"queued": True, "id": cid, "cmd": c.cmd}


@app.get("/api/v1/devices/{device_id}/commands")
def poll_command(device_id: str, device: str = Depends(device_auth)) -> dict:
    if device != device_id:
        raise HTTPException(403, "Device may only poll its own commands")
    db.touch_device(device_id)
    with db._lock:
        # S-07: commands older than COMMAND_TTL_S expire (a stale capture must not fire minutes later)
        db.x("UPDATE commands SET consumed_at='expired' WHERE device_id=? AND consumed_at IS NULL AND created_at<?",
             (device_id, db.shift(db.now(), -COMMAND_TTL_S)))
        rows = db.q("SELECT id, cmd FROM commands WHERE device_id=? AND consumed_at IS NULL ORDER BY id LIMIT 1", (device_id,))
        if not rows:
            return {"cmd": "none"}
        db.x("UPDATE commands SET consumed_at=? WHERE id=?", (db.now(), rows[0]["id"]))
    return {"cmd": rows[0]["cmd"], "id": rows[0]["id"]}


# ---------------------------------------------------------------- cognitive: ripeness
@app.post("/api/v1/infer/ripeness")
async def infer_ripeness(request: Request, device: str = Depends(device_auth)) -> dict:
    body = await request.body()
    if not body:
        raise HTTPException(400, "Empty body — send raw image/jpeg")
    if len(body) > 5_000_000:
        raise HTTPException(413, "Image larger than 5 MB")
    # S-28: CPU inference runs in the thread pool (not on the event loop) and outside db._lock.
    return await run_in_threadpool(_ripeness, body, device)


def _ripeness(body: bytes, device: str) -> dict:
    block = C.DEVICE_BLOCKS.get(device, "DEMO-A1")
    tmp = f"tmp_{uuid.uuid4().hex}"
    try:
        res = inference.predict(body, heatmap_name=tmp)   # slow part: no DB lock held (S-28)
    except inference.ModelUnavailable as e:
        raise HTTPException(503, str(e)) from e
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    tmp_img = C.IMAGE_DIR / f"{tmp}.jpg"
    tmp_img.write_bytes(body)
    tmp_heat = C.HEATMAP_DIR / f"{tmp}.png"
    try:
        with db._lock:   # short critical section: reserve the id, rename files, append evidence
            nxt = (db.q("SELECT COALESCE(MAX(id),0)+1 AS n FROM evidence")[0]["n"])
            name = f"ev_{nxt:06d}"   # heatmap/image name == evidence id
            if res.get("heatmap_url") and tmp_heat.exists():
                tmp_heat.replace(C.HEATMAP_DIR / f"{name}.png")
                res["heatmap_url"] = f"/static/heatmaps/{name}.png"
            else:
                res["heatmap_url"] = None          # PASS_D70_P1 m-4: never point at a tmp name
            tmp_img.replace(C.IMAGE_DIR / f"{name}.jpg")
            ev = evidence.append("ripeness", {"output": res, "image": f"/media/images/{name}.jpg",
                                              "harvest_rule": "M2 rule-based schedule (SIMULATED)"}, device, block)
    finally:                                       # m-4: no tmp_* files left behind if append raises
        tmp_img.unlink(missing_ok=True)
        tmp_heat.unlink(missing_ok=True)
    db.touch_device(device)
    return {**{k: res[k] for k in ("label", "confidence", "probs", "harvest_advice", "explanation",
                                   "heatmap_url", "model_version")}, "evidence_id": ev,
            "needs_review": res["needs_review"], "image_url": f"/media/images/{name}.jpg"}


# ---------------------------------------------------------------- application: dashboard feeds
def _latest_ripeness() -> dict | None:
    e = evidence.listing(limit=1, kind="ripeness")
    if not e:
        return None
    r = e[0]
    return {"evidence_id": r["evidence_id"], "created_at": r["created_at"], "block_id": r["block_id"],
            "device_id": r["device_id"], "image_url": r["record"].get("image"), **r["record"]["output"]}


@app.get("/api/v1/latest")
def latest(_=Depends(read_auth)) -> dict:   # also called directly by summary_estate
    # D-04 / D-16 (v0.2.6): "latest" = the most recently CAPTURED non-buffered reading per device, so a
    # buffered replay arriving after a fresh reading never replaces it, and a seq reset after a reboot
    # cannot pin an old reading. Devices that have sent only buffered rows fall back to their newest row.
    rows = db.q("""SELECT r.* FROM readings r JOIN (
                     SELECT d.device_id, COALESCE(
                       (SELECT f.id FROM readings f WHERE f.device_id=d.device_id AND f.buffered=0
                        ORDER BY f.captured_at IS NULL, f.captured_at DESC, f.id DESC LIMIT 1),
                       (SELECT MAX(g.id) FROM readings g WHERE g.device_id=d.device_id)) AS pick
                     FROM (SELECT DISTINCT device_id FROM readings) d) p ON r.id = p.pick
                   ORDER BY r.id DESC""")
    soil = []
    for x in rows:
        ev = evidence.get(x["evidence_id"])
        soil.append({"device_id": x["device_id"], "block_id": x["block_id"], "received_at": x["received_at"],
                     "captured_at": x["captured_at"], "buffered": bool(x["buffered"]), "seq": x["seq"], "reading": json.loads(x["payload"]), "recommendation": json.loads(x["recommendation"]),
                     "evidence_id": x["evidence_id"], "reviews": [r["record"] for r in evidence.reviews_for(x["evidence_id"])],
                     "calibration": ev["record"]["calibration"] if ev else None})
    devices = [dict(d) for d in db.q("SELECT device_id, last_seen, last_rssi, fw_version, tds_baseline, tds_margin, cal_id FROM devices")]
    return {"server_time": db.now(), "mode": C.DEPLOYMENT_MODE, "soil": soil, "ripeness": _latest_ripeness(),
            "devices": devices, "evidence_count": db.q("SELECT COUNT(*) n FROM evidence")[0]["n"]}


@app.get("/api/v1/evidence")
def evidence_list(limit: int = Query(50, le=1000), block_id: str | None = None, kind: str | None = None,
                  non_ok: bool = False, _=Depends(read_auth)) -> list[dict]:
    return evidence.listing(limit, block_id, kind, non_ok)


@app.get("/api/v1/evidence/verify")
def evidence_verify(_=Depends(read_auth)) -> dict:
    return evidence.verify()


@app.get("/api/v1/evidence/export", response_class=PlainTextResponse)
def evidence_export(block_id: str | None = None, since: str | None = None, _=Depends(read_auth)) -> str:
    return evidence.audit_pack(block_id, since)


@app.get("/api/v1/evidence/{evidence_id}")
def evidence_get(evidence_id: str, _=Depends(read_auth)) -> dict:
    e = evidence.get(evidence_id)
    if not e:
        raise HTTPException(404, "No such evidence record")
    e["reviews"] = evidence.reviews_for(evidence_id)
    return e


@app.post("/api/v1/evidence/{evidence_id}/review")
def evidence_review(evidence_id: str, rv: Review, _=Depends(admin_auth)) -> dict:
    target = evidence.get(evidence_id)
    if not target:
        raise HTTPException(404, "No such evidence record")
    if rv.decision == "override" and not rv.override_action:
        raise HTTPException(422, "override_action required when overriding")
    allowed = {"ripeness": RIPENESS_CLASSES, "ganoderma_screening": SCREENING_DECISIONS}.get(target["kind"], SOIL_ACTIONS)
    if rv.override_action is not None and rv.override_action not in allowed:
        raise HTTPException(422, f"override_action must be one of {list(allowed)} for a {target['kind']} record")
    orig = target["record"].get("output", {})
    rec = {"target": evidence_id, "decision": rv.decision, "by": rv.by, "note": rv.note,
           "original": orig.get("action") or orig.get("label"), "override_action": rv.override_action,
           "output": {"action": rv.override_action or orig.get("action") or orig.get("label"),
                      "reason": f"{rv.decision} by {rv.by}: {rv.note}".strip(": ")},
           # Overrides become labelled examples for the retraining queue (human-in-the-loop, D28).
           "retraining_candidate": rv.decision == "override"}
    if rv.summary_source:
        rec["summary_seen"] = {"source": rv.summary_source, "sha256": rv.summary_sha256}
    ev = evidence.append("review", rec, target["device_id"], target["block_id"])
    return {"evidence_id": ev, **rec}


@app.get("/api/v1/compliance/coverage")
def compliance_coverage(block_id: str | None = None, _=Depends(read_auth)) -> dict:
    from . import compliance
    rows = list(reversed(evidence.listing(limit=100000, block_id=block_id)))
    return {"block_id": block_id, "records": len(rows), "criteria": compliance.coverage(rows),
            "chain": evidence.verify_cached()}


@app.get("/api/v1/harvest/plan")
def harvest_plan(crew: int | None = Query(None, ge=1, le=500), _=Depends(read_auth)) -> dict:
    return analytics.harvest_plan(crew, _latest_ripeness())


@app.get("/api/v1/screening")
def screening(z: float = -1.5, p: float = 0.3, _=Depends(read_auth)) -> dict:
    c = analytics.cascade(z, p)
    if c.get("available"):
        # S-36(3): stages 2/3 rank the PRE-COMPUTED screening file; a live /infer/drone run is shown next to
        # it (latest ganoderma_screening record) but does not re-rank the ground-check list.
        c["stage3_ground"]["basis"] = ("pre-computed screening.json" if c["stage2_drone"]["source"]
                                       else "none (screening.json not yet available)")
        last = evidence.listing(limit=1, kind=drone.EVIDENCE_KIND)
        if last:
            o = last[0]["record"].get("output", {})
            c["stage2_drone"]["latest_live"] = {
                "evidence_id": last[0]["evidence_id"], "created_at": last[0]["created_at"],
                "palm_count": o.get("palm_count"), "ganoderma_suspects": o.get("ganoderma_suspects"),
                "tile": (o.get("source") or {}).get("tile"), "model_version": o.get("model_version")}
    return _no_metrics(c)


@app.get("/api/v1/satellite")
def satellite(_=Depends(read_auth)) -> dict:
    return analytics.satellite()


_METRIC_KEY = re.compile(r"metric|accura|recall|precision|map50|mae|f1|test_n", re.I)


def _no_metrics(d):
    """S-27/D51 (P3-M-2): read endpoints never carry metric numbers by default. Drops every metric-like key,
    recursively; the only gated route to metrics is GET /models?include_metrics=true + serving_path_verified."""
    if isinstance(d, dict):
        return {k: _no_metrics(v) for k, v in d.items() if not _METRIC_KEY.search(str(k))}
    if isinstance(d, list):
        return [_no_metrics(v) for v in d]
    return d


def _m1_status(m1: dict) -> str:
    """Effective M1 label, the same on every surface (D89 / P4-m-3): NOT AVAILABLE, PROVISIONAL or SAWIT_M1_LABEL."""
    if m1.get("available") is False:
        return "NOT AVAILABLE"
    return "PROVISIONAL" if m1.get("provisional") else C.M1_LABEL


def _m1_meta() -> dict:
    """/meta view of the M1 model file with the EFFECTIVE label, not the model JSON's own `provisional` flag."""
    m1 = inference.model_info()
    st = _m1_status(m1)
    return {**_no_metrics(m1), "provisional": st == "PROVISIONAL", "status": st}


@app.get("/api/v1/meta")
def meta(_=Depends(read_auth)) -> dict:
    return {"app": "SawitSense", "version": APP_VERSION, "mode": C.DEPLOYMENT_MODE,
            "thresholds": {"moisture_low": C.MOISTURE_LOW, "moisture_high": C.MOISTURE_HIGH, "ph_lime": C.PH_LIME,
                           "ph_watch_top": C.PH_WATCH_TOP,
                           "ph_typical_top": C.PH_TYPICAL_TOP, "ph_high": C.PH_HIGH, "tds_default_margin": C.TDS_DEFAULT_MARGIN},
            "actions": list(recommender.rules.PRIORITY), "ripeness_model": _m1_meta(),
            "fertiliser_model": _no_metrics((recommender._tree() or {}).get("meta")),
            "summary_prompt_version": nlp.PROMPT_VERSION}          # D99 (P8-m-2): check before adding the LLM key


@app.get("/api/v1/health")
def health() -> dict:
    db.q("SELECT 1")
    m = inference.model_info()
    return {"status": "ok", "version": APP_VERSION, "mode": C.DEPLOYMENT_MODE, "time": db.now(),
            "ripeness_model": m.get("model_version") if m.get("available", True) else None,
            "fertiliser_model": bool(recommender._tree())}


# ---------------------------------------------------------------- D70 dashboard extensions (SW-P9; not device-facing)
def _status_label(meta: dict | None, default: str) -> str:
    if not meta or meta.get("available") is False:
        return "NOT AVAILABLE"
    if meta.get("provisional"):
        return "PROVISIONAL"
    return default


def _metrics(meta: dict | None, include: bool) -> dict | None:
    """S-27 / SW-P10: no metric number by default; only on request AND only once SW Verification has
    reproduced it through the serving path (meta flag `serving_path_verified`)."""
    if not include or not meta or not meta.get("serving_path_verified"):
        return None
    m = meta.get("metrics_summary_serving_path")
    if not m:
        return None
    # P3-m-4: the shipped m1_ripeness.json predates the m-6 fix and has no `test_n`; tolerate it, say so
    n = meta.get("test_n")
    note = "internal test, not a field result" + ("" if n is not None else
                                                   "; n not recorded in this model file (exported before test_n)")
    return {"values": m, "n": n, "note": note}


def _drone_metrics(include: bool) -> dict | None:
    """S-27: drone metrics (models/m34_metrics.json) only on request and only once SW Verification has set
    `serving_path_verified`; the dashboard keeps them collapsed."""
    if not include:
        return None
    p = drone.MODEL_PATH.parent / "m34_metrics.json"
    try:
        m = json.loads(p.read_text()) if p.exists() else None
    except (OSError, ValueError):
        return None
    if not m or not m.get("serving_path_verified"):
        return None
    t = m.get("test") or {}
    vals = {"map50": t.get("map50"), "ganoderma_recall": (t.get("ganoderma") or {}).get("recall"),
            "ganoderma_precision": (t.get("ganoderma") or {}).get("precision"),
            "palm_count_mae": (t.get("palm_count") or {}).get("mae")}
    return {"values": vals, "n": t.get("tiles"), "note": m.get("label", "internal test, not a field result")}


@app.get("/api/v1/models")
def models(include_metrics: bool = False, _=Depends(read_auth)) -> dict:
    m1 = inference.model_info()
    tree = (recommender._tree() or {}).get("meta")
    dm = drone.model_info()          # cheap: reads the JSON only, never loads the ONNX session
    dmeta = dm if dm.get("available") else None
    dlic = (dmeta or {}).get("licence")
    dlic = dlic.get("model") if isinstance(dlic, dict) else dlic
    dset = (dmeta or {}).get("dataset")
    dset = (dset.get("citation") or dset.get("id")) if isinstance(dset, dict) else dset
    sat = analytics.satellite()
    cas = analytics.cascade()
    plan_ok = analytics.harvest_plan(None, None).get("available", False)
    last = {k: (evidence.listing(limit=1, kind=k) or [{}])[0].get("created_at")
            for k in ("soil_recommendation", "ripeness", "ganoderma_screening", "review")}
    m1_data = (m1.get("data") or "")
    cards = [
        {"id": "M1", "name": "Ripeness grading", "purpose": "Grade a fresh fruit bunch from a camera image",
         "input": "Bunch photo (camera node)", "method": m1.get("architecture", "CNN transfer learning") + "; CAM heat-map",
         "data": m1_data or None, "version": m1.get("model_version"),
         "status": _m1_status(m1),
         "last_used": last["ripeness"], "metrics": _metrics(m1, include_metrics),
         "caveat": "Trained on Indonesian public-dataset photos, weaker on Malaysian bunches; a grader reviews "
                   "low-confidence results"},
        {"id": "M2", "name": "Harvest timing", "purpose": "Turn the ripeness grade into harvest advice",
         "input": "M1 grade + harvest round", "method": "Rule-based schedule", "data": "Harvest round assumption",
         "version": "m2-rules-0.1", "status": "RULE-BASED", "last_used": last["ripeness"], "metrics": None,
         "caveat": "Schedule is SIMULATED (round length is an assumption)"},
        {"id": "M3", "name": "Ganoderma crown screening (drone)", "purpose": "Flag suspect palms on drone tiles",
         "input": "Drone RGB tile", "method": (dmeta or {}).get("architecture", "Object detector (planned)")
         + (" (ONNX, CPU)" if dmeta else ""),
         "data": dset, "version": (dmeta or {}).get("version"),
         "status": dm.get("status_label") or ("REAL DATA" if dmeta else "NOT AVAILABLE"),
         "last_used": last["ganoderma_screening"], "metrics": _drone_metrics(include_metrics) if dmeta else None,
         "caveat": "Survey tiles from another country shown against a demo block; screening, not diagnosis"
                   + ("; " + dlic if dlic else "")},
        {"id": "M4", "name": "Palm counting (drone)", "purpose": "Count palms per tile", "input": "Drone RGB tile",
         "method": "Same detector as M3 (one box per crown)", "data": dset,
         "version": (dmeta or {}).get("version"), "status": dm.get("status_label") or ("REAL DATA" if dmeta else "NOT AVAILABLE"),
         "last_used": last["ganoderma_screening"], "metrics": None, "caveat": "Illustrative tiles"},
        {"id": "M5", "name": "NDVI anomaly (satellite)", "purpose": "Find blocks whose canopy greenness drops",
         "input": "Sentinel-2 NDVI per block", "method": "Per-block z-score against the block's own NDVI history",
         "data": (cas.get("stage1_satellite") or {}).get("source") if cas.get("available") else None,
         "version": "m5-z-0.1",
         "status": "REAL DATA" if sat.get("available") and not sat.get("simulated") else "SIMULATED",
         "last_used": None, "metrics": None, "caveat": "Screening signal only"},
        {"id": "M6", "name": "Fertiliser/irrigation tree", "purpose": "Second opinion on the soil rules + confidence",
         "input": "Moisture, pH, TDS ratio, soil temperature", "method": "Decision tree (JSON) + path attributions",
         "data": (tree or {}).get("data"), "version": (tree or {}).get("model_version"),
         "status": "SIMULATED" if tree else "NOT AVAILABLE", "last_used": last["soil_recommendation"], "metrics": None,
         "caveat": "Rules decide; the tree only tempers confidence and flags disagreement"},
        {"id": "M7", "name": "MSPO evidence mapping", "purpose": "Tag each decision with MS 2530 criteria",
         "input": "Evidence records", "method": "Clause mapping + SHA-256 hash chain", "data": "MS 2530 clauses",
         "version": "m7-map-0.1", "status": "KNOWLEDGE-BASED", "last_used": last["soil_recommendation"],
         "metrics": None, "caveat": "Shows evidence coverage, not certification"},
        {"id": "F2", "name": "Crew allocation", "purpose": "Assign harvesters to blocks by urgency",
         "input": "Ripe bunch estimates, crew size, live grade", "method": "Greedy urgency allocation",
         "data": "Demo estate", "version": "f2-0.1", "status": "SIMULATED" if plan_ok else "NOT AVAILABLE",
         "last_used": None, "metrics": None, "caveat": "Estate figures are simulated"},
        {"id": "NLP", "name": "Plain-language summaries", "purpose": "Phrase decisions for a supervisor",
         "input": "Facts from the rules and models", "method": "Templates; optional LLM re-phrasing of the connecting words only (facts locked as placeholders)"
         + (f" ({nlp.status()['model']})" if nlp.enabled() else ""),
         "data": None, "version": nlp.PROMPT_VERSION, "status": nlp.status()["label"], "last_used": None,
         "metrics": None, "caveat": "Never decides; falls back to the template on any failure"},
    ]
    return {"models": cards, "nlp": nlp.status(), "metrics_policy": "hidden by default (D51, S-27)"}


@app.get("/api/v1/summary/estate")   # declared before /summary/{evidence_id} (S-36)
def summary_estate(llm: bool = True, _=Depends(read_auth)) -> dict:
    soil = latest(None)["soil"]
    f = nlp.estate_facts(analytics.harvest_plan(None, _latest_ripeness()), analytics.cascade(),
                         evidence.verify_cached(), soil)
    return {"scope": "estate", **nlp.summarise(f, use_llm=llm)}


@app.get("/api/v1/summary/{evidence_id}")
def summary_record(evidence_id: str, llm: bool = True, _=Depends(read_auth)) -> dict:
    e = evidence.get(evidence_id)
    if not e:
        raise HTTPException(404, "No such evidence record")
    f = nlp.facts_for(e, evidence.reviews_for(evidence_id))
    return {"scope": "record", "evidence_id": evidence_id, **nlp.summarise(f, use_llm=llm)}


# ---------------------------------------------------------------- D70 drone: M3 screening + M4 palm count (SW-P9)
DRONE_BLOCK = "DEMO-A1"      # D4 tiles (Indonesia) are shown against this demo block for illustration (SW-P10)
DRONE_JSON_MAX = 4096
DRONE_TOP_N = 25             # palms stored in the evidence record (the response carries all of them)


async def _raw_body(request: Request) -> bytes:
    """Read the body on the event loop; the handler itself stays a plain `def` (thread pool, S-28)."""
    return await request.body()


@app.get("/api/v1/drone/tiles")
def drone_tiles(_=Depends(read_auth)) -> dict:
    return _no_metrics(drone.list_tiles())


@app.post("/api/v1/infer/drone")
def infer_drone(request: Request, _=Depends(admin_auth), body: bytes = Depends(_raw_body)):
    """Two input kinds on one route, handled as separate branches (S-36):
    - application/json {"tile": "<name>"}: a bundled tile, looked up by name in drone.py's whitelist;
    - image/jpeg (≤ 5 MB): an uploaded tile.
    Inference runs here in the thread pool WITHOUT db._lock; only the evidence append takes the lock (S-28)."""
    ctype = (request.headers.get("content-type") or "").split(";")[0].strip().lower()
    if ctype == "application/json":
        if len(body) > DRONE_JSON_MAX:
            raise HTTPException(413, "JSON body too large")
        try:
            name = json.loads(body or b"{}").get("tile")
        except (ValueError, AttributeError) as e:
            raise HTTPException(400, 'Body must be JSON {"tile": "<name>"}') from e
        if not isinstance(name, str) or not drone.TILE_NAME_RE.fullmatch(name):
            raise HTTPException(400, "tile must be a name from GET /api/v1/drone/tiles")
        try:
            res = drone.predict_tile(name)
        except drone.UnknownTile as e:
            raise HTTPException(404, str(e)) from e
    elif ctype in ("image/jpeg", "image/jpg"):
        if not body:
            raise HTTPException(400, "Empty body — send raw image/jpeg")
        if len(body) > drone.MAX_JPEG_BYTES:
            raise HTTPException(413, "Image larger than 5 MB")
        try:
            res = drone.predict_jpeg(body)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
    else:
        raise HTTPException(415, 'Send application/json {"tile": "<name>"} or image/jpeg')
    if not res.get("available"):
        return JSONResponse(status_code=503, content=res)   # status "not_yet_available"; no evidence appended
    src = res.get("source") or {}
    record = {"output": {"action": "screen",
                         "reason": f"{res['palm_count']} palms counted, {res['ganoderma_suspects']} Ganoderma "
                                   f"suspect{'' if res['ganoderma_suspects'] == 1 else 's'} "
                                   "(screening, not diagnosis)",
                         "palm_count": res["palm_count"], "ganoderma_suspects": res["ganoderma_suspects"],
                         "palms": res["palms"][:DRONE_TOP_N], "thresholds": res.get("thresholds"),
                         "model_version": (res.get("model") or {}).get("version"), "source": src},
              "image": src.get("url"),
              "block_mapping": f"illustrative: D4 tile shown against demo block {DRONE_BLOCK}"}
    ev = evidence.append(drone.EVIDENCE_KIND, record, None, DRONE_BLOCK)   # takes db._lock briefly
    return {**res, "evidence_id": ev, "block_id": DRONE_BLOCK}


# ---------------------------------------------------------------- static
app.mount("/static/heatmaps", StaticFiles(directory=C.HEATMAP_DIR), name="heatmaps")
app.mount("/media/images", StaticFiles(directory=C.IMAGE_DIR), name="images")
app.mount("/static", StaticFiles(directory=C.STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(C.STATIC_DIR / "index.html")


@app.get("/harvester", include_in_schema=False)
def harvester():
    return FileResponse(C.STATIC_DIR / "harvester.html")
