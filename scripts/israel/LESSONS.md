# Israel 2026 build: what was hard, what we did, what to do next time

## Unit choice
Israel has one national list, so there are no constituencies. Real boundaries exist only for ~235 municipalities (2016 polygons), not the 1,224 voting localities. Chosen unit: municipal authority (city, local or regional council). Localities roll up by CBS coordinates (point in polygon, smallest containing polygon).
- 23 West Bank settlement tiles (grouped by regional council) and 14 unincorporated Negev localities have no polygons: tiles are Voronoi cells, labelled "(settlements, approx.)" / "(unincorporated, approx.)". West Bank tile area includes land where no Israeli votes are cast; do not read it as jurisdiction.
- Not on the map: 450,074 double-envelope votes (soldiers, diplomats, hospitals) and 7 localities without coordinates (8,560 votes).

## Data and reconciliation
- 2026 by locality: audit repo mirror of the Central Elections Committee file (final, 4 Nov). Valid total 5,691,426 matches. Party totals are within 0.1% of the committee's 30 Oct screen (the file is the later final).
- 2022 by locality: NitzanSelwyn/Voters-IL rounds/25.json. Valid total 4,764,742 matches the official figure. Not yet used on the page (swing layer pending).
- Government and CEC sites were unreachable from the shell; GitHub raw worked.

## Engine: three fixes (shared engine, all opt-in via config)
The warp stalled after pass 0 (minutes at t~1e-5). Cause: spectral ringing at sharp coasts drove interpolated density to ~0, so velocity exploded. Added `hex.warp_rp_min` (floor on density in the velocity), `warp_rho_min`, `warp_clip_lo/hi` (cap per-pass correction) and `warp_budget` (seconds per pass, keeps the last good layout). With `warp_rp_min` 0.05 each pass takes 5-12 s.
Result: 12 passes, mean area error ~35%, border retention 58%. Many tiny sparse regional councils sit on the one-hexagon floor. Next time: try 10,000 voters per hexagon and judge the floor effect (cf. CS-001).

## Palette
Nine parties validated in light mode (pass, with WARN on one adjacent pair and two low-contrast hues, covered by labels and table). Dark mode fails the lightness band and one deutan pair: do not claim dark mode is validated. Amcha Yisrael (wins one tile) is grouped as Other.

## Still to do
Turnout layer, swing vs 2022 (bloc basis), bilingual Hebrew/English briefing, per-locality detail in cards, bloc colouring.

## Update: charts and seats
- Scatter (density vs party vote) and grow/shrink ranking switched on via `charts` in config (data/unit-votes.csv). Chart copy written for NZ is corrected by exact-match replacements in il_patch.py.
- Seats hemicycle from the Knesset's final official results (120 seats, 11 lists; bloc totals 53 / 48 / 19). The seat counts are set in config `seats`; Be'Yahad and Democrats use two extra colours (they won no tile). Dots are labelled in chips, so colour is not the only cue.

## Update: readability pass 2
- Swing legend centred on the national change (-6.3 pts); turnout uses four steps (under 60, 60-70, 70-80, 80+).
- Zoom/pan wraps `svg.setAttribute('viewBox')` so every morph step respects the zoom window; buttons, wheel, drag and pinch; hidden in the Lens view.
- Seat chips scroll sideways per bloc (grid needs `minmax(0,1fr)` or the page overflows); colour-by control is sticky.
- Dark-mode party palette fails the lightness band and the deutan separation for red/green pairs (same trade-off as light mode): party colours stay recognisable, the key, chips and cards carry labels.
- Test lesson: Playwright `click()` scrolls the page, so compute drag coordinates from the map rect after the click.
