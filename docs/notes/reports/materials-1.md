# First session of the materials track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
CONTEXT IS LOW: a harness warning puts this agent at 90% used, so I stopped here to ask how you want to proceed. The materials track is NOT finished: there are no textures, no shader and no wall chart yet.

How do you want to proceed?
(A) Start a fresh materials agent that continues from the files below. I recommend this, because most of the work is still ahead.
(B) Have me continue in the context I have left, on a cut-down scope: the main walls (Llenroc, buff sandstone, old brick, limestone) and a basic opaque shader.
(C) Split the rest between two fresh agents, one for textures and one for the opaque and glass shader.

What exists:
- art/materials.json: 80 materials with fixed ids 0 to 79. The first 61 are your suggested names in order, followed by 19 extras such as sandstone_buff_ashlar, llenroc_rubble and bluestone_smooth. Each has tile size, albedo, roughness, metalness and relief, plus course and module sizes where regular. The values are my estimates.
- docs/notes/materials.md: the rules exporters need for UVs, how to paint weathering, glass (one opening = one room, with optional _LIGHTS and _FRAME attributes), and the planned API for ground modules.
- gen/tex/fetch.py: ran on the forge and downloaded 93 CC0 Poly Haven sets (4.2 GB) to ~/data/tex/ph.
- gen/tex/core.py: a GPU height-field engine covering stone and brick layouts, fracture detail from scans, ray-marched occlusion and a relight preview. It is written but has never been run or pushed to the forge.
- ~/opt/mats-venv on the forge: Python with torch 2.11, which sees the GPU.

Design I was following:
- One size class of 1024 px arrays: colour, normal, and occlusion/roughness/height, plus a small detail array. That is 4 texture units, against the 7 or 8 the engine leaves free.
- Important walls get 4 edge-matched variants, and each row of tiles is shifted sideways, so nothing repeats on a long wall.
- A per-stone random value in the spare alpha channel varies the tint from tile to tile.
- The 1024 px level ships in a separate file from the smaller levels, so a light version loads first.

## Files
- /Users/sickle/Coding/demos/far-above/art/materials.json
- /Users/sickle/Coding/demos/far-above/docs/notes/materials.md
- /Users/sickle/Coding/demos/far-above/gen/tex/fetch.py
- /Users/sickle/Coding/demos/far-above/gen/tex/core.py

## Checked
I rendered nothing and looked at no pictures, so I can say nothing about visual quality. What I checked: materials.json parses and its 80 ids run 0 to 79 without gaps; the scan download reported 93 sets, no failures, 4.2 GB; torch reports the forge GPU as available. The engine notes say M0 is ready and that 7 or 8 texture units are left for a material. core.py is untested.

## Weak
- No textures exist: no colour, normal or packed maps, and no KTX2 arrays. Download and GPU sizes are unmeasured.
- web/src/core/arch-material.ts does not exist, so buildings have no opaque or glass material. The notes describe its API as coming shortly, so anyone importing it now will fail.
- No wall chart and no comparison with photographs.
- gen/tex/core.py has never been run, so expect bugs. The per-material recipes and the KTX2 packing step are not written.
- Albedo, roughness, course and tile values in materials.json are estimates from general knowledge, not sampled from photographs. Wikimedia Commons answered 429 (too many requests), and the only dossiers I saw in data/refs (mcgraw-hall, uris-library) held measurement images, plans, aerials and lidar. I did not open them.
- docs/credits/materials.md is not written. The Poly Haven scans are CC0 but still need their credit lines.

## Asked for
- Decision needed: A (fresh agent continues), B (I continue on a reduced scope) or C (split textures and shader between two agents).
- Until arch-material.ts exists, building, kit and ground modules should use a placeholder material and must not import from it. The ids in art/materials.json are safe to use now.
- Refs track: straight-on, evenly lit close-ups of Llenroc (Stone Row and Willard Straight), McGraw Tower stone, Sage Hall brick, Johnson Museum concrete and Uris Hall steel would help most with colour and coursing.
