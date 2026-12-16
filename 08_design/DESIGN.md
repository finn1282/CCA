# SawitSense console: dashboard redesign (D104)

> Design member, 16 Dec. Scope: the live dashboard (`03_software/src/static/`) and the harvester view, on the **existing API unchanged** (05_api_spec v0.2.6). Working prototype in `prototype/`, screenshots in `screenshots/`, integration notes in `README.md`.

## 1. Direction

| | A. "Refined long page" | **B. "Operations console" (chosen)** |
|---|---|---|
| Idea | Keep the single scrolling page and grid; restyle cards, type and charts | App shell: nav rail + status rail + **six views that each fit one screen**, with the estate block map as the home view |
| Demo fit | The frame still has to scroll to each panel; beats 2 and 7 still need scrolling at 1920×1080 (D89) | Each beat opens a view that fits the screen with no scrolling at 1280×720 and 1920×1080 (measured, §9). The existing `#flow-card` style links still work |
| Look | Cleaner but still reads as a long report | Reads as an agritech operations console: dark, dense and calm, with status colour only where something needs action |
| Cost for Software | Low (CSS only) | Medium: new `index.html`, `styles.css`, `app.js` and `api.js` replace the old files. All logic is ported 1:1 and all old IDs are kept |

**Why B:** the stakeholder asked for modern and interactive, and the demo beats (D70, SCRIPT scene 8) are already one panel each, so one view per beat removes scrolling from the demo. The presentation frame keeps working because it navigates by fragment (`#mode`, `#flow-card`, `#rec-card`, `#cam-card`, `#harvest-card`, `#cascade-card`, `#ev-card`), and the router opens the view that contains that ID.

## 2. Layout per screen

Shell: **nav rail** (left, 4.75 rem: Estate, Decisions, Harvest, Screening, Evidence, then Models at the bottom; a red dot on Evidence when the chain is broken). The **status rail** across the top holds the brand / view title, mode, connection, chain, summaries, clock and the theme toggle. The second line holds the **model chips** (M1…NLP, each with its status label), which are visible on every view. The **offline banner** sits under the header when the backend is unreachable.

| View (rail) | Cards (grid at ≥ 1500 px · 1180–1500 · < 1180) | Demo beat |
|---|---|---|
| **Estate** (home) | Estate block map 1.18 fr · Recommendation + Live soil node 1 fr · Today on the estate (brief + latest-decisions feed) .86 fr. Below 1180 px: map and recommendation side by side, brief underneath | 0:00 header + map (`#mode`), NDVI layer click; 1:05 PLAIN cup FERTILISE (`#rec-card`) |
| **Decisions** | Decision flow (timeline, selected-summary callout, 7-step flow grid) 2.15 fr · Soil series (4 stacked band charts) 1 fr | 0:25 dry pot, 0:50 water (`#flow-card`) |
| **Harvest** | FFB ripeness camera (image + heat-map slider · grade, probabilities, explanation, M2 advice, last captures) 1.45 fr · Crew allocation (KPIs, crew slider, stacked bars) 1 fr | 1:20 Capture + slider (`#cam-card`); 1:45 crew 30→20 (`#harvest-card`) |
| **Screening** | Cascade: 1 Satellite (NDVI map, z-score bars with cut line, estate NDVI trend) › 2 Drone (tile picker, Run detector, boxes, KPIs, two threshold sliders) › 3 Ground-check list | 2:00 tile + Run detector (`#cascade-card`) |
| **Evidence** | Evidence chain (Verify + audit pack buttons, hash links, filtered table) 2 fr · MSPO coverage 1 fr | 2:30 Verify + MSPO audit pack (`#ev-card`) |
| **Models** | Model cards grid · Setup (TDS calibration and devices, collapsed) · data-source footer | Q&A |

## 3. Tokens

All in `prototype/styles.css` `:root` / `[data-theme]`. Dark is the default. Light is one click away (theme button, saved in `localStorage`) or set with `?theme=light`, so the presentation frame can choose to suit the room. **Decide at rehearsal on the real projector.**

| Token | Dark | Light | Meaning |
|---|---|---|---|
| `--bg` / `--surface` / `--surface-2` / `--surface-3` | #0a1210 / #111d19 / #172621 / #1e302a | #eef2ee / #fff / #f4f7f4 / #e7ede8 | page, card, inset, raised |
| `--ink` / `--ink-2` / `--muted` | #eaf3ee / #c4d3cb / #9db0a6 | #0f1a14 / #26352d / #4a5a51 | text levels |
| `--ok` ✓ / `--watch` ◆ / `--act` ▲ / `--none` – | #3ddc84 / #f5b13d / #ff6b6b / #7d9087 | #137a3a / #8f5400 / #c0262b / #5f6d66 | decision status (same as LED green/amber/red) |
| `--real` / `--prov` / `--sim` / `--info` / `--ai` / `--illu` | green / amber / violet #c4a2ff / blue #7cc0ff / cyan #5fdcec / orange #ffa060 | darker equivalents | honesty labels |
| `--brand` | #3fd58a | #13733f | primary buttons, selection, live trend line |
| `--focus` | #ffd166 | #9a5b00 | keyboard focus ring, deep-link flash |

Radii are 6 / 10 / 14 px. The card shadow is soft. Status fills are tints of the status colour (16–28 %) behind ink text, so text never sits on a saturated fill.

**Type:** system font stack only (no web fonts, offline-safe) with tabular numerals. The root size is `clamp(13.5px, 6px + .62vw, 19px)`, so 1280×720 and 1920×1080 show **the same layout**, scaled (≈ 14 px and 18 px base). Scale in rem: xs .81 · sm .875 · md 1 · lg 1.19 · xl 1.5 · 2xl 2.1 · 3xl 2.75 (the recommendation word). Labels are never below .7 rem; body text at 1280 is ≥ 13 px and at 1920 ≥ 16 px.

## 4. Components

- **Status pill** (header): a dot plus a word. The dot shape also changes (a round dot pulses while LIVE; a square means OFFLINE).
- **Honesty label** `.lab`: a tinted pill with a coloured border, a small square swatch and the **exact word** (`REAL DATA`, `PROVISIONAL`, `SIMULATED`, `RULE-BASED`, `KNOWLEDGE-BASED`, `AI-PHRASED`, `TEMPLATE`, `NOT AVAILABLE`, `ILLUSTRATIVE`, `LIVE`, `STALE`). Class = first word, as in the old `lab()`.
- **Block tile** (map): ID, a status glyph disc (✓ ◆ ▲ –), a big value, and a caption. A no-data tile has a dashed border. On the Soil layer, blocks without a sensor show **hint badges** from the other layers (`▲ NDVI`, `◆ crew partial`, `▲ crew deferred`, `▲ drone`), so the default layer is still informative. Selected = an ink ring plus a "selected" tag. The live-node tile has a pulsing dot.
- **Map hover card**: soil, NDVI z (flagged?), ripe bunches + over-ripe share, crew assigned/needed + status, bunches at risk, area/palms/planted, drone, MSPO (once loaded). It is labelled SIMULATED estate.
- **Recommendation**: an LED disc with a glyph, the action word in 3xl caps, the block + status kicker, a confidence meter, a ⚑ needs-review flag, the reason, rule rows (rule-ID chip, left border by severity), a "What would change it" box (counterfactual), the M6 line with its SIMULATED label, and review controls.
- **Flow step**: a numbered card with a severity top border and an arrow to the next step. The M6 path is shown as compact mono chips.
- **Charts** (Chart.js, vendored): theme-aware defaults, no vertical grid, few ticks, rounded bars, dark tooltips. The threshold-band plugin, action-change markers, z cut line and ⚠ risk labels are kept. The z bars are red only when flagged and grey otherwise, so the anomaly stands out. The estate NDVI line has a gradient fill.
- **Toast** (bottom right, `aria-live`): review logged, new bunch grade, failures.

## 5. Interaction and state rules

- **Deep links:** `#<any element id>` opens the view that holds it, scrolls the card into view and flashes it once. `#view-<name>` opens a view. Nav clicks use `replaceState`, so history stays clean.
- **Block map:** hover or focus shows the hover card. A click selects the block or clears it (the chip has ✕), and the selection filters the evidence table, MSPO coverage, crew chart (other bars dimmed) and ground-check list, as before. Arrow keys move between tiles. Clicking a crew bar or a z bar also selects that block.
- **Latest decisions feed** (Estate): a click opens Decisions on that record and turns off "follow newest".
- **Model chip** click opens that model card (Models view).
- **Live updates (subtle motion):** a new timeline dot scales in. A changed tile value flashes brand colour. A block whose action changes pulses twice. The recommendation word slides in when it changes. KPI numbers count up. Probability bars and MSPO bars grow. A new feed row has a short highlight. The LIVE dot pulses. All of this is CSS-only and switched off by `prefers-reduced-motion`. No animation loops except the LIVE dot and the skeleton shimmer.
- **States:**
  - *loading*: skeleton blocks in the tiles and brief.
  - *empty*: a dashed `.empty` box with the old wording (no camera result, drone not available, no palms to check, no soil readings).
  - *error*: an inline red message on the action (Verify failed, review failed) plus a toast.
  - *stale*: the Recommendation shows `STALE · reading N min old` when the server time minus `received_at` exceeds 120 s.
  - *offline*: when `/latest` fails, the pill shows OFFLINE, a red banner says "Backend not reachable · showing the last data received at HH:MM:SS UTC (N s ago)", cards desaturate and **write actions are disabled** (`.live-only`). It recovers on the next successful poll.
- **Polling budget unchanged** (S-32): `/latest` every 2 s; timeline/evidence/charts only when `evidence_count` changes; coverage/crew/brief every 30 s; models every 60 s; cascade/tiles once. The LLM is called only on a click or when the estate facts change (P3-m-2, PASS_D70_P1 m-3).

## 6. Honesty labels: where each appears

| Rule | New placement |
|---|---|
| M1 **PROVISIONAL** (D85/D89) | Header chip `M1 PROVISIONAL` (every view), camera card title, M1 step in the flow, model card |
| M5 REAL DATA / SIMULATED | Satellite stage title. The NDVI map layer shows the provenance label next to the layer switch (from `satellite.simulated`) |
| M6 / F2 **SIMULATED** | M6 line in the Recommendation, M6 flow step, `SIMULATED agronomy` on the card when a TDS rule fired, crew card title, map card title (`SIMULATED estate`), map hover card, harvester view header |
| Summaries TEMPLATE vs AI-PHRASED | Header pill `summaries: …`, brief card label, selected-decision label, Summary flow step label (`llm:` source → AI-PHRASED) |
| CLOUD vs LAPTOP | Header mode pill: `CLOUD Azure` (green) or `LAPTOP offline backup` (amber), from `/latest.mode` |
| live / stale / offline | Header connection pill, Recommendation label, offline banner |
| Drone ILLUSTRATIVE | Drone stage title, flow step, Drone map layer |
| **No metric numbers (D51)** | Kept: no accuracy, mAP or recall anywhere by default. Model cards show a metric only if `/models` returns one (it doesn't by default). The tiles' `gt_*` / `pred_*` counts are not shown |

## 7. Accessibility

- **Contrast:** every text/background token pair was checked with the WCAG formula (script run 16 Dec): dark theme minimum **6.1:1**, light theme minimum **4.8:1**. This covers ink on label tints, ink on block tints, button text, and status glyphs on their discs.
- **Status is never colour-only:** each status also has a glyph (✓ ◆ ▲ –) and a word (`ok`, `watch`, `act now`, `no data`, action names). Tiles, the feed and the evidence table show the glyph. Crew bars have a legend and ⚠ counts. Suspect boxes on the drone tile are solid red with a `▲ 0.83` tag, and palm boxes are dashed green.
- **Keyboard and screen readers:** blocks are buttons with `aria-label` and `aria-pressed`, timeline dots are focusable with Enter, the layer switch is a tablist, live regions are used for status, toasts and messages, and there is a visible 3 px focus ring. `prefers-reduced-motion` is honoured.
- The canvas images (camera, drone) have `aria-label`s, and their results are also given as text (grade, probabilities, counts).

## 8. Mapping: old → new

Every old ID is kept with the same meaning unless noted.

| Old element / panel / ID | New component (view) | Note |
|---|---|---|
| `header.top` brand + tagline | Status rail brand + view title | Tagline dropped (space) |
| `#mode` (CLOUD/LOCAL) | Mode pill (header) | **LOCAL now reads `LAPTOP offline backup`**; still the beat-1 anchor |
| `#conn` | Connection pill + `#offline-banner` (new) | Adds STALE/OFFLINE detail |
| `#chain-chip`, `#nlp-chip`, `#clock` | Header pills | Same text |
| `#model-chips` (`.mchip`) | Model chip row (header line 2) | Chips are clickable and open the model card |
| `#brief-card`, `#brief`, `#brief-chip` | Today on the estate (Estate) | Plus a new latest-decisions feed `#feed` |
| `#sel-brief`, `#sel-chip` ("Selected decision") | Callout above the flow (Decisions) | **Moved** from the brief card. Hidden below 1500 px width, where the Summary step shows the same text and label |
| `#map-card`, `#layers`, `#map`, `#map-legend`, `#map-filter` | Estate block map (Estate) | **SVG → HTML button grid** (`.blk[data-b]`), plus hover card `#map-tip`, layer provenance `#layer-lab`, hint badges |
| `#flow-card`, `#flow-follow`, `#timeline`, `#flow` | Decision flow (Decisions) | Timeline is drawn at true pixel width (no stretched dots). Flow is a grid of numbered steps |
| `#soil-card`, `#soil-dev`, `#tiles` | **Split:** `#soil-dev` + `#tiles` → new `#live-card` (Estate); `#soil-card` = series charts (Decisions) | `#soil-series-dev` added |
| `#ch-moist`, `#ch-ph`, `#ch-tds`, `#ch-temp` | Soil series (Decisions), stacked | Same bands plugin |
| `#rec-card`, `#rec-sim`, `#rec-main` (`.led`, `.act`), `#rec-conf`, `#rec-reason`, `#rec-actions`, `#rec-cf`, `#rec-ml`, `#rec-ev`, `#ovr-act`, `[data-review]`, `#rec-review` | Recommendation (Estate) | Adds `#rec-block`, `#rec-age` |
| `#cam-card`, `#cam-lab`, `#cam-model`, `#cam-canvas`, `#cam-empty`, `#cam-opacity`, `#cam-op-v`, `#capture`, `#cam-msg`, `#cam-res`, `#cam-probs`, `#cam-exp`, `#cam-adv`, `#cam-strip` | FFB ripeness (Harvest) | Same |
| `#harvest-card`, `#hv-risk`, `#hv-spare`, `#crew`, `#crew-v`, `#ch-crew`, harvester link | Crew allocation (Harvest) | Link has `id="harvester-link"` |
| `#cascade-card`, `#sat-lab`, `#sat-src`, `#sat-img`, `#ch-z`, `#ndvi-chart`, `#ndvi-none`, `#drone-lab`, `#tile-pick`, `#tile-run`, `#drone-msg`, `#drone-canvas`, `#drone-empty`, `#palm-th(-v)`, `#gano-th(-v)`, `#palm-n`, `#gano-n`, `#drone-note`, `#ground-basis`, `#ground-list` | Screening cascade (Screening) | `#sat-src` now also carries `satellite.attribution` (Copernicus) |
| `#ev-card`, `#chain`, `#verify`, `#verify-msg`, `#ev-kind`, `#ev-nonok`, `#export`, `#ev-tbl` | Evidence chain (Evidence) | Verify + audit pack moved into the card header |
| `#mspo-card`, `#mspo-scope`, `#mspo` | MSPO coverage (Evidence) | Adds KNOWLEDGE-BASED label |
| `#models-card`, `#models` | Models (Models) | Cards get `id="mcard-<ID>"` |
| `#cal-card`, `#cal-dev`, `#cal-base`, `#cal-margin`, `#cal-latest`, `#cal-save`, `#cal-msg`, `#dev-list` | Setup (Models), collapsed | Same |
| `footer.foot` (data sources) | Footer on the Models view | **Moved** off the other views. Copernicus and drone-data attributions still show on the Screening view next to the data |
| `harvester.html` (`#ripe`, `#jobs`) | Restyled mobile view, light theme, same API calls | Uses `api.js` |

Nothing was removed. The only moves are the `sel-brief` callout, the live tiles, and the footer, as noted above.

## 9. Fit check (measured, headless Chromium, prototype fixtures)

View content height vs viewport (no scroll when equal): **1920×1080: every demo view fits** (Estate, Decisions, Harvest, Screening, Evidence, offline). **1280×720: every demo view fits**. Models scrolls, but it is not a demo beat. A 1000-px-wide frame (today's 130 % zoom in the presentation) scrolls, as it does now. With this design the frame can run at **100 % zoom**, because the type already scales with width (see README).

## 10. Proposals (need API changes; not assumed by the prototype)

| # | Wish | Proposed change | Why | Without it |
|---|---|---|---|---|
| P1 | Live state for **all 9 blocks** on the Soil layer | none needed if more nodes post readings; otherwise a `GET /blocks/summary` with per-block latest action, NDVI z, crew status and drone flags in one call | One call instead of 3–4 for the map and hover card | Client joins `/latest`, `/harvest/plan`, `/satellite`, `/screening` (works today) |
| P2 | MSPO layer without 9 calls | `GET /compliance/coverage?by_block=true` → `{block_id: {ok,total}}` | The MSPO layer makes one call per block (user action only) | Keep the per-block loop (as today) |
| P3 | Reading-age stale flag | `latest.soil[].age_s` (server now − captured) | Client uses server_time − received_at; fine | Keep the client calculation |
| P4 | Drone tile result for the map's Drone layer per block | `stage2_drone.blocks[]` | Today only DEMO-A1 can show drone data | Keep illustrative DEMO-A1 only |
| P5 | Block geometry | `GET /estate/blocks` with grid position / polygon | The map derives position from the last two ID characters (`A1` → row A, col 1), as the old code did | Keep the ID rule (works for the demo estate) |
