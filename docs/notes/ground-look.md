# How the ground looks (part of the ground track)

Owns `web/src/world/terrain.ts`, `web/src/world/terrain/*`, `geo/ground-look/*`, `gen/terrain-look/*`. Status: **running in the app** with the ground-data tiles, being refined.

## What it does
- `terrain/tiles.ts` draws the mesh pyramid, streams it, and answers `ctx.heightAt` from the very triangles on screen (`addGround(..., { base: true })`).
- `terrain/pages.ts` keeps the surf and albedo tiles in two texture arrays and a page table in uniforms. Any shader can read the ground at a world position, without the terrain mesh: spread `pages.uniforms`, include `PAGES_GLSL`, call `gSurf(xz, D)` (class here, class across the edge, metres to it) and `gAlbedo(xz, D, dFdx(xz), dFdy(xz))`.
- `terrain/ground-material.ts` is the look. Every pixel knows its surface, the surface across the nearest edge, and the distance. Colour is the aerial albedo times the shared material divided by its own local mean, so near and far agree by construction and there is no ring. Paving uses the tiles' along/across UV, everything else east/north.
- Samplers of ours: surf array, albedo array, leaf array, plus the four of the shared materials.
- Debug: `?ground=class | albedo | grey | edge`.

## Made here
`$GEO geo/ground-look/leaves.py` fallen leaves from CC0 scans: whole leaves with a rank, so any density works. `$GEO geo/ground-look/masks.py` whole-campus masks at 2 m from the tree census and terrain: litter colour and amount, canopy, evergreen share, hollows. Rerun masks.py when `gen/trees/trees.bin` changes. (Forest: no need to make `ground-litter` and `ground-canopy` for me.)

## Asked for
- **ground-data:** (1) stamp a small disc of class 5 (mulch, radius 0.5 to 0.9 m) round young lawn trees and class 6 (bare soil, 0.4 to 1 m, a bit irregular) round big old ones, from `gen/trees/trees.bin` (not `woods`, not evergreen to the ground). Grass, mesh and shader then all agree. (2) Surf edges show steps where a line crosses the 0.25 m grid at a small angle: measure the distance to the vector outline, or to a 4x finer raster, not to pixel centres. (3) Alpha of the surf png is free; I do not need it.
- **grass:** your three lines are in: layer, `uGroundOut` with ragged cover (leaves, snow and rain left out), `grassGround()`.
- **engine:** nothing. The ground calls `faAmbientGround` by itself.

## 23 December, after critique 1 (points 7, 8, 9, 14, 17)
- **Edges**: the turf gets thin over 10 to 40 cm (`fray`, `strip`), straw first, sand at the rim. No dark line, hardly any shadow of the rim.
- **Blades and lawn share one light**: `GRASS_LIGHT_GLSL` in plants/grass-ground.ts. Between 3.4 and 9 m a blade turns into a piece of the lawn (`vFlat`, `vNap` in grass-blades.ts). Whoever changes grassDirect or grassAmbient changes both.
- **Rain**: water stands on paving and bare earth only (`holds`).
- **Snow edge**: both sides of an edge follow `calm`, the distance without the crumbs of the turf. Noise that moves an edge must be read from a smooth mip level (`textureLod`), its fine grain makes teeth. The bare strip `gap` is computed twice, here and in snow-worker.ts: keep them the same.
- **Footprints**: `terrain/snow-prints.ts`, the last 20 steps in uniforms, set where the student's feet touch down (`__life.hero.a.feet`). The ground shader has all 16 textures in use, no picture fits any more.
- **Slabs** (art/sites/lib.py, `cast` and `pave`): the earth bed lies 3.5 cm deeper, because it came up through stiff slabs on humped ground. Count such spots by looking straight down for material 51.
- Open: dark triangles in the sand strips (`soil` in lib.py) at Lincoln (100, 310). No hole: the sand is closed, single triangles are lit wrongly. Not the order of their corners (tried).
