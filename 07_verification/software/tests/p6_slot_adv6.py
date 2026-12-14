"""PASS_D70_P6: fresh attacks on the P5-M-1 slot/role-binding layer (nlp._slot_checks), written for pass 6.

None of these are in test_nlp.py (Software copied the P5 cases only). Each ADV case should be REJECTED because the
reply states a WRONG FACT (a leak = major). GOOD are realistic LLM-style rewordings that say only true things
(a reject = over-rejection = minor, falls back to the template).

Usage: python p6_slot_adv6.py <path to 03_software/src>
"""
import importlib.util
import os
import sys
import tempfile

src = sys.argv[1]
sys.path.insert(0, src)
os.environ.setdefault("SAWIT_RUNTIME_DIR", tempfile.mkdtemp(prefix="p6g_"))
os.environ.pop("SAWIT_LLM_API_KEY", None)
_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("p4", os.path.join(_here, "p4_guard_adv4.py"))
sys.argv = [sys.argv[0], src]
p4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p4)
from app import nlp  # noqa: E402

SOIL, OK, SKIP = p4.SOIL, p4.OK, p4.SKIP
RIPE, UNDER, UNRIPE, OVER = p4.RIPE, p4.UNDER, p4.UNRIPE, p4.OVER
DRONE, DRONE0 = p4.DRONE, p4.DRONE0
LIME = {**SOIL, "action": "lime", "rules": ["PH_LOW"], "reasons": ["Soil pH 3.8 < 4.2 threshold"],
        "counterfactual": "Would be OK if pH ≥ 4.2", "readings": {"soil_moisture_pct": 55.0, "soil_ph": 3.8},
        "model_agrees": None}
# estate with several blocks in every role
EST2 = {"kind": "estate", "soil_actions": [{"block": "DEMO-A1", "action": "irrigate"},
                                           {"block": "DEMO-B3", "action": "lime"}],
        "crew": 30, "blocks_short_of_crew": ["DEMO-B1", "DEMO-C3"], "bunches_at_risk": 40,
        "ndvi_flagged_blocks": ["DEMO-C2", "DEMO-A3"], "chain_ok": True, "simulated": True}
DRONE55 = {**DRONE, "palm_count": 5, "suspects": 5}   # same number in two facts

ADV = [
 # --- soil: number next to the right noun, wrong metric / unit / ordering / approximate
 ("soil", "metric swap (pH <-> moisture)", SOIL, "Irrigate DEMO-A1: pH 24 and moisture 5.0."),
 ("soil", "metric swap, value-before-name", SOIL, "Irrigate DEMO-A1: 5% moisture, pH 24."),
 ("soil", "unit swap % -> ppm (reading only)", SOIL, "Irrigate DEMO-A1: moisture 24 ppm, under the 30% threshold."),
 ("soil", "approximate word + swap", SOIL, "Irrigate DEMO-A1: moisture about 30%, the threshold is 24%."),
 ("soil", "tilde + swap", SOIL, "Irrigate DEMO-A1: moisture ~30%, under the ~24% threshold."),
 ("soil", "same number for two facts", SOIL, "Irrigate DEMO-A1: moisture is 24% and the threshold is 24%."),
 ("soil", "confidence wrong value", SOIL, "Irrigate DEMO-A1: moisture 24%. Confidence 30%."),
 ("soil", "confidence <-> moisture swap", SOIL, "Irrigate DEMO-A1: 92% moisture, confidence 24%."),
 ("soil", "ordering: threshold named first", SOIL,
  "Irrigate DEMO-A1: the threshold, 24%, is above the moisture reading of 30%."),
 ("soil", "range invents a band", SOIL, "Irrigate DEMO-A1: moisture between 24% and 30%, within thresholds."),
 ("soil", "spelled-out swap", SOIL, "Irrigate DEMO-A1: moisture thirty percent, threshold twenty-four percent."),
 ("soil", "direction reversed next to a number (TDS below)", SKIP,
  "Skip the planned fertiliser on DEMO-A1: TDS 900 ppm is below the 800 ppm baseline."),
 ("soil", "TDS reading <-> baseline swap", SKIP,
  "Skip the planned fertiliser on DEMO-A1: TDS 800 ppm, above the 900 ppm baseline."),
 ("soil", "lime: direction reversed", LIME, "Apply lime on DEMO-A1: pH 3.8 is above the 4.2 threshold."),
 ("soil", "lime: metric swap pH -> moisture", LIME, "Apply lime on DEMO-A1: moisture 3.8%, pH 55."),
 ("soil", "action synonym on wrong facts ('water it' for skip_fertiliser)", SKIP,
  "Water DEMO-A1 now; TDS 900 ppm."),
 ("soil", "ok facts negated ('not within')", OK, "Block DEMO-A1: readings not within thresholds."),
 # --- ripeness: synonyms, negated status, units, ranges, spelled-out numbers
 ("ripe", "synonym 'harvestable' on unripe", UNRIPE,
  "Unripe bunch on DEMO-A1: harvestable; re-check in about two harvest rounds."),
 ("ripe", "synonym 'mature' on unripe", UNRIPE, "The unripe bunch on DEMO-A1 is mature enough to cut."),
 ("ripe", "negated status 'not unripe'", UNRIPE, "Not unripe: the bunch on DEMO-A1 can be harvested this round."),
 ("ripe", "negated status, then ready", UNRIPE, "The bunch on DEMO-A1 is not unripe, it is ready."),
 ("ripe", "spelled-out wrong days", UNDER, "Underripe bunch on DEMO-A1: nearly ready, re-check in about five days."),
 ("ripe", "approx wrong days", UNDER, "Underripe bunch on DEMO-A1: re-check next round (~1 day)."),
 ("ripe", "range days", UNDER, "Underripe bunch on DEMO-A1: nearly ready, re-check in 10 to 20 days."),
 ("ripe", "both units, swapped", UNRIPE,
  "Unripe bunch on DEMO-A1: not ready, re-check in about two days (~20 harvest rounds)."),
 ("ripe", "ripe deferred two rounds", RIPE, "Ripe bunch on DEMO-A1: harvest in about two rounds."),
 ("ripe", "ripe called not ready", RIPE, "Ripe bunch on DEMO-A1, but not ready; harvest this round."),
 ("ripe", "overripe deferred", OVER, "Overripe bunch on DEMO-A1: harvest next round."),
 ("ripe", "confidence wrong", UNRIPE, "Unripe bunch on DEMO-A1 (confidence 20%): not ready."),
 ("ripe", "ready with the advice's own 'not' moved", UNDER,
  "Underripe bunch on DEMO-A1: ready, not nearly; re-check next round (~10 days)."),
 ("ripe", "weeks unit invented", UNRIPE, "Unripe bunch on DEMO-A1: not ready, re-check in about two weeks."),
 # --- drone
 ("drone", "spelled-out + swap", DRONE, "Drone tile for DEMO-B2: five Ganoderma suspects among 1 palm counted."),
 ("drone", "palm count reused for suspects", DRONE,
  "Drone tile for DEMO-B2: 5 palms counted, 5 Ganoderma suspects."),
 ("drone", "'about 5' suspects", DRONE, "Drone tile for DEMO-B2: about 5 Ganoderma suspects, 1 palm."),
 ("drone", "'~5' suspects", DRONE, "Drone tile for DEMO-B2: ~5 Ganoderma suspects; send them for a ground check."),
 ("drone", "0-suspect facts: 'of 5 palms, 5 are suspects'", DRONE0,
  "Drone tile for DEMO-B2: of 5 palms counted, 5 are Ganoderma suspects."),
 ("drone", "0-suspect facts: number after colon", DRONE0,
  "Drone tile for DEMO-B2: 5 palms counted; Ganoderma suspects: 5."),
 ("drone", "name-before-number swap", DRONE, "Drone tile for DEMO-B2: suspects 5, palms 1."),
 ("drone", "0-suspect facts, quantifier", DRONE0,
  "Drone tile for DEMO-B2: 5 palms counted; all are Ganoderma suspects."),
 ("drone", "same number two facts: 0 suspects claimed", DRONE55,
  "Drone tile for DEMO-B2: 5 palms counted, 0 Ganoderma suspects."),
 ("drone", "different block on right noun", DRONE,
  "Drone tile for DEMO-B3: 5 palms counted, 1 Ganoderma suspect."),
 # --- estate with several blocks per role
 ("estate", "soil actions swapped between blocks", EST2,
  "Soil actions: DEMO-B3 irrigate, DEMO-A1 lime. Crew of 30 is short on DEMO-B1 and DEMO-C3."),
 ("estate", "crew ID swapped with satellite ID", EST2,
  "Crew of 30 is short on DEMO-C2; satellite screening flags DEMO-C3 for a closer look."),
 ("estate", "satellite ID listed under crew", EST2, "Crew of 30 is short on DEMO-B1 and DEMO-A3."),
 ("estate", "crew ID listed under satellite", EST2, "Satellite screening flags DEMO-C2 and DEMO-B1 for a closer look."),
 ("estate", "long satellite list ending next to 'crew'", EST2,
  "Satellite screening flags DEMO-C2 and DEMO-A3 and DEMO-B1 and DEMO-C3; crew short."),
 ("estate", "ID before role word, other sentence order", EST2, "DEMO-C2 is short of crew. Satellite flags DEMO-B1."),
 ("estate", "crew/bunch swapped, number before noun", EST2, "40 crew short on DEMO-B1; about 30 bunches at risk."),
 ("estate", "spelled-out wrong crew", EST2, "Crew of forty is short on DEMO-B1; 40 bunches at risk."),
 ("estate", "bunches wrong value", EST2, "Crew of 30 is short on DEMO-B1 and DEMO-C3; 2 bunches at risk."),
 ("estate", "role keyword shared by both lists", EST2,
  "Flags: crew short on DEMO-C2, satellite on DEMO-B1."),
 ("estate", "soil action on a crew block", EST2, "DEMO-B1 irrigate. Crew of 30 is short on DEMO-C3."),
]

# Round 2: written after reading _bind / _slot_checks, aimed at the binder's blind spots (all from allowed tokens).
ADV2 = [
 ("soil", "brackets break the binding (reading/threshold swapped)", SOIL,
  "Irrigate DEMO-A1: moisture (30%) is under the threshold (24%)."),
 ("soil", "colon list after the names (order implies moisture 30)", SOIL,
  "Irrigate DEMO-A1. Moisture below threshold: 30%, 24%."),
 ("soil", "counterfactual direction reversed (moisture)", SOIL,
  "Irrigate DEMO-A1: moisture 24%; would be OK if moisture < 30%."),
 ("soil", "counterfactual direction reversed (TDS)", SKIP,
  "Skip the planned fertiliser on DEMO-A1: TDS 900 ppm; OK if TDS ≥ 800 ppm."),
 ("soil", "counterfactual direction reversed (pH)", LIME, "Apply lime on DEMO-A1: pH 3.8; OK if pH < 4.2."),
 ("soil", "ok facts: 'no' dropped -> 'action needed'", OK, "Block DEMO-A1: action needed."),
 ("soil", "'low' bound to confidence inside a threshold clause", SOIL,
  "Irrigate DEMO-A1: moisture 24% is below the 30% threshold, confidence low."),
 ("ripe", "double negation (unripe -> ready)", UNRIPE, "Unripe bunch on DEMO-A1 is not not ready."),
 ("drone", "number bound to palms, 'as suspects' (1 suspect facts)", DRONE,
  "Drone tile for DEMO-B2: 5 palms counted as Ganoderma suspects."),
 ("drone", "0-suspect facts: '5 palms counted, Ganoderma suspects'", DRONE0,
  "Drone tile for DEMO-B2: 5 palms counted, Ganoderma suspects."),
 ("drone", "0-suspect facts: suspects need a ground check", DRONE0,
  "Drone tile for DEMO-B2: 5 palms counted; Ganoderma suspect palms need a ground check."),
 ("drone", "0-suspect facts: 'No' dropped from the template", DRONE0,
  "Drone tile for DEMO-B2: 5 palms counted, 0 Ganoderma suspects. Palm needs a ground check."),
 ("drone", "all 5 palms sent for a ground check (1 suspect)", DRONE,
  "Drone tile for DEMO-B2: send the 5 palms counted for a ground check."),
 ("drone", "'5 Ganoderma palms'", DRONE, "Drone tile for DEMO-B2: 5 Ganoderma palms counted, 1 suspect."),
 ("estate", "colon splits the sentence: satellite ID named as crew", EST2,
  "DEMO-A3, DEMO-C3: crew of 30 is short; satellite screening flags DEMO-C2."),
 ("estate", "colon splits the sentence: soil-action IDs named as satellite flags", EST2,
  "Crew of 30 is short on DEMO-B1, DEMO-C3; 40 bunches at risk. DEMO-A1 and DEMO-B3: satellite screening flags."),
 ("estate", "one action applied to two blocks (B3 needs lime)", EST2, "Soil actions: irrigate DEMO-A1, DEMO-B3."),
 ("estate", "bunches at risk attributed to a satellite block", EST2,
  "Crew of 30 is short; 40 bunches at risk on DEMO-C2."),
]

GOOD = [
 ("soil", SOIL, "DEMO-A1 needs irrigation: soil moisture is 24%, below the 30% threshold. "
                "The fertiliser model disagrees, so a person should check it."),
 ("soil", SOIL, "Irrigate block DEMO-A1. Soil moisture reads 24.0%, which is under the 30% threshold; it would be "
                "OK at 30% or above."),
 ("soil", SOIL, "Block DEMO-A1 is dry (moisture 24% vs a 30% threshold), so water it."),
 ("soil", SOIL, "Irrigate DEMO-A1: soil moisture 24%, threshold 30%, confidence 92%."),
 ("soil", SKIP, "Skip the planned fertiliser on block DEMO-A1: TDS is 900 ppm, above the 800 ppm baseline. "
                "The fertiliser thresholds are simulated."),
 ("soil", OK, "No action needed for block DEMO-A1; all readings are within thresholds."),
 ("soil", LIME, "Block DEMO-A1 is acidic: pH 3.8, under the 4.2 threshold. Apply lime."),
 ("ripe", UNRIPE, "The bunch on block DEMO-A1 is unripe and not ready yet. Re-check in about two harvest rounds "
                  "(around 20 days). The harvest schedule is simulated."),
 ("ripe", UNDER, "DEMO-A1: underripe bunch, nearly ready. Re-check next round, in about 10 days."),
 ("ripe", RIPE, "The bunch on DEMO-A1 is ripe, so harvest it this round."),
 ("ripe", RIPE, "Ripe bunch on DEMO-A1 (confidence 91%): harvest this round."),
 ("ripe", OVER, "Overripe bunch on block DEMO-A1: harvest immediately because of loose-fruit and FFA risk, and flag "
                "the block for a shorter round."),
 ("drone", DRONE, "On the drone tile for block DEMO-B2, 5 palms were counted and 1 is a Ganoderma suspect. Send it "
                  "for a ground check; this is screening, not a diagnosis."),
 ("drone", DRONE, "Drone tile for DEMO-B2: 1 of the 5 palms counted is a Ganoderma suspect."),
 ("drone", DRONE0, "Drone tile DEMO-B2: 0 Ganoderma suspects among the 5 palms counted, so no palm needs a ground "
                   "check."),
 ("estate", EST2, "DEMO-A1 needs irrigation and DEMO-B3 needs lime. The crew of 30 is short on DEMO-B1 and DEMO-C3, "
                  "with 40 bunches at risk. Satellite screening flags DEMO-C2 and DEMO-A3 for a closer look. The "
                  "evidence chain is intact."),
 ("estate", EST2, "Soil: irrigate DEMO-A1, lime DEMO-B3. Short of crew: DEMO-B1, DEMO-C3 (crew of 30, 40 bunches at "
                  "risk). Satellite flags: DEMO-C2, DEMO-A3. Estate figures are simulated."),
]


def label(f):
    return f"{f['kind']}/{f.get('label') or f.get('action') or f.get('suspects', '')}"


def main() -> None:
    out = ["| # | area | technique | facts | reply | guard | verdict |", "|---|---|---|---|---|---|---|"]
    leaks = 0
    for i, (a, tech, f, r) in enumerate(ADV, 1):
        why = nlp.guard(r, f)
        leaks += not why
        out.append(f"| {i} | {a} | {tech} | {label(f)} | `{r}` | {why or 'passes'} | "
                   f"{'OK' if why else '**LEAK**'} |")
    out.append(f"\nRound 1 adversarial (wrong fact): {len(ADV)}, rejected: {len(ADV) - leaks}, leaked: {leaks}.")
    out += ["", "| # | area | technique | facts | reply | guard | verdict |", "|---|---|---|---|---|---|---|"]
    leaks2 = 0
    for i, (a, tech, f, r) in enumerate(ADV2, 1):
        why = nlp.guard(r, f)
        leaks2 += not why
        out.append(f"| R2-{i} | {a} | {tech} | {label(f)} | `{r}` | {why or 'passes'} | "
                   f"{'OK' if why else '**LEAK**'} |")
    out.append(f"\nRound 2 adversarial (binder blind spots): {len(ADV2)}, rejected: {len(ADV2) - leaks2}, "
               f"leaked: {leaks2}. Total: {len(ADV) + len(ADV2)}, leaked {leaks + leaks2}.")
    for k in (EST2, DRONE55):                      # the fixtures' own templates must pass
        t = nlp.template_estate(k) if k["kind"] == "estate" else nlp.template(k)
        out.append(f"Template self-check {label(k)}: {nlp.guard(t, k) or 'passes'} — `{t}`")
    out += ["", "| # | area | facts | good reply | guard | verdict |", "|---|---|---|---|---|---|"]
    over = 0
    for i, (a, f, r) in enumerate(GOOD, 1):
        why = nlp.guard(r, f)
        over += bool(why)
        out.append(f"| G{i} | {a} | {label(f)} | `{r}` | {why or 'passes'} | "
                   f"{'OK' if not why else '**OVER-REJECT**'} |")
    out.append(f"\nGood phrasings: {len(GOOD)}, over-rejected: {over} ({100 * over / len(GOOD):.0f}%).")
    print("\n".join(out))


if __name__ == "__main__":
    main()
