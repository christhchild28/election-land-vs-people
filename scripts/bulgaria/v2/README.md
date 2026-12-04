# Bulgaria v2 build
1. `python3 prep.py` — data gates, 31-district geometry
2. `python3 votes.py && python3 mkcfg.py`
3. `python3 ../../engine/build.py general/config.json`
4. For the runoff: `--only join` on runoff/config.json, copy the three warp files from general/, copy d and r from runoff/.cache/counties.json into warp-rings.json, then `--only warppage`
5. `python3 page.py` writes bulgaria/{index,runoff,bg,runoff-bg}.html
