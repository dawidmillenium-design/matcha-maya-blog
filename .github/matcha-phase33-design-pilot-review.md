# Phase 33 — Matcha Maya directory design pilot

Base: `4c344485773c4ac25f11afc85e9a5ef8d37b61b3` (merged Phase 32).

## Scope and design

- Homepage, `hub.html`, and 13 regional collections only. Existing emerald, mint and neutral palette, system typography and original SVG illustrations are retained. The desktop hero uses a two-column editorial layout; small screens stack the copy and clear existing planner-directory CTA before the illustration.
- The main hub puts its existing all-city guide/research links and regional directory before the city examples. A new optional region-name filter uses the already-rendered 13 region cards.
- The 13 regional collections use a compact introductory layout, generous card targets, and optional city-name filtering. Every directory link stays in the initial HTML, and all remain available without JavaScript. Filtering has a visible label, live result count, no-match state, Clear button and Escape reset. Initial card order is unchanged.
- Responsive wrapping navigation, 44px minimum primary/header targets, visible focus rings and a skip-to-main link are scoped to pilot pages. No external resources or libraries added.
- No article planner, calculator, research-card or draft proposal source was modified. No sitemap location, title, description, canonical or structured data changed. This is a design/interaction change, not a claim about rankings or user behaviour.

## Local validation

- `python generate_sitemap.py`: 235 editorial pages; only 15 changed HTML timestamps, 220 preserved.
- `python check_sitemap_quality.py`: 235 pages/H1s/assets, 213 distinct city guides covered, max click depth 2, no link/metadata errors or duplicate title/description findings; all 235 fingerprint ledger entries pass.
- DOM comparison against exact base preserved all prior text-node content, 532 prior href occurrences, IDs, canonical/meta/JSON-LD, image URLs/alt/dimensions/captions, and editorial disclosures; added only the skip links, filter controls and local pilot assets. All existing 278 directory-card occurrences preserved in order (overlapping lists).
- Node script syntax and mocked DOM behaviour passed on all 14 filter instances (normal search, case normalization, empty result, clear, Escape and no-JS HTML fallback).
- Browser visual verification is outstanding: the local Chromium executable is unavailable. Verify desktop and mobile rendering and keyboard interaction on a browser-accessible preview before merging. Static checks are not a substitute for a browser accessibility or WCAG conformance audit.
