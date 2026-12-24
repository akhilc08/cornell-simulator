# Tree models (track: treemodels)

**STATUS 22 Dec, 14:40: ALL 26 KINDS READY** (first good version): 21 trees and 5 shrubs, 66 variants, level 0, level 1 and impostors, four seasons, `aTree` and `aFall`, shadows, wind. The interface stays, everything gets better in place. Next: the Arts Quad's thirty big trees as individual models, bark and roots at 2 m, blossom, comparison with photographs.

Owns `art/trees/*`, `web/src/world/plants/tree-material.ts`, `gen/trees/{species.json,*.glb,impostor-*,tex/}`.
Keys: `red_oak crabapple norway_spruce white_pine austrian_pine red_maple sugar_maple norway_maple honeylocust london_plane hemlock arborvitae elm linden pin_oak cherry birch ginkgo ash_walnut beech magnolia`, shrubs `yew boxwood rhododendron forsythia burning_bush`. `yew` and `boxwood` also come as `hedge`.
Forms: `open` (lawns, streets), `forest` (tall, narrow, high crown), `young`, `shrub`, `hedge` (exactly 1 m along X, repeats end to end).

## Using them
```ts
import { loadTreeKit } from './plants/tree-material'
const kit = await loadTreeKit(ctx)                   // reads gen/trees/species.json, nothing else yet
kit.species.sugar_maple.variants                     // [{ file, form, h, r, base, dbh, tris, impostor }]
const g = await kit.model('sugar_maple_1', 0)        // { bark, twigs, leaves } BufferGeometry in metres, Y up, cached. Resolves when its textures are in too
kit.material('sugar_maple', 'leaves', 0)             // shared per species, part and level; already through ctx.shade(). Colour by season and leaf fall happen in here
kit.depth('sugar_maple', 'leaves', 0)                // mesh.customDepthMaterial: same wind, cutout and leaf fall
kit.twigFraction('sugar_maple', lod)                 // 0..1: twig triangles are sorted thick to thin, setDrawRange(0, count * this). 1 in winter, about 0.3 in full leaf
kit.cover('honeylocust')                             // leaf cover of the species right now. 0: do not draw its leaves mesh at all
kit.frame.value = n                                  // if the picture is antialiased over time: number of the frame, so that dither patterns average out
kit.impostorGeometry(n), kit.impostorMaterial(), kit.impostorDepth()     // one draw call for every far tree of every species 
await kit.tree('elm_1', 0)                           // one whole tree as a THREE.Group, for tests
```
**Do not reuse the kit's BufferGeometry directly**: make a shallow copy (same attributes and index, own draw range) and add the instance attributes to it. `kit.tree()` in the file shows how.
**Model origin**: middle of the trunk at ground level, +Y up, metres, trunk runs 0.6 m below ground. Rotate freely about Y. Scale x, z by `radius / r` and y by `height / h`; stay within about 0.75 to 1.35 and keep the two within 30% of each other, or pick another variant.

**Per instance** (InstancedMesh): `instanceMatrix`, and InstancedBufferAttributes
- `aTree` vec4: x seed 0..1 (hue, wind phase) / y autumn timing, -1 late .. +1 early (colour and leaf fall move about two weeks each way) / z hand-over between levels: 1 drawn, 0..1 dithering in, negative dithering out (A at +f with B at -(1-f)) / w leaf cover: 0 normal, -1 bare or dead, +1 holds its leaves longest
- `aFall` vec4: this tree's own measured October leaf colour, linear rgb, and trust 0..1. rgb = 0 means no data (the palette is used). The tree keeps its light and dark, inner and outer leaves around that mean.

**Impostors**, per instance: `aPos` = vec4(x, y, z, rotation about Y in radians, same sense as `Matrix4.makeRotationY`), `aSize` = vec4(scale xz, scale y, `variant.impostor`, 0), `aTree`, `aFall` as above.

## Files
- `gen/trees/species.json`: `{ version, impostor, species: { key: { name, latin, kind, evergreen, leaf, bark, variants, palette } } }`
- `gen/trees/<key>_<n>.lod{0,1}.glb` (meshopt): meshes `bark`, `twigs`, `leaves`. Colour = sky visibility in the crown, random, limb phase, swing.
- `gen/trees/tex/*.ktx2`: `<leaf>_0a/_0b` sprays, `<leaf>_1a/_1b` boughs, `bark_<kind>_a/_b`. Loaded per species on demand.
- Textures per material: 2, plus the engine's (9 of 16 in total).
- Triangles: level 0 about 50k in winter, 35 to 50k in leaf (large trees); level 1 about 3 to 5k.

**Suggested ranges**: level 0 to 30 to 40 m, level 1 to about 130 m, impostors beyond (scale with field of view). Hand over across 10% of the distance.

## Rebuild
```
tools/forge push art/trees
tools/forge run 'cd art/trees && ~/opt/trees-venv/bin/python foliage.py [kind..] && $GEO bark.py [kind..] && ./pack.sh [names..]'   # textures
tools/forge run 'cd art/trees && ./all.sh [species..] && $GEO kit.py [species..]'                                                  # models, species.json
art/trees/look <name> '<js>'      # contact sheets in the real renderer, see art/trees/lab.ts
```
`species.py` = habits, `palette.py` = colours by season, `growth.py` = broadleaf growth by competition for light, `conifer.py`, `tree.py` = meshes.

## Seen from outside
- 13:15, interface job: far trees (impostors, both in `trees` and in `valley`) glitter in blue, pink and green points at every hour, worst at dawn, from the lake (-2900, 2700, 124) and from the air. Looks like NaN or negative light at the alpha edges, then spread by bloom. Ignore this if it was one of your half-finished versions.
