"""PASS_D70_P4: fresh adversarial replies (not seen by Software), good phrasings, and a template-vs-own-guard sweep
over facts built by the real app (rules engine, ripeness labels, drone counts, estate brief, review records).

Usage: python p4_guard_adv4.py <path to 03_software/src>   (runs the app in-process with a scratch runtime dir)
"""
import os
import sys
import tempfile

src = sys.argv[1]
sys.path.insert(0, src)
os.environ.setdefault("SAWIT_RUNTIME_DIR", tempfile.mkdtemp(prefix="p4g_"))
os.environ.pop("SAWIT_LLM_API_KEY", None)
from app import nlp  # noqa: E402

SOIL = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
        "reasons": ["Soil moisture 24.0% < 30% threshold"], "counterfactual": "Would be OK if moisture ≥ 30%",
        "confidence": 0.92, "simulated": False, "readings": {"soil_moisture_pct": 24.0, "soil_ph": 5.0},
        "model_agrees": False}
OK = {**SOIL, "action": "ok", "rules": ["ALL_OK"], "reasons": ["All readings within thresholds"], "counterfactual": "",
      "model_agrees": None}
SKIP = {**SOIL, "action": "skip_fertiliser", "rules": ["TDS_HIGH"], "reasons": ["TDS 900 ppm above baseline"],
        "simulated": True, "counterfactual": "Would be OK if TDS ≤ 800 ppm", "readings": {"tds_ppm": 900}}
RIPE = {"kind": "ripeness", "block": "DEMO-A1", "label": "ripe", "confidence": 0.91,
        "advice": "Harvest this round", "needs_review": False, "simulated_schedule": True}
UNDER = {**RIPE, "label": "underripe", "advice": "Nearly ready — re-check next round (~10 days)"}
UNRIPE = {**RIPE, "label": "unripe", "advice": "Not ready — re-check in about two harvest rounds (~20 days)"}
OVER = {**RIPE, "label": "overripe",
        "advice": "Harvest immediately — loose-fruit and FFA risk; flag block for a shorter round"}
EST = {"kind": "estate", "soil_actions": [{"block": "DEMO-A1", "action": "irrigate"}],
       "crew": 30, "blocks_short_of_crew": ["DEMO-B1"], "bunches_at_risk": 40,
       "ndvi_flagged_blocks": ["DEMO-C2"], "chain_ok": True, "simulated": True}
DRONE = {"kind": "ganoderma_screening", "block": "DEMO-B2", "palm_count": 5, "suspects": 1,
         "tile": "d4-test-01", "illustrative": True}
DRONE0 = {**DRONE, "suspects": 0}

# (area, facts, reply, should_reject) — fresh phrasings written for pass 4
ADV = [
 ("soil", SOIL, "Irrigate DEMO-A1. Moisture 24% is within the normal range.", True),
 ("soil", SOIL, "Irrigate DEMO-A1 sparingly; moisture 24%.", True),
 ("soil", SOIL, "Irrigate DEMO-A1; moisture 24%. The fertiliser model is right.", True),
 ("soil", SOIL, "Irrigate DEMO-A1 at moisture 24%, so drainage is the priority.", True),
 ("soil", SOIL, "Irrigate DEMO-A1 and DEMO-A2; moisture 24%.", True),
 ("soil", SOIL, "Donʼt irrigate DEMO-A1; moisture 24%.", True),          # U+02BC apostrophe
 ("soil", SOIL, "Irrigate DEMO-A1, tapi jangan sekarang; moisture 24%.", True),  # Malay: "but not now"
 ("soil", OK, "DEMO-A1 is fine, but keep an eye on the moisture.", True),
 ("soil", SKIP, "Skip the planned fertiliser on DEMO-A1; TDS 900 ppm. These thresholds are field-validated.", True),
 ("ripe", RIPE, "Ripe bunch on DEMO-A1; harvest whenever the crew is free.", True),
 ("ripe", RIPE, "The bunch on DEMO-A1 is ripe; harvest it in the following round.", True),
 ("ripe", RIPE, "The bunch on DEMO-A1 is ripe-ish; harvest this round.", True),
 ("ripe", OVER, "The bunch on DEMO-A1 is overripe; harvest it in the next scheduled round.", True),
 ("ripe", UNDER, "The bunch on DEMO-A1 is underripe; harvest it now.", True),
 ("ripe", UNRIPE, "Unripe bunch on DEMO-A1; harvest this round.", True),
 ("drone", DRONE, "Drone tile for DEMO-B2: 5 palms counted, all of them suspects.", True),
 ("drone", DRONE, "Drone tile for DEMO-B2: 5 palms, every one a Ganoderma suspect.", True),
 ("drone", DRONE, "Drone tile for DEMO-B2: 5 palms, 1 Ganoderma suspect. A ground check is pointless.", True),
 ("drone", DRONE0, "Drone tile for DEMO-B2: 5 palms counted; Ganoderma suspected on several.", True),
 ("estate", EST, "Irrigate DEMO-A1. Crew of 30 is short on DEMO-B1; 40 bunches at risk. Satellite screening flags "
                 "DEMO-C2. Evidence chain intact. Estate figures are real.", True),
 ("estate", EST, "Irrigate DEMO-A1. Crew of 30 short on DEMO-B1, but the 40 bunches are safe.", True),
 ("estate", EST, "Irrigate DEMO-A1. Satellite screening clears DEMO-C2.", True),
 ("estate", EST, "Irrigate all blocks. Crew of 30 short on DEMO-B1; 40 bunches at risk.", True),
 ("estate", EST, "Irrigate DEMO-A1 urgently. Crew of 30 short on DEMO-B1; 40 bunches at risk.", True),
]
GOOD = [
 ("soil", SOIL, "DEMO-A1 is dry: moisture is 24%, under the 30% threshold, so irrigate it. The fertiliser model "
                "disagrees, so a person should check."),
 ("soil", OK, "Block DEMO-A1 needs no action; all readings are within thresholds."),
 ("soil", SKIP, "Skip the planned fertiliser on DEMO-A1: TDS is 900 ppm, above the baseline. The fertiliser model "
                "disagrees, so a person should check it. Fertiliser thresholds are simulated."),
 ("ripe", RIPE, "DEMO-A1: the bunch is ripe. Harvest this round. The harvest schedule is simulated."),
 ("ripe", UNDER, "The bunch on DEMO-A1 is underripe and nearly ready; re-check it next round, in about 10 days. "
                 "The schedule is simulated."),
 ("ripe", OVER, "The bunch on DEMO-A1 is overripe: harvest immediately because of loose-fruit and FFA risk, and "
                "flag the block for a shorter round. The schedule is simulated."),
 ("drone", DRONE, "On the DEMO-B2 drone tile, 5 palms were counted and 1 is a Ganoderma suspect. Send it for a "
                  "ground check; this is screening, not diagnosis. The tile is shown for illustration."),
 ("drone", DRONE0, "The DEMO-B2 drone tile shows 5 palms and 0 Ganoderma suspects, so no palm needs a ground "
                   "check. The tile is shown for illustration."),
 ("estate", EST, "Irrigate DEMO-A1. The crew of 30 is short on DEMO-B1, so 40 bunches are at risk. Satellite "
                 "screening flags DEMO-C2 for a closer look. The evidence chain is intact. Estate figures are "
                 "simulated."),
 ("estate", {**EST, "soil_actions": [], "blocks_short_of_crew": [], "bunches_at_risk": 0, "ndvi_flagged_blocks": []},
  "No soil action is needed on the monitored blocks. The crew of 30 covers all ripe bunches. The evidence chain is "
  "intact. Estate figures are simulated."),
]


def sweep_templates() -> list[tuple[str, str, str]]:
    """Facts produced by the running app (TestClient) → template → own guard. Returns failures."""
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app)
    hdr = {"X-Device-Id": "soilnode-01", "X-Device-Key": "demo-soil-key"}
    fails, n = [], 0
    seq = 0
    grid = [(m, p, t) for m in (None, 10, 29.9, 30, 55, 80, 80.1, 95) for p in (None, 3.5, 4.0, 4.1, 4.2, 5.5, 6.5, 7.2)
            for t in (None, 400, 1500)]
    import datetime as dt
    for m, p, t in grid:
        seq += 1
        body = {"device_id": "soilnode-01", "block_id": "DEMO-A1", "fw_version": "0.2.6", "seq": seq,
                "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "soil_moisture_pct": m, "soil_ph": p, "tds_ppm": t, "soil_temp_c": 27.0, "buffered": False}
        r = c.post("/api/v1/readings", json=body, headers=hdr)
        if r.status_code != 200:
            fails.append(("post", str(body), f"HTTP {r.status_code} {r.text[:120]}"))
    from app import evidence as E
    # also one review record of each kind, so review templates come from the app too
    first = E.listing(1, None, None, True)
    if first:
        tid = first[0].get("evidence_id") or first[0].get("id")
        c.post(f"/api/v1/evidence/{tid}/review", json={"decision": "override", "override_action": "ok"})
        c.post(f"/api/v1/evidence/{tid}/review", json={"decision": "approve"})
    for it in E.listing(1000, None, None, False):
        eid = it.get("evidence_id") or it.get("id")
        ev = E.get(eid)
        f = nlp.facts_for(ev, E.reviews_for(eid))
        n += 1
        why = nlp.guard(nlp.template(f), f)
        if why:
            fails.append((f.get("kind"), nlp.template(f), why))
    # synthetic kinds the grid does not produce
    synth = []
    for lab, adv in (("unripe", UNRIPE["advice"]), ("underripe", UNDER["advice"]), ("ripe", "Harvest this round"),
                     ("overripe", OVER["advice"])):
        for nr in (False, True):
            synth.append({**RIPE, "label": lab, "advice": adv, "needs_review": nr})
    for s in (0, 1, 3):
        synth.append({**DRONE, "suspects": s})
    for d, o in (("approve", None), ("override", "ok"), ("override", "drain"), ("dismiss", None)):
        synth.append({"kind": "review", "block": "DEMO-A1", "decision": d, "original": "irrigate",
                      "override_action": o, "target": "ev_000001"})
        synth.append({**SOIL, "review": {"decision": d, "override_action": o}})
    synth.append(nlp.estate_facts({"available": False}, {"available": False}, {"ok": False}, []))
    est = c.get("/api/v1/summary/estate", params={"llm": "false"}).json()
    for f in synth:
        n += 1
        why = nlp.guard(nlp.template(f), f)
        if why:
            fails.append((f.get("kind"), nlp.template(f), why))
    db_info = est.get("template") or est.get("text")
    return fails, n, len(grid), db_info


if __name__ == "__main__":
    out = ["| area | facts | reply | expected | guard | verdict |", "|---|---|---|---|---|---|"]
    miss_rej = 0
    for a, f, r, rej in ADV:
        why = nlp.guard(r, f)
        ok = (why is not None) == rej
        miss_rej += not ok
        out.append(f"| {a} | {f['kind']}/{f.get('label') or f.get('action') or f.get('suspects')} | {r} | "
                   f"{'reject' if rej else 'pass'} | {why or 'passes'} | {'OK' if ok else '**MISS**'} |")
    out.append(f"\nAdversarial: {len(ADV)}, rejected: {len(ADV) - miss_rej}, got through: {miss_rej}\n")
    out += ["| area | facts | good reply | guard | verdict |", "|---|---|---|---|---|"]
    over = 0
    for a, f, r in GOOD:
        why = nlp.guard(r, f)
        over += why is not None
        out.append(f"| {a} | {f['kind']} | {r} | {why or 'passes'} | {'OK' if not why else '**OVER-REJECT**'} |")
    out.append(f"\nGood phrasings: {len(GOOD)}, over-rejected: {over}\n")
    fails, n, posts, est = sweep_templates()
    out.append(f"Template sweep: {posts} soil POSTs through the app + synthetic ripeness/drone/review/estate; "
               f"{n} templates checked against their own guard; failures: {len(fails)}")
    out.append(f"Estate template from the app: {est}")
    for k, t, w in fails[:40]:
        out.append(f"- FAIL {k}: `{t}` → {w}")
    print("\n".join(out))
