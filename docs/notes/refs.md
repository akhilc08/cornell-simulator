# References (track: references)

What each of the 113 named buildings looks like and measures. Look, measure, model. The photographs do not ship.

| File | What |
|---|---|
| `data/refs/index.json` | slug, name, group, importance (1 landmark, 2 major, 3 supporting), OSM ids, centre, area, origin, rotation, rotation_fit, height, number of photographs, facts yes or no |
| `data/refs/<slug>/measure.jpg` | roof plan coloured by lidar height, aerial, four side views with a 1 m grid |
| `data/refs/<slug>/plan.jpg` | the same roof plan, large, every roof plane and wall length labelled |
| `data/refs/<slug>/aerial.jpg` | 2007, 2012, 2018, 2023 flights. They lean different ways, so each shows other walls |
| `data/refs/<slug>/measure.json` | numbers, see below |
| `data/refs/<slug>/lidar.ply` | lidar points in the building's own frame (minus `origin`), for an underlay in Blender |
| `data/refs/<slug>/photos/NN_*.jpg` | the photographs, up to 12, numbered. **Start with `sheet.jpg`** (all of them on one page), then open the numbers you need |
| `data/refs/<slug>/facts.md` | builder's description: years, architect, storeys, bays and window types counted per side, entrances, colours, roof, changes, what makes it recognisable. Numbers like `02` point to the photographs, `q006` to `_quad/`. Guesses are marked |
| `data/refs/<slug>/details.jpg` | **close-ups for the 8 m and 2 m standard**, with captions, for the twelve quad buildings plus Milstein, Rand and Bailey. The section "At 8 m and 2 m" in their `facts.md` goes with it. Crops are listed in `geo/refs/details.json`; add your own and run `python3 geo/refs/details.py <slug>` |
| `data/refs/<slug>/sources.json` | where each photograph is from (title, author, licence, page, year) |
| `data/refs/rotation.json` | **the better direction of each building**, see below |
| `data/refs/_quad/<name>/` | 542 real ground photographs of 11 Arts Quad buildings (2010), named by the side they were taken from. No licence: look only, never ship, never use as a texture |

**Turn every building by `rotation_fit`** (in `index.json` and `rotation.json`), not by `rotation` in `measure.json`. `rotation` comes from the outline's bounding box and is often 0.3 to 1 degree off, which moves the end of a 100 m building by up to a metre. `rotation_fit` is fitted to lidar points on the walls and to the roof planes; it agrees to about 0.15 degrees with ten angles that modellers measured themselves. 86 of 113 have one (27 have no clear answer: bent, round or tree-covered). `rotation` was left alone because finished models read it. Set `rotation=` in INFO. Lincoln Hall: 2.36, not the 2.05 handed over.

**Dates that matter.** McGraw Hall is a building site from 2025 to 2028 (model it as before). McGraw Tower was scaffolded in May 2024. Rand Hall has new glass since 2019. Thurston Hall got a new front, Tang Hall, by 2025 (see kimball-hall). Phillips Hall is being wrapped 2025 to 2027. The crescent's upper middle seats are red with CORNELL in white. The CIS building (2025) is in one aerial photograph only.

**Not in any named building** although they touch one: Grumman Hall (w403918013, between Upson and Rhodes), Eissner Pavilion (w318109997, at the Schwartz Center), Friends Hall (w1133979980, by Schoellkopf Hall), Hoy Road Garage (w117133783), Humphreys Service Building (w825241402). The facades track should carry them.

**measure.json** (metres, x east, y north, z NAVD88): `origin` [x, y, z] is the footprint centroid at the median ground height round the walls: **use it as the node origin**. `rotation` is the long axis, degrees anticlockwise from east. `footprint` rings (outer, then holes) come from the lidar roof edge, squared to the walls (`footprint_source`); OSM outlines here can be metres off (kept as `footprint_osm`, slid by `osm_shift`). Where lidar was too thin, `footprint_source` is `osm`. `edges[]` one per wall: ends `a`, `b`, `len`, compass direction it `faces`, `ground` at start, middle, end, `eave` (roof height just inside the wall) and `wall_inset` (how far the wall stands behind the roof edge, null when unseen). `roof[]` one per roof plane: `kind` flat or pitched, `slope`, `faces`, `z_low` to `z_high` (NAVD88), `low` to `high` (above median ground), `area` in plan, `outline`, `plane` [nx, ny, nz, d]. `peaks[]` are small tall things: chimneys, finials, plant.

Rebuild: `tools/dossier <slug>... | --group <name> | --all` (runs on the forge, pulls the results here).

Caveats: lidar is from 2020, so cis-building, ginsburg-hall, hu-shih-hall and mcclintock-hall have no usable roof, and ganedago-hall and morrison-hall may show unfinished work. cornell-store reads about 7% cover and still uses the OSM outline. Lidar has about 5 points per m2: eaves are good to about 0.15 m in height and 0.3 m in plan, thin things (finials, railings) may be missed.
Outlines are automatic. Small dents and cut corners are mostly noise; check against `aerial.jpg`. Known wrong: rhodes-hall (its curved wing is broken in two), ad-white-house and barnes-hall (slanted sides), lyon-hall and war-memorial (same OSM outline, not split; it covers Lyon, the memorial and McFaddin). myron-taylor-hall was measured again on 22 Dec at 12:43 (its west range and 39 m tower were missing before).

Terrain warning: parts of about 20 buildings were classed as ground in the lidar, so `dtm.tif` stands 3 to 10 m high there. Worst: schoellkopf-crescent (seating, may be right), biotechnology-building, willard-straight-hall, central-heating-plant, olin-chemistry, robert-purcell. List: `$GEO geo/refs/check_ground.py`. Some may be real slopes or terraces.

Other scripts: `geo/refs/commons_index.py` (photo metadata), `picks.json` + `photos_fetch.py` (downloader, forge), `rotation.py` (forge), `details.py` (close-ups), `index.py` (index.json), `credits.py` (docs/credits/refs.md), `summary.py -b` (doubtful outlines).
