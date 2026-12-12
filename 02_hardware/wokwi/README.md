# Wokwi firmware test — soil node (D60)

> Owner: Hardware. Runs the **real, unchanged** `firmware/soil_node/soil_node.ino` on Wokwi's simulated
> 30-pin ESP32 DevKit V1, with three potentiometers standing in for the analog sensors. The stakeholder runs it
> (Wokwi is account-bound, D31). Nobody on the team has logged in to Wokwi: `diagram.json` was checked against
> the Wokwi docs and the `wokwi-elements` source, and by `../sim3d/check_consistency.py` (Wokwi, 2026a; 2026b).

## Files
| File | What it is |
|---|---|
| `diagram.json` | Circuit: `wokwi-esp32-devkit-v1`, `board-ssd1306`, `wokwi-ds18b20` (+ 4.7 kΩ), `wokwi-dht22`, 3 × `wokwi-led` + 220 Ω `wokwi-resistor`, `wokwi-pushbutton`, 3 × `wokwi-potentiometer` |
| `libraries.txt` | The 7 libraries from `06_assembly_guide_beginner.md` §1 |
| `secrets.h` | **Wokwi-only, no real secrets**: SSID `Wokwi-GUEST`, empty password, placeholder backend `https://sawitsense-backend.invalid`. This is not the git-ignored `firmware/soil_node/secrets.h` and must never get real values |
| (you add) `sketch.ino` | A copy of `firmware/soil_node/soil_node.ino`, unchanged |

Pin wiring is the same as the breadboard build (`02_system_design.md` §3, `../sim3d/`):

| Simulated part | Stands for | ESP32 pin (silkscreen) | Firmware constant |
|---|---|---|---|
| `potMoist` SIG | moisture AOUT | D34 | `PIN_MOIST = 34` |
| `potPh` SIG | pH **after** the 10 k/20 k divider (the pin voltage, = Po × 0.667) | D35 | `PIN_PH = 35` |
| `potTds` SIG / VCC | TDS A / TDS + (switched supply) | D32 / D25 | `PIN_TDS = 32`, `PIN_TDS_PWR = 25` |
| `ds18` DQ (+ 4.7 kΩ to 3V3) | DS18B20 yellow | D4 | `PIN_DS18 = 4` |
| `dht` SDA | DHT22 out | RX2 (GPIO16) | `PIN_DHT = 16` |
| `led1/2/3` via 220 Ω | green / amber / red LED | D18 / D19 / D23 | `PIN_LED_G/A/R` |
| on-board blue LED | WiFi/upload status | D2 | `PIN_LED_NET = 2` |
| `btn1` | push button to GND | D27 | `PIN_BTN = 27` |
| `oled` SDA / SCL | SSD1306 | D21 / D22 | `Wire.begin(21, 22)`, 0x3C |

Note on part names: the brief said `wokwi-ssd1306`, but Wokwi documents the 4-pin I²C module as **`board-ssd1306`** (pins GND, VCC, SCL, SDA, default address 0x3c), so that is what `diagram.json` uses (Wokwi, 2026b).

## Run it (beginner steps)
1. Open **wokwi.com**, sign in, and choose **New Project → ESP32** (the Arduino ESP32 template).
2. Paste the files:
   - `sketch.ino`: delete the template code and paste the whole of `02_hardware/firmware/soil_node/soil_node.ino`. Do not edit it.
   - `diagram.json`: open the `diagram.json` tab, select all, and paste this folder's `diagram.json`.
   - `libraries.txt`: click the file-tab menu (▾) → **New file…** → `libraries.txt`, paste this folder's file. (Or use the Library Manager tab and add the same 7 names.)
   - `secrets.h`: **New file…** → `secrets.h`, paste this folder's `secrets.h`.
3. Press the green **▶ Start the simulation**. The first build takes a minute while the libraries install. The Serial Monitor opens under the circuit; type commands there.
4. Turn a pot by clicking it and dragging, or by selecting it and using the arrow keys. Click the DS18B20 or DHT22 while the simulation is running to change temperature/humidity.

Keep the project **private**. The Wokwi gateway is monitored, so never paste real WiFi passwords, device keys or the real backend URL (Wokwi, 2026c).

## What to expect
- **Network:** Wokwi's public gateway gives internet access but cannot reach your laptop or LAN. Reaching localhost needs the paid Private Gateway (Wokwi, 2026c). The placeholder URL never resolves (`.invalid`, RFC 2606), so every request fails with a negative HTTP code. The firmware then **falls back to LOCAL mode**, which is itself the test: on-device INTERFACES §4 thresholds, OLED tag `LOCAL`, readings buffered (up to 30).
- **TDS rules cannot fire in Wokwi.** The TDS baseline only comes from the backend (`GET …/calibration`), and LOCAL mode skips TDS rules without a baseline (INTERFACES §4). FERTILISE / SKIP FERTILISER are checked on real hardware with the backend (B-09, INT-21…24). In Wokwi you can only check the TDS ppm readout.
- **Boot Serial** (typical):
  ```
  SawitSense soil node fw 0.2.6 (soilnode-wokwi)
  [wifi] connected Wokwi-GUEST ip=10.… rssi=…
  [http] GET https://sawitsense-backend.invalid/api/v1/devices/soilnode-wokwi/calibration -> -1
  [read] seq=11 moist=26.7% (2400mV) pH=5.50 (PO 2.768V) tds=356ppm (0.968V) T=25.0 air=27.3C/65%
  [http] POST https://sawitsense-backend.invalid/api/v1/readings -> -1
  [buf] stored seq=11 (1 buffered)
  ```
  WiFi may connect only on the 2nd cycle; that's fine. Exact numbers depend on Wokwi's ADC model (pot 300 → 0.968 V → 356 ppm). Read the **mV / V values** in the `[read]` line, not the pot position. The tables below give mV thresholds.
- **Start state** (pot defaults): moisture ≈ 2400 mV → 26.7 % → red LED, OLED `IRRIGATE` / `moist 27%<30%` (demo plan 0:15 beat); pH ≈ 5.5 (OK); TDS ≈ 356 ppm.

### Threshold table (default calibration, DS18B20 at 25 °C)
Moisture `% = (2800 − mV) / 15` (dry 2800 mV, wet 1300 mV). pH: `PO = pin / 0.667`, `pH = 6.86 + (2.525 − PO) / 0.1789` (Nernst-corrected by the DS18B20 temperature). The pot gives `value / 1023 × 3.3 V`.

| Reading | Rule (INTERFACES §4) | Serial value | ≈ pot value |
|---|---|---|---|
| moisture < 30 % | IRRIGATE, red | moist mV > 2350 | > 728 |
| moisture 30–80 % | OK | 1600–2350 mV | 496–728 |
| moisture > 80 % | DRAIN, amber | < 1600 mV | < 496 |
| moisture null | `--` / null | < 100 mV or > 3250 mV | ≈ 0–30 or ≈ 1008–1023 |
| pH < 4.0 | LIME, red (beats WATCH; loses to IRRIGATE/DRAIN) | PO > 3.046 V (pH < 3.95 after rounding) | ≥ 630 |
| pH 4.0–4.2 | WATCH, amber | PO 3.001–3.037 V | 620–628 |
| pH 4.2–6.5 | OK, green | PO 2.589–3.001 V | 535–620 |
| pH > 6.5 | WATCH ("check / stop liming"), amber | PO < 2.589 V (pin < 1.726 V) | < 535 |
| pH null | `--` | PO < 0.2 V or > 4.9 V (pin > 3.27 V) | ≈ 0–40 or ≈ 1014–1023 |
| TDS | ppm readout only (rules need a baseline) | 0.3 V ≈ 119 ppm, 1.0 V ≈ 367 ppm, 2.3 V ≈ 1121 ppm; > 2.6 V → null | 93 / 310 / 713; > 806 |

Values are rounded to 1 decimal before the rules run (v0.2.3), so for example pH 3.96 shows as 4.0 → WATCH, not LIME (INT-27).

## Test checklist
Mapped to the assembly-guide steps (`06_assembly_guide_beginner.md` §4) and the HW test plan IDs (`07_verification/hardware/TEST_PLAN.md`). **Wokwi** = meaningful in simulation. **HW only** = must be done on the real board.

| # | Guide step | Test plan | Do in Wokwi | Expect | Where it counts |
|---|---|---|---|---|---|
| W-00 | — | — | Before anything else: type `raw` with each pot at 0, 512 and 1023 | Note the mV for each; this **mV column is authoritative** for all later rows (Wokwi's ADC model and `analogReadMilliVolts` cap near ~3.1 V) | Wokwi |
| W-01 | §3 / step 1 | E-02, E-12 | Start the simulation | G, A, R LEDs flash once at boot; blue on-board LED (D2) on once WiFi connects | Wokwi |
| W-02 | step 1 | B-16, E-13 | Short press (< 1.5 s) | Extra `[read]` line straight away | Wokwi |
| W-03 | step 1 / step 2 | B-16 | Long press (≥ 1.5 s), repeat | OLED pages cycle: DECISION → READINGS → NETWORK → CALIB | Wokwi |
| W-04 | step 2 | E-11 | Look at the OLED | Header `SawitSense  LOCAL`, no `[oled] not found` on Serial | Wokwi |
| W-05 | step 3 | B-05, B-06 (logic only) | Sweep `potMoist` | moisture % follows the formula; > 2350 mV → IRRIGATE red; < 1600 mV → DRAIN amber; middle → OK green (if pH OK) | Wokwi (logic). Real dry/wet mV and the 2450 mV ADC limit (E-06): HW only |
| W-06 | step 3 | B-05 | CALIB page (W-03), hold the button **5 s** with the pot at "dry", then again at "wet" | `[cal] dry=…`, `[cal] wet=…`; % rescales | Wokwi (flow); real points: HW only |
| W-07 | step 4 | B-10 | Click DS18B20 while running, set 30 °C | `T=30.0`; set 85 °C → `T` shows `nan` (power-glitch value rejected) | Wokwi |
| W-08 | step 5 | B-10 | Click DHT22, change temp/humidity | `air=…C/…%` follows | Wokwi |
| W-09 | step 6 | E-07 | Sweep `potTds` | ppm follows the DFRobot formula; > 2.6 V → `tds=nan` | Wokwi (formula only) |
| W-10 | step 6 | B-04, B-08, B-09 | — | TDS excitation current, pH/TDS interference, baseline rules | **HW only** (Wokwi does not simulate the probe or excitation; rules need the backend) |
| W-11 | step 7 | E-04, E-05 | Sweep `potPh` through the table | LIME / WATCH / OK / WATCH bands at the PO voltages above | Wokwi (logic) |
| W-12 | step 7 | B-01, B-02, B-07 | `cal ph686` / `cal ph401` / `cal show` with the pot at 2.525 V and 3.035 V PO | Slope ≈ 0.179 V/pH; `cal reset` restores defaults | Wokwi (command flow). **Accuracy, Po max, divider ratio: HW only** |
| W-13 | — | C-12, INT-08…11 | Moisture 24 % and pH 3.8 together | IRRIGATE wins (priority 4 > 3); then moisture 50 % → LIME | Wokwi |
| W-14 | — | B-11, C-10 | potMoist to whichever end gave < 100 mV or > 3250 mV in W-00; potPh → 0; potTds → max | Every soil value `--`/`nan` → amber `NO DATA` (never green). **If neither moisture end gave a null band in W-00, NO DATA cannot be shown in Wokwi** (an unconnected ADC pin reads like pot 0, so pulling the wire does not help): then only check that pH and TDS show `nan`/`--` and the status follows moisture alone, and check NO DATA on hardware (B-11) | Wokwi (partial) / HW |
| W-15 | — | C-11, INT-27 | pH pot for PO ≈ 3.044 V (pot 629; pH ≈ 3.96) | Shows 4.0 → WATCH, not LIME | Wokwi |
| W-16 | — | C-05 | Note `seq` in `[read]`; stop and restart | First seq after restart = 11 again (Wokwi starts with fresh flash each run; on hardware NVS keeps it monotonic) | HW for monotonic-over-reboot |
| W-17 | — | B-18 (partial) | Let it run 1–2 min | `[buf] stored …` grows; `[buf] kept seq=… (HTTP -1)` each cycle; OLED `buf:n` | Wokwi (buffering). Replay-first order and dashboard: HW + backend |
| W-18 | — | — | Type `raw`, `help`, `cal show`, `send` in the Serial Monitor | `[raw] moist … mV, pH pin … mV, TDS … mV` — TDS mV in `raw` is ~0 (probe unpowered: GPIO25 is off outside a reading); read TDS volts from the `[read]` line; help line; calibration dump; `send` forces a cycle | Wokwi |
| W-19 | — | B-17, INT-19, INT-20 | — | CLOUD/LAN switching, TLS with pinned roots, stage network | **HW only** (no backend reachable) |
| W-20 | §5 step 4 | B-14, C-14 | — | ESP32-CAM capture/upload | **HW only** (Wokwi has no ESP32-CAM/OV2640 board) |
| W-21 | — | B-03, B-12, B-13, B-15 | — | 3V3 rail under load, power bank, battery, boot with wiring | **HW only** |

Optional, advanced: once the stakeholder's Azure backend is deployed, you could set `API_BASE` to it (with the real root CA) and a **throwaway test device key** to see CLOUD mode in Wokwi. This is not required, and the key must be revoked afterwards.

## Limits of the simulation (honest list)
- Wokwi's analog simulation is basic. Pots give a clean voltage; real sensors have noise, drift and the ESP32's ADC non-linearity above ≈ 2450 mV (Wokwi, 2026b; Espressif Systems, 2026).
- No pH electrode, TDS probe excitation, calibration accuracy, power budget or brownouts.
- No ESP32-CAM.
- Flash (NVS) starts empty each run, so `seq` and calibration reset.

## References
- Espressif Systems (2026) *ESP32 Series Datasheet* [ESP32-DS].
- Wokwi (2026a) *wokwi-elements: esp32-devkit-v1-element.ts* (pin names, 28.2 mm board). Available at: https://github.com/wokwi/wokwi-elements (Accessed: 12 December 2026).
- Wokwi (2026b) *Wokwi Docs: board-ssd1306, wokwi-ds18b20, wokwi-dht22, wokwi-potentiometer, wokwi-pushbutton, wokwi-led, wokwi-resistor, libraries.txt*. Available at: https://docs.wokwi.com/parts/ (Accessed: 12 December 2026).
- Wokwi (2026c) *ESP32 WiFi networking guide* (Wokwi-GUEST, public vs private gateway). Available at: https://docs.wokwi.com/guides/esp32-wifi (Accessed: 12 December 2026).
