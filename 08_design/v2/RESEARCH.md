# v2 research notes (D114)

What I took from current dashboards and design systems, and where it landed in v2.
I searched with generic terms only (no project or personal details).

| Source | What it says | What v2 does with it |
|---|---|---|
| Linear UI redesign, [how we redesigned](https://linear.app/now/how-we-redesigned-the-linear-ui) and [design refresh](https://linear.app/now/behind-the-latest-design-refresh) | The theme comes from 3 variables (base, accent, contrast). Visual noise is cut, inactive navigation text is muted, icons are smaller, and status comes first. | One neutral scale plus one green accent. Inactive sidebar items are muted. Icons are 15–18 px at a 1.85 stroke. Colour appears only where it carries a status. |
| Vercel Geist, [geist](https://vercel.com/geist) and [colours](https://examples.vercel.com/geist/colors) | Colour scales are grouped by role: background, border, high-contrast, text. The grid is the base of the layout. | Tokens are named by role (`--n1…--n12`). Every view sits on a 12-column grid. |
| Radix Colors, [understanding the scale](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale) | In a 12-step scale, 1–2 are app backgrounds, 3–5 component states, 6–8 borders, 9–10 solids and 11–12 text. | v2 uses the same step roles: n1/n2 for the app and sidebar, n3–n5 for cards, tiles and hover, n6–n8 for borders, n11/n12 for text. Light and dark themes share the roles. |
| Tremor, [spark charts](https://tremor.so/docs/visualizations/spark-chart) | A KPI shows a value, a delta and a tiny chart with no axes. | The KPI strip has value, unit, status glyph and a 60-reading SVG sparkline. |
| Grafana stat panel, [thresholds](https://grafana.com/docs/grafana/next/panels-visualizations/configure-thresholds/) and [stat panel](https://docs.aws.amazon.com/grafana/latest/userguide/v12-panels-stat.html) | Thresholds drive the colour, a background tint can be used, and the sparkline sits under the value. | KPI tiles tint amber or red from the same thresholds as `/meta`. The sparkline is pinned to the tile's bottom edge. |
| Fluent 2 [spacing](https://learn.microsoft.com/en-us/windows/apps/design/style/spacing), Material [density](https://material.io/design/layout/applying-density.html), Polaris [density](https://polaris-react.shopify.com/design/layout/density) | Spacing uses a 4 px unit. Information-dense tools use compact density, and denser components need clear margins. | v2 uses a 4 px spacing scale, 0.75 rem gutters, compact cards, and a tighter vertical rhythm below 790 px height. |
| web.dev, [container queries](https://web.dev/articles/baseline-in-action-container-queries) | Container queries need a wrapper on grid cells. They work in Chrome 105+, Firefox 110+ and Safari 16+. | Cards are `container-type: inline-size`. The camera card stacks its image and result columns when the card itself is narrow. |
| Chrome, [same-document View Transitions](https://developer.chrome.com/docs/web-platform/view-transitions/same-document) | `document.startViewTransition()` is available from Chrome 111. | Switching views and the theme cross-fades through it, falls back to an instant switch, and is skipped under `prefers-reduced-motion`. |
| Dashboard pattern round-ups: [Domo](https://www.domo.com/learn/article/dashboard-design-examples-best-practices), [AdminLTE 2026](https://adminlte.io/blog/25-best-dashboard-design-examples-for-2026-real-products-principles/), [SaaS trends 2026](https://dev.to/thekitbase/saas-dashboard-design-trends-in-2026-with-examples-121m) | Use a single accent, keep colour for status, put a live activity feed beside the aggregates, keep density high with a strong hierarchy, and offer a command palette. | The Estate view puts aggregates (KPI strip and map) beside the decision (recommendation) and a "Latest decisions" feed. Ctrl+K opens a command palette. |
| John Deere Operations Center, [features](https://www.deere.com/en/technology-products/precision-ag-technology/operations-center/features) and [map view](https://support.koenigequipment.com/john-deere-operations-center-map-view) | The UI is map-centric: field boundaries, colour-by layers chosen on the map, and selecting a field opens its history. | The estate map is drawn as irregular SVG parcels with roads, a palm-row texture, a north arrow, a scale bar and the soil-node pin. A layer control sits on the map. Selecting a block filters the panels and opens an inspector line. |
| Lucide, [repo and licence](https://github.com/lucide-icons/lucide) | The licence is ISC. The maintainers advise shipping only the icons you use, not the full sprite. | v2 has its own 42-symbol sprite (`assets/icons.svg`), drawn in-house in the same 24-px / 2-px outline style. Nothing was downloaded: downloads need the user's permission, and this way no third-party licence is needed for the icons. |
| Inter, [repo](https://github.com/rsms/inter) and [download page](https://rsms.me/inter/download) | Inter 4.1 is released under SIL OFL 1.1, with the reserved font name "Inter". | `InterVariable.ttf` is copied from this machine's installed `inter-font` 4.1 package (not downloaded), with `LICENSE-Inter-OFL.txt`. CSS loads it under the family alias `InterV`, and the file itself is unmodified. It is not subset because fontTools isn't available; it is 880 KB and preloaded. |

## Diagnosis of v1 at the stakeholder's 1600×810 viewport

Evidence: `screenshots/00-v1-baseline-*-1600x810.png` (the integrated v1 served through the same local proxy).

1. **Type scaled with the viewport.** The root size was `clamp(13.5px, 6px + .62vw, 19px)`, so a wider screen produced the same layout, only bigger: 20 px brief text and a huge LIME headline. More pixels never meant more information.
2. **Mobile structure on a desktop.** v1 had a big icon-plus-label nav rail (a tab bar turned sideways), single-column cards and three equal heavy columns. No region was clearly primary.
3. **Dead space.** Eight dashed "— / no sensor" block tiles took half the Estate view. Several cards (Screening, Models) were one tall card with large internal gaps.
4. **No summary layer.** There were no KPI tiles, no trend at a glance and no activity feed; reading the state meant reading every card.
5. **Clipping.** At 1600×810 the Decisions view overflowed by 66 px (the soil-node row was cut off). The ≥1501 px "stretch" rule made the map grow instead of the content.
6. **Iconography.** v1 used mixed Unicode glyphs (✓ ◆ ▲ ⚑) at different weights and baselines.

## Design direction that followed: "Field Operations Console"

- Fixed refined type: 13 px at 1280–1366, 14 px at 1600, 15.5 px at 1920, and at most 18 px on 2560-class monitors. More width gives more room, not bigger letters.
- A desktop shell: sidebar with sections (it collapses to an icon rail below 1500 px), a top bar with the breadcrumb and status pills, and a desktop-style status bar holding the model honesty labels on every view.
- Bento layout on 12 columns: a KPI strip, then map (5), recommendation with the brief under it (4), and the activity feed (3).
- A compact SVG estate map instead of boxes, with layer chips inside empty parcels so they are never blank.
