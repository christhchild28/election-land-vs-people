# Trinidad and Tobago v2 build
1. `python3 prep.py` — data gates against the EBC 2025 and 2020 reports, geometry, configs
2. `python3 ../../engine/build.py electors/config.json` and the same for `ballots/config.json`
3. `python3 page.py` writes trinidad-tobago/{index,ballots}.html

`data/previous-page.html` is the earlier page, kept unchanged as the source of names and outlines. `data/corrections.json` lists the figures it had wrong.
