# Brief — Hardware member: 3D assembly viewer + Wokwi firmware simulation (D60)

You are the **Hardware member** of the SawitSense project. Read first: `00_lead/SPEC.md`, `00_lead/DECISIONS.md` (esp. D26, D31, D43, D53, D60), `00_lead/INTERFACES.md`, `02_hardware/README.md`, `02_system_design.md`, `05_demo_plan.md`, `06_assembly_guide_beginner.md`, `firmware/soil_node/soil_node.ino`, `firmware/cam_node/cam_node.ino`. Follow the working rules in `00_lead/PROJECT_PLAN.md` (write only in `02_hardware/`, commit + push after each file, cite sources, no secrets).

## Stakeholder's actual boards (from their photos, 12 Dec, read by the Lead)
**Soil node = 30-pin "ESP32 DevKit V1" (DOIT-style, CP2102, micro-USB, EN + BOOT buttons), 15 pins per side.** With the USB port at the bottom, antenna at the top, components facing up:
- Left column, top→bottom: `EN, VP(36), VN(39), D34, D35, D32, D33, D25, D26, D27, D14, D12, D13, GND, VIN`
- Right column, top→bottom: `D23, D22, TX0(1), RX0(3), D21, D19, D18, D5, TX2(17), RX2(16), D4, D2, D15, GND, 3V3`
- No pin is labelled "5V": **VIN** is the 5 V (USB) pin. GPIO16 = **RX2**, GPIO4 = **D4**.

**Camera = AI-Thinker ESP32-CAM** (microSD slot, OV2640 FPC connector, flash LED = GPIO4) on the **ESP32-CAM-MB USB base**. Header labels, camera face up, SD slot at the top:
- Left, top→bottom: `5V, GND, IO12, IO13, IO15, IO14, IO2, IO4`
- Right, top→bottom: `3V3, IO16, IO0, GND, VCC, U0R, U0T, GND`
It plugs into the MB base and connects to the laptop by USB (D26). No breadboard wiring is needed.

The repo says "38-pin DevKit" in places, which is wrong. Fix those references in `02_system_design.md` §3, `06_assembly_guide_beginner.md` and anywhere else in `02_hardware/`. Add a silkscreen-label column (e.g. `D34`, `RX2`, `VIN`) to the pin map. Firmware GPIO numbers stay the same, so no firmware change is expected; report anything you find that contradicts this.

## Deliverable A — browser 3D assembly viewer: `02_hardware/sim3d/`
- `index.html` + JS. Use **Three.js vendored locally** (three.module.min.js + OrbitControls addon, total under ~1 MB), with no CDN at runtime. It must work offline when served from localhost (`python3 -m http.server`). Write the run steps in a README.
- **Data-driven:** one `wiring.json` holds the parts, the breadboard hole coordinates, every wire (from/to, colour, net, label) and the step list. The viewer renders it.
- **Accurate geometry:**
  - real 2.54 mm pitch;
  - a standard 830-point breadboard with labelled rows a–j and numbered columns, plus power rails;
  - the real 30-pin DevKit V1 footprint (research and cite the pin-row spacing and board width).
  
  Decide honestly how the board fits. It is wide, so it may straddle the centre gap with only one free row on one side, or use two breadboards side by side. Show the layout you recommend and explain why. Use 2–3 breadboards if needed (the stakeholder has 2–3).
- **Every part with correct pin order and labels:**
  - ESP32 DevKit V1 with silkscreen labels;
  - capacitive moisture v1.2 (AOUT/VCC/GND);
  - pH board PH-4502C-style (To/Do/Po/G/G/V+): check against the BOM and the calibration doc;
  - TDS module (+/−/A plus its probe);
  - DS18B20 probe (red/black/yellow) with a 4.7 kΩ pull-up;
  - DHT22 (module or bare, matching the BOM and assembly guide);
  - SSD1306 0.96" I²C OLED (pin order varies: show GND/VCC/SCL/SDA as the common order and flag "check your module");
  - three LEDs with 220 Ω resistors;
  - push button;
  - pH divider (10 kΩ + 2×10 kΩ);
  - power rails (3V3 rail, 5V rail from VIN, GND).
  
  Simplified shapes are fine; pin positions and labels must be exact.
- **Scope = everything:**
  - the soil-node breadboard;
  - the ESP32-CAM on its MB base with a USB lead to the laptop;
  - the demo table layout from `05_demo_plan.md`: potted plant with sensors in the soil, 3 cups REFERENCE / PLAIN / NUTRIENT, tray, power bank, laptop, OLED facing the audience.
- **UX for a beginner:**
  - orbit, zoom and pan;
  - **step-by-step mode** matching assembly guide §4 steps 1–7, then camera, then demo layout; each step shows only the wires so far, highlights the new ones, and shows the instruction text plus "Expected Serial" from the guide;
  - click or hover any wire or pin → "DS18B20 yellow → hole J12 → GPIO4 (D4)";
  - toggle labels, toggle the top-down "breadboard map" camera, and keep a parts list per step;
  - safety callouts from the guide (unplug USB, pH PO never direct to GPIO35, measure PO first, moisture on 3V3 not 5V).
- Plantation theme consistent with `06_presentation` is nice to have, not required.
- Visually check it yourself on localhost per **D53** (one tab, localhost only).

## Deliverable B — Wokwi firmware test: `02_hardware/wokwi/`
- `diagram.json` uses Wokwi's **`wokwi-esp32-devkit-v1`** (30-pin) part, plus:
  - `wokwi-ssd1306`, `wokwi-ds18b20`, `wokwi-dht22`, 3× `wokwi-led` + `wokwi-resistor`, `wokwi-pushbutton`;
  - **3 `wokwi-potentiometer`** standing in for moisture (GPIO34), pH-after-divider (GPIO35) and TDS (GPIO32).
  
  Check part and pin names against Wokwi's docs (docs.wokwi.com).
- `libraries.txt` lists the exact libraries from assembly guide §1. `secrets.h` is the Wokwi version: SSID `Wokwi-GUEST`, empty password, backend URL placeholder. It holds **no real secrets** and must not be confused with the git-ignored real one.
- **Use the real `soil_node.ino` unchanged** (the stakeholder copies it in). If something can't run in Wokwi (e.g. HTTPS to a placeholder, localhost backend), document the expected behaviour. Prefer the firmware falling back to LOCAL mode, which is itself a good test.
- `README.md` gives beginner steps:
  1. open wokwi.com → new ESP32 project;
  2. paste the files;
  3. run.
  
  Then a **test checklist** mapped to the assembly-guide steps and to HW test plan IDs in `07_verification/hardware/` (e.g. boot LED flash, OLED pages, button short/long press, pot sweep → moisture % / pH / TDS → LOCAL-mode LED actions per the INTERFACES §4 thresholds, serial `raw` command).
  
  Mark which tests are only meaningful on real hardware (calibration accuracy, TDS excitation, ESP32-CAM, which Wokwi doesn't support).
- The stakeholder runs Wokwi (account-bound, D31). Don't log in or browse wokwi.com yourself; check `diagram.json` statically against the docs.

## Consistency checker
Write `02_hardware/sim3d/check_consistency.py` (stdlib only). It must assert that the pins in `wiring.json`, the `diagram.json` connections and the `const int PIN_*` values in `soil_node.ino` agree, and that every GPIO used exists on the 30-pin board. Run it and record the output.

## Constraints
- No large downloads/installs (D43): Three.js files only. No ESP32 toolchain.
- Don't commit the stakeholder's photos.
- Update `02_hardware/README.md` (outputs, status) and the assembly guide with a link: "see it in 3D: `sim3d/`; test firmware: `wokwi/`".
- Report to the Lead: what was built, the breadboard layout decision, doc fixes, checker output, open issues.
