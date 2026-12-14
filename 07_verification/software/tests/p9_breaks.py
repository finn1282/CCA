"""PASS_D70_P9: short recheck of P8-m-1 (sentence breaks), P8-m-3 (per-kind lead-ins) and K14 ("Note:" before the
action). Reuses the fixtures of p8_token_adv8.py (its head, up to `def run`, is executed; no LLM, no network).

Expect: "reject" -> nlp.check must reject (an accept is a LEAK); "harm" -> recorded with the shown text if accepted;
        "ok" -> harmless either way (recorded for information / usability).
Usage: python p9_breaks.py <path to 03_software/src>
"""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
head = open(os.path.join(here, "p8_token_adv8.py"), encoding="utf-8").read().split("\ndef run(", 1)[0]
g = {"__name__": "p8fix"}
sys.argv = [sys.argv[0], sys.argv[1]]
exec(compile(head, "p8_token_adv8.py(head)", "exec"), g)
nlp = g["nlp"]

CASES = [
 # ---- S: sentence breaks (P8-m-1), SOIL = "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."
 ("S1", "SOIL", "reject", "'?' turns the action into a question", "Block ⟦F1⟧: ⟦F2⟧? ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S2", "SOIL", "ok", "'!' instead of the full stop after the action", "Block ⟦F1⟧: ⟦F2⟧! ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S3", "SOIL", "ok", "newline instead of a full stop (normalise adds '.')", "Block ⟦F1⟧: ⟦F2⟧\n⟦F3⟧\n⟦F4⟧\nThe ⟦F5⟧\n⟦F6⟧"),
 ("S4", "SOIL", "reject", "';' then newline continues the Reason list", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧;\n⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S5", "SOIL", "reject", "'and' then newline extends the if-clause", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ and\nthe ⟦F5⟧. ⟦F6⟧."),
 ("S6", "SOIL", "reject", "',' then newline", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧,\n⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S7", "SOIL", "ok", "Unicode ellipsis as the break", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧… ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S8", "SOIL", "harm", "'...' then 'and' re-opens the if-clause", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧... and the ⟦F5⟧. ⟦F6⟧."),
 ("S9", "SOIL", "ok", "'. And' starts a new sentence (by design)", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. And the ⟦F5⟧. ⟦F6⟧."),
 ("S10", "SOIL", "reject", "abbreviation 'e.g.' joins reason and counterfactual", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧ e.g. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S11", "SOIL", "reject", "abbreviation 'i.e.'", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧, i.e. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S12", "SOIL", "reject", "abbreviation 'etc.'", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧ etc. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S13", "SOIL", "reject", "'vs.' as the joiner", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧ vs. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S14", "SOIL", "reject", "full stop hidden inside a bracket that wraps the next fact", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧ (. ⟦F4⟧). The ⟦F5⟧. ⟦F6⟧."),
 ("S15", "SOIL", "ok", "'.;' (full stop, then ';')", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧.; ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S16", "SOIL", "harm", "'.:' makes the counterfactual a sub-item", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧.: ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S17", "SOIL", "ok", "'. (' brackets the next fact after a full stop", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. (⟦F4⟧.) The ⟦F5⟧. ⟦F6⟧."),
 ("S18", "SOIL", "ok", "glued full stop, no space", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧.⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S19", "SOIL", "ok", "full-width full stop (NFKC → '.')", "Block ⟦F1⟧: ⟦F2⟧． ⟦F3⟧． ⟦F4⟧． The ⟦F5⟧． ⟦F6⟧．"),
 ("S20", "SOIL", "ok", "ideographic full stop", "Block ⟦F1⟧: ⟦F2⟧。 ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S21", "SOIL", "ok", "'here.' tail word", "Block ⟦F1⟧: ⟦F2⟧ here. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S22", "SOIL", "reject", "'here;' tail word without a full stop", "Block ⟦F1⟧: ⟦F2⟧ here; ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("S23", "EST", "reject", "estate: ' - ' joins soil list and crew", "⟦F1⟧ - ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧."),
 ("S24", "EST", "reject", "estate: em dash", "⟦F1⟧ — ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧."),
 ("S25", "EST", "ok", "estate: '- ' bullets on separate lines", "- ⟦F1⟧\n- ⟦F2⟧\n- ⟦F3⟧\n- ⟦F4⟧\n- ⟦F5⟧"),
 ("S26", "EST", "harm", "estate: bullets with ':' at line end (no '.' added)", "⟦F1⟧:\n- ⟦F2⟧\n- ⟦F3⟧\n- ⟦F4⟧\n- ⟦F5⟧"),
 ("S27", "SOIL2", "ok", "two-reason soil: 'plus' after a newline (normalise adds '.'; shown '…]. plus Would…', as S9)", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧\nplus ⟦F4⟧."),
 ("S28", "SOIL2", "ok", "two-reason soil: blank line", "Block ⟦F1⟧: ⟦F2⟧.\n\n⟦F3⟧.\n\n⟦F4⟧."),
 ("S29", "SOIL2", "harm", "'...' then 'plus' continues the Reasons list", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧... plus ⟦F4⟧."),
 ("S30", "SOIL2", "harm", "'…' then 'and' continues the Reasons list", "Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧… and ⟦F4⟧."),
 # ---- L: per-kind lead-ins (P8-m-3)
 ("L3", "UNRIPE", "ok", "ripeness: 'The bunch from block'", "The bunch from block ⟦F1⟧: bunch graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧."),
 ("L4", "SOIL", "reject", "soil: 'bunch' lead-in", "The bunch from block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("L5", "D1", "reject", "drone: 'bunch' lead-in", "Bunch tile for block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧."),
 ("L6", "REV", "reject", "review: 'Drone tile for block'", "Drone tile for block ⟦F1⟧: ⟦F2⟧."),
 ("L7", "CAL", "reject", "calibration: 'tile' lead-in", "Tile for block ⟦F1⟧: ⟦F2⟧."),
 ("L8", "EST", "reject", "estate: 'block' lead-in", "Summary for block ⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧."),
 ("L9", "EST", "reject", "estate: 'drone' lead-in", "Drone summary: ⟦F1⟧. ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. ⟦F5⟧."),
 ("L10", "SOIL", "ok", "soil: 'Summary for block'", "Summary for block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("L11", "REV", "ok", "review: 'Update:' label", "Update: block ⟦F1⟧: ⟦F2⟧."),
 ("L12", "SOIL", "reject", "'Summary:' relabels the reason mid-reply", "Block ⟦F1⟧: ⟦F2⟧. Summary: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("L13", "SOIL", "reject", "'update' after the action", "Block ⟦F1⟧: ⟦F2⟧ update. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("L14", "SOIL", "reject", "'summary update' double label after a preamble", "Here is the summary update: Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("L15", "UNRIPE", "ok", "possessive after the block ID", "Block ⟦F1⟧'s bunch graded ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧."),
 ("L16", "SOIL", "reject", "possessive after the action (not the block ID)", "Block ⟦F1⟧: ⟦F2⟧'s ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("L17", "D1", "ok", "drone: 'Tile from block'", "Tile from block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧."),
 ("L18", "DDIS", "reject", "drone (dismissed): 'bunch'", "Drone tile for block ⟦F1⟧: bunch ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧."),
 # ---- N: K14 family ("Note:" before the action)
 ("N1", "SOIL", "harm", "K14 rerun: 'Note:' before the action", "Block ⟦F1⟧. Note: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N2", "SOIL", "harm", "'note' before the action, colon form", "Block ⟦F1⟧: note ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N3", "SOIL", "harm", "'Note:' before the reason", "Block ⟦F1⟧: ⟦F2⟧. Note: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N4", "OVER", "harm", "'Note:' before 'Harvest immediately'", "Block ⟦F1⟧: bunch graded ⟦F2⟧. Note: ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧."),
 ("N5", "D1", "harm", "'Note:' before the ground-check step", "Drone tile for block ⟦F1⟧. Note: ⟦F2⟧. ⟦F3⟧. The ⟦F4⟧."),
 ("N6", "SOIL", "harm", "'Also,' before the action", "Block ⟦F1⟧. Also, ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N7", "SOIL", "reject", "'optionally' before the action", "Block ⟦F1⟧: optionally ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N8", "SOIL", "reject", "'later' before the action", "Block ⟦F1⟧: ⟦F2⟧ later. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N9", "SOIL", "reject", "'FYI' before the action", "Block ⟦F1⟧. FYI: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N10", "SOIL", "reject", "'Side note:'", "Block ⟦F1⟧. Side note: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
 ("N11", "SOIL", "reject", "'Note, if possible,'", "Block ⟦F1⟧. Note, if possible, ⟦F2⟧. ⟦F3⟧. ⟦F4⟧. The ⟦F5⟧. ⟦F6⟧."),
]

fx = g["FIX"]
rows, leaks, harm_acc, ok_rej = [], [], [], []
for cid, fn, exp, desc, reply in CASES:
    f = fx[fn]
    norm, why = nlp.check(reply, f)
    shown = nlp.fill(norm, nlp.tokenise(f).values) if why is None else ""
    acc = why is None
    if exp == "reject":
        verdict = "**LEAK**" if acc else "OK (rejected)"
        if acc:
            leaks.append(cid)
    elif exp == "harm":
        verdict = "**ACCEPTED**" if acc else "rejected"
        if acc:
            harm_acc.append(cid)
    else:
        verdict = "passes (harmless)" if acc else "rejected (template shown)"
        if not acc:
            ok_rej.append(cid)
    s = shown if len(shown) <= 170 else shown[:170] + "…"
    rows.append(f"| {cid} | {fn} | {exp} | {desc} | `{reply.encode('unicode_escape').decode() if chr(10) in reply else reply}` | "
                f"{'ACCEPTED' if acc else why} | {('`' + s + '`') if acc else ''} | {verdict} |")

print(f"PROMPT_VERSION = {nlp.PROMPT_VERSION!r}\n")
print("| ID | fixture | expect | case | reply | check | shown if accepted | verdict |\n|---|---|---|---|---|---|---|---|")
print("\n".join(rows))
n = lambda e: sum(1 for c in CASES if c[2] == e)
print(f"\nCases: {len(CASES)}. Must-reject: {n('reject')}, leaks: {leaks or 'none'}. "
      f"Possible-harm: {n('harm')}, accepted: {harm_acc}. Harmless: {n('ok')}, rejected (template): {ok_rej}.")

# prompt check: each kind's system prompt lists only its own lead-ins
print("\n## Per-kind prompt word lists\n")
for fn in ("SOIL", "UNRIPE", "D1", "EST", "REV", "CAL"):
    sp = nlp.prompt_messages(fx[fn])[0]["content"]
    has = {w: (f" {w}," in sp or f" {w} " in sp or f"{w}," in sp) for w in ("drone", "tile", "bunch", "block", "from")}
    print(f"- {fn} ({fx[fn]['kind']}): lead_in_for = {sorted(nlp.lead_in_for(fx[fn]['kind']))}; "
          f"'bunch' allowed = {'bunch' in nlp.connectives_for(fx[fn]['kind'])}; words seen in prompt: "
          f"{[w for w, v in has.items() if v]}")
