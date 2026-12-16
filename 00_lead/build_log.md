# Build Log — SawitSense hardware (kept by the build coach, `briefs/build_coach.md`)

## Setup
- Computer: Arch Linux, Arduino IDE 2.x installed. ESP32 board package: confirm "esp32 by Espressif Systems" 3.x is installed.
- Serial permission: working (uploads succeed).
- Boards: 30-pin ESP32 DevKit V1 (soil), AI-Thinker ESP32-CAM + MB base (camera); 2 × 400-point breadboards (D60/D61).

## Parts on hand / to buy
| Item | Status |
|---|---|
| Resistors 10k, 330k, 4.7k | On hand (counts not yet confirmed; need ≥ 4 × 4.7k, ≥ 3 × 10k, +1 × 10k if bare DHT22) |
| 220–330 Ω ×3 (LEDs) | **To buy** for the demo; 4.7k stand-in for bench tests (D62) |
| SD card | Not needed |

## Progress
| Step | Status | Date | Evidence / readings |
|---|---|---|---|
| Header spacing check | ✅ 11 holes inclusive | 2026-12-12 | Measured by stakeholder |
| Dry fit (rails on vs BB2 top strip removed) | ⏳ to do | | |
| T0 Blink on GPIO2 | ✅ | 2026-12-12 | Blue LED blinks |
| T1 First Verify/Upload `soil_node.ino` | ✅ runs (core/library versions not yet recorded) | 2026-12-12 | `[read]` every 10 s, `[buf] stored` (no WiFi yet) |
| 0 Boards + rails | ⏳ | | |
| 1 LEDs + button | ✅ | 2026-12-12 | Stakeholder confirmed (4.7k stand-ins) |
| 2 OLED | ✅ | 2026-12-12 | Stakeholder confirmed |
| 3 Moisture | ✅ | 2026-12-12 | air ≈2295–2308 mV (lower than guide's ≈2800), water 1120 mV (100%); spread ≈1180 mV (> 800 OK). Calibrate dry/wet in step C |
| 4 DS18B20 | ✅ | 2026-12-12 | T=30.2 (pull-up placed d25 → BB2 3V3 rail directly) |
| 5 DHT22 | ✅ | 2026-12-12 | air=30.4C/77% |
| 6 TDS | ✅ (salt-rise check pending) | 2026-12-12 | tds=66ppm (0.176V) in tap water. Board is "TDS BOARD V1.0": signal is `AO` on the unpopulated 4-hole header (`AO T1 - +`); the 3-pin `- T +` JST is a temperature-probe input, not the output. First wiring to `T` read a fixed ≈0.95 V wet or dry |
| 7 pH | ✅ B-01 ✅ B-02 ✅ (D63 method) | 2026-12-12 | After jumper removed, 4.01: pin 2028 mV (ratio 1.33 ✅), `pH=4.00 (PO 3.044V)` uncalibrated. Board PH-4502C type (offset pot = one next to BNC). 6.86: pin 1265–1272 mV → PO ≈ 2.53–2.54 V (pot at end of travel, cannot go lower; within ±0.05). 4.01: pin 1523–1527 mV → PO ≈ 3.05 V (≤ 4.6 V ✅), ≈ +0.5 V vs 6.86 |
| C Calibration | ✅ moisture + pH (6.86 re-check OK per stakeholder, `cal id` set); TDS baseline pending (needs backend) | 2026-12-12 | dry 2308 / wet 1071 mV; V6.86 2.534 / V4.01 3.044 V; slope 0.179 V/pH @29.1 °C; tdsK 1.000 (logged in 04_calibration §6) |
| K Camera | ⏳ `[cam] ok`, WiFi joined, `/preview` works ✅; `[infer]` pending backend | 2026-12-12 | First upload was soil_node.ino to the CAM by mistake (LoadProhibited boot loop); fixed by uploading cam_node.ino from its own IDE window |
| W WiFi + backend (R-06/R-07, soil) | ✅ soil node → Azure over pinned TLS | 2026-12-17 | Azure `p4-d104` live (deploy finished 00:41; D113/D116 v2 dashboard later), Always On, both device keys 200 / wrong key 401. Evidence log reset 01:03 (old DB in `/home/data/old-20261216-170122/`). Soil `secrets.h` filled (hotspot, keys, `API_BASE` Azure, `API_BASE_LOCAL` laptop hotspot IP); readings every 10 s, `buffered:false`, RSSI −24…−33 dBm, chain intact. Cam `secrets.h` filled, **not yet re-uploaded** |
| R-12 TDS baseline (D117 two cups) | ✅ | 2026-12-17 | REFERENCE = tap water + fertiliser: TDS 510–520 ppm, pH 8.1–8.2, moisture 56–58 % → **WATCH** (pH > 6.5). Baseline **514.6 ppm**, margin 0.30, saved 01:39 |
| R-13 PLAIN check (tap water) | ✅ | 2026-12-17 | First reading after dip (~10 s): 123 ppm → **FERTILISE**; then 54–70 ppm, pH 6.3–8.3 (never < 4.0), FERTILISE held 4 min. Tap water alone ≈ pH 7.5–8 → REFERENCE pH 8.1 is the water, not the probe |
| B-16 button | ⏳ | 2026-12-17 | Short press during R-13 gave no extra off-cycle reading on Azure (10 s rhythm unchanged); check `[read]` in Serial Monitor |
| D Demo run (step 5, 17 Dec) | ✅ functional; timing **not confirmed** | 2026-12-17 | Stakeholder: "the demo works good". Azure records (local time): 01:52:13 IRRIGATE (moist 7.9 %) → 01:53:17 human review → 01:53:33 WATCH after water (moist 52 %, pH 8.2, D117 option A) → 01:54:29 ripeness via `upload.sh` (`1_ripe_FullyRipe1032.jpg`): RIPE 0.999, heat-map, "Harvest this round" → 01:55:24 Ganoderma screening run → 01:56:33 FERTILISE (tap water 54.6 ppm) → 01:57:25 back in REFERENCE, WATCH (515 ppm). Evidence chain 161/161 intact. Deviations: PLAIN beat done after camera + screening (dry → PLAIN 4:20, vs 0:40 planned); at the dry beat the probes were in tap water, not REFERENCE (masked by IRRIGATE). Stopwatch total not yet reported (target ≤ 2:45) |
| Other B-tests | ⏳ | | |

## Open issues
- **D117 option A (stakeholder, 17 Dec):** REFERENCE pH 8.1 accepted. On stage the water beat goes IRRIGATE → **WATCH (amber, pH > 6.5)**, not OK/green as `05_demo_plan.md` §2 says; the speaker says "watch: pH above 6.5". Presentation (SCRIPT.md / water beat) to align.
- After step 7 TDS read 302 ppm (0.904 V) vs 53–66 ppm (0.14–0.18 V) before: check AO contact (≈0.9 V = floating) and that TDS probe is in its own cup.
- TDS `AO` connection: confirm soldered header vs temporary jumper pushed into hole; must be soldered before the demo.
- ~~Guide step 6 `A` vs `AO`~~: note added to guide §4 step 6 (D64).
- pH probe (Chinese manual, E-201-C type): 8 h KCl activation on first use; stakeholder says it shipped in storage solution, so proceeding without extra soak. If readings are slow/drifting, soak overnight in the cap.
- No multimeter: B-01/B-02 via ESP32 `raw` + temporary b1 → GND jumper (D63).
- LEDs will be dim with 4.7k; buy 220–330 Ω before the demo.
- Record core/library versions + `Sketch uses …` lines in `04_calibration.md` §6 (K-01/K-02 evidence).
- Viewer not visually re-checked since commit 1a96a39. Ask the stakeholder whether the holes in `sim3d/` match their boards.

## Handoff to the Lead (17 Dec, 01:5x, build coach)
Status: steps 1–3 of tonight's test pass (soil node on Azure, TDS baseline, PLAIN cup). The full demo run (step 5) **worked end to end** (see the D row above; beat order and timing still to confirm); the run sheet given to the stakeholder follows `05_demo_plan.md` §2 + `SCRIPT.md` scene 8. Changes for the Lead to make or dispatch:
1. **Camera beat = photo upload, not the ESP32-CAM** (stakeholder decision tonight; D113 fallback made the plan). Command: `cd ~/sawitsense_demo_photos && ./upload.sh 1_ripe_FullyRipe1032.jpg` (posts a D1 held-out photo to `/api/v1/infer/ripeness` as `cam-01`; key read from `~/secrets.txt`, not printed; folder is outside the repo). Needs a DECISIONS row, and updates to `05_demo_plan.md` §2 beat 5 / roles (M1 no longer lays a print under the camera; M2 runs the command instead of clicking Capture), `SCRIPT.md` 1:20 (say it is an uploaded test photo, per D113), `HW_REMAINING.md` R-16/R-17 (camera hardware tests not run). Cam `secrets.h` is filled but the board was not re-uploaded.
2. **D117 two cups + option A:** `SCRIPT.md:58` (0:50 water beat) says "The advice clears" — with REFERENCE pH 8.1 the screen shows **WATCH (amber)** after watering; M3 adds "only a pH watch is left: the water is above pH 6.5" (or the stakeholder acidifies REFERENCE later and re-sets the baseline).
3. **HW Verification alignment to D117:** `HW_REMAINING.md` R-12/R-13/R-14 and `TEST_PLAN.md` B-09/B-19 still say pot leachate / distilled water / NUTRIENT cup; `sim3d/app.js` mentions distilled water.
4. **Evidence log** was reset at 01:03; it now holds tonight's test records. Re-set the TDS baseline after any later reset (it lives in the same DB).
5. **Open hardware items** unchanged from `07_verification/hardware/HW_REMAINING.md` (LED resistors R-02, TDS `AO` solder R-03, B-tests); B-16 button: a short press showed no extra off-cycle reading on Azure, check in Serial Monitor.

## Next session
- W: WiFi + backend (guide §5, `secrets.h`), then TDS baseline + 3 cups (B-09), camera (K), demo run-through (D), remaining B-tests (V).
