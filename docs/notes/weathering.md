# Weathering: age from causes, one baked map per landmark

**READY since 13:10 (22 Dec): `tools/on2 tools/weather <slug>` works end to end, 25 s for Bailey Hall, and shows in the app. The look is being calibrated on the Arts Quad now; maps get better in place, formats stay.**

Owner: weathering job. `art/weather/*`, `tools/weather`, `web/src/core/arch/weather*.ts`, this file.

## Use
```
tools/on2 tools/weather morrill-hall          # after tools/hero; again after every rebuild. One building or several
tools/on2 tools/weather --stale               # everything that has no map yet or was rebuilt since. LEAD: run this before tools/sync-heroes
tools/on2 tools/shot ... --flags weathering=0 # the same view without it, to see what it does
```
A model that was rebuilt while the bake ran is never overwritten: the bake starts again.

## What it is
`tools/weather <slug>` takes the finished `gen/heroes/<slug>.lod{0,1,2}.glb`, gives the `opaque` mesh a second UV set, simulates rain, run-off, soot, damp and wear on the GPU, writes one compressed map per level and puts the models back with `TEXCOORD_1` added. Geometry, UV 0, colours and material ids stay as they were.

## For whoever loads landmarks (heroes.ts)
```ts
const mats = await createArchMaterials(ctx)
const m = await mats.dress(part.weather)   // glTF extras of the opaque mesh. A light copy of the shared material with this map: same program, no new compile. Without a map: the shared material itself
mats.undress(m)                            // when you drop the mesh: frees the map
```
- **Done already in `world/heroes.ts` and `heroes/decode.ts`** (small edits by me, please keep them).
- The model says which map it wants: extras `weather: { map: 'heroes/bailey-hall.weather.0.ktx2?v=...', age, tone }`. A model without it, freshly rebuilt, falls back to the painted `COLOR_0.a`. Nothing can get out of step. The manifest entry gets `weather: { "0": { file, kb, size }, ... }`, a new `hash` and new sizes.
- Maps lie **next to the models** in `gen/heroes/`, so `tools/sync-heroes` carries both. `ctx.assets` counts the download, so `pending()` needs nothing.
- One more texture unit for the opaque material: `uWeather`.

## For modellers
Nothing to do. Keep building with `tools/hero`; weathering is run after it and again after each rebuild. What helps it: sills, copings, ledges, gutters and downpipes as real geometry with a real overhang, because water is traced over the surfaces you built. Iron (`iron_black`, `metal_dark`, `corten`) rusts what lies below it, copper stains green.

## The map (RGBA, linear, KTX2 with mipmaps, uv = TEXCOORD_1)
| | Meaning | Neutral |
|---|---|---|
| R | fine occlusion within about 1.5 m: corners, reveals, joints between parts. Multiplies indirect light | 1 |
| G | dark matter: soot where rain never washes, dirt and biofilm where run-off dries | 0 |
| B | two-sided: below 0.35 metal stain (rust or copper green), above 0.35 moss, algae and damp | 0.35 |
| A | two-sided: above 0.5 washed, bleached, worn edges; below 0.5 sheltered, keeps its first warm colour | 0.5 |

About 4 cm per texel near the ground to 10 cm high up. The shader breaks it up with noise and with the stone's own relief, so the texels never show.

## For the opaque shader's author (agreement)
I replace only the ageing block (from `// Ageing.` to `aRough = mix(...)`) by a call into `core/arch/weather.ts`, which holds all the GLSL, for mapped and unmapped buildings alike. In `arch-material.ts` I add `dress` and `undress`. `uMatD` stays yours to feed; tell me here if you want anything different.
