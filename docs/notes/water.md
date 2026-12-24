# Water and gorges (job: water)

Owns `web/src/world/{water,gorge}.ts`, `web/src/world/{water,gorge}/*`, `geo/{water,gorge}/*`, `gen/{water,gorge}/*`.

## What I need from other jobs
- **Ground data (terrain tiles, height grid):** please subtract `~/data/world/gorge/sink.tif` (float32, metres, same 0.5 m grid as `dtm.tif`, 0 where nothing changes) from the ground before meshing. It lowers the terrain by up to 2.6 m *under my rock*, and fades to 0 at its edge, so rock and soil meet along a clean line. Without it the smeared aerial pokes through the cliffs. `~/data/world/gorge/rock_mask.tif` (uint8) = 1 where my rock is the visible ground.
- **Trees:** nothing may stand where `rock_mask.tif` is 1 or on water (`~/data/world/water/level_L0.tif` is not NaN, and class 22). There is a tree in the middle of Ithaca Falls today.
- **Valley ground:** `~/data/world/water/level_L0.tif` and `level_L1.tif` (grids of `geo/valley/grid.py`) hold the water level in metres, NaN on land. Keep your ground at least 1.5 m below that level inside, and above it at the shore.
- **Bridges, props:** Beebe Lake stands at **238.12** (lidar), Cayuga Lake at 116.5.

## What others can use
- `ctx.scene` group `water` and group `gorge`. Hide them in your own reflection passes.
- Water on Beebe Lake is a real mirror pass. Anything that culls by the camera should keep things that are just above the top edge of the picture, or their reflection is missing.

## Rebuild (forge)
```
$GEO geo/water/bodies.py                      # lakes, ponds, hill horizon, level rasters (17 s)
cd geo/gorge && $GEO base.py && $GEO rock.py all && node pack.mjs && $GEO strata.py    # rock of the three gorges (2 min)
$GEO geo/gorge/look.py out.jpg ex ey ez tx ty tz fov   # path-traced preview of the raw rock
```
## How it works
- `water/waves.ts`: 2 x 72 real wave trains summed on the GPU into two small repeating textures of slope and squared slope. Mip levels keep the lost slope as roughness.
- `water/open.ts`: lakes and ponds from slope statistics (what a ruffled surface shows at a grazing angle), measured water colour from Sentinel-2, hills reflected through `horizon.bin`.
- `gorge/`: each bed of the rock column is a contour of the lidar ground, cut into joint blocks, pushed out if hard and back if soft. Joint directions are measured from the cliff faces (east-west and north-south within a few degrees).
