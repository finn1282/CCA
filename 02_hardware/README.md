# 02_hardware — README

## Status
**Step 2 deliverables written and pushed (23 Nov 2026).** Contract: `00_lead/INTERFACES.md` **v0.2.6** (D25, D30, D33, D39, D46). Firmware 0.2.6 (both sketches). Verification Pass 1 fixes applied (see below).
**Build status (D64, 12 Dec 2026):** stakeholder compiled and flashed both sketches; soil-node steps 1–7 wired and passing, moisture/pH calibrated, camera `[cam] ok` + `/preview`; WiFi/backend, TDS baseline, demo run and the remaining bench tests pending — see `00_lead/build_log.md` and `07_verification/hardware/TEST_PLAN.md`.
**Compile = stakeholder build step (D43):** no ESP32 core on the team machine; firmware reviewed statically by Verification (Pass 1–2). First compile follows `06_assembly_guide_beginner.md` §3.1. Bench test on real hardware still needed (only the person holding the parts can do it).
**D89 (14 Dec 2026):** `05_demo_plan.md` rewritten to the D70 presentation demo (SCRIPT.md scene 8, 8 beats): dry pot → water → **PLAIN cup only** → camera on a printed **D1 held-out test photo** (D85, picked with `03_software/training/ripeness/d1_test_photos.py`, pre-checked through `/infer`); Azure primary / laptop offline backup, devices + laptop on the phone hotspot (D70d); no video fallback (D48). TDS baseline from REFERENCE kept as a pre-demo calibration step (FERTILISE is relative to it). NUTRIENT cup kept as an optional rehearsal check (B-09), not on stage. Wording aligned in `04_calibration.md` §3, `03_bom.md`, `02_system_design.md` §7, `01_requirements_and_specs.md`, guide §5. Firmware unchanged (0.2.6).
Audience (D23): demo, Verification and presentation — hardware detail does not go into the report.
**D60 (12 Dec 2026):** stakeholder's boards confirmed as a **30-pin ESP32 DevKit V1** (soil node) and an **AI-Thinker ESP32-CAM on the MB USB base**. Docs corrected (38-pin/NodeMCU → 30-pin DevKit V1, silkscreen labels added). Built: **`sim3d/`** 3D assembly viewer and **`wokwi/`** firmware simulation, plus a consistency checker (233/233 pass, incl. footprint keep-out). Firmware unchanged. Visual check of `sim3d/` done on localhost (D53). **Re-layout (D60, later):** stakeholder has **two 400-point half-size boards** whose rail strips come off, numbered from the other end (column 1 away from the USB socket): ESP32 headers in BB1 j29–j15 / BB2 a29–a15 with a ≈ 7–8 mm gap set by the ESP32 (not butted); OLED, LEDs, button, pH divider and DS18B20 pull-up in columns 14–1; moisture, pH board, TDS board, DHT22 module and DS18B20 leads off-board on F-M jumpers. HW verification PASS_D60 items H60-01…09 folded in; `Adafruit BusIO` added to the library list.

## Inputs used
`00_lead/SPEC.md`, `PROJECT_PLAN.md`, `DECISIONS.md` (D17, D20, D21, D23–D46), `INTERFACES.md` v0.2.6, `07_verification/hardware/PASS_2_REPORT.md`, `07_verification/hardware/PASS_1_REPORT.md`, `components.md`,
`01_research/00_baseline_brief.md`, `05_hardware_notes.md`, `sources.md`, `00_lead/briefs/hardware_sim.md` (D60).

## Outputs
| File | Content |
|---|---|
| `PLAN.md` | Approach, tasks, ideas, conflicts, proposals HW-P1…P9 with Lead rulings |
| `01_requirements_and_specs.md` | Demo objectives → O1/O3/O4, FR/NFR, component specs, demo → real deployment mapping (R-HW1 citations filled) |
| `02_system_design.md` | Block + data-flow + wiring diagrams, pin map, netlist, pH divider, CAM role, power budget, placement |
| `03_bom.md` | Owned parts, approved purchases (D21, D27) ≈ RM44–84 |
| `firmware/soil_node/soil_node.ino` + `secrets.h.example` | All sensors, NVS calibration, OLED pages, LEDs, button, HTTPS POST + CLOUD/LOCAL decision, cloud→local base fallback, 30-reading offline buffer with replay, TDS baseline fetch |
| `firmware/cam_node/cam_node.ino` + `secrets.h.example` | Command-poll capture, local `/capture` + `/preview` page, capture on boot, raw JPEG POST, same cloud/LAN logic; both examples pin DigiCert Global Root G2 + Microsoft RSA Root CA 2017 |
| `firmware/.gitignore` | Keeps `secrets.h` out of git |
| `04_calibration.md` | Moisture dry/wet, pH 6.86/4.01 two-point + temperature slope, TDS compensation + backend baseline, log table |
| `05_demo_plan.md` | Hardware side of the 8-beat D70 demo (D89: PLAIN cup only, D1 test photo, Azure primary), setup timeline, fallbacks, pre-show checklist, rehearsal-only cups |
| `06_assembly_guide_beginner.md` | Tools, IDE/core/libraries, breadboard basics (two-breadboard layout for the 30-pin board), one-sensor-at-a-time tests, flashing, troubleshooting |
| `sim3d/` | **3D assembly viewer** (Three.js r170 vendored, offline): `index.html` + `app.js` render `wiring.json` (every part, hole and wire; steps 0–9 = setup, guide §4 steps 1–7, camera, demo table); hover/click shows the net, e.g. `DS18B20 yellow → hole BB2-h53 → GPIO4 (D4)`. Run: `python3 -m http.server` in the folder. README has the breadboard-layout decision with cited dimensions |
| `sim3d/check_consistency.py` | Stdlib checker: `wiring.json` ⇔ `wokwi/diagram.json` ⇔ `const int PIN_*` in `soil_node.ino`; every GPIO exists on the 30-pin board; safety nets (pH Po never on a GPIO, moisture on 3V3) |
| `wokwi/` | **Wokwi firmware test**: `diagram.json` (`wokwi-esp32-devkit-v1`, 3 pots for moisture/pH/TDS, SSD1306, DS18B20, DHT22, LEDs, button), `libraries.txt`, Wokwi-only `secrets.h` (no real secrets), README with beginner steps + test checklist W-01…W-21 mapped to guide steps and TEST_PLAN IDs |

## Pin map summary (ESP32 DevKit V1, 30-pin — GPIO (`silkscreen`))
Moisture 34 (`D34`) · pH (10 k/20 k divider) 35 (`D35`) · TDS 32 (`D32`, power switched by 25 `D25`) · DS18B20 4 (`D4`) · DHT22 16 (`RX2`) · OLED 21/22 (`D21`/`D22`) ·
LEDs G/A/R 18/19/23 (`D18`/`D19`/`D23`) · status LED 2 (`D2`, on-board) · button 27 (`D27`) · 5 V = `VIN`. Analog only on ADC1; no strapping pins used for inputs.

## Interface assumptions
- INTERFACES v0.2.2 as written; `GET /api/v1/devices/{id}/calibration` → `{tds_baseline_ppm, tds_margin, updated_at}` (D30); `tds_baseline_ppm: null` clears the node's cached baseline.
- Commands endpoint: `{"cmd":"capture"}` triggers a capture, `{"cmd":"none"}` = idle; clear-on-delivery confirmed by Verification INT-16.
- `age_s` is sent on every reading (0 when fresh).
- Node sends `ec_us_cm: null` (backend derives).

## Assumptions
- Default calibration constants are placeholders until bench calibration.
- Power figures in `02_system_design.md` §6 are estimates; verify with a USB meter.
- Purchase prices approximate/unverified.
- Root CA for the Azure endpoint must be exported on the day the URL exists (instructions in `secrets.h.example`).

## Verification notes
- Compile: stakeholder build step (D43); record core/library versions in `04_calibration.md` §6.
- Bench checks B-01…B-16 (TEST_PLAN §B) need the person holding the parts.

## Verification Pass 1 fixes (D33)
| ID | Fix | Files |
|---|---|---|
| D-01 | Three TDS cups: REFERENCE sets baseline, PLAIN → FERTILISE, NUTRIENT → SKIP (D89: NUTRIENT now rehearsal only) | `04_calibration.md` §3, `05_demo_plan.md` |
| D-02 | Default pH constants 2.525 V (6.86) / 3.035 V (4.01); guide expects pH≈7.0 at PO 2.50 V | `soil_node.ino`, `06_…md` |
| D-03 | Pin self-signed DigiCert Global Root G2 (+ Microsoft RSA Root CA 2017 backup) with SHA-256 fingerprints, checked against the system trust store [AZ-CA] | both `secrets.h.example` |
| D-04 (HW side) | Buffer replayed before the fresh reading | `soil_node.ino` `cycle()` |
| D-05 | CLOUD/LAN/LOCAL tags; cloud retried every 5 min while on LAN (both nodes) | firmware, FR4/FR7, demo fallbacks |
| D-06 | 4xx: fresh reading not buffered; buffered entry dropped and logged | `soil_node.ino` |
| D-07 | Documented ADC accurate range 150–2450 mV [ESP32-DS] vs dry point; optional 10 k/33 k divider | `04_calibration.md` §1 |
| D-08 | Null/missing baseline clears cache + NVS | `fetchCalibration()` |
| D-09 | `age_s` added (v0.2.2) | `toJson()` |
| D-10 | Defined start state: probes in REFERENCE, pot dry → IRRIGATE only | `05_demo_plan.md` |
| D-11 | TDS troubleshooting line corrected | `06_…md` |

## v0.2.3 changes (D39)
- All soil sensors null → amber `NO DATA` in CLOUD/LAN/LOCAL (`showNoData()`).
- Readings rounded once at capture to 1 decimal; payload and LOCAL rules use the same values (pH and TDS now sent with 1 decimal).
- One key for both backends documented in both `secrets.h.example` files and the guide; one-backend-at-a-time demo rule in `05_demo_plan.md` §3.

## Verification Pass 2 fixes (D46)
| ID | Fix |
|---|---|
| D-13 | Only 400/413/422 drop a reading; 401/403/404/408/429/5xx/transport keep it buffered (`isRejected()`) |
| D-14 | CLOUD/LAN tag by URL scheme (https/http) in both sketches; identical primary/fallback URL not retried; demo plan §3 note |
| D-15 | REFERENCE cup = pot leachate; pH checks (REFERENCE 4.2–6.5, PLAIN ≥ 4.0 after 60 s) in calibration §3 and pre-show checklist |
| D-17 | Guide §3.1 "Verify first, then Upload", success line, warnings vs `error:`, compile-error table in §6, full CLI sequence (core/lib install, secrets copy), build-versions row in calibration log |
| D-18 | Header comments and `FW_VERSION` = 0.2.6 in both sketches |

## Open issues for Lead
1. Bench tests B-01…B-16 need the person holding the hardware.
2. (D60) **Two-breadboard layout:** BB2's top rail strip is removed (stakeholder confirmed the strips come off). The 10-hole header spacing is derived from Wokwi's drawing, not a datasheet: the stakeholder checks it before pressing in (guide §2 step 0): the two pin rows are 10 hole-steps apart: counting the holes both pins sit in, that's 11 holes (9 empty holes between). 10 or 12 counted that way means stop. Stakeholder's count: 11 holes inclusive = correct. Column numbers follow the stakeholder's boards (29→15 for the 15-pin header; their note "29→17" read as 29→15).
2a. (D60, proposal for the Lead — firmware not changed) `raw` reads TDS with GPIO25 off, so it prints ~0 mV (H60-05). Option: power TDS for 800 ms inside the `raw` command. Docs now say to read TDS volts from the `[read]` line.
3. (D60) Brief named `wokwi-ssd1306`; Wokwi documents the 4-pin I²C OLED as **`board-ssd1306`**, which is what `diagram.json` uses. Nobody has run the Wokwi project yet (D31: stakeholder runs it).
4. (D60) In Wokwi the TDS FERTILISE/SKIP rules cannot fire: the baseline only comes from the backend, which Wokwi cannot reach (placeholder URL → LOCAL mode). Covered on hardware by B-09 / INT-21…24.
5. (D60) Cosmetic: the `soil_node.ino` header comment still says "NodeMCU ESP32". It was left unchanged so the firmware stays byte-identical (the Wokwi test uses it unchanged). No firmware contradiction found: every PIN_* GPIO exists on the 30-pin board (GPIO16 = RX2; WROOM-32, so 16/17 are free).
6. (D60) Module pin orders (OLED, DHT22 module, TDS board) vary by seller; the viewer and guide flag "check your module's labels".

## Research requests
- R-HW1 — answered in `01_research/07_field_evidence_and_naming.md`; citations used in `01_requirements_and_specs.md` §5.

## New sources used
None beyond `01_research/sources.md` ([ESP32-DS] and [AZ-CA] were added there in research wave 3).
(D60) Used in `sim3d/README.md` / `wokwi/README.md`, not yet in `01_research/sources.md` (Research to add if any reach a deliverable): Wokwi Docs (parts, ESP32 WiFi guide, libraries) and `wokwi-elements` source; BusBoard BB400 datasheet (Mouser); DigiKey BB400 listing; SparkFun PRT-12002; Pololu #351; espboards.dev DOIT ESP32 DevKit V1; Fritzing forum DevKit V1 measurement (2018). All accessed 12 Dec 2026, full Harvard entries in those READMEs.
