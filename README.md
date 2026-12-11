# Land vs people

Interactive election cartograms. Each page opens on a country's real map; tap a region and it morphs in place from land area to a hexagon cluster sized by population (or voters, or electoral votes). A dashed outline keeps the true shape.

**Live:** https://christhchild28.github.io/election-land-vs-people/

| Page | Election | Hexagon = | Regions |
|---|---|---|---|
| [`usa/`](usa/) | 2024 presidential | electoral votes | 50 states + DC |
| [`brazil/`](brazil/) | 2026 presidential runoff | ~250,000 registered voters | 27 states |
| [`bulgaria/`](bulgaria/) | April 2026 parliamentary and November 2026 presidential runoff (English, Bulgarian) | 10,000 registered voters | 31 electoral districts |
| [`new-zealand/`](new-zealand/) | 2026 general (preliminary, official 27 Nov) | population | 64 general + 7 Māori electorates ([`maori/`](new-zealand/maori/)) |
| [`israel/`](israel/) | 2026 Knesset (official) | registered voters, 20,000 per hexagon | 269 municipalities; double-envelope votes excluded; West Bank and Negev tiles approximate |
| [`trinidad-tobago/`](trinidad-tobago/) | 2025 general | registered electors, or ballots cast | 41 constituencies |
| [`spain/what-if/`](spain/what-if/) | 2026 general (provisional) | map of regions, 30 voter groups | 19 regions |

Each page is a single standalone HTML file (D3 7.9.0 from cdnjs, Google Fonts). No build step is needed to host them.

## Using the pages

Tap a region to resize it; tap several to compare; drag a box to select many; use the menu to search, sort and switch the colour mode; Rearrange lets you drag hexagons (saved in your browser). On phones the details panel is a bottom sheet.

## Data sources and caveats

Full source notes are in each page's footnote. Summary:

**United States**
- Results aggregated from a public county-level GitHub dataset of 2020 and 2024 presidential results (CSVs in `scripts/usa/`). State boundaries are from public-domain US Census-derived TopoJSON.
- Turnout figures (from Ballotpedia) are approximate.
- Swing is the change in Harris/Biden two-party share vs 2020, capped at 6 points for colour. "Flipped" means the popular-vote winner changed.
- Maine and Nebraska electoral-vote splits are shown. Alaska is drawn at 40% scale and Hawaii is an inset; DC is drawn as an enlarged circle.
- Texas's hexagon cluster stays stringy whatever the layout seed.

**Brazil**
- State results are first-round/runoff totals by state as entered in `scripts/brazil/results.py`. Turnout change is missing for RO, TO, AL, PB, PI and SE.

**Bulgaria**
- 31 electoral districts for the April 19 parliamentary election and the November 1 presidential runoff, from the Central Election Commission.
- Sofia's three districts and Plovdiv city are separated using polling-station locations, so those inner lines are approximate. Votes from abroad are not on the map.

**Trinidad and Tobago**
- Final EBC results for 2025 and 2020. Seven constituencies have no swing (no UNC candidate, or Tobago). Boundaries are simplified.

**Spain: what if only … had voted?** (`spain/what-if/`)
- Group estimates come from CIS microdata (study 3584 for 2026, study 3411 for 2023), scaled so each region matches its actual provisional or final result. The scaling assumes the survey's error was the same in every group. Estimates, not official results; groups with fewer than 100 interviews in a region are flagged and under 30 are not shown.
- Provisional count; overseas votes (counted from 4 December) are not included. The 2026 inputs need rerunning when the official count is published.

## Repository layout

```
index.html            landing page
usa/ brazil/ bulgaria/ israel/ new-zealand/ trinidad-tobago/   the pages (index.html each)
assets/thumbs/        landing-page thumbnails
scripts/              reference build pipelines and data
```

**Navigation.** Every page carries a top bar (all elections, previous and next election, links between that country's own pages) and a matching bottom bar. They are added by `python3 scripts/gallery_nav.py`, run from the repo root. The script is safe to run again and must be run after any page is rebuilt or a new page is added; the order of the gallery and the Bulgarian and Spanish labels (drafts, not yet checked by native speakers) are at the top of the script.

`scripts/` holds the Python pipelines (projection, hexagon packing by annealing, piece generation, template patching and assembly) and intermediate data. They are reference material, not turnkey: several scripts contain absolute paths from the original scratch workspace and need adjusting to run.

## Licence

Code: MIT (see `LICENSE`). Election data and boundaries stay under their original sources' terms.
