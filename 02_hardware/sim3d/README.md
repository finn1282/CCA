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
| Hover or click a wire, pin or part | e.g. `DS18B20 yellow → hole BB2-h53 → GPIO4 (D4)`. Click copies it to "Selected" in the panel |
| **Labels** (L) | Show or hide the text labels |
| **Map view** (M) | Top-down "breadboard map" camera (rows a–j and columns 1–63 readable) |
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
- **Pitch 2.54 mm.** Standard **830-point** breadboard: 63 columns × rows a–j (630 tie points) + 4 power rails (2 × 100 tie points), 165.1 × 54.6 mm (BusBoard Prototype Systems, n.d.; DigiKey, 2026). Rail holes are drawn in groups of 5. Exact rail offsets vary by maker.
- **ESP32 DevKit V1, 30 pins, 15 per side**, ≈ 51.45 × 28.33 mm (espboards.dev, 2026). A measured board was 28.2 × 51.8 mm (Fritzing forum, 2018).
- **Header row spacing = 25.4 mm (10 holes).** Wokwi's DevKit V1 model is 28.2 mm wide in a 107-unit viewBox, with the headers at x = 5 and 101.3 units: 96.3 × 28.2 / 107 = 25.4 mm. The pin pitch is 9.5 units = 2.5 mm (Wokwi, 2026). This matches the 1.0 in row pitch of the Espressif-style DevKit footprint. **Check it on your board with a ruler: count the holes between the two header rows once the board is lightly placed (10 holes).**
- Pin labels and order: the stakeholder's photo of the actual board, 12 Dec (`00_lead/briefs/hardware_sim.md`).
- Module pin orders: pH board To/Do/Po/G/G/V+ (Eisele, 2026 [RAW-PH]). TDS +/−/A [DFR-SEN0244]. Moisture v1.2 AOUT/VCC/GND [DFR-SEN0193]. OLED GND/VCC/SCL/SDA is the common order, but **check your module**. DHT22 module + / out / − is shown; check your module's print.

## Breadboard layout decision — two breadboards
**Recommended:** two 830-point boards. Slide off **BB2's top power-rail strip**, push BB2 against BB1, then fit the ESP32 with the USB pointing left: left header (EN … VIN) in **BB1 row j, columns 2–16**, right header (D23 … 3V3) in **BB2 row a, columns 2–16**.

Why:
1. The header rows are 10 holes apart, and the board (28.2–28.3 mm) covers 11 holes.
2. **One breadboard does not work.** Rows sit at hole offsets a0 b1 c2 d3 e4 | f7 g8 h9 i10 j11, so only a+i or b+j are 10 apart. With a+i, the left header has **0** free holes (b–e are under the PCB) and the right header has 1 (j). With b+j it is 1 and 0. One header always ends up with no free hole, and both headers carry signals: 7 used pins on the left (VIN, GND, D25, D27, D32, D34, D35) and 9 on the right (3V3, GND, D4, RX2, D18, D19, D21, D22, D23).
3. **Two boards with rails attached do not work either.** On a 54.6 mm board the 11-hole terminal area leaves (21.5 − 11) / 2 = 5.25 holes to each edge, so BB1 j → BB2 a is 10.5 holes (26.7 mm). That is 1.3 mm too far for the pins.
4. **Removing BB2's top rail strip** lets BB2's row a sit exactly 10 holes from BB1 row j, with a small air gap. Stick both boards to a tray or cardboard. Every pin then has **4 free holes**: BB1 rows f–i for the left header and BB2 rows b–e for the right. BB1's bottom rails end up under the ESP32 and stay unused.

Rails: BB1 top red = **5V (VIN)** for the pH board only. BB2 bottom red = **3V3** for the OLED, moisture, DS18B20 and DHT22. Both blue rails = GND, linked at column 61. If your rails have a break in the middle (the red/blue line is interrupted), bridge it.

**Fallback** if the rail strip is not removable: leave the ESP32 off the breadboard and put female-to-male jumpers (BOM item 11) on each used header pin, or use a third breadboard with its rail strip removed. The stakeholder has 2–3 boards.

## Assumptions / open points
- Rail-strip removal applies to the common MB-102-style 830 boards (dovetailed strips). Check yours before the build.
- Off-board module positions on the table are illustrative. Real jumper lengths (20 cm F-M) may need extension leads for the moisture probe in the pot.
- The ESP32-CAM model shows the header labels from the photo. Its geometry is simplified (no breadboard wiring is needed).

## References
- BusBoard Prototype Systems (n.d.) *BB830 solderless breadboard datasheet*. Available at: https://ci.mines-stetienne.fr/m-info/iot/docs/Breadboard-BB830.pdf (Accessed: 12 December 2026).
- DigiKey (2026) *BusBoard BB830 — Solderless Breadboard Terminal Strip 6.50" × 2.20" (165.1 mm × 54.6 mm)*. Available at: https://www.digikey.co.uk/product-detail/en/busboard-prototype-systems/BB830/19200392 (Accessed: 12 December 2026).
- espboards.dev (2026) *DOIT ESP32 DEVKIT V1*. Available at: https://www.espboards.dev/esp32/esp32doit-devkit-v1/ (Accessed: 12 December 2026).
- Fritzing forum (2018) *Doit esp32 devkit v1* (measured 28.2 × 51.8 mm). Available at: https://forum.fritzing.org/t/doit-esp32-devkit-v1/6158 (Accessed: 12 December 2026).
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

221/221 checks passed — all consistent
```
All 221 checks pass (`-v` lists each one). Mutation test: moving the moisture wire to the D35 strip, putting its VCC on 5V, and renaming two Wokwi pins produced 8 FAILs as expected.
