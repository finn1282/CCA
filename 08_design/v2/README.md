# SawitSense dashboard v2 (D114): Field Operations Console

This is a drop-in replacement for `03_software/src/static/`. The files keep the integrated paths (`/static/...`) and
`window.SAWIT_CONFIG = { live: true }`. Research and the v1 diagnosis are in [RESEARCH.md](RESEARCH.md).

## Files

| File | Status |
|---|---|
| `index.html` | New desktop shell: sidebar, top bar, status bar, 12-column views. Every v1 element ID is kept. |
| `style.css` | Rewritten: 12-step neutral tokens (dark and light), fixed type scale, bento grid, SVG map, KPI strip, palette, toasts. |
| `app.js` | Same data flow, polling budget (S-32) and honesty rules as the integrated file, including Software's P10b fixes. New: KPI sparklines, SVG estate map, feed, command palette, toasts, crosshair and gradient charts, view transitions. |
| `api.js` | Unchanged copy of the integrated file. |
| `harvester.html` | Same page, mapped to the new tokens. |
| `assets/icons.svg` | 42 in-house outline icons. `app.js` fetches the sprite once from the same origin and inlines it. |
| `assets/fonts/InterVariable.ttf` + `LICENSE-Inter-OFL.txt` | Inter 4.1 (OFL), copied from the local system package. |
| `vendor/chart.umd.min.js` + licence | Unchanged. |

## Layout, primary size 1600×810 (laptop 1920×1080 at scale 1.2)

- **Estate:** KPI strip across the top, holding 4 soil tiles with sparklines, an air/link tile and an "Estate today" tile (SIMULATED) with bunches at risk, NDVI-flagged blocks and records chained. Below it are three columns:
  - SVG estate map (5 columns).
  - Recommendation with the estate brief under it (4).
  - Latest-decisions feed (3).
- **Decisions:** the timeline across the full width, the selected-decision summary, the decision flow as a 7-step horizontal pipeline, then the 4 soil charts in a row.
- **Harvest:** camera (7 columns), crew allocation (5).
- **Screening:** the 3 stages side by side.
- **Evidence:** chain and table (8), MSPO coverage (4).
- **Models & setup:** a reference page. It scrolls, and that is deliberate.

## Kept behaviour (checklist for Software)

- **Presentation anchors:** `#mode`, `#flow-card`, `#rec-card`, `#cam-card`, `#harvest-card`, `#cascade-card`, `#ev-card` and `#mcard-<id>` work as before. Every element ID from v1 `index.html` is still present.
- **Hash router:** `#<element-id>` opens the view that contains the element and flashes its card. `#view-<name>` opens a view.
- **Keyboard:** single-letter keys are untouched, so the presentation frame's F/O/S/U/T/B keys still work. The only new shortcut is Ctrl/Cmd+K, which opens the command palette. The palette only navigates and runs read-only actions (switch view or layer, select a block, open a record, Verify, theme). It never writes.
- **Honesty labels are all kept:**
  - M1 PROVISIONAL, on the camera card and in the status bar.
  - REAL DATA / SIMULATED / ILLUSTRATIVE / KNOWLEDGE-BASED / RULE-BASED.
  - TEMPLATE / AI-PHRASED (brief, selected decision, flow).
  - CLOUD / LAPTOP (`#mode`).
  - LIVE / STALE / OFFLINE (conn pill, `#rec-age`, map layer label).
  - D51: no metric numbers by default. The internal test results stay inside a collapsed `<details>` on the model cards.
- **Software fixes kept:**
  - STALE and greyed chips while offline (`markChips`), with "chain: last checked HH:MM:SS".
  - The 401/403 token banner.
  - `?api=` is ignored when live (`api.js` is unchanged).
  - `rec-reason` / `rec-ml` tooltips.
  - Chart title padding.
  - The map re-renders when the live state flips.
  - The estate brief is fetched as a template first, and the LLM is called only when the facts change.
- **Polling is unchanged:**
  - `/latest` every 2 s.
  - Timeline, evidence and charts only when `evidence_count` changes.
  - Coverage, crew and brief every 30 s.
  - Models every 60 s.
  - Cascade and tiles once.
  - The sparklines reuse the `/readings` call the charts already make, so there are **no new endpoints and no extra requests**.

## Test results

Headless Chromium against the local app (simulator data, LAPTOP mode), served through a local proxy that puts v2 under `/static/`:

| Viewport | Demo views scroll? | Console errors | External requests |
|---|---|---|---|
| **1600×810 (primary)** | no | 0 | 0 |
| 1366×768, 1536×864, 1920×1080, 2560×1440 | no | 0 | 0 |
| 1920×1080 at 125 % (1536×864 CSS) and 150 % (1280×720 CSS) | no | 0 | 0 |

The test also checked that no card, stage or KPI tile clips its content. The only remaining hits are the deliberate connector lines between flow steps.

Interactions checked:
- NDVI layer and hover tooltip.
- Block select: the inspector line appears and the feed, evidence, crew, MSPO and ground list are filtered.
- Ctrl+K palette.
- Light theme.
- Run detector: 5 palms, 1 suspect, logged as evidence.
- Verify chain.
- Lime scenario: the KPI tile, map parcel and recommendation turn red.
- Offline: `/api` returns 503, the banner appears, chips grey to STALE, and everything recovers on its own.
- Harvester page on mobile (390×844).

`prefers-reduced-motion` turns off every animation and the view transitions.

## Integration notes

1. Copy `index.html style.css app.js api.js harvester.html assets/ vendor/` over `03_software/src/static/`. The old inline icon sprite is gone, and the new one lives in `assets/icons.svg`, so `/static/assets/` has to be served. It already is, under the same static mount.
2. Nothing in the API changes. `/satellite.aoi` (if present) drives the scale bar. Without it, the bar is hidden.
3. The font is 880 KB, preloaded and cached. If the B1 cold start matters, `font-display: swap` falls back to the system UI font, so nothing blocks.
4. The prototype fixture switcher in `app.js` only runs when `SAWIT_CONFIG.live` is false. The live build never shows it.
5. Browser support: CSS `color-mix()`, container queries and `:focus-visible` need Chrome/Edge 111+, Firefox 113+ or Safari 16.2+. View Transitions are optional.

## Screenshots (`screenshots/`)

- Best first:
  - `10-primary-mode-1600x810.png`
  - `17-primary-lime-act-now-1600x810.png`
  - `10-primary-flow-card-1600x810.png`
  - `11-primary-ndvi-hover-1600x810.png`
- `10-primary-*`: every view at 1600×810.
- Primary-size states:
  - `12` light theme
  - `13` detector run
  - `14` command palette
  - `15` offline banner
  - `16` harvester mobile
- `20-matrix-*`: the other sizes and zoom levels.
- `00-v1-baseline-*`: integrated v1 at 1600×810, for comparison.
