# PASS D60 — independent check of the 3D viewer, Wokwi kit and D60 doc fixes

**Date:** 12 Dec 2026. **Verifier:** HW Verification.
**Scope:** `02_hardware` at `3acd769`:
- `sim3d/`: `wiring.json`, `app.js`, `index.html`, `check_consistency.py`, README
- `wokwi/`: `diagram.json`, `libraries.txt`, `secrets.h`, README
- D60 doc edits in `02_system_design.md`, `03_bom.md` and `06_assembly_guide_beginner.md`

**Ground truth:**
- the stakeholder's silkscreen order in `00_lead/briefs/hardware_sim.md`
- `const int PIN_*` in `firmware/soil_node/soil_node.ino` (fw 0.2.6)
- INTERFACES §4

The author's report was not relied on; every result below was re-derived.

## Verdict
> **Lead update, received during this pass:** the stakeholder's breadboards are **2 × half-size 400-point boards (30 columns)**, not 830-point. That makes the whole breadboard layout invalid → **H60-10**. Hardware will redo the layout in `wiring.json`, the viewer and guide §2, and a re-verify will follow.
>
> **Parts of this report that are independent of the layout and stand as they are:** pin truth, electrical safety, Wokwi, checker, and doc leftovers.
>
> **Geometry findings (§2, H60-01/02/03), the hole-by-hole trace in §1 and the visual check in §4:** they were already done before the update and are kept for the record only. H60-01's gap rule still applies to any two-board join, because half-size boards have the same ~55 mm width and the same rail-strip construction. Treat it as input to the re-layout.

**Pass with major defects.**

Pin truth, electrical safety, the Wokwi diagram, `secrets.h`, the checker and the viewer rendering all pass.

The one major defect is the physical breadboard instruction. Every place that tells the stakeholder how to join the two breadboards says to *push BB2 against BB1*. That cannot give the 10-hole header spacing. The author's own 3D model and README already show a ~7.6 mm gap instead (H60-01).

Fix H60-01 before the stakeholder builds. The minor defects can be fixed in the next doc pass.

Firmware: unchanged since `1dbf23e` (`git diff --stat` shows no firmware files), so earlier compile and logic results stand.

## 1. Pin truth and electrical safety: pass
**ESP32 header map** (`wiring.json` part `esp32`):
- **Left header, idx 1–15:** EN, VP, VN, D34, D35, D32, D33, D25, D26, D27, D14, D12, D13, GND, VIN → BB1 j16…j2.
- **Right header:** D23, D22, TX0, RX0, D21, D19, D18, D5, TX2, RX2, D4, D2, D15, GND, 3V3 → BB2 a16…a2.
- **Orientation:** the board turned 90° with USB to the left puts the left header on the far (BB1) side, with VIN at column 2 and EN at column 16. That is consistent.
- **Matches:** the brief's silkscreen order, letter for letter, and `02_system_design.md` §3 (side · position column checked row by row, including D2 = right·12 and GPIO0 not broken out).

**Wire-by-wire trace** (manual: each wire → strip → header pin):

| Signal | Path (`wiring.json`) | GPIO | Firmware | `diagram.json` |
|---|---|---|---|---|
| Moisture AOUT | → BB1 g13 | D34 / 34 | `PIN_MOIST 34` | `potMoist:SIG → esp:D34` |
| pH Po | → a24 → 10 k (c24–c28) → node col 28 → b28 → h12 | D35 / 35 | `PIN_PH 35` | `potPh:SIG → esp:D35` (post-divider voltage) |
| Divider bottom | col 28 → 10 k (d28–d32) → 10 k (c32–T−) → GND | — | `PH_DIVIDER = 20/30` | — |
| TDS A | → BB1 g11 | D32 / 32 | `PIN_TDS 32` | `potTds:SIG → esp:D32` |
| TDS + | → BB1 g9 | D25 / 25 | `PIN_TDS_PWR 25` | `potTds:VCC → esp:D25` |
| DS18B20 DQ | yellow h53, jumper g53 → BB2 d6; 4.7 k i53 → 3V3 rail | D4 / 4 | `PIN_DS18 4` | `ds18:DQ → esp:D4` + `r4` 4700 Ω to 3V3 |
| DHT22 out | h58, jumper g58 → BB2 d7 | RX2 / 16 | `PIN_DHT 16` | `dht:SDA → esp:RX2` |
| LEDs G/A/R | c10/c11/c16 → c24/c28/c32 → 220 Ω (d→f) → anode h24/h28/h32; cathode → j → B− | D18/D19/D23 | 18/19/23 | `esp:D18/D19/D23 → r1..3 → led:A`, `led:C → GND.1` |
| Button | g7 → h42 (corner f42); diagonal corner e40 → a40 → T− | D27 / 27 | `PIN_BTN 27`, `INPUT_PULLUP` | `btn1:1.l → D27`, `2.l → GND.2` |
| OLED SDA/SCL | h43 → e12 / h42 → e15 | D21 / D22 | `Wire.begin(21,22)`, 0x3C | `oled:SDA → D21`, `SCL → D22` |

**Supplies:**
- **VIN → BB1 top red = 5V:** used only by pH V+.
- **3V3 → BB2 bottom red:** OLED, moisture, DS18B20, DHT22, pull-up. This matches guide §2/§4 and the §3 netlist.
- **Moisture on 3V3:** yes.
- **pH Po:** never direct to a GPIO.
- **Pull-ups:** 4.7 k DS18B20 present. The DHT22 module has its pull-up on the module; the guide covers the bare sensor (+10 k).
- **LEDs:** 220 Ω in series, anode on the GPIO side.
- **Button:** to GND.

**Shorts:** no strip is shared between nets. The diagonal button corners work in either orientation. BB1 a–e cols 24/28/32 and BB2 a–e cols 24/28/32 are on different boards.

**Strapping and ADC:** analog inputs are ADC1 only. D2 is used only as the on-board LED. D5/D12/D15 are unused.

## 2. Breadboard geometry
| Claim | Independent result |
|---|---|
| 830-point board = 165.1 × 54.6 mm | **Confirmed** for BusBoard BB830: DigiKey listing, Arrow BB830T 165.1 × 54.6 × 8.5 mm. Generic MB-102 listings say 165 × 55 mm. |
| Rails attached: BB1 j → BB2 a = 10.5 holes | **Arithmetic correct** if the 11-hole terminal area is centred: (21.5 − 11)/2 = 5.25 per side. With a 55 mm MB-102 it is 10.65. Either way it is not 10, and butting boards cannot bring them closer, so the "rails attached fails" conclusion is **robust**. Exact rail offsets are **not confirmed** by any datasheet found; the cited BB830 PDF returns 404 (H60-03). |
| Single board fails (a+i or b+j leaves one header with 0 free holes) | **Confirmed** from the row offsets (a0…e4, f7…j11) and a 1.45 mm PCB overhang ((28.3 − 25.4)/2). |
| Header rows 25.4 mm (10 holes) apart | **Plausible, not confirmed by a datasheet.** DOIT publishes no mechanical drawing. Supporting evidence: espboards.dev gives 51.45 × 28.33 mm and a Fritzing forum user measured 28.2 × 51.8 mm, so a 10-pitch row spacing leaves a ~1.4 mm edge, which is consistent. The Wokwi element (re-fetched: header x = 5 / 101.3 in a 107-unit, 28.2 mm viewBox) gives 25.38 mm, but that is a simulator drawing, not a datasheet, and its vertical scale differs (0.269 mm/unit: average pin spacing 9.61 units = 2.58 mm, not "9.5 units = 2.5 mm"). The Fritzing post's hole/padding figures are ambiguous. **Stakeholder must count 10 holes** (H60-02). |
| Removing BB2's top rail strip and **pushing BB2 against BB1** gives exactly 10 | **Not possible → H60-01.** A rail strip carries two hole rows 2.54 mm apart plus plastic margins, so it is ≥ ~3 pitches wide. Removing it and butting the boards gives j → a ≈ 10.5 − ≥3 ≈ ≤ 7.5 holes, which is too close. The layout works only with an air gap of ≈ 3 holes (7–8 mm), with the ESP32's pins setting the spacing. The author's model already does this: `app.js:166–167` draws BB1's body ending at 16.25 holes and BB2's starting at row a − 1.75 holes, a 7.6 mm gap, clearly visible in map view. `sim3d/README.md:50` says "with a small air gap", which contradicts the instruction four lines earlier. |

**Viewer pin placement: pass.**
- `buildEsp()` places every header pin and its pick-target at `holePos(pin.hole)`, and the PCB is centred between the EN and D23 holes. Pins cannot drift from the claimed holes.
- In map view: the left header sits in BB1 row j and the right header in BB2 row a; silkscreen reads VIN…EN and 3V3…D23 left→right; BB1 row i and BB2 row b are uncovered.
- Hover on the D4 pin shows `ESP32 pin D4 = GPIO4 · hole BB2-a6 · Connected: 4.7 kΩ pull-up 1, DS18B20 yellow`, which is correct.

## 3. Wokwi: pass with minor test-expectation issues
**Valid JSON** (`python3 -m json.tool`): `diagram.json` and `wiring.json`.

**Part types and pins** (checked against `wokwi/wokwi-docs` part pages and `wokwi-elements/src/esp32-devkit-v1-element.ts`, fetched 12 Dec):

| Part | Pins used | Attrs | Result |
|---|---|---|---|
| `wokwi-esp32-devkit-v1` | VIN, GND.2 (left, VIN side), D34, D35, D32, D25, D27, 3V3, GND.1 (right), D4, RX2, D18, D19, D21, D22, D23, TX0, RX0 | — | all names exist in the element. GND.2 is the left/analog side and GND.1 the right side, matching the physical split |
| `board-ssd1306` | GND VCC SCL SDA | `i2cAddress "0x3c"` | correct. The brief's `wokwi-ssd1306` does not exist; the author's deviation is right |
| `wokwi-ds18b20` | VCC DQ GND | `temperature` | correct |
| `wokwi-dht22` | VCC SDA GND (NC unused) | `temperature`, `humidity` | correct |
| `wokwi-potentiometer` ×3 | GND SIG VCC | `value` 0–1023 | correct |
| `wokwi-pushbutton` | 1.l, 2.l (opposite contacts) | `color` | correct |
| `wokwi-led` ×3 | A, C | `color`, `label` | correct |
| `wokwi-resistor` ×4 | 1, 2 | `value` 220 / 4700 | correct |

**Connections vs `wiring.json`:** identical GPIO per signal (manual trace plus checker).

**`libraries.txt`:** the 7 names match guide §1 and the Arduino Library Manager names exactly: `ArduinoJson`, `Adafruit SSD1306`, `Adafruit GFX Library`, `OneWire`, `DallasTemperature`, `DHT sensor library`, `Adafruit Unified Sensor`. Wokwi's docs do not say whether dependencies (Adafruit BusIO) are pulled in automatically. If the first build fails on `Adafruit_I2CDevice.h`, add `Adafruit BusIO`. That is an observation, not a defect.

**`secrets.h`:**
- No real secrets.
- All 11 symbols the sketch uses from `secrets.h.example` are present: WIFI_SSID, WIFI_PASS, WIFI_SSID_2, WIFI_PASS_2, DEVICE_ID, DEVICE_KEY, BLOCK_ID, API_BASE, API_BASE_LOCAL, ROOT_CA, ALLOW_INSECURE_TLS.
- Logic with these values:
  - `API_BASE_LOCAL ""` is skipped by `requestAny` (`strlen == 0 → continue`).
  - `.invalid` gives a transport error (< 0), so `localDecision`, `bufferPush` and the `[buf] kept … (HTTP -1)` path run as the README says.
  - `ROOT_CA ""` is never used successfully because DNS fails first.
  - `WIFI_SSID_2 ""` is not added.
- The file is tracked (not caught by `firmware/.gitignore`, which only covers `firmware/`).

**README checklist vs firmware** (`soil_node.ino` 0.2.6):

| Check | Result |
|---|---|
| W-01 LED self-test | correct: G/A/R 250 ms each |
| W-02 / W-03 / W-06 button | correct: 40 ms debounce, 1.5 s page, 5 s on CALIB captures dry then wet |
| W-04 OLED header | `LOCAL` after the first cycle: correct |
| W-07 85 °C → nan | correct |
| W-13 priority | correct: IRRIGATE (4) > LIME (3) |
| W-16 seq | 11 after a fresh NVS: correct (0 + 10 + 1) |
| W-17 buffer | correct |
| Test-plan IDs cited | all exist in `TEST_PLAN.md` |

**Maths spot-check** (default calibration, slope (3.035 − 2.525)/2.85 = 0.17895 V/pH):

| Check | Result |
|---|---|
| Moisture pot 744 | 2400 mV → 26.7 % → IRRIGATE, OLED `moist 27%<30%` ✓ |
| pH pot 572 | pin 1.845 V, PO 2.768 V → pH 5.50 ✓ |
| Moisture band edges | 2350/1600 mV → pots 728.5/496 ✓ |
| pH 4.2 and 6.5 edges | PO 3.001 / 2.589 V ✓ |
| pH null edges | pin > 3.267 V or PO < 0.2 V ✓ |
| TDS | 0.3/1.0/2.3/2.6 V → 118.9/367.5/1120.9/1422 ppm ✓ |
| INTERFACES §4 bands and priority | match `localDecision()` ✓ |

Deviations are in H60-04 to H60-08.

## 4. Viewer (localhost only, one tab, D53): pass with cosmetic issues
- Served with `python3 -m http.server 8765 --bind 127.0.0.1`, opened in one new tab in the Claude tab group; tab closed and server stopped afterwards.
- **Steps 0–9:** all render, checked by screenshot (0, 1, 4, 7, 8, 9) and by a programmatic sweep of all ten plus the L/A/M/R toggles. No `error` events and no console messages.
- **Requests** (server log and `performance` entries): only `/`, `app.js`, `vendor/three.module.min.js` (r170), `vendor/OrbitControls.js`, `wiring.json`, and `favicon.ico` (404, harmless). **No CDN.** The vendor folder is ~725 kB.
- **Step text vs guide:** steps 1–7 match guide §4 (instruction, Expected Serial, If wrong) word for word. Step 8 matches §5 step 4. The step 0 text carries H60-01, and step 6 carries H60-07.
- **Safety callouts present:** unplug USB, PO never direct, measure PO first, moisture on 3V3, pH V+ on 5V.
- **Hover:** wire `DQ strip → GPIO4 (D4) / hole BB2-g53 → hole BB2-d6 → GPIO4 (D4) / Net ONEWIRE · yellow wire · step 4` and the D4 pin text are both correct.
- **Camera step:** headers 5V, GND, IO12 … IO4 / 3V3, IO16, IO0 … GND with the SD slot at the top, matching the brief.

## 5. Consistency checker: pass
`python3 02_hardware/sim3d/check_consistency.py` → `221/221 checks passed — all consistent`, exit 0. The table matches the README.

**Mutation test** on a scratch copy outside the repo; every mutation was detected, and the exit code was 1 on failure and 0 when clean:

| # | Mutation | Detected by |
|---|---|---|
| M1 | wiring: D34 ⇄ D35 header holes swapped | header-pitch check + PIN_MOIST/PIN_PH mismatch (3 FAIL) |
| M2 | wiring: moisture AOUT and pH-node wires swapped | PIN_MOIST/PIN_PH (2) |
| M3 | diagram: LED G/A GPIOs swapped | PIN_LED_G/A (2) |
| M4 | firmware `PIN_DHT = 17` | PIN_DHT + "wires no unused GPIO" (3) |
| M5 | wiring: pH Po straight onto D35 strip | "SAFETY Po not on any GPIO" + net short (3) |
| M6 | moisture VCC on 5V rail | "SAFETY moisture on 3V3" (3) |
| M7 | green LED reversed | LED anode/cathode check (1) |
| M8 | 5V rail jumpered to 3V3 rail (col 51) | "SAFETY 5V and 3V3 separate" + 6 consumer checks (8) |
| M9 | DS18B20 pull-up not on 3V3 | r_pu on 3V3 (1) |
| M10 | diagram `dht:DATA` (invalid pin name) | PIN_DHT net empty (1) |
| M11 | diagram `esp:GND.3` | Wokwi pin-name check (1) |
| M12 | diagram `wokwi-dht11` | part-set check (1) |
| M13 | wiring: D25 ⇄ D26 header order | "left header order = photo" + PIN_TDS_PWR (3) |
| M14 | Wokwi pot VCC on VIN | "potPh VCC on 3V3" (1) |

The checker keeps its own copy of the silkscreen order (lines 23–24). That copy equals the brief.

## 6. Doc consistency
**Inside `02_hardware/`:**
- No leftover 38-pin/NodeMCU claims that contradict D60.
- The only hit is the `soil_node.ino:2` header comment "NodeMCU ESP32". The author left it unchanged deliberately so the Wokwi copy stays byte-identical (`02_hardware/README.md:84`). It is cosmetic and is folded into the existing D-18 (header comments).
- There is no "5V pin" wording anywhere; VIN is used throughout.

**Outside `02_hardware/`** (for the Lead, not edited):

| File:line | Text |
|---|---|
| `components.md:3` | "NodeMCU ESP32" |
| `04_technical/TECHNICAL_SUMMARY.md:140` | "NodeMCU ESP32 running firmware 0.2.6" |
| `01_research/05_hardware_notes.md:10, 48` | "NodeMCU ESP32" / "NodeMCU via USB" |
| `00_lead/SPEC.md:40, 47` | "(NodeMCU ESP32)" / "NodeMCU ESP32 ×1" |
| `00_lead/briefs/hardware.md:17` | "full NodeMCU ESP32 pin map" (historical brief) |

## Defects
| ID | Sev | File:line | Issue / evidence | Suggested fix | Owner | Status |
|---|---|---|---|---|---|---|
| H60-01 | **major** | `06_assembly_guide_beginner.md:31`; `sim3d/README.md:44` (vs :50); `sim3d/wiring.json:14, 1260, 1266` (step 0 instruction + "If wrong") | The instructions say to push BB2 against BB1 after removing its top rail strip, and the "If wrong" text says misalignment means "the boards are not touching". Butting the boards makes BB1 j → BB2 a ≈ 10.5 − (rail strip ≥ ~3 holes) ≈ ≤ 7.5 holes, not 10, so the right header cannot enter. The author's own model draws a 7.6 mm gap (`app.js:166–167`, visible in map view) and README :50 says "small air gap". A beginner following the text will fail at step 0. | Rewrite as: "Leave a gap of about 7–8 mm (≈ 3 holes) between the boards. Press the left header lightly into BB1 j2–j16, slide BB2 until a2–a16 sit under the right header, press both in, then tape both boards down (a strip of cardboard in the gap helps)." Change "If wrong" to: "Right header doesn't meet row a → adjust the gap, not the columns." Also fix the `layout_decision.summary` wording. | Hardware | open |
| H60-02 | minor | `06_assembly_guide_beginner.md:30`; `sim3d/wiring.json:9`; `sim3d/README.md:39` | "25.4 mm (10 holes)" is stated as fact in the guide, but the only dimensional source is a simulator drawing plus board width. No DOIT mechanical drawing exists, and clones vary. The "pin pitch 9.5 units = 2.5 mm" arithmetic is off (≈ 9.61 units, the art is not to scale). | Add the README's "count 10 holes between the header rows before pressing in" check to guide §2, with a branch for "9 holes → tell Hardware". Drop or correct the 9.5-unit remark. | Hardware | open |
| H60-03 | minor | `sim3d/README.md:62` | Cited BB830 datasheet URL returns HTTP 404. The BB830 geometry is applied to generic MB-102 boards (55 mm, rail removability assumed). | Cite the Mouser/BusBoard datasheet or the DigiKey listing. Note that MB-102 is 55 mm (10.65 holes); the conclusion is unchanged. | Hardware | open |
| H60-04 | minor | `wokwi/README.md:57, 60, 62–73, 95` | Pot→mV is assumed linear (value/1023 × 3.3 V). `analogReadMilliVolts` applies ADC calibration, and a real ESP32 at 11 dB tops out ≈ 3.1 V with an offset near 0. If Wokwi models that, W-14 ("all pots max → NO DATA") shows moisture 0 % → IRRIGATE (3250 mV unreachable), and the pot-value column and start state shift. Not verifiable without running Wokwi. | Add a **W-00**: type `raw` with each pot at 0 / 512 / 1023 and record the mV. Make the mV column authoritative. W-14: potMoist → whichever end gives < 100 mV or > 3250 mV per W-00 (else delete `potMoist:SIG`'s wire), potPh → 0, potTds → max. | Hardware | open |
| H60-05 | minor | `firmware/soil_node/soil_node.ino:476–477` (with :189–192); `wokwi/README.md:99`; guide :66 | `raw` reads PIN_TDS while PIN_TDS_PWR is LOW, so `TDS … mV` is always ≈ 0, on hardware and in Wokwi (pot VCC on D25). The README W-18 and the guide imply it is meaningful. | Docs: "TDS mV in `raw` is 0 (probe unpowered); read TDS volts from the `[read]` line." Optional firmware change (via Lead): power TDS for 800 ms inside `raw`. | Hardware | open |
| H60-06 | minor | `wokwi/README.md:68, 96` | W-15 "PO ≈ 3.036 V (pH 3.96)": 3.036 V is pH 4.00; pH 3.96 is PO 3.044 V (pot 629). The table's LIME edge (PO > 3.037 V, pot > 628) ignores the 1-dp rounding: pots 628–629 show 4.0 → WATCH, and LIME starts at pot ≥ 630 (PO ≥ 3.046 V). | Fix W-15 to "PO ≈ 3.044 V (pot 629)". LIME row: "PO > 3.046 V (pH < 3.95 after rounding), pot ≥ 630". | Hardware | open |
| H60-07 | minor | `06_assembly_guide_beginner.md:63`; `sim3d/wiring.json:1358` | Expected Serial "`tds=150ppm (0.3V)`" contradicts the firmware's DFRobot formula: 0.30 V at 25 °C → 119 ppm (the Wokwi README table correctly says 119). The pre-existing guide text was copied into the viewer. | "`tds≈120ppm (0.30V)` in tap water (varies with your water)" in both places. | Hardware | open |
| H60-08 | minor | `wokwi/README.md:49–55` | Boot-serial example: TDS line "355ppm (0.970V)": pot 300 gives 0.968 V → printed 356. Also `wifiMulti.run(3000)` may time out on the first attempt in Wokwi (Wokwi docs suggest channel 6 for a fast connect), in which case the first cycle has no `[wifi] connected` and no calibration GET line. | Fix the numbers. Add: "WiFi may connect on the 2nd cycle; that's fine." | Hardware | open |
| H60-10 | **major** | `sim3d/wiring.json` (`breadboards[].cols: 63`, parts/wires up to column 61); `sim3d/README.md:31, 43–55`; `06_assembly_guide_beginner.md:30–34`; `03_bom.md:18` ("Breadboards (830-point) 2 / 2–3") | Lead, 12 Dec: the stakeholder owns 2 × half-size 400-point boards (30 columns, rows a–j, rails both sides). The layout uses columns 2–61 (LEDs 24–33, button 40–42, OLED 40–43, DS18B20 53–55, DHT22 57–59, GND link 61), so about half the parts and wires land in holes that don't exist. The ESP32 header alone takes columns 2–16 of each board, leaving ~14 columns per board. | Re-layout on 2 × 30-column boards: keep the ESP32 at columns 1–15/2–16 with the H60-01 gap rule, and pack the LEDs, OLED, DS18B20 and DHT22 into columns 17–30. Or move off-board modules onto F-M leads. Update `breadboards`, the checker's 830-point hole model, the viewer, guide §2 and the BOM. Hardware member to redo; verification to follow. | Hardware | open |
| H60-09 | minor | `sim3d/app.js` (tooltip / step change) | Cosmetic: the hover tooltip is not cleared when the step changes (a stale DS18B20 tooltip shows on steps 8/9). Steps with `"view": "map"` open in perspective until M is pressed (check intent). The USB label is clipped behind the side panel at default framing. | Hide the tooltip on step change; apply the step's `view` or drop the field. | Hardware | open |

**Totals:** 2 major (H60-01, H60-10), 8 minor, 0 blockers.

## Stakeholder must check physically
1. **Header spacing.** Lightly place the DevKit V1 on one breadboard and count the holes between the header rows. Expect **10** (25.4 mm). If it is 9, stop and tell Hardware; the layout changes.
2. **Rail strip.** Check that BB2's top rail strip slides off (dovetail). Then set the board gap with the ESP32 itself, ≈ 7–8 mm, not butted (H60-01). Tape both boards down.
3. **Split rails.** If the red/blue lines are broken mid-board, bridge them on BB1 top (T+/T−) and BB2 bottom (B+/B−). Columns 33–61 carry the GND/3V3 for the divider, button, OLED, moisture, DS18B20 and DHT22.
4. **Module labels.** OLED pin order (GND/VCC/SCL/SDA vs VCC/GND…), DHT22 module + / out / − order and its on-board pull-up (bare sensor → add 10 k), TDS board +/−/A order.
5. **Button.** The 6 × 6 button straddles the centre gap (legs 6.5 mm vs 7.62 mm). Press it in firmly and check with a multimeter or the short-press `[read]`.
6. **pH Po.** Do B-01 (PO ≤ 4.6 V with PO disconnected) **before** wiring Po to the divider.
7. **Wokwi.** Run W-00 (`raw` at pot 0/512/1023) first (H60-04). If `potTds` always reads 0 V even during `[read]`, Wokwi may not drive pot VCC from a GPIO; move `potTds:VCC` to 3V3 for that test only.
8. **Wokwi build.** If the first build fails on `Adafruit_I2CDevice.h`, add `Adafruit BusIO` to `libraries.txt`.

## Sources
- Wokwi docs (GitHub `wokwi/wokwi-docs`, `docs/parts/*.md`, `guides/libraries.md`, `guides/esp32-wifi.md`) and `wokwi/wokwi-elements` `src/esp32-devkit-v1-element.ts`, fetched 12 Dec 2026.
- DigiKey BB830 listing (165.1 × 54.6 mm): https://www.digikey.co.uk/product-detail/en/busboard-prototype-systems/BB830/19200392. Arrow BB830T: https://www.arrow.com/en/products/bb830t/busboard-prototype-systems.
- espboards.dev, *DOIT ESP32 DEVKIT V1* (51.45 × 28.33 mm): https://www.espboards.dev/esp32/esp32doit-devkit-v1/.
- Fritzing forum (2018), measured 28.2 × 51.8 mm: https://forum.fritzing.org/t/doit-esp32-devkit-v1/6158.
- [ESP32-DS] and [ESPFAQ] as in earlier passes.

---

# Pass 2: re-verify after the 400-point re-layout (D61)

**Date:** 12 Dec 2026.
**Scope:** `02_hardware` at `0d82046` (commits `0894fe4`…`0d82046`) and `00_lead/DECISIONS.md` D61.
**Not changed since Pass 1:** the firmware (still 0.2.6, byte-identical) and `wokwi/diagram.json`.

## Verdict
**Pass 2: pass with 1 major and 3 minor new defects (H60-11…14).**
- H60-01…10 are closed. H60-05 is closed as docs-only, accepted per D61.
- The 400-point layout is electrically correct hole by hole and stays within columns 1–29.
- The checker scores 229/229 and catches every mutation, including holes in column 31.
- The viewer renders all ten steps on localhost with no errors.

**The new major is physical:**
- The red LED's cathode jumper sits in BB2 **j6**, which is underneath the OLED module.
- Its GND rail hole, B−8, is about 0.9 mm from the OLED's edge.

As written, the stakeholder cannot seat both the OLED and that jumper.

## 1. Hole-by-hole layout (`wiring.json` vs viewer vs guide §2/§4): pass, except H60-11
**Independent script** (not the checker): 112 distinct holes used, each exactly once.
- Every column is in 1–29.
- Every rail hole is in `rail_cols` (25 per rail, none at 6/12/18/24).
- Nothing uses BB2's removed top rail.

**ESP32** (stakeholder numbering: column 1 at the end away from the USB, `x = (30 − col) × P`):
- Left header BB1 j15 (EN) … j29 (VIN).
- Right header BB2 a15 (D23) … a29 (3V3).
- Both match the silkscreen order in the brief, in order.
- Header rows are 25.4 mm apart (BB2 origin 21 holes; row a vs BB1 row j at 11).
- The modelled gap between the board bodies is (21 − 16.22 − 1.75) × 2.54 = **7.7 mm**, consistent with H60-01.

| Net | Holes (verified strip by strip) | Result |
|---|---|---|
| 5V | VIN j29 → f29 → BB1 T+29; pH V+ → T+27 | only the pH board on 5V ✓ |
| 3V3 | 3V3 a29 → e29 → BB2 B+29; OLED g3 → B+13; moisture B+17; DHT22 B+20; DS18B20 red B+22; pull-up j25 → B+25 | ✓ |
| GND | GND j28 → f28 → BB1 T−28; GND a28 → e28 → BB2 B−28; **rail link BB1 T−14 ↔ BB2 B−14** (both rail holes exist; the wire arches over the ESP32's antenna end); LEDs B−11/9/8; OLED B−10; moisture B−16; DHT22 B−19; DS18B20 B−21; button a13 → T−13; TDS T−27; pH G T−26/T−25; divider c1 → T−2 | ✓ (half-size rails are not split) |
| LEDs | D18 c21 → c13, 220 Ω d13 → f13, anode h13, cathode h12 → j12 → B−11. D19 c20 → c10 / d10 → f10 / h10 / h9 → j9 → B−9. D23 c15 → c7 / d7 → f7 / h7 / h6 → **j6** → B−8 | electrically ✓, physically ✗ (H60-11) |
| Button | e13/f13/e11/f11 straddle the gap; D27 g24 → h11 (corner f11); a13 (corner e13) → T−13, diagonal | ✓ |
| OLED | j4 GND, j3 VCC, j2 SCL, j1 SDA; g4 → B−10, g3 → B+13, h2 → e16 (D22), h1 → e19 (D21) | ✓ |
| Moisture AOUT | → BB1 g18 (D34) | ✓ |
| TDS | + → g22 (D25), A → g20 (D32) | ✓ |
| DS18B20 | yellow → BB2 c25 (D4); 4.7 kΩ d25 → f25 + j25 → 3V3 rail | ✓ |
| DHT22 | out → BB2 c24 (RX2) | ✓ |
| pH Po | → BB1 a9; 10 k c9 → c5; node col 5 b5 → h19 (D35); 10 k d5 → d1; 10 k c1 → T−2 | 10 k + 20 k ✓, Po never direct ✓ |

**Guide and viewer:**
- The guide §4 "Holes used" table (lines 76–84) and the §2 rail bullet match `wiring.json` entry for entry.
- The viewer's step 0–7 "Here:" texts match as well.
- The optional bare-DHT22 holes (d24 → f24 + j24) are free.

**ESP32 PCB footprint:**
- The antenna end overhangs to about column 12.4.
- In BB1 row j and BB2 row a, columns 13–14 are covered, but nothing is placed there.
- Rows f–i (BB1) and b–e (BB2) stay clear.

**The OLED question** (the Lead asked whether the OLED body overlapping BB2's rails is physically plausible):
- **The overlap itself is plausible.** The viewer models a 27.3 × 27.8 mm module with its header centred, the common 0.96" size. It covers x 56.7–84.0 mm, i.e. columns ≈ −3.1 to 7.7, from 2.2 mm before row j to ~14 mm past BB2's front edge. It also overhangs the column-1 end by ~2.6 mm.
- The module sits cantilevered on its 4 pins, about 2.5 mm above the board (header spacer).
- Rail holes 1–5 and 7 underneath it are unused. That is fine.
- **But:**
  - **j6** (red LED cathode jumper) is inside the footprint, 4.2 mm in from its edge.
  - **B−8** (that jumper's rail end) is 0.86 mm outside the edge, so a 2.54 mm Dupont housing overlaps it.
  - The viewer shows this: the red cathode jumper starts under the OLED's corner in map view.
- `sim3d/README.md:61` itself says the OLED "covers part of the 3V3/GND rails around columns 1–9", which includes B−8 and B−9, both used by LED cathodes.
- The OLED's own power jumpers (g4 → B−10, g3 → B+13) pass over the module's header-side corner. That is acceptable if they are arched, but untidy.
- The checker does not model part footprints. I confirmed this with a scratch mutation: a wire into BB2 a14 (under the ESP32's antenna) and one into j5 (under the OLED) both passed, 231/231.

## 2. 400-point dimension sources
| Source (as cited) | Fetched 12 Dec | Result |
|---|---|---|
| SparkFun PRT-12002 | "83.5 x 54.5 x 8.5mm", 30 rows × 10 columns, 2 power buses, interlocking | **confirmed** |
| DigiKey BB400 | **"3.30" L x 2.10" W (83.8mm x 53.3mm)"** | **cited as 84.0 × 54.3 mm: misquoted** (H60-12) |
| Pololu #351 | "3.2" x 2.1"" (81.3 × 53.3 mm), tabs and slots, discontinued | width confirms 53.3 mm |
| Mouser BB400 datasheet | the URL returns an HTML page to a script | not verifiable here |

**Consequence:**
- Half-size boards come in 53.3 mm or 54.5 mm widths. With the terminal area centred, butting two boards with rails attached gives **9.98–10.46 holes**.
- So the "rails attached cannot work" step (sim3d README :51, `wiring.json` why[2]) is established only for 54.5 mm boards. For 53.3 mm boards it may fit exactly.
- This does not break the chosen method: strip removed, gap set by the ESP32, which works for either width.
- It does make the fallback statement "no two-board arrangement reaches exactly 10 holes" (README :56) unproven.
- The checker hard-codes a width of 54.2–54.7 mm (line 193).

## 3. Each H60 fix
| ID | Status | Evidence |
|---|---|---|
| H60-01 | **closed** | Guide §2 step 1–3: "Do not push the boards together", gap ≈ 7–8 mm, "change the gap, not the columns". Step 0 `if_wrong` rewritten; `layout_decision.summary` and README :45/:52 consistent. The model gap is 7.7 mm, and the new checker gap check (6–9 mm) caught my "butted" mutation. |
| H60-02 | **closed** | Guide §2 step 0 "count 10 holes; 9 or 11 → stop"; viewer step 0; README :40 says "derived, not from a datasheet"; the 9.5-unit remark is replaced with 9.61. |
| H60-03 | **closed → H60-12** | The 404 link is replaced with BB400, SparkFun and Pololu sources. The DigiKey figure is misquoted (see §2). |
| H60-04 | **closed (residual H60-13)** | W-00 `raw` sweep added; the mV column is authoritative; W-14 reworked. |
| H60-05 | **closed as docs-only (D61: firmware frozen)** | Guide :66, Wokwi W-18 and `02_hardware/README.md:82` say TDS mV in `raw` is ~0; read TDS from `[read]`. |
| H60-06 | **closed** | Re-computed: pot 629 → pin 2.0290 V → PO 3.0435 V → pH 3.962 → 4.0 WATCH; pot 630 → PO 3.0484 V → pH 3.935 → 3.9 LIME. LIME edge PO > 3.0457 V (pH < 3.95). README :68 and W-15 now match. |
| H60-07 | **closed** | Guide :63 and `wiring.json:1444` say `tds≈120ppm (0.30V)` (formula gives 118.9). |
| H60-08 | **closed** | Boot example `tds=356ppm (0.968V)`; "WiFi may connect only on the 2nd cycle". |
| H60-09 | **closed** | No stale tooltip after step changes; step `view` values now `board`/`cam`/`demo` and applied; USB label visible; `favicon.ico` no longer requested (server log: only `/`, `app.js`, vendor files, `wiring.json`). |
| H60-10 | **closed** | 30-column boards, `rail_cols` 25 per rail, maximum column used 29. BOM item 10 says "400-point half-size, 30 columns, 2 / 2". No "830" is left in `02_hardware/` (outside the vendor bundle). |

**Libraries:** `Adafruit BusIO` added to `libraries.txt` and to the guide §1 table ("needed by Adafruit GFX Library", with an "Install all" note). The name matches the Library Manager. ✓

## 4. Wokwi README maths (W-00 / W-14 / W-15 / W-18)
- **W-00:** sound. It makes the measured mV the reference, so it no longer matters whether Wokwi's ADC is linear.
- **W-14:**
  - potPh → 0 gives null either way: 0 mV → PO < 0.2 V, and even with an ADC offset of ~140 mV → PO 0.21 V → pH ≈ 19.8 > 14 → NAN.
  - potTds → max gives null either way (> 2.6 V even with a ~3.1 V cap).
  - potMoist "to whichever end gave < 100 mV or > 3250 mV" is right. The fallback "if neither, pull its SIG wire" probably does not help, because an unconnected ADC pin in Wokwi will read like pot 0 → H60-13.
- **W-15:** correct (see H60-06 above).
- **W-18:** correct, and matches the firmware: `raw` reads PIN_TDS while PIN_TDS_PWR is LOW.
- **Other rows, re-checked:** moisture 2350/1600 mV edges (pots 728.5/496), pH 4.2/6.5 edges (PO 3.001/2.589 V), and TDS 0.3/1.0/2.3/2.6 V → 119/367/1121/1422 ppm. All ✓ against INTERFACES §4.

## 5. Checker
`python3 02_hardware/sim3d/check_consistency.py` → **229/229 passed**, exit 0. New checks: column range, 30 columns, 25 rail holes, body 54.2–54.7 × 83–84.5 mm, gap 6–9 mm.

**Mutation test** on a scratch copy (`mut2/`, outside the repo); exit 1 on every mutation:

| # | Mutation | Detected by |
|---|---|---|
| M1 | SDA wire to **BB2 e31** | "every hole exists (400-point model)" + I2C SDA mismatch |
| M2 | red LED cathode at **h31** | hole check + LED check |
| M3 | GND link to rail column 30 (no rail hole) | hole check + GND net split (6+ FAIL) |
| M4 | wire into removed BB2 top rail | hole check + GND split |
| M5 | D34 ⇄ D35 header holes | header pitch + PIN_MOIST/PIN_PH |
| M6 | Po straight onto the D35 strip | SAFETY Po + net short |
| M7 | moisture VCC on 5V rail | SAFETY moisture on 3V3 |
| M8 | 5V rail jumpered to 3V3 rail | SAFETY 5V/3V3 separate + consumers |
| M9 | SDA jumper into an LED strip hole (c13) | double-used hole + net short + SDA |
| M10 | two wires in j12 | double-used hole |
| M11 | green LED reversed | LED polarity |
| M12 | rail link to 3V3 instead of GND | net short + GND split |
| M13 | BB2 butted (origin 2 holes closer) | 25.4 mm header check + H60-01 gap check |
| M14 | diagram LED G/A swapped | PIN_LED_G/A |
| M15 | firmware PIN_DHT = 17 | PIN_DHT + unused GPIO |
| M16 | diagram `dht:DATA` | PIN_DHT net empty |
| M17 | pull-up lower end off the 3V3 strip | r_pu on 3V3 |
| — | wire into BB2 a14 (under ESP32 antenna) and j5 (under OLED) | **not detected** (231/231): no footprint keep-out, see H60-11 |

## 6. Viewer (localhost only, one tab, D53)
- Served on 127.0.0.1:8765 and opened in one new tab; tab closed and server stopped afterwards.
- A tab on `localhost:8000` already in the group belongs to another session and was left alone.
- **Steps 0–9:** all walked. Programmatic sweep: no `error` events, no console messages, and the only resource host was `localhost:8765`. Screenshots taken of 0, 2 (map), 5, 7, 8 and 9.
- **Step 0:** shows the two half boards with a visible gap, the removed strip lying aside, and "col 1 this end" labels.
- **Hover:** `ESP32 pin D34 = GPIO34 · hole BB1-j18 / Connected: Moisture v1.2 AOUT` ✓.
- **Step 2 map view:** the OLED body covers BB2's rails at the column-1 end, and the red-LED cathode jumper starts under it (H60-11).

## 7. Doc leftovers
- `00_lead/SPEC.md` and `00_lead/briefs/hardware.md` were fixed in `d392d1f`.
- **Still "NodeMCU", for the Lead:**
  - `components.md:3`
  - `04_technical/TECHNICAL_SUMMARY.md:140`
  - `01_research/05_hardware_notes.md:10, 48`
- `00_lead/briefs/hardware_sim.md:23` still says "a standard 830-point breadboard". It is a historical brief, superseded by D61.
- Inside `02_hardware/`, the only hit is the deliberate `soil_node.ino:2` comment.

## New defects (Pass 2)
| ID | Sev | File:line | Issue / evidence | Suggested fix | Owner | Status |
|---|---|---|---|---|---|---|
| H60-11 | **major** | `sim3d/wiring.json:1115–1116` (w11 `BB2:j6 → BB2:B-:8`); guide `06_assembly_guide_beginner.md:77`; `sim3d/README.md:61`; `check_consistency.py` (no footprint check) | The red LED cathode jumper hole **j6** lies under the OLED module: the OLED spans x 56.7–84.0 mm (≈ cols ≤ 7.7), j6 is at x 61.0 mm, and the body starts 2.2 mm before row j. Its rail hole **B−8** is 0.86 mm from the OLED edge, so a Dupont housing collides. The module sits ~2.5 mm above the board, so a jumper cannot pass under it. The OLED and this jumper cannot both be fitted as the hole table says. The README's own note ("covers … rails around columns 1–9") admits the overlap. The OLED power jumpers (g4 → B−10, g3 → B+13) also cross the module's header corner. | Keep every hole used in BB2 row j and the B−/B+ rails at **column ≥ 9** (≥ 10 for comfort). Examples: move the red LED group so its cathode is not in column ≤ 8, e.g. red cathode from g6 to a free B− hole (13/15/17); or shift the three LED groups up one column pair; or put the OLED on F-F/F-M jumpers. Add a footprint keep-out check (ESP32 PCB, OLED body) to `check_consistency.py`. Then re-run the guide §4 table and the viewer. | Hardware | open |
| H60-12 | minor | `sim3d/README.md:38, 51, 56, 65`; `sim3d/wiring.json` `sources.breadboard`, `layout_decision.why[2]`; `check_consistency.py:193` | DigiKey's BB400 page says **83.8 × 53.3 mm**, not 84.0 × 54.3 as cited; Pololu #351 is also 2.1" = 53.3 mm. On 53.3 mm boards, butting two boards with rails attached gives ≈ 9.98 holes, i.e. the ESP32 may fit **without** removing a strip. "Rails attached do not work" and the fallback "no two-board arrangement reaches exactly 10 holes" are unproven for those boards. The chosen method still works for both widths. | Correct the quote. Change why[2]/README :51 to "54.5 mm boards: 10.5 holes, no; 53.3 mm boards: ≈ 10, may fit — try it first if your strip won't come off". Widen the checker's width check to 53.2–54.7 mm. | Hardware | open |
| H60-13 | minor | `wokwi/README.md:96` (W-14) | "if neither [end gives < 100 / > 3250 mV], pull its SIG wire": an unconnected ADC pin in Wokwi most likely reads the same as pot 0, so this does not create a null moisture reading. | Replace with: "if neither end gives a null band, NO DATA cannot be shown in Wokwi; check potPh/potTds nulls here and NO DATA on hardware (B-11)". | Hardware | open |
| H60-14 | minor | `06_assembly_guide_beginner.md:84–85` | No blank line between the "Holes used" table and the next paragraph, so GitHub-flavoured Markdown renders "The exact hole for every wire…" as an extra table row. | Insert a blank line after line 84. | Hardware | open |

**Pass 2 totals:**
- **Open:** H60-11 (major), H60-12, H60-13, H60-14 (minor).
- **Closed:** H60-01…10 (H60-05 docs-only per D61).

## Stakeholder physical checks (update)
1. Count 10 holes between the header rows (unchanged).
2. Measure your half boards' width.
   - **≈ 53 mm:** try two boards butted with rails attached first. If the right header drops into BB2 row a, keep all four rails.
   - **≈ 54.5 mm** (or if that doesn't fit): use the strip-off + gap method.
3. **Don't wire the red LED cathode at j6 / B−8 until H60-11 is fixed.** Seat the OLED first and check which rail holes stay reachable.
4. Items 4–8 from Pass 1 still apply: module labels, button seating, B-01 before Po, Wokwi W-00, BusIO (now in `libraries.txt`).

---

# Pass 3 (D94, 14 Dec 2026): H60 fix re-check, D-13…D-18 static re-check, D89 alignment
Static only (no hardware, no ESP32 core on this machine, D43). Repo at `d61708e`; `02_hardware` fixes in `1a96a39` (H60-11…14) and `345ec07` (D-13…D-18, firmware 0.2.6); demo plan `e1dab96`.

## Verdict
**Pass with 1 minor.** H60-11 (major) is **closed**; H60-12, -13, -14 are closed. D-13, D-14, D-15 (docs), D-16 (Software), D-17 and D-18 are closed statically; the hardware confirmations ride on B-17, B-18 and B-19. New: **H60-15 (minor)**, the 3D viewer's demo table still shows the pre-D89 set.

## 1. H60-11 footprint keep-out
- `python3 02_hardware/sim3d/check_consistency.py -v` → **233/233 checks passed**, including
  `[PASS] layout (H60-11): body outlines defined for the ESP32, OLED and button` and
  `[PASS] layout (H60-11): no hole used under an on-board part's body (ESP32 incl. antenna end, OLED, button); wire ends ≥ 0.4 hole clear (ok)`.
- `wiring.json` w11 is now `BB2:g6 → BB2:B-:13` ("clear of the OLED"); guide `06_assembly_guide_beginner.md:77` says **g6 → rail 13** and that row j / rail holes at columns 1–8 are under the OLED; `sim3d/README.md:61` matches.
- **Mutation (scratch copy of `sim3d/`, `wokwi/`, `firmware/` outside the repo):** w11 put back to `BB2:j6 → BB2:B-:8` → `[FAIL] layout (H60-11) … (BB2:j6 (w11) under/at oled; BB2:B-:8 (w11) under/at oled)`, 232/233. The check catches the original defect. **H60-11 closed.**
- Viewer not re-opened in a browser this run (static only); the build log also notes the viewer was not visually re-checked after `1a96a39`.

## 2. H60-12…14
| ID | Evidence | Status |
|---|---|---|
| H60-12 | `sim3d/README.md:37,50,65` cite BB400 83.8 × 53.3 mm and give the width-dependent butt fit (53.3 mm → 9.98 holes, may fit; 54.5 mm → no); guide :32 asks the stakeholder to measure and dry-fit first | closed |
| H60-13 | `wokwi/README.md:96` (W-14) now says an unconnected ADC pin reads like pot 0, and falls back to checking NO DATA on hardware (B-11) | closed |
| H60-14 | guide: blank line after the "Holes used" table before "The exact hole …" | closed |

## 3. D-13…D-18 (Pass 2 defects) re-checked statically
| ID | Evidence | Status |
|---|---|---|
| D-13 | `soil_node.ino:292-293` `isRejected()` = 400/413/422 only; 401/403/404/408/429/5xx/transport keep the reading buffered (`:386-388`, `:400-405`). A stopped Azure app (403) no longer drops readings | closed (static); hardware: B-18 with the cloud stopped |
| D-14 | `soil_node.ino:305` tags CLOUD/LAN by `https://` vs `http://`, not by slot | closed (static); hardware: B-17 |
| D-15 | `04_calibration.md` §3 (REFERENCE from pot leachate, pH 4.2–6.5; PLAIN pH not below 4.0, checked at 15 s); `05_demo_plan.md` §6 pH checks 1–2 | closed (docs); hardware: B-19 |
| D-16 | `03_software/src/app/main.py:334-335`: `/latest` = newest `captured_at`, non-buffered row (INTERFACES v0.2.6) | closed (static, Software); INT-33 not re-run here |
| D-17 | guide §3.1 (`:46-53`) Verify first, expected `Sketch uses …` line, warnings vs `error:`; compile-error table in §6 (`:127-133`). The stakeholder's first compile succeeded (D64) | closed |
| D-18 | `soil_node.ino:3,32` and `cam_node.ino:3,21` say 0.2.6 | closed |

Nit (not a defect, no owner action needed): `soil_node.ino:328` comment still says `age_s` is "0 for fresh readings"; INTERFACES v0.2.6 defines it as seconds since capture and the code sends that.

## 4. D89 alignment
- `05_demo_plan.md` (e1dab96) matches `06_presentation/SCRIPT.md` scene 8: beat times 0:00/0:25/0:50/1:05/1:20/1:45/2:00/2:30, PLAIN cup only, D1 held-out print, cut rules 8:35 / 9:15, no video fallback (D48), Azure primary / laptop backup / phone hotspot. SCRIPT's third cut rule (past 9:50 at the cascade, don't run the detector) is operator-only and not needed in the hardware plan.
- `02_system_design.md:159`, `03_bom.md:40`, `04_calibration.md` §3 mark NUTRIENT as rehearsal only.
- TEST_PLAN updated: B-09 → rehearsal, new B-19 (on-stage PLAIN), G-01, G-02, G-07, G-08.

## New defect
| ID | Sev | File:line | Issue / evidence | Suggested fix | Owner | Status |
|---|---|---|---|---|---|---|
| H60-15 | minor | `sim3d/wiring.json:1523` (demo note "cups REFERENCE / PLAIN / NUTRIENT … ESP32-CAM 25–30 cm above the A5 FFB print"), `:1600` (NUTRIENT cup part); `sim3d/app.js:499` (NUTRIENT tooltip), `:523-524` ("25–30 cm" label and tooltip) | The viewer's demo-table step still shows the pre-D89 stage set: a NUTRIENT cup on the table and a 25–30 cm print height, while `05_demo_plan.md` §6/§7 has REFERENCE / PLAIN / RINSE only and "about 30 cm; 25–40 cm works". The remote-viewing copy published under D91 carries the same text. Cosmetic: does not affect wiring or the checker | Drop the NUTRIENT cup from the stage table (or label it "rehearsal only"), change the label to "≈ 30 cm (25–40 cm)" and "D1 test print"; republish the D91 copy if it should follow | Hardware | **closed**: fixed in `dbb486a`; re-check below |

## Totals after Pass 3
- **Open:** none. (H60-15 was closed by `dbb486a`; see the re-check below.)
- **Closed:** H60-01…14; D-13…D-18 (static; hardware confirmations in B-17/B-18/B-19).

## H60-15 re-check (14 Dec 2026, static)
Commit `dbb486a` changes 2 files (`sim3d/app.js`, `sim3d/wiring.json`):
- `wiring.json`: the step 9 note now reads "cups REFERENCE / PLAIN (+ rinse) … (NUTRIENT cup is rehearsal only, D89) → ESP32-CAM ≈ 30 cm (25–40 cm) above the A5 D1 test print". The NUTRIENT cup entry is removed from the stage cups.
- `app.js:499`: the NUTRIENT tooltip says "rehearsal only". It is not reached, because that cup is no longer in the scene.
- `app.js:523-524`: the print tooltip and label say "≈ 30 cm (25–40 cm)" and "D1 test print".

Results:
- `check_consistency.py -v`: **233/233** checks pass.
- `node --check app.js`: OK.
- `wiring.json` parses as JSON.
- Remaining NUTRIENT mentions are only the step 6 TDS note (`wiring.json:1478`) and colour/tooltip branches that are no longer used. Both are fine.
- Nit, no action needed: the texture drawn on the print still says "A5 FFB print (ripe)".

The Lead has republished the D91 copy. **H60-15 closed.**
