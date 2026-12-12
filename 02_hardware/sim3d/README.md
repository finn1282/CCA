# sim3d — 3D assembly viewer (D60)

> Owner: Hardware. A browser 3D model of the SawitSense soil node (30-pin ESP32 DevKit V1 on two breadboards),
> the ESP32-CAM on its MB base, and the demo table. It works **offline**: Three.js r170 is vendored in `vendor/`
> (MIT licence, about 0.7 MB) and nothing loads from a CDN.

## Run it
```
cd 02_hardware/sim3d
python3 -m http.server 8000
```
Open **http://localhost:8000/** in Chrome, Edge or Firefox. It must be served over http: opening `index.html` as a `file://` page cannot load `wiring.json`. Stop the server with Ctrl+C.

| Control | Action |
|---|---|
| ◀ / ▶ or ← / → | Previous / next step (Step 0 setup, guide §4 steps 1–7, Step 8 camera, Step 9 demo table) |
| Drag / right-drag / wheel | Orbit / pan / zoom |
| Hover or click a wire, pin or part | e.g. `DS18B20 yellow → hole BB2-c25 → GPIO4 (D4)`. Click copies it to "Selected" in the panel |
| **Labels** (L) | Show or hide the text labels |
| **Map view** (M) | Top-down "breadboard map" camera (rows a–j and columns 1–30 readable) |
| **Show all** (A) | Every wire and part at once, in the demo pose |
| **Reset view** (R) | Re-frame the current step |

Each step shows only the wires placed so far. The new ones pulse. The panel shows the guide's instruction, **Expected Serial**, "If wrong", safety callouts and the parts list.

## Files
| File | What it is |
|---|---|
| `wiring.json` | **Single source of truth**: breadboard hole model, parts with pin → hole maps (or 3D pin offsets for off-board modules), all 35 wires (from/to, colour, net, label, step), the 10 steps, demo-table scene, sources and the layout decision |
| `index.html`, `app.js` | Viewer. It renders `wiring.json`, computes connectivity (strips, rails, wires) and builds hover text from that, so labels cannot drift from the wiring |
| `check_consistency.py` | Stdlib checker: `wiring.json` ⇔ `../wokwi/diagram.json` ⇔ `const int PIN_*` in `soil_node.ino`, and every GPIO exists on the 30-pin board |
| `vendor/three.module.min.js`, `vendor/OrbitControls.js`, `vendor/THREE_LICENSE.txt` | Three.js r170 (three@0.170.0 from npm), unmodified |

To change the wiring, edit `wiring.json`, then run `python3 check_consistency.py` (exit 0 = consistent).

## Geometry and sources
- **Pitch 2.54 mm.** Half-size **400-point** breadboard: 30 columns × rows a–j (300 tie points) + 4 power rails on two 50-point distribution strips; sizes vary by maker: BusBoard BB400 83.8 × 53.3 mm (3.30 × 2.10 in; DigiKey, 2026), Pololu #351 3.2 × 2.1 in ≈ 81.3 × 53.3 mm (Pololu, 2026), SparkFun PRT-12002 83.5 × 54.5 × 8.5 mm (SparkFun, 2026); see also the BB400 datasheet (BusBoard Prototype Systems, n.d.). Boards interlock with tabs/slots on their sides (Pololu, 2026; SparkFun, 2026). The model uses 84.0 × 54.46 mm and 25 rail holes per rail in groups of 5; exact rail offsets vary by maker.
- **Column numbering = the stakeholder's boards.** Their printed numbers run the opposite way to a "column 1 on the left" drawing, so the viewer puts **column 1 at the right-hand end** (the end away from the ESP32's USB socket) and prints the numbers that way; row letters run **a → j from the back of each board towards the audience** (printed at both ends, and "rows a→j ↓" on each board's centre gap). Every hole in `wiring.json`, the tooltips, this README and the guide uses this numbering. With 15 pins per header, the headers occupy **columns 29–15** (VIN/3V3 at 29, EN/D23 at 15); the stakeholder's "29→17" note can only be 29→15, since 15 pins need 15 columns. If a board is numbered the other way, use the hole *positions* in the viewer, not the numbers.
- **ESP32 DevKit V1, 30 pins, 15 per side**, ≈ 51.45 × 28.33 mm (espboards.dev, 2026). A measured board was 28.2 × 51.8 mm (Fritzing forum, 2018).
- **Header row spacing = 25.4 mm (10 hole-steps) — derived, not from a datasheet.** Wokwi's DevKit V1 drawing is 28.2 mm wide in a 107-unit viewBox with the headers at x = 5 and 101.3 units: 96.3 × 28.2 / 107 = 25.4 mm, consistent with a 28.2–28.3 mm board leaving ≈ 1.4 mm edges (Wokwi, 2026). The drawing is not to scale along the headers (pin spacing ≈ 9.61 units on average at 0.269 mm/unit vertically), so it is used only for the across-board distance. **Check it on your board (ESP32 laid lightly on one breadboard): the two pin rows are 10 hole-steps apart: counting the holes both pins sit in, that's 11 holes (9 empty holes between). 10 or 12 counted that way means stop and tell Hardware.**
- Pin labels and order: the stakeholder's photo of the actual board, 12 Dec (`00_lead/briefs/hardware_sim.md`).
- Module pin orders: pH board To/Do/Po/G/G/V+ (Eisele, 2026 [RAW-PH]). TDS +/−/A [DFR-SEN0244]. Moisture v1.2 AOUT/VCC/GND [DFR-SEN0193]. OLED GND/VCC/SCL/SDA is the common order, but **check your module**. DHT22 module + / out / − is shown; check your module's print.

## Breadboard layout decision — two 400-point boards with a gap
**Recommended:** slide off **BB2's top power-rail strip** (the stakeholder confirmed their strips come off). **Do not butt the boards together.** Place BB2 below BB1 with the column numbers lined up, press the ESP32's left header (VIN … EN) lightly into **BB1 row j, columns 29–15** with the USB socket pointing off the board past column 30, slide BB2 until its **row a, columns 29–15** sits under the right header (3V3 … D23), press both headers in, then tape both boards to a tray or card. The ESP32's own pins set the ≈ 7–8 mm (≈ 3-hole) gap. If the right header does not meet row a, **adjust the gap, not the columns**.

Why:
1. The header rows are 10 hole-steps apart (derived above), and the board (28.2–28.3 mm) covers 11 holes.
2. **One breadboard does not work.** Rows sit at hole offsets a0 b1 c2 d3 e4 | f7 g8 h9 i10 j11, so only a+i or b+j are 10 apart. With a+i the left header has **0** free holes (b–e are under the PCB) and the right header 1 (j); with b+j it is 1 and 0. One header always has no free hole, and both headers carry signals: 7 used pins on the left (VIN, GND, D25, D27, D32, D34, D35) and 9 on the right (3V3, GND, D4, RX2, D18, D19, D21, D22, D23).
3. **Two boards with rails attached, butted: depends on the width.** With the 11-hole terminal area centred, BB1 j → BB2 a = width / 2.54 − 11 holes: **54.5 mm boards → 10.46 holes** (≈ 1.2 mm too far, does not fit); **53.3 mm boards → 9.98 holes** (may fit). So measure the width / dry-fit first; if the right header drops into BB2 row a with all rails on, keep them. The strip-off + gap method below stays the default because it works for both widths.
4. **Removing BB2's top rail strip and butting the boards is too close** (≤ 7.5 holes; the strip is ≥ 3 holes wide). Hence the gap set by the ESP32 itself. Every ESP32 pin then has **4 free holes**: BB1 rows f–i (left header) and BB2 rows b–e (right header). At most 2 of them are used on any pin (D4: probe lead + pull-up). BB1's bottom rails sit under the ESP32 and stay unused.
5. **Space:** the headers take columns 29–15, leaving **columns 14–1** on each board. On-board: OLED (BB2 j4–j1), three LEDs + 220 Ω (BB2 columns 13–6), button (BB1 columns 13–11), pH divider (BB1 columns 9–1), DS18B20 4.7 kΩ pull-up (BB2 column 25, d→f). **Off-board on female-to-male jumpers** into the ESP32's strips or the rails: moisture sensor, pH board, TDS board, DHT22 module, DS18B20 probe leads. A bare 4-pin DHT22 would add a 10 kΩ at BB2 d24→f24 plus a jumper j24 → 3V3 rail.

Rails: BB1 top red = **5V (VIN, f29)** for the pH board only. BB2 bottom red = **3V3 (e29)** for the OLED, moisture, DS18B20 and DHT22. Both blue rails = GND (f28 / e28), linked by one wire at column 14. If your rails have a break in the middle (the red/blue line is interrupted), bridge it.

**Fallback** (if no strip comes off and a butted dry fit does not reach row a, i.e. 54.5 mm boards): keep the ESP32 off the breadboards and push female-to-male jumpers (BOM item 11) onto the 16 used header pins; the two boards carry only components and rails.

## Assumptions / open points
- Off-board module positions on the table are illustrative. Real jumper lengths (20 cm F-M) may need extension leads for the moisture probe in the pot.
- The ESP32-CAM model shows the header labels from the photo. Its geometry is simplified (no breadboard wiring is needed).
- The OLED module (27.3 × 27.8 mm, ≈ 2.5 mm above the board) overhangs BB2's front edge and covers row j and both BB2 rails up to column ≈ 7.7. Every BB2 row-j and rail hole used is at column ≥ 9; the red LED's cathode jumper starts at **g6** and goes to GND rail hole **13** (H60-11). `check_consistency.py` enforces this with body outlines (`footprint`) for the ESP32 (incl. the antenna end, columns ≈ 12.4–15), the OLED and the button: no other leg inside an outline and no jumper end within 0.4 hole (1 mm, Dupont housing).

## References
- BusBoard Prototype Systems (n.d.) *BB400 solderless breadboard datasheet*. Available at: https://www.mouser.com/datasheet/2/58/BPS-DAT-(BB400)-Datasheet-932623.pdf (Accessed: 12 December 2026).
- DigiKey (2026) *BusBoard BB400 solderless breadboard, 3.30 × 2.10 in (83.8 × 53.3 mm)*. Available at: https://www.digikey.ca/en/products/detail/busboard-prototype-systems/BB400/19200389 (Accessed: 12 December 2026).
- espboards.dev (2026) *DOIT ESP32 DEVKIT V1*. Available at: https://www.espboards.dev/esp32/esp32doit-devkit-v1/ (Accessed: 12 December 2026).
- Fritzing forum (2018) *Doit esp32 devkit v1* (measured 28.2 × 51.8 mm). Available at: https://forum.fritzing.org/t/doit-esp32-devkit-v1/6158 (Accessed: 12 December 2026).
- Pololu (2026) *400-point breadboard (#351), 3.2 × 2.1 in, tabs and slots (discontinued)*. Available at: https://www.pololu.com/product/351 (Accessed: 12 December 2026).
- SparkFun (2026) *Breadboard — self-adhesive (white), PRT-12002*. Available at: https://www.sparkfun.com/products/12002 (Accessed: 12 December 2026).
- Wokwi (2026) *wokwi-elements: esp32-devkit-v1-element.ts*. Available at: https://github.com/wokwi/wokwi-elements/blob/main/src/esp32-devkit-v1-element.ts (Accessed: 12 December 2026).
- [RAW-PH], [DFR-SEN0244], [DFR-SEN0193], [ESP32-DS], [ESPFAQ] — see `01_research/sources.md`.

## Checker output (last run 12 Dec 2026)
```
$ python3 02_hardware/sim3d/check_consistency.py
SawitSense consistency check — 02_hardware/sim3d/wiring.json | 02_hardware/wokwi/diagram.json | 02_hardware/firmware/soil_node/soil_node.ino

signal       firmware  wiring.json  diagram.json
PIN_MOIST      GPIO34  [34]         [34]        
PIN_PH         GPIO35  [35]         [35]        
PIN_TDS        GPIO32  [32]         [32]        
PIN_TDS_PWR    GPIO25  [25]         [25]        
PIN_DS18        GPIO4  [4]          [4]         
PIN_DHT        GPIO16  [16]         [16]        
PIN_LED_G      GPIO18  [18]         [18]        
PIN_LED_A      GPIO19  [19]         [19]        
PIN_LED_R      GPIO23  [23]         [23]        
PIN_BTN        GPIO27  [27]         [27]        
I2C SDA        GPIO21  [21]         [21]        
I2C SCL        GPIO22  [22]         [22]        
PIN_LED_NET     GPIO2  [2]          [2]         


233/233 checks passed — all consistent
```
All 233 checks pass (incl. column range 1–30, 25 rail holes, board 84.0 × 54.46 mm model within the 53.3–54.5 mm makers' range, modelled 7–8 mm gap, footprint keep-out) (`-v` lists each one). Mutation tests: moving the moisture wire to the D35 strip, putting its VCC on 5V and renaming two Wokwi pins gave 8 FAILs; for the footprint check, putting the red-LED cathode jumper back at j6 → B−8 (and B−8 alone), moving the GND-link jumper end to BB1 j14 (under the ESP32 antenna end) and a jumper end at BB1 e12 (next to the button body) each FAIL the H60-11 check.
