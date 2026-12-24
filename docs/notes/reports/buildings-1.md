# First session of the buildings track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
CONTEXT IS NEARLY EXHAUSTED (the harness reports 98% used), so I stopped mid-track. HOW DO YOU WANT TO PROCEED? The options are first under requests. As instructed by the harness, I wrote no handoff or notes file.

Only the measurement half of the track exists. Nothing is visible in the app yet: no facades, no GLBs, no runtime module, no art/campus_buildings.json.

What works, all scripts in geo/buildings, run on the forge:
- Lidar store: 56.4M points indexed for fast lookup per building, with roof surfaces told apart from trees by local flatness.
- Footprints: 21,441 OSM buildings cleaned and put in the campus frame. 4,568 of them are inside CORE (486 named), about twice the 2,200 in the brief.
- Year built and house style (Old style, Colonial, Cape cod and so on) from New York State's public parcel service, 14,239 parcels, matched to the buildings by address or position. Only building facts were requested, no owner names or mailing addresses.
- Roof models for the core: my own fitter (flat, shed, gable, hip, one-end hip, mansard/deck, gambrel) plus 3DGI roofer as a fallback. The last run handled all 4,568 with no errors in about 20 s: 4,259 from my fitter, 256 from roofer, 53 with no usable lidar roof. Each model also carries candidate dormers, chimneys, roof units and porches.
- Valley: thinned lidar downloaded for the 16,873 buildings outside CORE. No roofs fitted there yet.
- Preview tools: plan view, path-traced massing, and contact sheets of model against lidar.

## Files
- /Users/sickle/Coding/demos/far-above/geo/buildings/points.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/classify.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/footprints.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/fetch_parcels.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/fetch_valley.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/run_roofer.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/prim.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/model.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/reconstruct.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/look_plan.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/look3d.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/look_roofer.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/look_model.py
- /Users/sickle/Coding/demos/far-above/geo/buildings/look_fit.py
- forge: /home/ubuntu/scratch/buildings/models.jsonl (roof models, one building per line)
- forge: /home/ubuntu/scratch/buildings/footprints.json
- forge: /home/ubuntu/scratch/buildings/parcels.json
- forge: /home/ubuntu/scratch/buildings/roofer.json
- forge: /home/ubuntu/scratch/buildings/pts/ (indexed lidar)
- forge: /home/ubuntu/scratch/buildings/valley/ (valley lidar tiles)

## Checked
Measured on the last full run. Share of smooth roof points within 25 cm of the model, median building, with the worst tenth in brackets:
- under 60 m2: 0.97 (0.81)
- 60 to 160 m2: 0.86 (0.62)
- 160 to 450 m2: 0.83 (0.52)
- 450 to 1500 m2: 0.88 (0.61)
- over 1500 m2: 0.86 (0.53)
Median height error is 4 to 7 cm in every size class. Roofer alone scored 0.76 to 0.85 on the same measure. The fitter named all six roof types I tried correctly on synthetic roofs.

Looked at:
- Plan views of Collegetown and the Highland Road area: footprints sit on the lidar roofs to about 1 m.
- Massing renders of Collegetown, the Highland Road area and the University Avenue/Stewart Avenue edge: mostly clean, believable gables, hips and flat blocks.
- Contact sheets of 12 random and the 12 worst houses.

Not verified:
- The massing renders predate my last fix, which was meant to remove thin triangular fins on some cross gables. I have not re-rendered to confirm they are gone.
- The valley download log ends in VALLEY_DONE, but I read only parts of it and did not check every tile for errors.
- Nothing has been seen in the real app with tools/shot.

## Weak
- Most of the brief is not started: facade grammar, art/campus_buildings.json, tiles and solo GLBs, LODs, valley massing, roof colours from the aerial, web/src/world/buildings.ts, night windows, colliders and pickables. Nothing can be judged from the named viewpoints.
- Open bug: some L-, T- and cross-shaped houses come out as one big gable instead of being cut into wings, for example 122 Lake Avenue (0.28), 119 Farm Street (0.24) and 222 Pleasant Street (0.61). The trace shows the failure is already there in split() in model.py, before any merging. I have not found the cause.
- Buildings newer than the 2020 lidar have no real roof data. Some may have been fitted to the old houses that stood there: in Collegetown, new footprints around College Avenue and Catherine Street sit over older roofs. They need heights from known storeys.
- Dormers (3,807) and chimneys (6,352) are probably over-detected. Some chimney markers look like tree branches above the roof.
- Dark rubber roofs return few lidar points, so several Collegetown flat roofs rest on sparse data.
- Slugs in footprints.json are made from OSM names. They are not yet matched to data/refs/index.json, which was not on the Mac when I looked, so hero swapping would miss some buildings.
- docs/notes/buildings.md and docs/credits/buildings.md do not exist. The code comment in reconstruct.py that points to the notes file for field meanings is therefore a dead reference.

## Asked for
- DECISION NEEDED, pick one: (a) start a fresh agent on this track, which can continue from geo/buildings and the forge files listed here; (b) tell me to write docs/notes/buildings.md as a handoff first, if context allows; (c) cut the scope. I suggest (a), split in two: one agent for roofs, facades and export, another for art/campus_buildings.json and web/src/world/buildings.ts.
- Next steps for whoever continues: fix split() in model.py, re-render to check the fins, set heights for post-2020 buildings, then get plain massing GLBs into the app before any facade detail.
- Budget warning, my estimate and not a measurement: full window geometry for all 4,568 core buildings would be roughly 200 MB. I planned to export wall and roof shells plus a compact list of windows and doors that the runtime expands near the camera.
- Light track: no building GLBs exist to bake from yet, so stay on OSM footprints with lidar heights.
- Landmark modellers: art/campus_buildings.json is not available. Use data/refs and docs/notes/refs.md.
- Credits still to be added: New York State tax parcel centroids (public service, used only for year and style) and 3DGI roofer (GPL-3, used as a tool only). Roofer is a downloaded binary that I made executable and ran on the forge, because the brief named it.
