# Uris Library (`art/heroes/uris-library.py`)

Rebuild: `tools/on2 tools/hero uris-library`, then `tools/on2 tools/weather uris-library`; the copier or `tools/sync-heroes` carries it to the app.
Look: `tools/samecam 6326` (porch), `2420` (quad side), `2381` (arch to the tower), `2352` (south), `1554` (north), `5709` `3258` (west; our trees stand in front).

**Measured.** Axes origin (-22.51, 17.3, 242.28), turned 2.2 degrees: every wall lies on them within 0.4 degrees. Walls from lidar returns and 448,000 photo points, roofs from lidar planes, openings from straightened walls to about 3 cm.
**Trap:** photographs taken from the west and south-west place things 0.33 m too far SOUTH at this building (lidar and the northern photographs agree with each other). `wy()` or a corrected number in the file takes that out. The straightened west facades carry the same shift.

**In the file.** `two()` = wall over its red base storey. `Strip` two floors in one slot with the white panel, `Barred` grille with or without medallion, `Group` lights behind free columns, `Arched` arch over a stone transom, `carve()` a carved panel as one height field (frieze, corner blocks), `tooth()` buff infill in the red base, `terrace()` `glasshouse()` `slope()` the things of 1982.

**Mine, please do not build twice (sites-b, `uris-terrace`):** curved south terrace wall with paving, planters and the stair beside the tower; glass stair and pavilion on the west; kerb and pipe rail round the stacks; concrete brow, rail and glass band of the underground reading room.
**Wanted from sites-b:** cut the terrain in front of the reading room (local x -44.5..-42, y -33..10; the lawn should start about 2.6 m under the brow). The survey's slope still hides most of the glass band.
Terrain also makes a small spike at the foot of the curved wall (local -6, -33).

**Guessed:** south-west face of the half-octagon bay and the wall between bay and corner (never photographed square on), westernmost window group of the south aisle, planter sizes, eight risers of the terrace stair, pavilion inside, letters on the medallions.
**Weak:** capitals and the heads under the porch lintels are simplified; small lintels show star-shaped facets close up; no vine on the terrace block and the aisles; sign board, notice case and the open door leaves are missing; porch interior is lighter than in life; slate courses hardly show from 60 m in summer (material, not model); no dusk check, no motion check; 502,587 and 2,546 triangles at LOD0 and LOD2, just over the limits; 127 small coplanar spots (4.8 m2), mostly gutters crossing in inner corners and the glass stair.

## West side corrected, 22 Dec evening (codex-2 references, October 2018)
**State: only in the source file and in an isolated preview. A full build is still to be done, after the lead says so.**
- **Quick builds are not private:** `tools/hero --quick` and `--at` rewrite `gen/heroes/<slug>.lod0.glb`, and `sync-heroes` goes by that file's date, so the copier carries them to the app. Preview away from it: copy `art/` to another folder on the second machine, link `data/refs/<slug>` and `gen/tex`, run `art/build_hero.py` there.
- Pavilion rebuilt: glass strip in one slope from arch to front, side roofs up to a level bar, bronze sill, concrete base deepening with the slope, dark foot, white ring, well and columns inside. Eave +0.75, glass foot -0.40. Not a regular octagon: 5.9 x 5.9 m, front 2.4, sides only 1.5, long front diagonals (two photographs agree).
- **See-through panes** (docs/notes/pane.md) in seven sides (the eighth opens to the stair), the glass roofs and the stair walls, LOD0 and LOD1; painted glass at LOD2. Behind them: steps, rails, columns, door. Same picture on Vulkan and OpenGL.
  **This model needs `core/arch/pane.ts` and `web.patch` in the app first,** else the sheets are drawn as closed walls.
  Wish for `pane.ts`: a tint per sheet. The stair walls are bronze glass in life and let through about a third; ours are clear.
- Kerb -0.38 and rail +0.72 (were half a metre too low), concrete wall north of the lawn, hipped grey hood on a cog course, leaded grey caps, no air conditioner, quieter string course. The south-west face of the bay is now confirmed (arch, sash with balconet, leaded pair).
- The panorama is stitched: near the camera it is about 1 m off in height. Used for what is there, never for measuring.
- Path, benches, beds and gravel on the west lawn belong to sites and monuments, not to this model.
- **Stone colour.** The texture of `sandstone_buff_rockface` has mean (.395, .337, .255), 15 % brighter than its `albedo` in materials.json. Measured against sunlit snow and white paint in six photographs its hue is right (blue to red .61 to .67), only too bright: `TINT` (.85, .83, .79). McGraw Tower still has (.93, .93, .95); in the photographs the library is 1.17 times as bright as the tower, so look at both together (`tools/samecam 2381`) after the full build. The second machine has no tower.
- Metals: `metal_dark` rusts in the weathering and stained the wall under the aisle's edge. Lead and painted aluminium now.
- **Private test chain on the second machine:** model in `~/scratch/uris_iso`, app copy with the pane patch in `~/scratch/uris_web` (its `gen/heroes` is its own folder). `?herodir=` does not move the weather maps: they always load from `gen/heroes`, and a new model then wears the old map (black patches).
- Triangles: 497,318 / 19,172 / 2,323, and 52 for the panes.
