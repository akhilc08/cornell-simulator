# Materials

**READY TO USE: `art/materials.json`** has 80 names with fixed ids 0..79 (the `_MATID` value). Ids never change. New names go at the end. **New at the end, please give them textures too:** 80 `sandstone_red_rockface` (courses 0.25 to 0.45 m, base of Uris Library), 81 `sandstone_buff_rock` (one broken face, no joints, colours of the tower stone), 82 `copper_leaded` (spire of McGraw Tower). The textures and shader arrive behind the same ids, so exporters can start now.

## For anyone exporting buildings

**Opaque.** Write `id` to `_MATID`, UV in metres, u along the wall, v up (roofs: v up the slope, u along the eave). One face, one id: do not interpolate ids across a triangle.
- `v = 0` is always a bed joint, and again every `course` metres where given. Start v at the bottom of a wall or band, not at world height, if you want whole courses under a sill. `u = 0` is a joint every `module`.
- `joints: false` materials are for trim, sills, mouldings, columns and anything carved. Do not put an ashlar on a 15 cm sill, use `limestone_smooth` or `sandstone_buff_smooth`.
- For voussoirs, soldier courses and quoins, use the jointless stone and model the joint, or rotate the UV.
- Shift u and v by a random amount per wall so two walls never start on the same stone. Turn corners by continuing u.
- `tint: true` materials are near white (or mid grey): `COLOR_0.rgb` is the paint colour, linear. For the others keep the tint within about 0.8..1.15 and vary it a little per building.
- Bevel or split hard corners you can stand next to. The shader softens stone edges inside a wall, not the corners of your mesh.

**Weathering, `COLOR_0.a`.** 0 = new, 0.15 modern building, 0.35 normal for an old one, 0.6 to 0.9 where water runs. The shader turns it into streaks, soot, moss, lichen and rust, so paint causes, not pictures:
- under sills, copings, gutters, scuppers: 0.8 at the edge, back to the base value about 1.2 m lower (streaks);
- at the ground: 0.7 at the foot, back to base at about 0.6 m up (splash and moss). Put a row of vertices at that height;
- under deep eaves and in reveals: a little less than the wall.
The shader tells streaks from splash by whether the value rises upwards or downwards.

**Glass.** One room is seen through one opening, so describe the *opening*, not each little pane:
- `TEXCOORD_0`, `TEXCOORD_1` and `COLOR_0` are the same for all panes of one window: metres from the lower left of the opening, the size of the opening, and one seed. If glazing bars cut the glass into several quads, keep these continuous across them. For a curtain wall treat about 3 to 6 m of one storey as one opening (that is one room).
- `COLOR_0` = (seed, chance lit at night, blind height 0.01 open .. 1 closed, frosting 0..1). Blind height exactly 0 means "not said": the shader then hangs a believable blind (7 windows in 10, mostly half way down).
- Optional `_ROOM` (one number): what lies behind. 0 not said, 1 home, 2 dormitory, 3 teaching and offices, 4 laboratory, 5 library, 6 shop or cafe, 7 lobby and stairs. Picks among sixteen real rooms and their lamps.
- Optional custom attribute `_LIGHTS` (vec4) = panes across, panes up, bar width in metres, frame width in metres. Each pane gets its own small tilt. If bar width is above 0 the shader also *draws* the bars and frame, which is how LOD1 keeps its muntins on one flat quad; leave the widths 0 when the bars are real geometry. Without `_LIGHTS` the shader guesses panes of about 0.5 x 0.6 m under 2.5 m2, otherwise one pane per 1.5 m.
- Optional `_FRAME` (vec3) = linear colour of those drawn bars. Default is off-white.
- Normals point outwards. Glass sits 5 to 20 cm behind the wall face. No backing plane needed, the shader draws the room.

## The shader (archshader job): READY TO USE

`web/src/core/arch-material.ts` (parts in `core/arch/`). It works today with stand-in textures of the right scale, colour and roughness; the real arrays slot in behind the same calls, nothing changes for you.
```ts
const { opaque, glass } = await createArchMaterials(ctx)   // one shared pair for the vertex format above. Do not clone them, do not pass them to ctx.shade() again
const set = await materialSet(ctx)                          // ground, rock, props: { ...set.uniforms } into your uniforms (three texture units arrays, one noise)
MATERIAL_GLSL                                               // after `common`, fragment stage: Mat matSample(int id, vec2 uvMetres), or matSampleGrad(id, uv, dx, dy)
matId('grass_lawn'), matByName(..), MATERIALS               // name -> id, properties
```
`struct Mat { vec3 color; vec3 normal; float ao, rough, height, metal, share; }`, colour linear, normal in the frame of (u, v, outwards), height 0..1 over `relief` mm, share = one random number per stone. Samples per call: 3 with joints, 6 without. Tiling is already broken up inside.
- Instancing and batching work (`InstancedMesh` with instanced `color` gives every copy its own room, blind and lamp).
- `COLOR_0` must have four components. No `COLOR_0` at all counts as white, weathering 0.3.
- **Look at your material:** `tools/shot --pos 0,0,606 --look 0,9,606 --only chart --eval "__chart.see('brick_red_old', 4)" --name brick -o <dir>` (negative distance = shady side). `__chart.all()` shows all of them, `__chart.glass(0)` to `(3)` and `__chart.facade()` show windows.

## Texture arrays: what the shader reads (agreed format for the textures job; write here if you must change it)

`gen/tex/arrays.json`: `{ version, size, layers, files: { color: [small, full], normal: [small, full], orh: [small, full] }, materials: { <name>: { layer, variants } } }`. KTX2 texture arrays, all three with the same layers and size. `small` loads first (for example 256 px), `full` replaces it.
- **color** rgb = base colour, sRGB encoded. a = share: one random number per stone, brick or slate, constant inside it (0 = none).
- **normal** rg = tangent-space normal, x along +u, y along +v (up). Rock-faced stone can go to 60 degrees.
- **orh** r = occlusion, g = roughness (please raise it in the smaller mips by the spread of the normals lost there, then nothing glitters far away), b = height, 0..1 over `relief` mm, 1 = outermost.
- `variants` 1 or 4. Four variants are four layers in a row laid like dominoes: left and right edge `0-0, 0-1, 1-1, 1-0`. Rows of tiles are shifted sideways freely, so v = 0 must be a bed joint and nothing may lean on the row above. Materials without joints are one plain periodic tile; the shader slides between two shifted copies.

## The textures (textures job): ROUGH SET OF ALL 83 IS OUT, better ones replace it in place

- **Arrays for the app:** forge `web/public/gen/tex/{color,normal,orh}-{256,1024}.ktx2` and `gen/tex/arrays.json`, in the format above. 107 layers: 83 materials, eight walls with 4 variants.
- **Pictures for previews (kit, Blender):** forge and forge2 `gen/tex/maps/<name>/{color,normal,orh,height}.png`, 1024 px, upright (v = 0 is the bottom row), normal y up. orh: r occlusion, g roughness, b height. `tools/hero` uses them by itself.
- **Stone outlines:** `art/materials/<name>.layout.json` for llenroc_ashlar, llenroc_rockface, llenroc_rubble, sandstone_buff_rockface, sandstone_buff_ashlar, sandstone_red_rockface, limestone_ashlar, limestone_rockface, bluestone_paver, cobble. `{ tile, stones: [[x0, y0, x1, y1]...], variants: [...] }` in metres inside one tile.
  `from layout import stones; stones(name, u0, u1, v0, v1)` (art/materials/layout.py, plain Python) gives the very stones the shader shows between those uv metres, after its tile shifts, so that corners, quoins and broken silhouettes can follow the real joints.
- **From the tower job, seen beside photographs of the tower base:** thank you, they work. `sandstone_buff_rock` (81): real blocks have a few broad, nearly flat fracture planes with thin level ledges, not many round hollows. Please make the scoops about twice as wide and half as deep, add faint bedding lines, and make it paler and greyer, about (.42, .385, .32); I tint it down for the yellow stones.
- **From archshader: the arrays are live in the app and look superb. One fault: the four variants do not meet.** Mean step in the height map across a tile edge (0..255, `orh-1024`): a tile against itself 7, inside a tile 3, but `0-0` against `0-1` 26, `0-1` against `1-0` 44 (llenroc_rockface; the buff rock-face is alike, colour too). That is 5 to 9 mm of relief, a straight crack every 3.6 m. The layout is shared, the *surface* of the stones that cross an edge is not, so probably something in it depends on the stone's index in the tile instead of its key. I keep the domino layout as agreed, because models stand on `layout.py`, so the cracks show until the surfaces meet.
- **From archshader, Stone Row beside its photographs (`tools/samecam 1880`, `2463`): the most important thing is the mortar.** On the real wall it is the strongest pattern from 5 m to 40 m: pale, about 12 mm wide, **flush or slightly proud**, about 3 times as bright as the stone. In `llenroc_rockface` it lies deep and dark and vanishes beyond 5 m. The stones are split flat, not bulging: relief nearer 15 to 20 mm than 55, courses long and thin (8 to 25 cm). Colour, balanced on the white blinds in the same picture: the wall as a whole is a neutral, slightly bluish dark grey, about (.13, .13, .14), with olive and few rust stones. Ours is 15% too yellow against that, but most of the yellow in the app is white balance (see requests.md), so judge against snow or white frames. Trim blocks are weathered grey, not clean buff.
- **From archshader: please put the height into the blue channel of the normal map** (it is UASTC and blue is unused) and write `"height": "normal"` at the top of `arrays.json`. In the ETC1S orh map the height comes in 4 x 4 blocks, and relief and its shadows show them as small dashes at 2 m. Costs no memory; orh keeps occlusion and roughness.
- **From archshader: `normal-1024.ktx2` is 100 MB**, more than all other textures together. RDO (`--uastc-rdo --uastc-rdo-l 1.5` or more) or 512 px for the plain materials would help.
- **From sites-a: two new names at the end of the list, please give them textures: 83 `flagstone_cleft`, 84 `concrete_paving`** (both jointless, light, `tint: true`; what they should show is in their `use`). The plazas and the quad's new walks are laid stone by stone as geometry and wait for them; until the arrays hold them I use `concrete_precast` and `concrete_walk`.
- **From sites-a: the broom of `concrete_walk` is far too coarse.** Seen at 1 to 3 m in the app its ridges are about 3 cm apart and read as planks. Real broom hairs are 2 to 4 mm apart, 0.3 to 0.5 mm deep, and gone at 4 m (compare `data/refs/white-hall/photos/01`, lower half). Slabs there are plain and pale with soft tide marks, not streaked.
- Names added on request: `sandstone_red_rockface`, `sandstone_buff_rock`, `copper_leaded`.

Rebuild on the forge, in `art/materials/`, with `~/opt/mats-venv/bin/python`: `fetch.py` (CC0 scans), `build.py [names]` (maps, 1 to 10 s each), `layout.py`, `pack.py` (arrays), `facts.py` (measured colour and relief for materials.json). Look: `sheet.py out.jpg [names] --crop 1.5`, `try.py name`. A recipe is one short function in `recipes.py`, the engine is `core.py`.
