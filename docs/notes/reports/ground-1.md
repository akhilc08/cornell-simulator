# First session of the ground track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
CONTEXT IS LOW, AND I NEED A DECISION. A session hook reported my context as critical (it said 93% used and 22% remaining, which don't add up). It told me to say so and ask how to proceed, and not to save state or write handoff files on my own. The ground track is at its foundation stage, not finished. The question is the first item under requests.

What exists:
- Aerials, all warped to the campus frame over CORE in ~/data/ortho/ on the forge. The NYS spring flights are 2023, 2018 and 2015 (true 12 inch, stored at 0.25 m, RGB+NIR), 2012 (true 6 inch, 0.15 m, RGB+NIR, the finest available) and 2007 (6 inch, 0.15 m, RGB). The direct downloads on gis.ny.gov work, but 2023 is only 12 inch over campus.
- Five USDA NAIP flights at 0.5 m, including peak autumn colour on 18 Oct 2024 and 21 Oct 2022.
- A first, rough height grid and surface-class grid in gen/ground/, with fixed formats and fixed class numbers so other tracks can start. The surface map is OSM lines and areas at default widths plus simple lidar rules. The height is the lidar bare earth, lightly smoothed.
- A shared browser loader, web/src/world/terrain/ground-data.ts, giving height, class, surface word and two GPU textures.
- docs/notes/ground.md, with the aerial paths, formats and class numbers.

What does not exist yet: terrain.ts, built-ground.ts, the terrain mesh and its levels of detail, shadow-free albedo, fitted path and road edges, stairs, kerbs, walls, markings, close-up shading, seasons, and the addGround registration. The app still stands on the engine's coarse lidar ground.

## Files
- /Users/sickle/Coding/demos/far-above/geo/ground/ortho_index.py
- /Users/sickle/Coding/demos/far-above/geo/ground/ortho_fetch.py
- /Users/sickle/Coding/demos/far-above/geo/ground/ortho_warp.sh
- /Users/sickle/Coding/demos/far-above/geo/ground/naip.sh
- /Users/sickle/Coding/demos/far-above/geo/ground/crop.py
- /Users/sickle/Coding/demos/far-above/geo/ground/align.py
- /Users/sickle/Coding/demos/far-above/geo/ground/osm.py
- /Users/sickle/Coding/demos/far-above/geo/ground/classes.py
- /Users/sickle/Coding/demos/far-above/geo/ground/grids.py
- /Users/sickle/Coding/demos/far-above/geo/ground/surface_v0.py
- /Users/sickle/Coding/demos/far-above/web/src/world/terrain/ground-data.ts
- /Users/sickle/Coding/demos/far-above/docs/notes/ground.md
- forge: /home/ubuntu/data/ortho/{2023,2018,2015,2012,2007}.tif
- forge: /home/ubuntu/data/ortho/naip_{2024,2022,2021,2019,2015}.tif
- forge: /home/ubuntu/data/ortho/align.json
- forge: /home/ubuntu/data/world/ground/{terrain,surface}.tif
- forge: /home/ubuntu/far-above/web/public/gen/ground/{height.json,height.bin.z,surface.json,surface.bin.z,classes.json}

## Checked
Looked at:
- The 2023 aerial over all of CORE.
- The Arts Quad at 8 px per metre in 2023, and side by side in 2018, 2015 and 2007. The paths, brick plaza, tree shadows and the Goldwin Smith shadow are all clear. The flights differ in sun, lean and leaf, so one year can fill in what another has in shadow.
- Lidar intensity, surface height and hillshade over the quad. Intensity separates asphalt, concrete and grass clearly, and sun shadows do not affect it.

Measured:
- Median shift that would move each aerial onto the lidar, east / north in metres: 2023 +0.22 / +0.02, 2018 -0.46 / 0.00, 2015 -0.09 / +0.18, 2012 +0.16 / -0.14, 2007 +0.30 / -0.11, NAIP 2024 -0.25 / -0.08, 2022 +0.03 / -0.20, 2021 +0.35 / -0.55, 2019 +0.14 / +0.14, 2015 +0.76 / -1.55. Correlation was only about 0.38 to 0.49 on 3 to 34 windows per flight, so treat these as rough.
- Height grid: 3501 x 3001 at 1 m, 4.9 MB, elevations 116.3 to 302.7 m.
- Surface grid: 7000 x 6000 at 0.5 m, 1.4 MB. Largest shares: lawn 58.2%, building 11.0%, road 9.4%, woodland 7.5%.

Not checked:
- I never looked at the rough surface map or the smoothed terrain as pictures.
- ground-data.ts has not been type-checked or run in the app.
- I took no tools/shot captures.
- I did not see the NAIP script's final "done" line, but the alignment script opened and read all five NAIP files.

## Weak
- Most of the brief is not started: albedo, fitted edges, terrain mesh, built ground, shading, seasons and the precise runtime providers.
- The published surface map is a placeholder. Path and road widths are defaults, not fitted to the aerial, so edges can be well outside the 0.3 m target. Planting beds and bare dirt are almost absent, and lawn is the default wherever nothing else matched.
- The published height still has the lidar's pits and steps near buildings. It has no kerbs or stairs, is not levelled under buildings, and I have not checked the gorges under the bridges.
- The browser loader is untested. If it fails, any module importing it fails too.
- Aerial offsets were measured weakly and no correction has been applied. NAIP 2015 is off by about 1.7 m.
- docs/credits/ground.md is not written. It needs NYS orthoimagery, USDA NAIP and OpenStreetMap, and I have not checked the redistribution terms for the NYS imagery.
- surface_v0.py took 6 minutes because it rasterises paths one at a time. Batch them before reusing it.

## Asked for
- DECISION NEEDED: how do you want to proceed with the ground track? (a) Start a fresh ground agent from the files above, which I recommend. (b) Split it in two: one agent for data, albedo, surface fitting and mesh, another for terrain.ts, built-ground.ts and shading. (c) Have me continue in whatever context is left, which risks stopping partway through a piece.
- If you want a written handoff or design notes from me, please ask for them. I was told not to write any unprompted.
- Tell grass, trees, props and buildings that gen/ground/* and surface.tif are rough stand-ins. The formats and class numbers are meant to stay, but the contents will change.
- Engine, light and materials: by your notes, a ground material uses 5 engine, 4 light and 4 material samplers, which leaves 3 of the 16 for ground textures. Please don't add any more to ground materials.
