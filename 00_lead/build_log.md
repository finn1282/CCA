# Build Log — SawitSense hardware (kept by the build coach, `briefs/build_coach.md`)

## Setup
- Computer: Arch Linux, Arduino IDE 2.x installed. ESP32 board package: confirm "esp32 by Espressif Systems" 3.x is installed.
- Serial permission: `uucp` group (not yet confirmed).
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
| T0 Blink on GPIO2 | ⏳ in progress: Blink loaded, `LED_BUILTIN` → `2` explained | 2026-12-12 | |
| T1 First Verify/Upload `soil_node.ino` | ⏳ | | |
| 0 Boards + rails | ⏳ | | |
| 1 LEDs + button | ⏳ stakeholder has started wiring LEDs (with 4.7k stand-ins) | 2026-12-12 | |
| 2 OLED · 3 Moisture · 4 DS18B20 · 5 DHT22 · 6 TDS · 7 pH | ⏳ | | |
| Calibration · WiFi/backend · Camera · Demo · B-01…B-16 | ⏳ | | |

## Open issues
- LEDs will be dim with 4.7k; buy 220–330 Ω before the demo.
- Viewer not visually re-checked since commit 1a96a39. Ask the stakeholder whether the holes in `sim3d/` match their boards.

## Next session
- Finish T0 (Blink upload; hold BOOT if stuck at "Connecting…"), then T1, then step 0/1 checks.
