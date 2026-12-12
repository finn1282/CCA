#!/usr/bin/env python3
"""SawitSense hardware consistency checker (stdlib only).

Asserts that three descriptions of the soil node agree:
  1. sim3d/wiring.json          (3D viewer: holes, wires, parts)
  2. wokwi/diagram.json         (Wokwi simulation)
  3. firmware/soil_node/soil_node.ino  (`const int PIN_*` values + Wire.begin(SDA, SCL))
and that every GPIO used exists on the stakeholder's 30-pin ESP32 DevKit V1 (D60).

Connectivity is computed (breadboard strips, rails, wires, part pins), not read from labels.
Run from anywhere:  python3 02_hardware/sim3d/check_consistency.py      (exit code 0 = all pass)
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HW = HERE.parent
WIRING = HERE / "wiring.json"
DIAGRAM = HW / "wokwi" / "diagram.json"
INO = HW / "firmware" / "soil_node" / "soil_node.ino"

# ---- The stakeholder's board (photo, 12 Dec; 00_lead/briefs/hardware_sim.md). USB at the bottom, top->bottom.
LEFT = ["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"]
RIGHT = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2", "RX2", "D4", "D2", "D15", "GND", "3V3"]
SPECIAL = {"VP": 36, "VN": 39, "TX0": 1, "RX0": 3, "TX2": 17, "RX2": 16}


def silk_gpio(name):
    if name in SPECIAL:
        return SPECIAL[name]
    m = re.fullmatch(r"D(\d+)", name)
    return int(m.group(1)) if m else None


BOARD_GPIOS = {g for g in (silk_gpio(n) for n in LEFT + RIGHT) if g is not None}
# Wokwi wokwi-esp32-devkit-v1 pin names (wokwi-elements esp32-devkit-v1-element.ts pinInfo)
WOKWI_ESP_PINS = set(LEFT + RIGHT) - {"GND"} | {"GND.1", "GND.2"}

results = []


def check(ok, what, detail=""):
    results.append((bool(ok), what, detail))
    return ok


class UF:
    def __init__(self):
        self.p = {}

    def find(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)

    def same(self, a, b):
        return self.find(a) == self.find(b)

    def members(self, a):
        r = self.find(a)
        return {k for k in list(self.p) if self.find(k) == r}


# ================================================================ firmware
src = INO.read_text(encoding="utf-8")
fw = {m.group(1): int(m.group(2)) for m in re.finditer(r"const\s+int\s+PIN_(\w+)\s*=\s*(\d+)\s*;", src)}
m = re.search(r"Wire\.begin\(\s*(\d+)\s*,\s*(\d+)\s*\)", src)
fw_sda, fw_scl = (int(m.group(1)), int(m.group(2))) if m else (None, None)
check(len(fw) == 11, "firmware: 11 `const int PIN_*` constants parsed", ", ".join(f"{k}={v}" for k, v in fw.items()))
check(fw_sda is not None, "firmware: Wire.begin(SDA, SCL) parsed", f"SDA={fw_sda} SCL={fw_scl}")
for k, v in list(fw.items()) + [("I2C_SDA", fw_sda), ("I2C_SCL", fw_scl)]:
    check(v in BOARD_GPIOS, f"GPIO{v} ({k}) exists on the 30-pin DevKit V1")
analog = {"MOIST": fw.get("MOIST"), "PH": fw.get("PH"), "TDS": fw.get("TDS")}
check(all(32 <= g <= 39 for g in analog.values()), "analog inputs on ADC1 (GPIO32–39)", str(analog))

# ================================================================ wiring.json
W = json.loads(WIRING.read_text(encoding="utf-8"))
hm = W["hole_model"]
ROWS = hm["rows"]
RAIL_COLS = set(hm["rail_cols"])
boards = {b["id"]: b for b in W["breadboards"]}
P = W["pitch_mm"]


def parse_hole(h):
    """BB1:j13 | BB2:B+:54 -> (board, kind, row_or_rail, col) or None if invalid."""
    mm = re.fullmatch(r"(BB\d):([a-j])(\d+)", h)
    if mm:
        b, r, c = mm.group(1), mm.group(2), int(mm.group(3))
        return (b, "t", r, c) if b in boards and 1 <= c <= boards[b]["cols"] else None
    mm = re.fullmatch(r"(BB\d):([TB][+-]):(\d+)", h)
    if mm:
        b, rail, c = mm.group(1), mm.group(2), int(mm.group(3))
        if b not in boards or c not in RAIL_COLS or c > boards[b]["cols"]:
            return None
        if rail[0] == "T" and not boards[b]["top_rails"]:
            return None
        if rail[0] == "B" and not boards[b]["bottom_rails"]:
            return None
        return (b, "r", rail, c)
    return None


def strip_of(h):
    b, kind, r, c = parse_hole(h)
    if kind == "r":
        return f"{b}:{r}"
    return f"{b}:{'ae' if ROWS[r] <= 4 else 'fj'}:{c}"


def hole_z(h):
    b, kind, r, c = parse_hole(h)
    oz = boards[b]["origin"][2]
    return oz + (ROWS[r] if kind == "t" else hm["rails"][r]) * P


uf = UF()
parts = {p["id"]: p for p in W["parts"]}
occupied = {}
bad_holes = []


def occupy(h, who):
    if parse_hole(h) is None:
        bad_holes.append(f"{who}@{h}")
        return
    if h in occupied:
        bad_holes.append(f"{h} used by {occupied[h]} and {who}")
    occupied[h] = who
    uf.union(h, strip_of(h))


esp = parts["esp32"]
esp_gpio_of = {}   # node 'esp32:<name>' -> gpio
for pin in esp["pins"]:
    node = f"esp32:{pin['name']}"
    occupy(pin["hole"], node)
    uf.union(node, pin["hole"])
    if pin["gpio"] is not None:
        esp_gpio_of[node] = pin["gpio"]
for p in W["parts"]:
    if p["id"] == "esp32":
        continue
    for pin, h in p.get("holes", {}).items():
        node = f"{p['id']}:{pin}"
        occupy(h, node)
        uf.union(node, h)
    for pin in p.get("pins", []):
        uf.find(f"{p['id']}:{pin['name']}")
    for a, b in p.get("internal", []):
        uf.union(f"{p['id']}:{a}", f"{p['id']}:{b}")

step_ids = {s["id"] for s in W["steps"]}
for wi in W["wires"]:
    for end in (wi["from"], wi["to"]):
        if end.startswith("BB"):
            occupy(end, wi["id"])
        else:
            pid, pin = end.split(":", 1)
            ok = pid in parts and any(x["name"] == pin for x in parts[pid].get("pins", []))
            check(ok, f"wiring: wire {wi['id']} endpoint {end} is a real part pin")
    uf.union(wi["from"], wi["to"])
    check(wi["step"] in step_ids, f"wiring: wire {wi['id']} belongs to an existing step", str(wi["step"]))
check(not bad_holes, "wiring: every hole exists (400-point model) and no hole is used twice", "; ".join(bad_holes) or "ok")
# column range: every referenced hole fits the stakeholder's half-size boards
all_holes = list(occupied)
max_col = max(parse_hole(h)[3] for h in all_holes)
check(all(b["cols"] == 30 for b in boards.values()), "layout: both boards are 30-column (400-point half-size)")
check(all(1 <= parse_hole(h)[3] <= boards[parse_hole(h)[0]]["cols"] for h in all_holes),
      "layout: every used hole is within columns 1–30", f"max column used = {max_col}")
check(len(RAIL_COLS) == 25 and max(RAIL_COLS) <= 30, "layout: 25 holes per rail (400-point board)", str(sorted(RAIL_COLS)))

# ESP32 footprint vs the board in the photo
lefts = sorted([p for p in esp["pins"] if p["side"] == "left"], key=lambda p: p["index"])
rights = sorted([p for p in esp["pins"] if p["side"] == "right"], key=lambda p: p["index"])
check([p["silk"] for p in lefts] == LEFT, "wiring: left header order = photo (EN … VIN)")
check([p["silk"] for p in rights] == RIGHT, "wiring: right header order = photo (D23 … 3V3)")
check(all(p["gpio"] == silk_gpio(p["silk"]) for p in esp["pins"]), "wiring: silkscreen → GPIO mapping (RX2=16, VP=36 …)")
cols_l = [parse_hole(p["hole"])[3] for p in lefts]
cols_r = [parse_hole(p["hole"])[3] for p in rights]
check(all(abs(a - b) == 1 for a, b in zip(cols_l, cols_l[1:])) and cols_l == cols_r,
      "wiring: 15 pins per side at 2.54 mm pitch, both headers in the same columns")
dz = {round(hole_z(r["hole"]) - hole_z(l["hole"]), 2) for l, r in zip(lefts, rights)}
check(dz == {25.4}, "wiring: header rows 25.4 mm (10 holes) apart", f"{dz} mm")
# Breadboard-fit arithmetic for the layout decision
body = hm["body_rows"]                # outer row offsets of a full 54.6 mm board (rows a..j = 0..11)
gap_with_rails = (body[1] - 11) + (0 - body[0])
check(53.2 <= (body[1] - body[0]) * P <= 54.7, "layout: modelled board width within 53.3–54.5 mm (400-point half-size, BB400/Pololu 53.3, SparkFun 54.5)", f"{(body[1]-body[0])*P:.2f} mm")
bcols = hm["body_cols"]
check(81.0 <= (bcols[1] - bcols[0]) * P <= 84.5, "layout: board body length 81.3–84 mm (400-point half-size)", f"{(bcols[1]-bcols[0])*P:.1f} mm")
# H60-01: with BB2's top rail strip removed the boards must NOT touch; the ESP32 sets a ~3-hole gap
bb1_edge = boards["BB1"]["origin"][2] / P + body[1]
bb2_edge = boards["BB2"]["origin"][2] / P - hm["removed_strip_block_margin_rows"]
gap_mm = (bb2_edge - bb1_edge) * P
check(6.0 <= gap_mm <= 9.0, "layout (H60-01): modelled air gap between the boards ≈ 7–8 mm (not butted)", f"{gap_mm:.1f} mm")
# H60-12: rails attached + butted gives (width/P - 11) holes edge-to-edge: 54.5 mm -> 10.46 (no), 53.3 mm -> 9.98 (may fit)
for wmm, fits in ((54.5, False), (53.3, True)):
    g = wmm / P - 11
    check((abs(g - 10) < 0.1) == fits, f"layout: {wmm} mm boards butted with rails -> BB1 j to BB2 a = {g:.2f} holes ({'may fit' if fits else 'does not fit'}; strip-off + gap works for both)")
check(gap_with_rails > 10, "layout: modelled boards WITH rails put BB1 j and BB2 a > 10 holes apart",
      f"{gap_with_rails} holes = {gap_with_rails*P:.1f} mm vs 25.4 mm")

# H60-11: footprint keep-out. No other part's leg inside a part body; no wire end within 0.4 hole (Dupont housing).
def hole_xy(h):
    b, kind, r, c = parse_hole(h)
    return c, boards[b]["origin"][2] / P + (ROWS[r] if kind == "t" else hm["rails"][r])
own = {}
for p in W["parts"]:
    for pin in p.get("pins", []):
        if "hole" in pin: own[pin["hole"]] = p["id"]
    for h in p.get("holes", {}).values(): own[h] = p["id"]
fp_bad = []
for p in W["parts"]:
    fp = p.get("footprint")
    if not fp: continue
    for h, who in occupied.items():
        if own.get(h) == p["id"]: continue
        m = 0.4 if who.startswith("w") and who[1:].isdigit() else 0.0
        c, r = hole_xy(h)
        if fp["cols"][0] - m < c < fp["cols"][1] + m and fp["rows_abs"][0] - m < r < fp["rows_abs"][1] + m:
            fp_bad.append(f"{h} ({who}) under/at {p['id']}")
check(sum(1 for p in W["parts"] if p.get("footprint")) >= 3, "layout (H60-11): body outlines defined for the ESP32, OLED and button")
check(not fp_bad, "layout (H60-11): no hole used under an on-board part's body (ESP32 incl. antenna end, OLED, button); wire ends ≥ 0.4 hole clear", "; ".join(fp_bad) or "ok")
check(not boards["BB2"]["top_rails"], "layout: BB2 top rail strip removed (chosen layout)")


def wnet_gpios(node):
    return {esp_gpio_of[n] for n in uf.members(node) if n in esp_gpio_of}


def wnet_has(node, esp_name):
    return uf.same(node, f"esp32:{esp_name}")


# net-label consistency: same label => same computed net; different labels => different nets
label_nodes = {}
for wi in W["wires"]:
    label_nodes.setdefault(wi["net"], set()).add(uf.find(wi["from"]))
check(all(len(v) == 1 for v in label_nodes.values()), "wiring: every wire net label is one connected net",
      ", ".join(f"{k}:{len(v)}" for k, v in label_nodes.items() if len(v) != 1) or "ok")
roots = [next(iter(v)) for v in label_nodes.values()]
check(len(set(roots)) == len(roots), "wiring: different net labels are not shorted together")

# ================================================================ diagram.json
D = json.loads(DIAGRAM.read_text(encoding="utf-8"))
dparts = {p["id"]: p["type"] for p in D["parts"]}
duf = UF()
for c in D["connections"]:
    a, b = c[0], c[1]
    for end in (a, b):
        pid, pin = end.split(":", 1)
        if pid.startswith("$"):
            continue
        check(pid in dparts, f"wokwi: connection endpoint {end} refers to a part")
        if pid == "esp":
            check(pin in WOKWI_ESP_PINS, f"wokwi: esp pin name '{pin}' exists on wokwi-esp32-devkit-v1")
    duf.union(a, b)
check(dparts.get("esp") == "wokwi-esp32-devkit-v1", "wokwi: board is wokwi-esp32-devkit-v1 (30-pin)")
types = sorted(dparts.values())
need = {"wokwi-potentiometer": 3, "wokwi-led": 3, "wokwi-resistor": 4, "wokwi-pushbutton": 1,
        "wokwi-ds18b20": 1, "wokwi-dht22": 1, "board-ssd1306": 1}
check(all(types.count(t) == n for t, n in need.items()), "wokwi: part set (3 pots, 3 LEDs+220 Ω, 4.7 kΩ, button, DS18B20, DHT22, SSD1306)",
      ", ".join(f"{t}×{types.count(t)}" for t in need))


def dgpio(pin):
    return silk_gpio(pin)


def dnet_gpios(node):
    out = set()
    for n in duf.members(node):
        pid, pin = n.split(":", 1)
        if pid == "esp" and dgpio(pin) is not None:
            out.add(dgpio(pin))
    return out


def dnet_has(node, esp_pin):
    names = [esp_pin] if esp_pin != "GND" else ["GND.1", "GND.2"]
    return any(duf.same(node, f"esp:{n}") for n in names)


# ================================================================ three-way pin agreement
EXPECT = [  # firmware constant, wiring node, wokwi node
    ("MOIST", "moist:AOUT", "potMoist:SIG"),
    ("PH", "r_ph_top:2", "potPh:SIG"),
    ("TDS", "tds:A", "potTds:SIG"),
    ("TDS_PWR", "tds:+", "potTds:VCC"),
    ("DS18", "ds18:YELLOW", "ds18:DQ"),
    ("DHT", "dht:OUT", "dht:SDA"),
    ("LED_G", "r_led_g:1", "r1:1"),
    ("LED_A", "r_led_a:1", "r2:1"),
    ("LED_R", "r_led_r:1", "r3:1"),
    ("BTN", "btn:2b", "btn1:1.l"),
]
rows = []
for const, wnode, dnode in EXPECT:
    f = fw.get(const)
    wg, dg = wnet_gpios(wnode), dnet_gpios(dnode)
    ok = wg == {f} and dg == {f}
    rows.append((f"PIN_{const}", f, wg, dg))
    check(ok, f"PIN_{const}={f}: wiring.json {wnode} → {sorted(wg)}, diagram.json {dnode} → {sorted(dg)}")
for name, f, wnode, dnode in [("I2C SDA", fw_sda, "oled:SDA", "oled:SDA"), ("I2C SCL", fw_scl, "oled:SCL", "oled:SCL")]:
    wg, dg = wnet_gpios(wnode), dnet_gpios(dnode)
    rows.append((name, f, wg, dg))
    check(wg == {f} and dg == {f}, f"{name}={f}: wiring.json → {sorted(wg)}, diagram.json → {sorted(dg)}")
# on-board status LED: nothing else may be wired to GPIO2
f = fw.get("LED_NET")
check(f == 2 and len(uf.members("esp32:D2")) <= 3 and not any(duf.same("esp:D2", c[0]) for c in D["connections"] if not c[0].startswith("esp:D2")),
      f"PIN_LED_NET={f}: on-board blue LED, no external wiring on D2 in either file")
rows.append(("PIN_LED_NET", f, {2}, {2}))
# every GPIO the files wire up is one the firmware uses (no stray GPIO)
used_fw = set(fw.values()) | {fw_sda, fw_scl}
wired_w = {g for n, g in esp_gpio_of.items() if len(uf.members(n)) > 3}   # pin + hole + strip = 3 nodes when unused
wired_d = {dgpio(c.split(":", 1)[1]) for conn in D["connections"] for c in conn[:2]
           if c.startswith("esp:") and dgpio(c.split(":", 1)[1]) is not None} - {1, 3}
check(wired_w <= used_fw, "wiring.json wires no GPIO the firmware does not use", str(sorted(wired_w - used_fw)) or "ok")
check(wired_d <= used_fw, "diagram.json wires no GPIO the firmware does not use", str(sorted(wired_d - used_fw)) or "ok")

# ================================================================ series parts, power, safety
for c in "gar":
    check(uf.same(f"r_led_{c}:2", f"led_{c}:A") and wnet_has(f"led_{c}:C", "GND.L"), f"wiring: LED {c}: GPIO → 220 Ω → anode, cathode → GND")
for i in (1, 2, 3):
    check(duf.same(f"r{i}:2", f"led{i}:A") and dnet_has(f"led{i}:C", "GND"), f"wokwi: led{i}: GPIO → r{i} → A, C → GND")
check(wnet_has("btn:1a", "GND.L"), "wiring: button other side → GND")
check(dnet_has("btn1:2.l", "GND"), "wokwi: button other side → GND")
# pH divider: Po -> 10k -> node(GPIO35) -> 10k -> 10k -> GND
check(uf.same("ph:Po", "r_ph_top:1"), "wiring: pH Po → 10 kΩ top")
check(uf.same("r_ph_top:2", "r_ph_b1:1") and uf.same("r_ph_b1:2", "r_ph_b2:1") and wnet_has("r_ph_b2:2", "GND.L"),
      "wiring: divider node → 10 kΩ → 10 kΩ → GND (20 kΩ bottom)")
check(not wnet_gpios("ph:Po"), "SAFETY wiring: pH Po is NOT on any GPIO directly")
check(wnet_has("ph:V+", "VIN"), "wiring: pH V+ on the 5V rail (VIN)")
check(wnet_has("ph:G1", "GND.L") and wnet_has("ph:G2", "GND.L"), "wiring: both pH G pins grounded")
check(not uf.same("ph:To", "esp32:VIN") and len(uf.members("ph:To")) == 1 and len(uf.members("ph:Do")) == 1, "wiring: pH To / Do not connected")
for node in ["moist:VCC", "oled:VCC", "ds18:RED", "dht:+", "r_pu:2"]:
    check(wnet_has(node, "3V3") and not wnet_has(node, "VIN"), f"wiring: {node} on 3V3 (not 5 V)")
check(uf.same("r_pu:1", "ds18:YELLOW"), "wiring: 4.7 kΩ between DS18B20 yellow and 3V3")
check(duf.same("r4:1", "ds18:DQ") and dnet_has("r4:2", "3V3"), "wokwi: 4.7 kΩ between DQ and 3V3")
for node in ["moist:GND", "oled:GND", "ds18:BLACK", "dht:-", "tds:-", "esp32:GND.R"]:
    check(wnet_has(node, "GND.L"), f"wiring: {node} on GND")
check(not uf.same("esp32:VIN", "esp32:3V3"), "SAFETY wiring: 5V (VIN) and 3V3 nets separate")
check(not uf.same("esp32:VIN", "esp32:GND.L") and not uf.same("esp32:3V3", "esp32:GND.L"), "SAFETY wiring: no power-to-GND short")
check(not wnet_has("moist:VCC", "VIN"), "SAFETY wiring: moisture sensor on 3V3, not 5V")
check(not duf.same("esp:3V3", "esp:VIN") and not duf.same("esp:3V3", "esp:GND.1"), "SAFETY wokwi: no 3V3/VIN/GND short")
for pot in ("potMoist", "potPh"):
    check(dnet_has(f"{pot}:VCC", "3V3"), f"wokwi: {pot} VCC on 3V3 (max 3.3 V at the ADC pin)")

# ================================================================ report
print("SawitSense consistency check —", WIRING.relative_to(HW.parent), "|", DIAGRAM.relative_to(HW.parent), "|", INO.relative_to(HW.parent))
print()
print(f"{'signal':<12} {'firmware':>8}  {'wiring.json':<12} {'diagram.json':<12}")
for name, f, wg, dg in rows:
    print(f"{name:<12} {('GPIO'+str(f)):>8}  {str(sorted(wg)):<12} {str(sorted(dg)):<12}")
print()
fails = [r for r in results if not r[0]]
for ok, what, detail in results:
    if not ok or "-v" in sys.argv:
        print(f"[{'PASS' if ok else 'FAIL'}] {what}" + (f"  ({detail})" if detail else ""))
print(f"\n{len(results) - len(fails)}/{len(results)} checks passed" + ("" if fails else " — all consistent"))
sys.exit(1 if fails else 0)
