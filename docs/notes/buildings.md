# Buildings: shapes (town job) and the model file the facades job reads

Owns `geo/buildings/*` except `facades/`, `art/campus_buildings.json`, `web/src/world/town.ts`, `gen/town/*`. The facades job owns `geo/buildings/facades/*`, `gen/buildings/*`, `web/src/world/buildings.ts`.

**MODEL FILES READY (first version, format fixed).** Better roofs, colours and heights replace the content in place. Read them fresh on each run, never copy numbers out.

## One clean model per core building (forge)
`~/data/buildings/index.json` (small list), `core.jsonl` (all 4,568, one per line), `core/<id>.json` (one each). Python: `from bmodel import load, index, world, local, roof_h, tris` in `geo/buildings/bmodel.py`; `load(tile='-2_1')`, `load(['w545748177'])`. `tris(m)` is the plain massing.

**Frame.** `origin` = campus x, y, z: footprint centre at the median ground height round the walls (use it as node origin). `rot` = radians anticlockwise from east to the local u axis (u is the long side). Everything below is local metres: (u, v) in plan, heights above `origin[2]`. The ground is `~/data/world/ground/terrain.tif`, the terrain as drawn.

| Field | Meaning |
|---|---|
| `id slug name addr` | OSM id (`w`ay or `r`elation), slug for named ones (same as data/refs), name, street address |
| `hero` | true: a hand-made version exists or is planned (113 dossiers). Export it alone as `solo/<slug>` so it can be swapped |
| `use` | house garage shed apartments mixed (shops below flats) shop office hotel fraternity dorm hall (academic) school church civic industrial parking barn greenhouse canopy tank ruin |
| `year style storeys attic` | tax roll year and house style (Old style, Colonial, Cape cod, Ranch, Bungalow ...), storeys above ground, `attic` = usable gable above the eaves |
| `tile` | 250 m tile, floor(x/250)_floor(y/250) |
| `outline holes` | roof edge (drip line), counterclockwise |
| `wall overhang` | the wall line: the outline moved in by the overhang. 0 for flat roofs with a parapet |
| `eave top` | main eaves height (length-weighted median of outer walls), highest roof point |
| `blocks[]` | the volumes it was built from, biggest first in area terms: `rect` [u0,u1,v0,v1], `roof` flat shed gable hip halfhip deck (hip with flat top, mansard) gambrel, `ridge` along `u` or `v`, `eave`, `top`, `slope` (rise over run) |
| `roof[]` | every visible roof face, no overlaps: `poly`, `holes`, `plane` [a,b,c] with height = a u + b v + c, `block`, `flat` |
| `edges[]` | `[ua,va,ha, ub,vb,hb, kind, face, other]`, face on the left of a to b. kinds: `eave` (gutter), `rake` (gable verge, bargeboard), `top` (high side of a shed), `flat` (parapet or edge of a flat roof), `ridge hip valley`, `abut` (this face runs into a higher wall: flashing) |
| `walls[]` | every visible piece of wall as a polygon. `a b` ends in plan, left to right seen from outside; `n` outward normal; `len`; `poly` [[s,h]...] s metres from a, first `nb` points are the bottom line (ground or the lower roof), the rest the top line under the roof; `eave` height of the square part, `top`, `low`; `kind` `outer` or `step` (rises from a lower roof); `front` 0..1 how much it faces the street |
| `street` | nearest point of its own street (campus x, y): doors and porches look there |
| `dormers[]` | `at` centre of the front where it leaves the roof, `out` direction it faces, `w`, `depth` in plan, heights `base eave top`, `kind` gable or shed |
| `chimneys[] plant[] porches[]` | `at base top w d`; roof plant boxes `rect base top`; low roofs outside the outline: `rect`, `out`, `high` at the wall, `low` at the outer edge |
| `roofing` | `pitched` and `flat` material names, `tint` and `flat_tint`: **measured albedo, linear rgb** (divide by the material's own albedo for a tinted material), `src` aerial or guess |
| `walling` | wall material when known (named campus buildings), else null: yours to choose |
| `fit` | `score` share of clean lidar points within 25 cm of the roof, `src` fit, roofer, storeys (no usable lidar), `cover` |

Notes: sink outer walls about 0.5 m below the bottom line. `poly` on a gable end already has its triangle. Step walls have no overhang inset. A block's hidden parts are not in `walls`, so windows placed on `walls` never end up indoors.

## Rebuild
```
tools/forge push geo/buildings art/campus_buildings.json data/refs/index.json
tools/forge run 'cd geo/buildings && $GEO reconstruct.py && $GEO export.py'       # roofs, then clean models
```
Before that, once: `points.py classify.py fetch_parcels.py footprints.py run_roofer.py fetch_valley.py` (each says what it writes). Scratch data in `~/scratch/buildings/`.

## State
See the bottom of this file as it grows.

## Far level of the ordinary buildings (23 Dec, olin; `docs/notes/buildings-far.patch`)
- Beyond `FAR` (450 m at low, 600, 800, 1200) tiles are drawn from blocks of 3 x 3: `build(b, 3, ...)`, walls, roofs, windows two by two, porches as a roof with an edge. 168 triangles a house instead of 362. One BatchedMesh a block and material, one instance a tile.
- The coarse level (lod 2) of a far tile is no longer built. A quarter of a tile only gets lod 1 when it is near itself (`alt`).
- Hidden tiles: an invisible box round each far tile is drawn after everything solid, every eighth frame, and asks the card whether it leaves a pixel. Twice no: the tile stays away. In view again after turning: back at once.
- The Mac's files have the shop signs, the main forge's have not: `buildings-far-forge.patch` is for the forge.
