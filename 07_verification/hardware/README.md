# 07_verification/hardware: README

## Status
**D60 pass complete (12 Dec 2026): pass with 2 majors.** This pass checked the 3D viewer, the Wokwi kit and the 30-pin doc fixes: `PASS_D60.md` (defects H60-01…09). Pin truth, electrical safety, `diagram.json` and `secrets.h` pass. The checker scores 221/221 and caught all 14 mutations. The viewer renders on localhost with no CDN requests.

Major open defects:
- **H60-10:** the layout assumes 830-point boards. The stakeholder has 2 × 400-point (30-column) boards, so a re-layout is pending; the geometry will be re-verified after it.
- **H60-01:** the instruction to push BB2 against BB1 is wrong. The 10-hole header spacing needs a ~7–8 mm gap set by the ESP32, and this applies to any re-layout.

**Pass 2 complete (23 Nov 2026).** This pass re-ran the static review and the backend integration checks against INTERFACES **v0.2.4**.

Not done here:
- **Compiling** is a **stakeholder build step** (D43/D44: no ESP32 core is installed on this machine).
- **Bench tests** wait for the person holding the parts.

## Latest pass
`PASS_D60.md` (12 Dec 2026) covers `02_hardware` at `3acd769`: `sim3d/`, `wokwi/`, and the D60 edits to `02_system_design.md`, `03_bom.md` and `06_assembly_guide_beginner.md`.
- The firmware has not changed since Pass 2.
- It ends with a list of physical checks for the stakeholder: count 10 holes between the headers, the rail strip and the gap, split rails, module label orders, and Wokwi W-00.

Previous: `PASS_2_REPORT.md` covers:
- `02_hardware` at `873a615` (soil_node 0.2.3, cam_node 0.2.2)
- backend `03_software/src` at `47b18ff`

Results:
- 11 of 12 Pass 1 defects closed; D-07 accepted.
- Integration: 30/32 (1 fail → D-16, 1 n/a).
- 3-cup TDS demo logic matches the backend rules.

## Open defects
**16 open: 3 major, 13 minor, 0 blockers** (D60: 2 major + 8 minor; Pass 2: 1 major + 5 minor).

| ID | Sev | Owner | One line |
|---|---|---|---|
| H60-01 | major | Hardware | "Push BB2 against BB1" can't give 10 holes; it needs a ~7–8 mm gap set by the ESP32 (guide :31, sim3d README :44, wiring.json step 0) |
| H60-10 | major | Hardware | Layout built for 830-point (cols to 61); the stakeholder has 2 × 400-point (30 cols). Re-layout, then re-verify |
| H60-02 | minor | Hardware | 25.4 mm header spacing has no datasheet source; add a "count 10 holes" check to guide §2 |
| H60-03 | minor | Hardware | BB830 datasheet link is 404; MB-102 is 55 mm |
| H60-04 | minor | Hardware | Wokwi pot→mV assumed linear; W-14 NO DATA may show IRRIGATE. Add a W-00 `raw` calibration step |
| H60-05 | minor | Hardware | `raw` reads TDS with excitation off, so TDS mV is always ≈ 0 |
| H60-06 | minor | Hardware | W-15 PO/pH numbers; LIME edge ignores 1-dp rounding (pot ≥ 630) |
| H60-07 | minor | Hardware | "tds=150ppm (0.3V)" vs formula 119 ppm (guide :63, viewer step 6) |
| H60-08 | minor | Hardware | Wokwi boot-serial numbers; WiFi may connect on the 2nd cycle |
| H60-09 | minor | Hardware | Viewer cosmetics: stale tooltip, step `view` not applied, clipped USB label |
| D-17 | major | Hardware | Beginner guide can't yet carry a first-time compile: no Verify step, no success line, no compile-error table, incomplete CLI |
| D-13 | minor | Hardware | Any 4xx outranks a transport error, so readings are dropped (for example a stopped Azure app returns 403) |
| D-14 | minor | Hardware | If the laptop is the primary in `API_BASE`, laptop results are tagged CLOUD |
| D-15 | minor | Hardware | 3-cup demo: the REFERENCE pH must be 4.2–6.5 (tap water → WATCH); PLAIN pH drift < 4 → LIME |
| D-16 | minor | Software | `/latest` picks by highest seq, so it freezes after a seq restart (NVS erase) |
| D-18 | minor | Hardware | Header comments say fw 0.2.0 |

Closed in Pass 2: D-01…D-06 and D-08…D-12. Accepted: D-07.

## Outputs
| File | Content |
|---|---|
| `TEST_PLAN.md` | All test cases with current status, including the stakeholder compile commands (§E) and bench tests B-01…B-18 |
| `PASS_1_REPORT.md` | Pass 1 (v0.2.1) results and defects D-01…D-12 |
| `PASS_2_REPORT.md` | Pass 2 (v0.2.4) re-check, new defects D-13…D-18, integration log |
| `PASS_D60.md` | D60 pass: 3D viewer, Wokwi kit, 30-pin doc fixes, checker mutation test, defects H60-01…09, stakeholder physical checks |
| `README.md` | This file |

## Inputs used
- SPEC, PROJECT_PLAN, DECISIONS (D17, D21, D25–D44), INTERFACES v0.2.4
- `01_research/05_hardware_notes.md`
- `02_hardware/*`, `03_software/src`

New source keys, still to be added to `01_research/sources.md`:
- [ESP32-DS]: Espressif *ESP32 Series Datasheet* v5.3, https://documentation.espressif.com/esp32_datasheet_en.pdf
- [AZ-CA]: Microsoft Learn *Azure Certificate Authority details*, https://learn.microsoft.com/en-us/azure/security/fundamentals/azure-ca-details

## Handoff notes
- **Integration harness.** It is a Python script kept outside the repo; it replays the firmware's exact requests. To reproduce:
  1. Run `SAWIT_RUNTIME_DIR=<tmp> ../.venv/bin/uvicorn app.main:app --port 8899` from `03_software/src`.
  2. Run the INT cases in TEST_PLAN §F. Demo keys: `soilnode-01:demo-soil-key`, `cam-01:demo-cam-key`.
  3. Always stop the server afterwards.
- **TLS check (host side).** Extract the PEM blocks from `secrets.h.example`, then run `openssl s_client -connect example.azurewebsites.net:443 -CAfile <pem>`. It should report `Verify return code: 0`.
- **Compile.** Do not install the ESP32 core here (D43). The stakeholder runs TEST_PLAN §E and sends back the logs plus `core list`/`lib list`.
- **Bench order.** B-01 (pH PO max, with PO disconnected) must come **before** PO is wired to GPIO35.
- **D60 viewer check.** Run `python3 -m http.server 8765 --bind 127.0.0.1` in `02_hardware/sim3d`, open one tab on localhost only (D53), then stop the server. The checker mutation scripts ran on a scratch copy outside the repo. To repeat them, copy `sim3d/`, `wokwi/` and `firmware/` into a temporary `02_hardware/` and edit there.
- **Outside 02_hardware: NodeMCU wording for the Lead** (D60): `components.md:3`, `04_technical/TECHNICAL_SUMMARY.md:140`, `01_research/05_hardware_notes.md:10,48`, `00_lead/SPEC.md:40,47`, `00_lead/briefs/hardware.md:17`.
- **Next pass trigger.** The H60-10 re-layout (re-verify geometry, hole map, viewer and checker), the H60-01 fix, or the stakeholder's Wokwi or breadboard results. Also any of: the D-17/D-13/D-14/D-15 fixes, the Software D-16 fix, the stakeholder's compile logs, the Azure URL, or bench results.

## Open issues for Lead
1. D-17 is rated major because, under D43, the stakeholder's compile is the firmware's first ever. The guide is the only safety net.
2. INTERFACES says `age_s` is "0 for fresh readings", but the firmware sends the true time since capture (≈2 s or more). This is harmless; consider rewording it to "seconds since capture".
