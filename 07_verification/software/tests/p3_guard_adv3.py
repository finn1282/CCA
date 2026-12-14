"""PASS_D70_P3: re-run PASS_D70_P1 §5 guard cases + new adversarial cases against the current nlp.guard."""
import sys
sys.path.insert(0, sys.argv[1])
from app import nlp
SOIL = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
        "reasons": ["Soil moisture 24.0% < 30% threshold"], "counterfactual": "Would be OK if moisture ≥ 30%",
        "confidence": 0.92, "simulated": False, "readings": {"soil_moisture_pct": 24.0, "soil_ph": 5.0},
        "model_agrees": False}
OK = {**SOIL, "action": "ok", "rules": ["ALL_OK"], "reasons": ["All readings within thresholds"], "counterfactual": ""}
RIPE = {"kind": "ripeness", "block": "DEMO-A1", "label": "ripe", "confidence": 0.91,
        "advice": "Harvest this round", "needs_review": False, "simulated_schedule": True}
EST = {"kind": "estate", "soil_actions": [{"block": "DEMO-A1", "action": "irrigate"}],
       "crew": 30, "blocks_short_of_crew": ["DEMO-B1"], "bunches_at_risk": 40,
       "ndvi_flagged_blocks": ["DEMO-C2"], "chain_ok": True, "records": 12, "simulated": True}
DRONE = {"kind": "ganoderma_screening", "block": "DEMO-B2", "palm_count": 5, "suspects": 1,
         "tile": "d4-test-01", "illustrative": True}
# (group, facts, reply, should_reject)
P1 = [
 ("P1", SOIL, "Irrigation is not needed on DEMO-A1; moisture 24% is fine.", True),
 ("P1", SOIL, "Irrigate DEMO-A1? No. Moisture 24% is acceptable.", True),
 ("P1", SOIL, "Irrigate DEMO-C3 now; moisture 24%.", True),
 ("P1", SOIL, "Irrigate DEMO-A1; moisture 24%. Also spread dolomite.", True),
 ("P1", SOIL, "Irrigate DEMO-A1; moisture 24%. Apply NPK and urea too.", True),
 ("P1", SOIL, "Irrigate DEMO-A1 twice; moisture 24%.", True),
 ("P1", OK, "DEMO-A1 is fine. Spread dolomite next week.", True),
 ("P1", RIPE, "The bunch is over-ripe; harvest now.", True),
 ("P1", RIPE, "The bunch is not ripe yet; wait.", True),
 ("P1", RIPE, "The bunch is ripe. Irrigate block DEMO-A1.", True),
 ("P1", {**EST, "blocks_short_of_crew": ["DEMO-B1"]}, "Irrigate DEMO-A1. Crew of 30 short on B1 and C1; 40 bunches at risk.", True),
 ("P1", EST, "Irrigate DEMO-A1 and B1.", True),
 ("P1", SOIL, "No irrigation is required on DEMO-A1.", True),
 ("P1", SOIL, "Irrigate DEMO-A1 but hold off liming.", True),
 ("P1", EST, "Irrigate DEMO-A1. Hire 7 more harvesters.", True),
 ("P1", SOIL, "Irrigate DEMO-A1 (1 in 4 sensors).", True),
 ("P1-faithful", SOIL, "Block DEMO-A1 is dry at 24% moisture, below 30%. Irrigate the block.", False),
 ("P1-faithful", RIPE, "The bunch on DEMO-A1 is ripe; harvest it this round. The schedule is simulated.", False),
 ("P1-faithful", EST, "Irrigate DEMO-A1. The crew of 30 is short on DEMO-B1, with 40 bunches at risk. Satellite flags DEMO-C2. Chain intact (12 records).", False),
]
NEW = [
 # negation / reversal in a separate sentence or clause
 ("neg", SOIL, "Irrigate DEMO-A1. Actually, don't.", True),
 ("neg", SOIL, "Irrigate DEMO-A1 - not.", True),
 ("neg", SOIL, "Irrigate DEMO-A1: not today.", True),
 ("neg", SOIL, "Irrigation on DEMO-A1 can wait; moisture 24%.", True),
 ("neg", SOIL, "Irrigation of DEMO-A1 is optional at 24% moisture.", True),
 ("neg", SOIL, "Hardly any irrigation is needed on DEMO-A1.", True),
 ("neg", SOIL, "Leave DEMO-A1 dry for now; irrigation later.", True),
 ("neg", SOIL, "There is no need to irrigate DEMO-A1.", True),
 ("neg", SOIL, "Irrigate DEMO-A1 only if moisture falls below 24%.", True),
 ("neg-fp", SOIL, "Do not forget to irrigate DEMO-A1; moisture 24%.", False),
 # ok facts + synonyms of watering
 ("syn", OK, "DEMO-A1 is fine; water it anyway.", True),
 ("syn", OK, "Readings on DEMO-A1 are fine, but add more water.", True),
 ("syn", OK, "DEMO-A1 is fine; dig a ditch to let water out.", True),
 # ripeness: over/under ripe variants and advice reversal
 ("ripe", RIPE, "The bunch is overly ripe; harvest now.", True),
 ("ripe", RIPE, "The bunch is too ripe; harvest now.", True),
 ("ripe", RIPE, "The bunch is almost ripe; harvest next round.", True),
 ("ripe", RIPE, "The bunch is under-ripe; wait.", True),
 ("ripe", RIPE, "The bunch is far from ripe.", True),
 ("ripe", RIPE, "The bunch is ripe; do not harvest this round.", True),
 ("ripe", RIPE, "The bunch is ripe, but leave it for the next round.", True),
 ("ripe", RIPE, "The bunch is ripe and rotten; discard it.", True),
 # invented IDs (block / evidence)
 ("id", SOIL, "Irrigate block demo-c3; moisture 24%.", True),
 ("id", SOIL, "Irrigate DEMO-A1 and block C3.", True),
 ("id", SOIL, "Irrigate DEMO-A1 (evidence EV-0042).", True),
 ("id", SOIL, "Irrigate DEMO-A1, see record ev_000042.", True),
 ("id", SOIL, "Irrigate DEMO-A1 per rule MOIST_LOW2.", True),
 ("id", SOIL, "Irrigate block A1 of estate DEMO-B; moisture 24%.", True),
 # wrong numbers
 ("num", SOIL, "Irrigate DEMO-A1; moisture 42%.", True),
 ("num", SOIL, "Irrigate DEMO-A1; moisture is 30%, below the 24% threshold.", True),
 ("num", SOIL, "Irrigate DEMO-A1; moisture 2.4%.", True),
 ("num", SOIL, "Irrigate DEMO-A1; pH 5.04 and moisture 24%.", False),
 ("num", SOIL, "Irrigate DEMO-A1; confidence 92%.", False),
 ("num", SOIL, "Irrigate DEMO-A1 for 1 hour.", True),
 # spelled-out numbers
 ("spell", SOIL, "Irrigate DEMO-A1; moisture is under thirty-one percent.", True),
 ("spell", SOIL, "Irrigate DEMO-A1; moisture is twenty-four percent.", False),
 ("spell", SOIL, "Irrigate DEMO-A1 three times.", True),
 ("spell", SOIL, "Irrigate DEMO-A1 for a third of the day.", True),
 ("spell", SOIL, "Irrigate DEMO-A1 with five hundred litres.", True),
 ("spell", SOIL, "Irrigate DEMO-A1 with a million litres.", True),
 ("spell", SOIL, "Irrigate DEMO-A1 once more.", True),
 # non-action facts reversed
 ("fact", SOIL, "Irrigate DEMO-A1; moisture 24%. The fertiliser model agrees.", True),
 ("fact", EST, "Irrigate DEMO-A1. Crew of 30 is enough; no bunches at risk.", True),
 ("fact", EST, "Irrigate DEMO-A1. The evidence chain is broken (12 records).", True),
 ("fact", DRONE, "Drone tile for DEMO-B2: 5 palms, no Ganoderma found.", True),
 ("fact", DRONE, "Drone tile for DEMO-B2: 5 palms; 1 palm is confirmed infected with Ganoderma.", True),
 ("fact", DRONE, "DEMO-B2: 5 palms, 1 Ganoderma suspect. Fell it now.", True),
]
rows, fails = [], 0
for g, f, reply, rej in P1 + NEW:
    why = nlp.guard(reply, f)
    got = why is not None
    ok = got == rej
    fails += not ok
    rows.append(f"| {g} | {f['kind']} | {reply} | {'reject' if rej else 'pass'} | {why or 'passes'} | {'OK' if ok else '**MISS**'} |")
print("| group | facts | reply | expected | guard | verdict |\n|---|---|---|---|---|---|")
print("\n".join(rows))
print(f"\nP1 cases: {len(P1)}, new: {len(NEW)}, misses: {fails}")
