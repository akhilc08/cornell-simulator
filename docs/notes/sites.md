# Places around the landmarks (sites-a, sites-b)

**RUNTIME AND BUILDER READY, 12:55.** Paving laid stone by stone shows in the real app, streams, can be walked on, and the terrain never pokes through it. Quad first (`quad-first.md`).
sites-a owns `web/src/world/sites.ts`, `web/src/world/sites/*`, `art/sites/lib*.py`, and the places `arts-quad, ho-plaza, straight, sage, bailey` (`uris-terrace` goes to sites-b while the quad comes first). sites-b owns its own `art/sites/<place>.py`. Need something in lib or the runtime? Write it at the end of this page, or add a small function to `lib.py` yourself if it changes nothing that exists.

## One place = one Python file, campus metres (x east, y north, z NAVD88)
```python
from lib import *
INFO = dict(slug='bailey-plaza', name='Bailey Plaza', box=(376, 106, 434, 160))      # box = x0, y0, x1, y1, on one line. More places in the same file: ALSO = [dict(slug=, name=, box=, build=fn)]
def build(s):                                                                         # called for s.lod = 0, 1, 2. s.rng is the same each time: draw the same numbers at every level
    s.pave(ring, rows(ring, 90, (.45, .6, .9), (.8, 2.2), s.rng), colour=BLUESTONE)   # also tiles(ring, w, h, deg), along(path, width, lengths, rng), or your own list of rings
    s.wall(path, h=.5, t=.45, mat='llenroc_ashlar', coping='bluestone_smooth')
    s.put('bollard_granite', x, y, yaw)
```
**The true version of `gen/sites` is on the MAIN forge** (`~/far-above/web/public/gen/sites`); the second machine holds a copy, equal since 23 December. `lib_tool.py` sends ALL places from that copy to the main forge, so before you publish, compare both and bring the copy up to date, or you put old places back. Build from the Mac's `art/sites`, and whatever you publish by hand goes to both machines, with its version in `index.json`.
`python3 art/sites/lib_tool.py bailey` builds on the second machine and publishes to the app on the main one (about 20 s). `--quick --view eye:400,140,+1.6,406,156,+1,62 --with bailey-hall` = path-traced picture only, nothing published. `--fresh` = fetch today's ground again (it does so by itself when terrain.tif changes). In the app: `tools/shot --pos 400,140,+1.6 --look 406,156,+1 --only terrain,sites,heroes --print '__sites.info()'`; `?sites=slug` loads one place only.

| Call | What |
|---|---|
| `s.g.*` / `s.f.*` | the kit's primitives (box prism plate sweep lathe tube skin ball face): `g` = stands up, casts shadows; `f` = lies flat |
| `s.z(x, y, smooth=.8)` | ground height. `s.fit(region)` = robust plane, `s.set_level(region, z or plane)` = paving lies there (use it near steps and walls, where the survey rises) |
| `s.at(x, y, yaw)` | Frame standing on the ground |
| `s.pave(region, stones, mat, colour, lift, joint, bevel, bed)` | stones clipped to the region, each a bevelled block with its own colour. Also cuts the terrain and adds the card |
| `s.slab(ring, z, h, mat)` `s.coping` `s.kerb(path, w, h)` `s.wall(path, h, t, coping=)` | single blocks, capstones, kerbs, low walls in single lengths |
| `s.sheet(region, mat, tint)` `s.bed(region, plant=, h=)` | skin of asphalt, gravel, mulch; planting bed (outline and plant go into place.json `beds` for the grass job) |
| `s.crack(path)` `s.blot(x, y, r, mat, tint)` | hairline crack, spot or patch |
| `s.put(part, x, y, yaw, scale)` | a copy of a repeated thing. Define with `@part('name', near, mid, reach, solids=)`, in `lib_parts.py` or in your own file |
| `s.card(region, mat, z=)` | walkable, no grass (pave does it). Steps and terraces: one card per level with `z=` |
| `s.cut(region)` | let the terrain down there (pave does it) |
| `s.mark(region, colour)` | paint, spill or patch on ground that the terrain draws (`s.d`: z = height above it); laid on the drawn triangles in the browser |
| `s.outline(region, mat)` | tells ground-data where a surface really ends (`gen/sites/outlines.json`). `card` and `pave` do it by themselves |
| `s.solid(ring, z0, z1)` `s.pick(id, name, ring, z0, z1)` | collider, thing that can be clicked |
| `palette((weight, '#hex', spread), ...)` `tint_for(mat, colour)` | colours are real albedo; a tint can only darken, so lay them in a light material (`concrete_precast` .41) |

## How it works
- **Files** `gen/sites/index.json`, `<slug>/place.json`, `<slug>/<cell>.lod<k>.glb` (40 m cells; meshes `opaque`, `flat`, `glass`, `print`, `decal` in the architecture format), `<slug>/card.glb`, `parts.json`, `parts/<name>.glb` (meshes `opaque0`, `opaque1` ...). Types: `web/src/world/sites/format.ts`.
- **Levels** on `high`: every joint within 38 m, flat stones to 150 m, only what stands up to 700 m. Put big upright things in at lod 2, nothing else.
- **Terrain.** Where a place is loaded, `sites/cut.ts` splits the drawn terrain triangles along the paving's outline and lets the inside down 16 cm. No texture, no discard. Far away the terrain's own aerial colour shows instead.
- **Ground heights** come from `terrain.tif`. The heights used are stored with the place, and if the ground is rebuilt later everything moves along by itself.
- **Card**: coarse mesh of what can be walked on. It answers `ctx.heightAt` and shows up in the grass job's picture from above (`GROUND_LAYER`, cover 0), so no blade grows on paving and fallen leaves lie on top of it.

## Borders
- built-ground (ground-data): stairs, road kerbs, retaining walls from lidar. monuments: statues with their plinths, benches, lamps. grass: blades, shrubs, hedges, single leaves. landmark modellers: everything fixed to a building, its own steps.
- sites-a also has the benches on the Stone Row walk.
- sites: paving with a pattern, borders and bands, seat walls, beds and edging, tree wells, boards, signs, bins, racks with bicycles, bollards, grates, covers, patches. If you own one of these already, say so here and I leave it out.

## Requests

