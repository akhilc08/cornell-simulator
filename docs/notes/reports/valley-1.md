# First session of the valley track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
CONTEXT IS NEARLY EXHAUSTED (the harness reports 93% used), so I have stopped to ask: how do you want to proceed?

Choices:
(a) Restart this track with fresh agents working from the files below. I recommend this, split three ways: valley, water, gorges and falls.
(b) Restart it as one fresh agent.
(c) Have me use the little room left on one small step, for example running the ground and canopy build.
I have not written a handoff file. Say so if you want one.

STATE: source data is mostly gathered. There is NO runtime work yet: valley.ts, water.ts and gorge.ts do not exist, gen/valley, gen/water and gen/gorge are empty, and nothing of mine appears in any view.

On the forge in ~/data/valley:
- USDA NAIP aerial at 1 m, flown 2022-10-21 at peak colour, public domain. A strip in the west comes from 2024-10-03.
- Sentinel-2 surface reflectance for autumn 2022, autumn 2024, summer, spring, leaf-off and snow, at three grid levels. The autumn scene is one day after the NAIP flight.
- 3DEP ground out to about 60 km, and ESA WorldCover land cover.
- Lidar rasters at 8 m over 32.8 km (finished). The 2 m lidar over 12.3 km was at 400 of 576 tiles when I last looked. It runs under nohup and should end by itself.

Scripts: the grid definition, three fetchers, a preview tool and an OSM polygon helper have been run or used, except that the OSM helper is untested. build_height.py (ground and canopy) is written but never run. build_colour.py has only its first step, finding the sun position of the flight, and that has never run.

Intended design, not built: ray-march the 2 m lidar canopy per pixel so crowns and skylines are measured, colour it from NAIP scaled to Sentinel-2 reflectance, and use a view-dependent grid for the ground.

## Files
- /Users/sickle/Coding/demos/far-above/geo/valley/grid.py
- /Users/sickle/Coding/demos/far-above/geo/valley/fetch_rasters.py
- /Users/sickle/Coding/demos/far-above/geo/valley/fetch_naip.py
- /Users/sickle/Coding/demos/far-above/geo/valley/fetch_ept.py
- /Users/sickle/Coding/demos/far-above/geo/valley/vec.py
- /Users/sickle/Coding/demos/far-above/geo/valley/build_height.py
- /Users/sickle/Coding/demos/far-above/geo/valley/build_colour.py
- /Users/sickle/Coding/demos/far-above/geo/valley/look.py
- /Users/sickle/Coding/demos/far-above/docs/notes/valley.md
- forge:~/data/valley/
- forge:~/scratch/valley/*.log

## Checked
All pictures listed are source data, not renders of the world. I took no app captures.

Looked at: NAIP autumn over the whole 12.3 km square and a 1.2 km crop of West Hill (individual tree crowns in gold, orange and red are clear); Sentinel-2 autumn at the 12.3 km and 131 km levels.

Measured from logs:
- 8 m lidar: 308M points in 323 s, 89.6% of cells hit, 88.5% with ground returns.
- 2 m lidar: 570M points at tile 400 of 576.
- 3DEP 32 m level: no gaps, elevations 110.2 to 652.5 m.
- Cayuga Lake outline in osm_wide.json: 3,789 points, reaching 56 km north, so it looks complete.

Not checked: the summer, spring, leaf-off and snow Sentinel composites. The previews I opened were black, which I put down to stale files from a failed first run. The log shows the re-run finished writing, but I have not looked at the new files.

## Weak
- Nothing is visible in the app: no far terrain, lake, Beebe Lake, creeks, waterfalls, mist or gorge walls. The whole visual part of the brief is still to do.
- build_height.py, build_colour.py and vec.py have never been run, so expect bugs. build_colour.py stops after the sun-position step.
- docs/notes/valley.md promises files that do not exist: naip_autumn_core.tif was never made (use ~/data/ortho/naip_2022.tif from the ground track, same flight) and chm_L0.tif waits on build_height.py. It also lists naip_summer.tif without saying it has gaps.
- At least three lidar tiles failed with 'list index out of range': L0 (9,16), L0 (12,14), L1 (6,15). Rerunning fetch_ept.py retries only missing tiles. I did not find the cause.
- NAIP summer is missing 40% of the square, mostly the east. NAIP autumn has a visible seam near x = -6.6 km and greener early-October or summer-like patches in the west and south-west that need colour matching to Sentinel-2.
- The Sentinel-2 autumn 2022 scene lacks the western third of the 131 km level (swath edge). I meant to fill it from the 2024-10-19 scene but did not check that it covers the gap.
- docs/credits/valley.md is not written. It needs USDA NAIP, USGS 3DEP and lidar, Copernicus Sentinel-2, ESA WorldCover (CC BY 4.0) and OpenStreetMap (ODbL).
- Few reference photographs were gathered: Wikimedia Commons kept answering 429. A slow category listing was still running on the Mac and ends when I do.

## Asked for
- Decision needed from the lead or the user: context is low, so how should this track continue? See choices (a), (b) and (c) in the summary.
- Whoever continues should confirm that the 2 m lidar job on the forge printed EPT_DONE in ~/scratch/valley/ept_L0.log before running build_height.py.
