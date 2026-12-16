# 05 — Live Demo Plan (hardware side of the D70 demo)

> Owner: Hardware, for Presentation. The demo is scene 8 of the 12:30 talk (7:30–10:15, **8 beats, 2:45**; `06_presentation/SCRIPT.md` scene 8, `STORYBOARD.md` §3, `REHEARSAL.md`). It walks the D70 dashboard; the hardware supplies the live soil readings (beats 2–4) and the camera capture (beat 5). Contract: INTERFACES v0.2.6, firmware 0.2.6 (unchanged).
> **D89 (14 Dec 2026):** this plan now matches the presentation: dry pot → water → **PLAIN cup only** → camera on a printed **D1 (Indonesian) held-out test photo** (D85). The NUTRIENT cup beat is dropped on stage ("skip fertilising after fertiliser" is said, not shown); the NUTRIENT cup stays as an optional rehearsal check (§7). Hosting: **Azure primary, laptop offline backup**, devices and laptop on the **phone hotspot** (D70d).

## 1. Roles
| Role | Who | Does |
|---|---|---|
| Presenter | [Member 3] (demo 0:00–1:45), then [Member 4] (1:45–2:45) | [Member 3] speaks the soil beats, presses the node's send button, pours the water, dips the probes; [Member 4] takes over after the camera beat (crew → Screening → Evidence) (D109) |
| Operator | [Member 2] | Laptop: advances beats, does every dashboard click and runs the photo upload (`~/sawitsense_demo_photos/upload.sh`, D118), heat-map slider, Tamper/Undo), calls fallbacks (F/O/S/U, `REHEARSAL.md` §4) |
| Cups | [Member 1] | Stands by the cups: rinses the probes and holds the PLAIN cup ready, so [Member 3] only dips and presses |

## 2. Script (demo-relative time; master clock = 7:30 + t)
Hardware beats in **bold**; lines are in `SCRIPT.md` scene 8 (the presenter says those, not this table).

| t | Beat | Table action | What the audience sees |
|---|---|---|---|
| 0:00 | 1 Header + map | — (pot dry, probes + DS18B20 in **REFERENCE**, start state D-10) | Model chips, estate map, NDVI layer |
| **0:25** | **2 Dry pot** | Press the node's send button | Red LED, OLED **IRRIGATE** "moist 24%<30%" (only rule firing: pH OK, TDS ≈ baseline); dashboard decision flow: reading → rule → tree → IRRIGATE + counterfactual → summary → hash |
| **0:50** | **3 Water** | Pour ~100 mL water, press send | Moisture rises → **OK, green** (D117 two-cup set-up with REFERENCE pH > 6.5: **WATCH, amber** — say "watch: pH above 6.5"); new dot on the timeline, new hash link |
| **1:05** | **4 PLAIN cup** | [Member 1] hands over the PLAIN cup (tap water, D117); probes + DS18B20 in, press send | TDS < 0.7 × baseline → amber **FERTILISE**, labelled **SIMULATED agronomy**. "Skip the next round after fertilising" is **said only** (no NUTRIENT cup) |
| **1:20** | **5 Camera** | Operator runs `cd ~/sawitsense_demo_photos && ./upload.sh 1_ripe_FullyRipe1032.jpg` (a **D1 held-out test photo**, posted as cam-01; the ESP32-CAM is not used, D118); speaker says it is an uploaded photo; operator slides heat-map opacity | Grade + confidence + heat-map; **no accuracy figure** (D51); spoken: public Indonesian dataset, provisional for Malaysian bunches (D85) |
| 1:45 | 6 Crew | — | Crew allocation (simulated) |
| 2:00 | 7 Cascade | — | NDVI → drone tile → ground-check list |
| 2:30 | 8 Verify | — | Chain links green, MSPO audit pack |

**Cut rules (X-08, SCRIPT.md):** past **8:35** when the water beat ends → skip the PLAIN cup beat (probes stay in REFERENCE). Past 9:15 after the camera beat → skip crew (never the camera). Hard stop 10:15.
**pH settle time:** on stage the probes sit in PLAIN only ~10–15 s before send, not the 60 s used in calibration. The rehearsal check in §6 is therefore done at **15 s**.

## 3. Backend: Azure primary, laptop offline backup (D70d, supersedes the D39 laptop-primary option)
- Both boards: `API_BASE` = the Azure App Service URL (`https://…azurewebsites.net`, OLED tag **CLOUD**); `API_BASE_LOCAL` = the laptop's IP on the phone hotspot, port 8000 (OLED tag **LAN** if used). Steps: `03_software/deploy/DEPLOY_AZURE.md` §7–8.
- The laptop runs the same API as a standby with the **same `SAWIT_DEVICE_KEYS`**; nobody opens its dashboard unless the operator presses **F**.
- Both devices **and the presentation laptop** join the **phone hotspot** (no venue Wi-Fi). `WIFI_SSID_2` may hold a spare network but is not planned for use.
- If Azure fails on stage, the nodes switch to LAN by themselves and retry the cloud every 5 min; the operator presses **F**. The two backends keep separate evidence logs (after F, the chain shown is the laptop's).

## 4. Setup timeline (venue)
| T− | Task |
|---|---|
| Day before | Full rehearsal on the **same phone hotspot**, power and projector, against the Azure URL (`REHEARSAL.md` §3); calibrate moisture; charge power bank + phone. Pick and pre-check the **D1 test photos** (§4a) |
| Morning | pH two-point calibration (`04_calibration.md` §2), set `cal_id`; prepare cups (fresh buffers; REFERENCE = tap water + fertiliser, PLAIN = tap water from a bottle brought from the same tap, D117) |
| 30 min | Azure `GET /api/v1/health` green; start the laptop backup with the same `SAWIT_DEVICE_KEYS`; laptop and both devices on the hotspot; 3 warm-up readings + one photo upload against Azure (first calls load the models) |
| 15 min | Table layout (`02_system_design.md` §7); power bank → soil node; laptop USB → CAM |
| 10 min | Both nodes joined (OLED network page shows IP and **CLOUD**; CAM Serial shows IP) |
| 8 min | **TDS baseline (pre-demo calibration, still needed):** probes in **REFERENCE** → set the TDS baseline in the dashboard calibration panel (`04_calibration.md` §3). FERTILISE fires only against this baseline (< 0.7 ×), so without it the PLAIN beat shows nothing. Dip-check PLAIN (FERTILISE at 15 s), rinse, probes back to REFERENCE. CAM framing with `/preview` |
| 5 min | Dry soil check (IRRIGATE only showing); probes rinsed and in REFERENCE; PLAIN cup with [Member 1]; D1 print by the camera stand |

### 4a. Camera photo (D85)
- Use only **D1 (Indonesian) photos from the model's held-out test split**, never training/validation and **not D2 FFBtest** photos (the shipped M1 grades D2 poorly). Pick them with `03_software/training/ripeness/d1_test_photos.py` (must print `OK: counts match the shipped model's test split`; steps in `03_software/06_implementation_guide_beginner.md` §9).
- Print 1–2 per class in colour, about A5, bunch filling most of the page; attribution (CC BY 4.0) on the back.
- **Pre-check (D118):** the four photos in `~/sawitsense_demo_photos/` were scored with the shipped M1 (ripe 99.8 %, backup ripe 99.6 %, underripe ≈ 100 %, unripe 99.9 %; internal check, not shown on screen, D51). Upload one once before the presentation to confirm the camera key works.
- Keep the **original file** of the stage print on the laptop as the camera-offline fallback (`REHEARSAL.md` §4, `CAMERA_CMD`), not a phone photo of the print.

## 5. Fallbacks (operator calls it; presenter keeps talking)
| Failure | Symptom | Fallback | Time |
|---|---|---|---|
| Hotspot has no internet / Azure down or slow | OLED tag CLOUD → **LAN**; health light red | Nodes already post to the laptop; operator presses **F** | 5 s |
| TLS certificate error (HTTP −1 on cloud only) | LAN tag, laptop base works | Continue on the laptop (F); do **not** reflash on stage | 0 s |
| Hotspot lost completely | OLED **LOCAL** + "NO NET", buffer count rising | Decisions continue on OLED/LEDs (LOCAL); operator presses F, then **S** (simulator against localhost) to keep the beats; buffered readings replay with `buffered:true` and `age_s` when the link returns | 10 s |
| Node readings don't arrive, backend up | No new dot after send | Operator presses **S** and runs the simulator command | 10 s |
| Photo upload fails | `upload.sh` prints an error / no new result | Check Azure health and the camera key in `~/secrets.txt`; laptop backup: `./upload.sh <photo> http://localhost:8000` | 10 s |
| Camera offline / CAM brownout loop | CAM unreachable; Serial "Brownout detector was triggered" | Operator presses **S** and runs the camera command (posts the checked D1 original file as cam-01). Later: move the CAM to the 2-port power bank / shorter cable | 10 s |
| Sensor reads `--` | OLED `--`, payload `null`; all soil sensors null → amber **NO DATA** | "Failed sensors are sent as null, never faked" — reseat the wire, continue | 0 s |
| Running long | Presenter clock amber/red | Cut rules in §2 (skip PLAIN beat first) | — |
No recorded-video fallback (D48): if everything fails, finish the beats verbally on the OLED/LEDs and move on at 10:15.

## 6. Pre-show checklist
- [ ] `secrets.h` filled on both boards: hotspot SSID, `API_BASE` = Azure URL, `API_BASE_LOCAL` = laptop IP on the hotspot (fixed IP if the phone allows), device keys, root CA
- [ ] Laptop backup started with the same `SAWIT_DEVICE_KEYS` as Azure; dashboard opened on Azure only
- [ ] Power bank stays on ≥ 15 min at node load (auto-off test); laptop sleep off, USB ports stay powered
- [ ] pH calibrated today, `cal show` slope 0.16–0.19 V/pH, `cal_id` = today
- [ ] REFERENCE cup = **tap water + fertiliser** (D117); **TDS baseline set from it**
- [ ] pH check 1: REFERENCE reads **4.2–6.5** (OK, green). If it reads > 6.5 (WATCH, amber), the start state is amber: the 17 Dec test records the reading and the choice (accept, or acidify/change REFERENCE) in `build_log.md` (D117)
- [ ] pH check 2: PLAIN reads **not below 4.0 at 15 s** after dipping (stage timing; else LIME outranks FERTILISE)
- [ ] PLAIN reads < baseline × 0.7 → FERTILISE
- [ ] Start state: pot dry (< 30 %), probes in REFERENCE, OLED shows IRRIGATE only
- [ ] Cups labelled and filled (REFERENCE, PLAIN); rinse under the tap / water bottle, never in PLAIN; paper towels; tray
- [ ] D1 held-out test print(s) (§4a), pre-checked through `/infer`; attribution on the back; original file on the laptop
- [ ] CAM framing checked with `/preview` (about 30 cm; 25–40 cm works)
- [ ] No analog wire on an ADC2 pin; pH pin ≤ 3.1 V (Verification checks [ESPFAQ] [RAW-PH])

## 7. Optional / rehearsal only (not on stage)
- ~~**NUTRIENT cup**~~: dropped (D117, two cups only). The "skip after fertilising" rule is said aloud only; TEST_PLAN B-09 is not run on hardware.
- **Acidic cup** → red **LIME** "pH 3.8<4.0": rehearsal check only (no lime beat since D48).
