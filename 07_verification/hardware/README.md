# 07_verification/hardware: README

## Status
**D60 Pass 2 complete (12 Dec 2026): pass with 1 major.** This re-checked the 400-point re-layout (D61) at `0d82046`. H60-01…10 are closed; H60-05 is closed as docs-only per D61.

New defects:
- **H60-11 (major):** the red LED cathode jumper j6 sits under the OLED module, and its rail hole B−8 touches the OLED edge.
- **H60-12…14 (minor):** BB400 width misquoted (53.3 mm boards may fit with rails attached); Wokwi W-14 fallback; a markdown table break in the guide.

Checks: hole map ✓, checker 229/229 + 17 mutations ✓, viewer steps 0–9 ✓ on localhost. Details are in `PASS_D60.md` § "Pass 2".

*Pass 1 of D60 (same day): pass with 2 majors.* This pass checked the 3D viewer, the Wokwi kit and the 30-pin doc fixes: `PASS_D60.md` (defects H60-01…09). Pin truth, electrical safety, `diagram.json` and `secrets.h` pass. The checker scores 221/221 and caught all 14 mutations. The viewer renders on localhost with no CDN requests.

Its two majors were H60-10 (830-point layout) and H60-01 (boards butted); both are closed in D60 Pass 2.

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
**10 open: 2 major, 8 minor, 0 blockers.** D60 Pass 2: 1 major + 3 minor. Pass 2 (Nov): 1 major + 5 minor. H60-01…10 closed.

| ID | Sev | Owner | One line |
|---|---|---|---|
| H60-11 | major | Hardware | Red LED cathode jumper BB2 j6 is under the OLED body; B−8 touches its edge. Keep row-j/rail holes at column ≥ 9; add a footprint check |
| H60-12 | minor | Hardware | DigiKey BB400 is 83.8 × 53.3 mm (cited as 84.0 × 54.3); on 53.3 mm boards rails-attached ≈ 10 holes may fit; fallback text unproven |
| H60-13 | minor | Hardware | Wokwi W-14 "pull its SIG wire" won't give a null moisture reading |
| H60-14 | minor | Hardware | Guide :84–85 has no blank line after the hole table, so the paragraph renders as a table row |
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
| `PASS_D60.md` | D60 Pass 1 (3D viewer, Wokwi kit, 30-pin doc fixes, H60-01…10) and Pass 2 (400-point re-layout re-check, H60-11…14), checker mutation tests, stakeholder physical checks |
| `HW_REMAINING.md` | D94 ordered readiness checklist before the demo (25 items, R-01…R-25) for the build coach |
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
- **Outside 02_hardware, still "NodeMCU"** (after D61): `components.md:3`, `04_technical/TECHNICAL_SUMMARY.md:140`, `01_research/05_hardware_notes.md:10,48`. `00_lead/briefs/hardware_sim.md:23` ("830-point") is a historical brief.
- **Next pass trigger.** The H60-11 fix (re-check the hole table, the viewer and the new footprint check), the stakeholder's board width, Wokwi W-00 or breadboard results. Also any of: the D-17/D-13/D-14/D-15 fixes, the Software D-16 fix, the stakeholder's compile logs, the Azure URL, or bench results.

## Open issues for Lead
1. D-17 is rated major because, under D43, the stakeholder's compile is the firmware's first ever. The guide is the only safety net.
2. INTERFACES says `age_s` is "0 for fresh readings", but the firmware sends the true time since capture (≈2 s or more). This is harmless; consider rewording it to "seconds since capture".
