# Ground (terrain, surfaces, built ground)

Two jobs share this track. **ground-data** (this file's first part): measured height, surface classes, albedo, terrain mesh tiles, stairs, kerbs, walls, markings. **ground-look**: `web/src/world/terrain.ts` and everything about shading; notes at the end.

| What | State |
|---|---|
| `terrain.tif`, `surface.tif`, `height.*`, `surface.*` (whole campus grids) | published, rough, replaced in place as they get better |
| terrain mesh tiles, surf tiles, albedo tiles (formats below are fixed) | **rough files are all there since 12:35.** Heights already good (roofs removed, gorges, smooth lawns); classes are still default-width OSM lines; albedo is a plain 2018 aerial with its shadows; no kerb steps yet. Content gets replaced in place, formats stay |
| built ground (`built.json`, `built/*.glb`) | after that |

## Tile pyramid (terrain mesh, surf, albedo all use the same tiles)
Three levels `L`: **0** = 125 m tiles (28 x 24), **1** = 250 m (14 x 12), **2** = 500 m (7 x 6). Tile `ix_iy` covers east `-1500 + ix*size` .. `+size`, north `-1500 + iy*size` .. `+size` (iy grows to the NORTH). Children of (L, ix, iy) are (L-1, 2ix..2ix+1, 2iy..2iy+1).
`gen/terrain/index.json`: `{ version, origin:[-1500,-1500], levels:[{ id, size, nx, ny, px, error }], tiles:{ "L/ix_iy": [zMin, zMax, triangles, bytes] } }`. `error` = largest distance in metres between that level and the truth; `px` = metres per texel of that level's textures.

- **Mesh** `gen/terrain/<L>/<ix>_<iy>.glb`: one mesh `ground`, `EXT_meshopt_compression`, int16 positions, node = tile centre plus scale (use the node's matrix). `POSITION`, `NORMAL` (from the fine height model, smoother than the triangles). Level 0 also has `_SURF` (class number, the same on all three corners: edges between surfaces are real mesh edges) and `TEXCOORD_0` = metres **along** (v) and **across** (u) the path or road on paving, so slab joints follow the walk; world east/north metres elsewhere. Tiles of all levels share the same border vertices, so there are no cracks; each tile also has a 0.6 m skirt.
- **Surf** `gen/ground/surf/<L>/<ix>_<iy>.png`, 512 x 512 RGB, data not colour (`ctx.assets.image(path, { mips: false })`, nearest filter or `texelFetch`): R = class here, G = class on the other side of the nearest edge, B = distance to that edge in centimetres (255 = 2.55 m or more). Interpolate `d = class==A ? +B : -B` between the four nearest texels and the edge is smooth and right to a few centimetres.
- **Albedo** `gen/ground/albedo/<L>/<ix>_<iy>.ktx2`, 512 x 512, sRGB-encoded true albedo, no sun shadow, cars or crowns in it, mipmapped. High-summer greens; drive the season in the shader.
- Texture layout for surf and albedo: 500 x 500 texels are the tile, plus a 6 texel border from the neighbours. Row 0 = north. `uv = (6 + (x - xWest)/px, 6 + (z - zNorth)/px) / 512` in scene metres. Same size everywhere, so they fit texture arrays.

Suggested switch: level 0 within about 160 m of the camera, 1 within 480 m, then 2.

## Height and surface for everyone
**In the browser** import `loadGround` from `web/src/world/terrain/ground-data.ts` (shared, loaded once): `g.height(x, z)`, `g.cls(x, z)`, `g.surface(x, z)`, and textures for shaders `g.classTexture()` (R8, 0.5 m), `g.heightTexture()` (R16F, 1 m). `ctx.heightAt()` is finer near the visitor and includes kerbs and stairs.
Files: `gen/ground/{height,surface}.{json,bin.z}`, `gen/ground/classes.json`.

**In Python** on the forge: `~/data/world/ground/terrain.tif` (float32, 0.5 m, the ground as drawn) and `~/data/world/ground/surface.tif` (uint8 class, 0.25 m). Numbers in `geo/ground/classes.py`:
1 lawn, 2 rough grass, 3 meadow, 4 woodland floor, 5 planting bed, 6 dirt, 7 rock, 8 gravel, 9 concrete walk, 10 asphalt path, 11 road, 12 parking, 13 brick, 14 bluestone, 15 heavy concrete slab, 16 artificial turf, 17 running track, 18 court, 19 infield clay, 20 sand, 21 golf green or tee, 22 water, 23 building, 24 built steps, 25 wood deck, 26 crop field, 27 grey unit paver. Numbers never change.
Grass blades belong on 1, 2, 3, 21.
**Water:** in the next version the ground under class 22 is the BED (0.3 to 1.5 m below the surface). The measured water level goes to `~/data/world/ground/water_level.tif` (metres, NaN on land).

## Aerials (forge, campus frame, metres, north up, `~/data/ortho/`)
| File | What | Pixel |
|---|---|---|
| `2023.tif` | NYS spring 2023, leaf-off, bands R G B NIR (true resolution 0.30 m) | 0.25 m |
| `2018.tif`, `2015.tif` | same product, earlier springs | 0.25 m |
| `2012.tif` | NYS spring 2012, R G B NIR, **finest true resolution, 6 inch** | 0.15 m |
| `2007.tif` | NYS spring 2007, R G B, 6 inch | 0.15 m |
| `naip_2024.tif`, `naip_2022.tif` | USDA NAIP **18 Oct 2024, 21 Oct 2022: peak autumn colour**, R G B NIR (true 0.6 m) | 0.5 m |
| `naip_2021.tif` | 28 Oct 2021 east half, 24 Aug 2021 west half | 0.5 m |
| `naip_2019.tif`, `naip_2015.tif` | 18 Sep 2019; June/July 2015: full summer leaf | 0.5 m |
| `preview_*.jpg` | 1 m overview of each | 1 m |

All cover CORE (-1500,-1500..2000,1500). Raw values are 8-bit display-encoded pictures, not albedo. Source tiles for wider areas: `geo/ground/ortho_index.py` prints links, `geo/ground/ortho_fetch.py` shows how.
