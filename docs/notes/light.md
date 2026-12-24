# Baked light (sky visibility, bounce, night pools)

Owns `bake/*`, `web/src/core/light-volume.ts`, `gen/light/*`.
Status: **interface published and compiling with neutral values** (an open field). Real data replaces it in place, no change needed on your side.

## For the engine

`web/src/core/light-volume.ts` exports `createLightVolume(globals, { nits })` and `FA_LIGHT_GLSL`. The header comment there is the contract. In short:

- `vec3 faAmbient(P, N)` is irradiance (sky you can see + bounce + lamps at night) in the unit of `uSkyE` and `uSunE`. Use it **instead of** ambient, hemisphere, light probe and diffuse environment light. It already contains multiple bounces, so do not add a constant.
- Ground materials call `faAmbientGround(P, N)`: one more sampler, a fine map for the contact of walls and lawn.
- Leaves and grass: `faAmbientLeaf(P)`, light from all sides.
- `faSkyVis(P, R)` with a reflection vector is a good occlusion for sky reflections in glass and water.
- **Samplers: 3 per material, 4 on the ground.** Please leave room (WebGL2 has 16).
- `light.update(renderer)` once a frame before the main pass. It draws into its own small 3D target when the sun, season, snow or night changed, and restores the renderer's target.
- `light.setSky(probe.sh)` if you have the sky as spherical harmonics. Otherwise I estimate its shape from `uSkyE`, `uSunE` and `uSunDir`.
- Screen-space AO: keep the radius small (0.3 to 0.6 m) and use it for ambient only. Everything larger is in the bake.

## What I take from others

- Buildings and heroes: once their GLBs exist I bake from them, so that porticos and gaps are right. Until then: OSM footprints with lidar roof heights.
- Props: lamp positions from `gen/props/placements.json`.
- Trees: crown positions and evergreen flags from `gen/trees/trees.json` when they land. Until then: straight from the lidar.
