# 06 — Beginner Assembly & Flashing Guide

> For any team member, no prior electronics needed. Build **one sensor at a time**, check the expected Serial
> output, then add the next. Pin numbers: `02_system_design.md` §3. Calibration: `04_calibration.md`.
> **See it in 3D: `sim3d/`** (every step, hole by hole: `cd 02_hardware/sim3d && python3 -m http.server 8000`, open http://localhost:8000). **Test the firmware: `wokwi/`** (Wokwi simulation, no hardware needed).
>
> **Your board** (D60): the soil node is a **30-pin ESP32 DevKit V1** (DOIT-style, CP2102, micro-USB, EN + BOOT buttons), 15 pins per side. Pins are labelled on the board by their **silkscreen** name, which this guide gives in brackets, e.g. GPIO34 (`D34`), GPIO16 (`RX2`). There is no pin labelled 5V: **VIN** is the 5 V pin. The camera is an AI-Thinker ESP32-CAM on its ESP32-CAM-MB USB base.

## 1. Tools & software
- Laptop (Windows/macOS/Linux), the 2 micro-USB **data** cables (D27) — a charge-only cable shows no serial port.
- Multimeter (borrow one for the pH check), small screwdriver (pH potentiometer), tweezers/pliers optional.
- **Arduino IDE 2.x** (arduino.cc) — or `arduino-cli`.
- ESP32 board support: *File → Preferences → Additional boards manager URLs* →
  `https://espressif.github.io/arduino-esp32/package_esp32_index.json`, then *Boards Manager* → install **esp32 by Espressif Systems** (3.x).
- USB driver if no port appears: CP210x (Silicon Labs) or CH340 (WCH), depending on the chip near the USB socket.
- Libraries (*Library Manager*), exact names:
  | Library | Author | Used by |
  |---|---|---|
  | ArduinoJson (7.x) | Benoit Blanchon | both |
  | Adafruit SSD1306 | Adafruit | soil |
  | Adafruit GFX Library | Adafruit | soil |
  | OneWire | Paul Stoffregen et al. | soil |
  | DallasTemperature | Miles Burton | soil |
  | DHT sensor library | Adafruit | soil |
  | Adafruit Unified Sensor | Adafruit | soil |
  | Adafruit BusIO | Adafruit | soil (needed by Adafruit GFX Library) |
  The Library Manager offers to install dependencies (BusIO for GFX, Unified Sensor for DHT): click **Install all**. WiFi, HTTPClient, WebServer, Preferences and esp_camera come with the ESP32 board package.

## 2. Breadboard basics (2 minutes)
- In the middle, each column of 5 holes (a–e, and f–j) is connected; the centre gap separates the two sides. The long red/blue rails along the edges are each connected end to end (if the printed line has a break in the middle, bridge it with a wire).
- **The 30-pin DevKit V1 is too wide for one breadboard.** Its two header rows are 25.4 mm (10 hole-steps) apart, so on a single board one header would have no free hole. **Use your two half-size (400-point, 30-column) breadboards** (`sim3d/README.md` explains why):
  0. **Check first:** lay the ESP32 lightly on one breadboard (don't press): the two pin rows are 10 hole-steps apart: counting the holes both pins sit in, that's 11 holes (9 empty holes between). 10 or 12 counted that way means stop and tell Hardware — the layout below would not fit. Also measure the boards' width: half-size boards are 53.3 mm or 54.5 mm wide. On ≈ 53 mm boards, a **dry fit** with both boards butted and all rails on may already put the right header over BB2 row a — if it does, you may keep all four rails. Otherwise (and on 54.5 mm boards) use the method below, which works for both widths.
  1. Slide the power-rail strip off the **top** edge of breadboard 2 (BB2). **Do not push the boards together** — that makes them too close. Put BB2 below breadboard 1 (BB1) with the column numbers lined up and a gap of about 7–8 mm (≈ 3 holes).
  2. Hold the ESP32 with the USB socket pointing off the board past column 30. Press the left header (`VIN` … `EN`) lightly into **BB1 row j, columns 29–15** (`VIN` in j29, `EN` in j15), then slide BB2 until its **row a, columns 29–15** sit under the right header (`3V3` in a29, `D23` in a15). Press both headers in: the ESP32's own pins set the gap. If the right header does not meet row a, **change the gap, not the columns**.
  3. Tape or stick both boards to a tray or cardboard so the gap cannot change.
  4. Each pin now has 4 free holes in its column: BB1 rows f–i for the left header, BB2 rows b–e for the right header. Modules that are not on the boards (moisture, pH board, TDS board, DHT22, DS18B20 leads) plug into these holes or the rails with female-to-male jumpers.
- **Hole names in this guide** use the numbers printed on the stakeholder's boards (column 1 at the end away from the USB socket; rows a → j from the back of each board towards you). *If your board's numbers run the other way, use the viewer's hole positions, not the numbers.*
- Rails: BB1 top red rail = **5V** (wire f29 → rail, from `VIN`; used only by the pH board), BB2 bottom red rail = **3V3** (wire e29 → rail), both blue rails = **GND** (wires f28 and e28 → rail, and one wire linking the two GND rails at column 14). BB1's bottom rails sit under the ESP32: leave them unused.
- **Always unplug USB before changing wires.** Red = power, black = GND, other colours = signals.

## 3. Flash a test first
1. Plug in the ESP32 DevKit V1, select *Board* **ESP32 Dev Module** ("DOIT ESP32 DEVKIT V1" also works), choose the new *Port*.
2. *File → Examples → 01.Basics → Blink*, change `LED_BUILTIN` to `2`, Upload. The blue on-board LED (GPIO2, `D2`) blinks → toolchain works.
   If upload stalls at "Connecting…", hold the **BOOT** button until it starts writing.

### 3.1 Compile safety — Verify first, then Upload
These sketches were first compiled on the stakeholder's machine on 12 Dec 2026 (D64; no ESP32 toolchain on the team machine, D43). If you compile on a new machine, still treat the first compile as a test step of its own.
1. Create `secrets.h` first (§5 step 1) in the sketch folder — the sketch does not compile without it.
2. Click **Verify (✓)**, not Upload. This separates *compile* errors (your code/libraries) from *upload* errors (cable/port/boot mode).
3. Success looks like this at the end of the output:
   `Sketch uses 1012345 bytes (77%) of program storage space. Maximum is 1310720 bytes.`
   `Global variables use 45678 bytes (13%) of dynamic memory …`
   (numbers will differ). **Warnings are fine** (e.g. `ADC_11db` is deprecated in ESP32 core 3.x); any line containing **`error:`** is not — look it up in the compile-error table in §6.
4. Only after a clean Verify, click **Upload**.
5. **Record what worked:** *Tools → Board → Boards Manager* version of "esp32 by Espressif Systems" and each library version from §1, in the calibration log (`04_calibration.md` §6, "Build versions" row). If a later update breaks the build, reinstall exactly these versions.

## 4. Wire and test one sensor at a time
Open *Tools → Serial Monitor* at **115200** baud. For each step, flash `firmware/soil_node/soil_node.ino` (after §5 step 1 creates `secrets.h`; WiFi can stay unconfigured for now) and watch the `[read]` line every 10 s. Missing sensors print `nan` and are sent as `null` — that is expected until they are wired.

| Step | Wire | Expected Serial | If wrong |
|---|---|---|---|
| 1 LEDs + button | GPIO18/19/23 (`D18`/`D19`/`D23`) → 220 Ω → LED long leg; short leg → GND. Button: GPIO27 (`D27`) ↔ GND | At boot G, A, R flash once; short press triggers an extra `[read]` line | LED reversed → flip it |
| 2 OLED | VCC→3V3, GND, SDA→21 (`D21`), SCL→22 (`D22`). Pin order varies (GND VCC SCL SDA is common): follow your module's labels | No `[oled] not found`; screen shows "SawitSense" | Swap SDA/SCL; some boards are 0x3D |
| 3 Moisture | VCC→**3V3**, GND, AOUT→GPIO34 (`D34`) | `moist=..% (2800mV)` in air (≈ 2300–2900 mV depending on the sensor; the stakeholder's reads ≈ 2300), ~1100–1300 mV in water (above ~2450 mV the ADC is less accurate — see `04_calibration.md` §1 step 5) | 0 mV → AOUT wire; 3300 mV → powered from 5 V or wrong pin |
| 4 DS18B20 | Red→3V3, black→GND, yellow→GPIO4 (`D4`), **4.7 kΩ between yellow and 3V3** | `T=24.5` (room) | `nan` → pull-up missing; 85.0 → power glitch |
| 5 DHT22 | + →3V3, − →GND, out→GPIO16 (labelled **`RX2`**) (bare sensor: add 10 kΩ out→3V3) | `air=27.3C/65%` | `nan` → wrong pin order, wait 2 s after boot |
| 6 TDS | + → **GPIO25** (`D25`, not 3V3), − →GND, A→GPIO32 (`D32`); probe in a cup of tap water. *"TDS BOARD V1.0" variant (D64):* the signal is **`AO`** on the 4-hole header `AO T1 - +` (solder a header strip; a loose jumper reads ≈ 0.9 V floating). The 3-pin `- T +` connector is a temperature-probe input, **not** the output | `tds≈120ppm (0.30V)` in tap water (varies with your water), higher in NUTRIENT | 0 ppm always → probe not in water / + wire not on GPIO25 or loose / A wire not on GPIO32 |
| 7 pH (careful) | First do `04_calibration.md` §2.1 with a multimeter. Board V+ → **5V rail (VIN)**, G → GND, PO → 10 kΩ → GPIO35 (`D35`), and GPIO35 → 20 kΩ (two 10 kΩ in series) → GND | `pH≈7.0 (PO 2.50V)` in 6.86 buffer before calibration (rough; defaults assume 2.50 V @ pH 7) | `nan` → board unpowered / PO > 4.9 V; never connect PO directly to GPIO35 |

Type `raw` in the Serial Monitor to print raw millivolts any time. TDS mV in `raw` is 0 (the probe is unpowered between readings); read TDS volts from the `[read]` line.

**Holes used on the two boards** (stakeholder numbering; the same as `sim3d/`):

| Step | Holes |
|---|---|
| 0 Rails | `VIN` f29 → BB1 5V rail · `GND` f28 → BB1 GND rail · `3V3` e29 → BB2 3V3 rail · `GND` e28 → BB2 GND rail · BB1 GND rail ↔ BB2 GND rail at column 14 |
| 1 LEDs | jumpers BB2 c21 → c13 (`D18`), c20 → c10 (`D19`), c15 → c7 (`D23`); 220 Ω d13→f13, d10→f10, d7→f7; LED long leg h13 / h10 / h7, short leg h12 / h9 / h6; black jumpers j12 → GND rail 11, j9 → rail 9, **g6 → rail 13** (row j and the rail holes at columns 1–8 are under the OLED) |
| 1 Button | BB1 e13, f13, e11, f11 (straddles the gap); jumper g24 (`D27`) → h11; a13 → GND rail |
| 2 OLED | BB2 j4 GND, j3 VCC, j2 SCL, j1 SDA (screen over the front edge); g4 → GND rail, g3 → 3V3 rail, h2 → e16 (`D22`), h1 → e19 (`D21`) |
| 3 Moisture (off-board) | AOUT → BB1 g18 (`D34`); VCC → BB2 3V3 rail; GND → BB2 GND rail |
| 4 DS18B20 (leads) | yellow → BB2 c25 (`D4`); 4.7 kΩ d25→f25 + jumper j25 → 3V3 rail; red → 3V3 rail; black → GND rail |
| 5 DHT22 (off-board) | out → BB2 c24 (`RX2`); + → 3V3 rail; − → GND rail (bare sensor: 10 kΩ d24→f24 + jumper j24 → 3V3 rail) |
| 6 TDS (off-board) | + → BB1 g22 (`D25`); A → BB1 g20 (`D32`); − → BB1 GND rail |
| 7 pH (off-board board) | Po → BB1 a9; 10 kΩ c9→c5; jumper b5 → h19 (`D35`); 10 kΩ d5→d1; 10 kΩ c1 → BB1 GND rail; V+ → BB1 5V rail; both G → BB1 GND rail |

The exact hole for every wire in these steps is shown in `sim3d/` (one 3D step per row above). The pot-based Wokwi version of the same circuit is in `wokwi/`.

## 5. Integrate and flash for the demo
1. In `firmware/soil_node/`, copy `secrets.h.example` → `secrets.h` and fill in the **phone hotspot** SSID/password, `API_BASE` (the Azure App Service URL, D70d), `API_BASE_LOCAL` (laptop IP on the hotspot, port 8000 — the offline backup), `DEVICE_KEY` (from Software — **one key for both backends**: start the laptop server with the same `SAWIT_DEVICE_KEYS` as the cloud app, otherwise the LAN fallback answers 401) and the root CA (instructions inside the file). **Never commit `secrets.h`** (it is git-ignored).
2. Verify (§3.1), then Upload; Serial must show `[wifi] connected …` and, once the backend is up, `[CLOUD] action=… ev=…` (or `[LAN] …` when the answering base is an `http://` laptop URL).
3. Calibrate (`04_calibration.md`).
4. **Camera:** in `firmware/cam_node/`, create `secrets.h` the same way (`DEVICE_ID "cam-01"`). Seat the ESP32-CAM on its USB base (camera facing away from the USB socket), *Board* **AI Thinker ESP32-CAM**. Open `cam_node.ino` in **its own IDE window** and check the tab name says `cam_node` before you click Upload (flashing `soil_node` to the CAM gives a `LoadProhibited` boot loop; just re-upload `cam_node`, D64). Upload (the base handles boot mode; if it fails, hold IO0 on the base, tap RST, release IO0). After upload press **RST**. Serial shows `[cam] ok`, `[wifi] … local page http://<ip>/` and a boot capture `[infer] ripe (0.87) …`.
5. Open `http://<cam-ip>/preview` to aim the camera, then use the dashboard **Capture** button. For the demo, aim at a printed **D1 held-out test photo** (D85), pre-checked through `/infer` (`05_demo_plan.md` §4a); the TDS baseline is set from the REFERENCE cup before the demo (`04_calibration.md` §3).

CLI equivalent (full sequence from the repo root; nobody has run it yet — your build is the first compile):
```
# one-time setup (~1–2 GB download)
arduino-cli config init
arduino-cli config add board_manager.additional_urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index && arduino-cli core install esp32:esp32
arduino-cli lib install "ArduinoJson" "Adafruit SSD1306" "Adafruit GFX Library" "OneWire" "DallasTemperature" "DHT sensor library" "Adafruit Unified Sensor" "Adafruit BusIO"

# secrets (then edit both files)
cp 02_hardware/firmware/soil_node/secrets.h.example 02_hardware/firmware/soil_node/secrets.h
cp 02_hardware/firmware/cam_node/secrets.h.example  02_hardware/firmware/cam_node/secrets.h

# verify (compile only) — must end with "Sketch uses … Maximum is …" and no "error:"
arduino-cli compile --fqbn esp32:esp32:esp32    02_hardware/firmware/soil_node
arduino-cli compile --fqbn esp32:esp32:esp32cam 02_hardware/firmware/cam_node
#   if "Sketch too big":  --fqbn esp32:esp32:esp32:PartitionScheme=huge_app

# upload (port: /dev/ttyUSB0 on Linux, COMx on Windows, /dev/cu.* on macOS)
arduino-cli upload -p /dev/ttyUSB0 --fqbn esp32:esp32:esp32    02_hardware/firmware/soil_node
arduino-cli upload -p /dev/ttyUSB0 --fqbn esp32:esp32:esp32cam 02_hardware/firmware/cam_node

# record the versions that worked (paste into 04_calibration.md §6)
arduino-cli core list; arduino-cli lib list
```

## 6. Troubleshooting
| Problem | Likely cause | Fix |
|---|---|---|
| No serial port | Charge-only cable / missing driver | Use a D27 data cable; install CP210x/CH340 driver |
| `Failed to connect to ESP32` | Not in boot mode | Hold BOOT (DevKit V1) or IO0 (CAM base) while uploading |
| `secrets.h: No such file` | Not created | Copy `secrets.h.example` → `secrets.h` |

**Compile errors (Verify step)** — fix, then Verify again:
| Error text contains | Cause | Fix |
|---|---|---|
| `ArduinoJson.h: No such file`, `DHT.h: No such file`, `Adafruit_SSD1306.h: No such file`, `OneWire.h` / `DallasTemperature.h: No such file` | Library not installed | Install it from the §1 table (exact name and author) |
| `'JsonDocument' does not name a type`, or hints about `StaticJsonDocument` / `DynamicJsonDocument` | ArduinoJson **6** installed | Library Manager → ArduinoJson → install **7.x** |
| `esp_camera.h: No such file`, `WiFi.h: No such file` | Wrong board selected or ESP32 core not installed | Board **AI Thinker ESP32-CAM** (cam) / **ESP32 Dev Module** (soil); install "esp32 by Espressif Systems" |
| `Sketch too big` / `text section exceeds available space` | Default partition too small | *Tools → Partition Scheme →* **Huge APP (3MB No OTA)** (CLI: `:PartitionScheme=huge_app`) |
| `'WIFI_SSID_2' was not declared`, `'API_BASE_LOCAL' was not declared`, `'ROOT_CA' was not declared`, `'ALLOW_INSECURE_TLS' …` | Old or incomplete `secrets.h` | Re-copy from the current `secrets.h.example`, then refill your values |
| `ADC_11db is deprecated` (warning) | ESP32 core 3.x naming | Harmless — ignore |
| Board resets when WiFi starts / CAM "Brownout detector was triggered" | Weak USB supply or long cable | Short cable, different port, 2-port ≥2 A bank (D27) [RNT-CAM] |
| Analog values jump wildly or read 4095/0 while WiFi on | Sensor on an ADC2 pin | Only GPIO32–39 for analog [ESPFAQ] |
| Board won't boot with wires attached | Something on GPIO0/2/5/12/15 | Move it; see pin map |
| OLED blank | Wrong address / SDA-SCL swapped | Check wiring; try 0x3D |
| pH stuck at one value / `nan` | Board not on 5 V, probe cap still on, divider wrong | Check VIN 5 V, remove cap, measure PO |
| pH drifts | Probe not settled / TDS interference | Wait 30–60 s; firmware already turns TDS off for pH |
| HTTP −1 on cloud, local works | TLS root CA wrong/rotated | Re-export root CA; emergency `ALLOW_INSECURE_TLS 1` (log it) |
| HTTP 401/403 | Wrong `DEVICE_KEY` / `DEVICE_ID`, or laptop server started without the cloud's `SAWIT_DEVICE_KEYS` | Ask Software for the key; restart laptop server with the same `SAWIT_DEVICE_KEYS` |
| OLED stays on LOCAL (or LAN when the cloud should work) | Backend unreachable (LAN: cloud down/TLS; node retries cloud every 5 min) | Check laptop IP matches `API_BASE_LOCAL`, firewall allows port 8000 |
| CAM poll never captures | Dashboard command not issued / wrong device id | Check `cam-01`; use local `/capture` page |
| Power bank switches off | Load too low for auto-off detection | Use the 2-port bank or keep laptop/USB meter in line |
