# See-through glass (olin, 22 Dec)

For the few places where a real room stands behind the glass. Everything else keeps `g.glass`, which is one draw and needs no room.

## In a building file

    from kit_ext import pane
    pane.clear(b, F, ring, z=-.04)            # one sheet in wall frame F, outside = F's z. A list of rings: one sheet each, each mirrors a little differently
    R = pane.room(b)                          # draws like b.g; everything drawn with it stands in the lit room
    R.box(..., ('paint_smooth', '#8a6a44'))   # w=0 lit by the lamps, w=1 is a lamp, w=.1 to .3 a wall washed with light

**Coloured glass:** `pane.clear(..., tint=pane.BRONZE)`, or any three shares of red, green and blue that get through, e.g. `tint=(.40, .31, .19)`. Default: clear. Smaller numbers are darker. It is a second, very cheap layer
under the mirror (mesh `tint`), made only for buildings that ask for it. An app without `createTint` in `core/arch/pane.ts` can not load such a model.

**Uris pavilion: one line per side,** in place of its `g.glass`: `pane.clear(b, Frame.wall(p0, p1), rect(0, z0, L, z1), -.04)`. One ring per sheet if there are mullions. Floor, ceiling and furniture inside go through `pane.room(b)`.

- LOD0 and LOD1 only. At LOD2 use `g.glass(..., lit=1.)`: that level is one batch and knows only two materials.
- One side. Seen from inside, the sheet is not there. For a corner you look through twice, put a sheet on each side: only those facing you are drawn.
- Sheets of one building are drawn in the order you made them, over everything opaque. They only add a mirror and darken, so a wrong order is hardly seen.
- `room` has flat colour, no textures and no shadows, and does not weather. Keep it behind glass. The hidden-face removal leaves panes and rooms alone, so do not draw what nobody sees.
- What stands in front of the sheet (mullions, notices) is ordinary `b.g`.

## In the app
Clear sheets and rooms are in web/src since 22 Dec. Coloured glass needs `docs/notes/sunlight.patch` (it holds the sky change as well) before the first model with a tint goes live: without it such a model can not be drawn.

## How it works
- The sheet mirrors sky, trees, lawn and houses through `archWorld`, as all our glass does, and lays that over the finished picture. No second drawing of the scene.
- It leaves the alpha of the picture alone (contact shade and antialiasing keep data there) and writes no depth, so antialiasing follows the room behind.
- `#include <aomap_fragment>` must stay in its shader: `heroes.ts` hangs the dissolve between levels on it.
- **OpenGL:** with three's own lighting in the shader the sheet vanished on OpenGL, without any error, and was right on Vulkan. The place was narrowed to the lighting block, the cause inside it is not known. The sheet needs none of it, so the block is out.

## Measured (A10G, OpenGL, window 1512 x 982, drawn at 1134 x 737)
| Olin hall | sheet | painted glass on the same sheets | room behind |
|---|---|---|---|
| from the path, 13 % of the picture changed by it | 0.036 ms | 0.15 ms | 0.006 ms |
| close, 38 % | 0.076 ms | 0.39 ms | 0.011 ms |

Repeated draws in one query, slope of 5 against 45. A single draw is too short for the timer, and `tools/perf` shows nothing for it.

**For tests on your own copy of the app:** without `gen/arch/surround.*` glass mirrors only sky and a blurred hill, and costs a tenth. On Vulkan open and close an empty WebGL page first, else the context is lost and textures are missing.

**For archshader:** `archWorld` draws fine stripes on mirrored houses, because the height map steps along their walls. `pane.ts` (`WORLD`) looks the wall up a little behind its skin. The same two lines would help all glass; I have not touched `reflect.ts`.
