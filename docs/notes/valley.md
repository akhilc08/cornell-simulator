# Valley and water (track: valley)

Owns `geo/valley/*`, `web/src/world/{valley,water,gorge}.ts`, `gen/{valley,water,gorge}/*`.

## Useful to other tracks (forge, `~/data/valley/`)
- `naip_autumn.tif` 1 m RGB+NIR, x -8192..4096, y -5120..7168. **USDA NAIP flown 2022-10-21, peak colour, public domain.** Every tree on campus in its real October colour.
- `naip_autumn_core.tif` the same at 0.5 m over CORE. `naip_summer.tif` 1 m, 2021-08-24.
- `s2_{autumn,summer,spring,bare,snow}_{L0,L1,L2}.tif` Sentinel-2 surface reflectance (x 1/10000; bands R G B NIR SCL). Autumn is 2022-10-22, one day after the NAIP flight. Real albedo.
- `ept_L0.npz` / `chm_L0.tif` 2 m lidar canopy height for the same 12.3 km square.

## Meaning of the grids: `geo/valley/grid.py`
L0 2 m 12.3 km, L1 8 m 32.8 km, L2 32 m 131 km. Campus frame, row 0 is north.

## Runtime (planned, being built)
- `valley.ts` far ground, forest, fields, town ground outside CORE. Earth curvature is baked into the vertices.
- `water.ts` Cayuga Lake, Beebe Lake, creeks, falls, ponds. It owns the water surface in CORE too: terrain should stay solid under it (bed level), not draw water.
- `gorge.ts` rock faces over ground steeper than about 45 degrees near Fall Creek and Cascadilla Creek.
