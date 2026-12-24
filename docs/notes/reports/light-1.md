# First session of the light track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
CONTEXT IS NEARLY FULL (the harness reports 93% used), so I am stopping to ask how you want to proceed. This track is not finished: there is no baked light in the app yet and nothing in gen/light/.

What exists:
- Interface stub: web/src/core/light-volume.ts with createLightVolume(), FA_LIGHT_GLSL, faAmbient, faAmbientGround, faAmbientLeaf, faSkyVis and faGroundVis. It returns open-field light only, so there is no shade or bounce from it.
- Traced world, built from the lidar: smooth ground, 4,352 building footprints with lidar roof heights, bridge decks, and tree crowns with separate leaf and bare densities plus an evergreen share.
- Ground colour for four states (summer, autumn, bare, snow), and wall and roof colour per building. 72 buildings have hand-set wall colours, the rest use defaults.
- GPU tracer in CUDA through CuPy. Kernels for sky openness, the ground map and multi-bounce sunlight for many sun positions have run on small test blocks. The camera and reference kernels are written but have never been run.

Not started: the full bake, light-leak filling at walls, compression and packing, the real loader and shader, night lamps, and the path-traced comparison.

How do you want to proceed?
(a) Recommended: start a fresh agent on this track from the files below. The remaining order is full bake, fill and pack, loader and GLSL, then proof.
(b) I use my remaining room for a rough sky-visibility volume only, with no bounce, night or proof.
(c) Leave the neutral stub in place for now.

I have not written a handoff file. Tell me if you want one.

## Files
- /Users/sickle/Coding/demos/far-above/web/src/core/light-volume.ts
- /Users/sickle/Coding/demos/far-above/docs/notes/light.md
- /Users/sickle/Coding/demos/far-above/bake/world.py
- /Users/sickle/Coding/demos/far-above/bake/albedo.py
- /Users/sickle/Coding/demos/far-above/bake/fa.cu
- /Users/sickle/Coding/demos/far-above/bake/fa.py
- /Users/sickle/Coding/demos/far-above/bake/probe.py
- /Users/sickle/Coding/demos/far-above/bake/look_world.py
- forge: ~/scratch/light/world/*.npy (traced world, rebuilt by bake/world.py then bake/albedo.py)
- forge: ~/opt/light/venv (Python environment with CuPy 14.3)

## Checked
Looked at one picture: a plan view of the traced world around the Arts Quad, before the last fix. Buildings, gorge edge, evergreens and bridges sat in the right places. It also showed a false leafy fringe along the walls, caused by lidar returns from the walls. I changed the code and rebuilt the world, but did not render it again to confirm the fringe is gone.

Measured on the forge:
- World build: 79 s on its first run.
- World load: 5 s and 1.9 GB of GPU memory.
- Sky openness: 256 x 256 x 8 cells at 512 rays each in 0.20 s, about 1.3 billion rays per second. By extrapolation, all three planned sky levels (about 15 million cells) would take well under a minute.
- Ground map: 512 x 512 texels in 0.04 s.
- Bounce: 1,024 cells x 256 paths x 7 suns in 0.59 s.
- Mean upward sky openness in the test block rises from 0.48 with leaves and 0.66 bare near the ground to 0.85 and 0.92 at the 8th layer (about 15 m), which is the expected direction.
- Vertical optical depth of crowns averages 2.8 in leaf and 0.37 bare.

Not checked: light-volume.ts has not been type-checked or run in WebGL. docs/notes/light.md says it is 'compiling', and that is not verified. I pulled the ground colour sheet and a second world picture but did not look at them. The tracer has not been compared with any independent renderer.

## Weak
- No baked light is delivered. The app gets open-field ambient light from this track, so walls, courtyards, gorges and the ground under trees will look flat until the bake is finished.
- None of the places the brief asked to look at hardest (Stone Row shadow side, Arts Quad trees, Goldwin Smith portico, Klarman and the gaps, gorges, wall and lawn contact) has been traced or examined, and there is no reference comparison.
- The stub has never been compiled, although docs/notes/light.md says it has.
- Buildings are solid from roof to ground, so porticos and arches are filled in until the real building models are used.
- At least one footprint on the former baseball field appears to be newer than the 2020 lidar, so it has an invented, wedge-shaped roof.
- About 9.7% of the cells in the small bounce test came back invalid. I assume they lie inside buildings, but did not check. The step that fills such cells is not written.
- Leaf density is a tuned guess (scaled to a target depth), not a measurement. Leaf colours, lawn colours and wall colours are also my estimates.
- Night light from lamps and windows is not started.

## Asked for
- Lead: please choose (a), (b) or (c) from the summary. A fresh agent on this track is my recommendation.
- Engine: when wiring in light-volume.ts, run the type check and a shader compile first, because I have not. Leave room for 3 texture samplers per material and 4 on the ground.
- Engine: please confirm that uSunE is irradiance on a surface facing the sun. The bounce calculation assumes that.
- Buildings and heroes: tell this track when GLBs and the manifest are ready, so porticos and narrow gaps can be traced from real geometry.
- Props: publish lamp positions in gen/props/placements.json for the night light.
