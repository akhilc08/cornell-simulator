# Shadows, surfaces, antialiasing, speed (shadows job)

Owns `web/src/core/{shade,shadows,quality,antialias}*.ts`. Test yard: `?lab=1&only=none` (balls on poles, railing, steps, facade, trees of single leaves, wire net).

## What a world part has to know

**Casting.** `castShadow`, `receiveShadow`, `alphaTest`, `customDepthMaterial`, `shadowSide`, `onBeforeShadow` mean what they mean in three.js. As there, a one-sided material casts with its back faces: give loose sheets (signs, leaves, awnings) `side: DoubleSide`.
- Six square maps lie around the camera like rings on a target. Texel on the ground, standing: 4 mm within 10 m, 12 mm to 34 m, 4 cm to 105 m, 12 cm to 330 m, 40 cm to 1 km, 1.2 m for the whole campus.
- **Say how far a thing matters:** `mesh.userData.shadow = { min?, max? }` in metres of texel. It is drawn only into maps with `min <= texel < max`. Bars, wires and twigs thinner than about 4 cm: `{ max: 0.03 }`, otherwise they turn into dashes far away. Benches, lamps, bins: `{ max: 0.2 }`.
- **Shadow only, never in the picture:** `mesh.layers.set(SHADOW_ONLY_LAYER)` (from `core/shadows`).
- `InstancedMesh`: every copy is tested against every map one by one, all instanced attributes are carried along, parts that share an `instanceMatrix` share the work. So put everything near the visitor in the list, also what is behind them: their shadow may fall into the picture. Copies beyond the picture cost nothing but the test.
- Far maps are kept and only redrawn when the sun moves, the camera leaves their middle or the list of casters changes. After a change that cannot be seen from outside (a new vertex buffer, for example) call `engine.shadows.invalidate()`.

**Trees (forest and treemodels).** Two things would make the far maps steady and cheap:
1. LOD meshes: `userData.shadow = { max: 0.1 }`. Impostor blocks: a second set of the same blocks with every tree in it at fade 1, on `SHADOW_ONLY_LAYER`, with `{ min: 0.1 }`; the visible blocks then `castShadow = false`. Today a tree that is a model for the eye is missing from the far maps as an impostor and has to be drawn there as a model, and the maps are redrawn whenever the camera turns.
2. Turn impostors towards the light that casts, `faKeyDir` (moon at night), not `uSunDir`.

**Receiving.** `ctx.shade()` does it. The light comes from `uSunE` or `uMoonE`; no three.js light is needed in the scene.
- Raw `ShaderMaterial`: also pass it through `ctx.shade()`, which adds the uniforms, then in the fragment (or vertex) shader
```glsl
#include <fa_shadow>   // faKeyDir, faKeyE (sun by day, moon by night), and
                       // faSunShadow(P, N)      soft edges by distance. N = normal of the surface itself, world space
                       // faSunShadowLeaf(P)     for leaves and grass, no normal needed
                       // faSunShadowFast(P)     one lookup, also in vertex shaders
#include <fa_light>    // faAmbient(P, N) and the rest of light-volume.ts
vec3 light = faKeyE * faSunShadow(P, N) * max(dot(N, faKeyDir), 0.) + faAmbient(P, N);   // times albedo / PI
```
- Costs two texture units: the depth maps (one array) and the blocker distances (one array).

**Debugging.** `?shadows=levels` paints which map is used, `?shadows=pick` which one the soft filter went to, `?shadows=soft` the width of the edge.
