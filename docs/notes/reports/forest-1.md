# First session of the forest track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
CONTEXT IS LOW AND THE TRACK IS NOT FINISHED. The tree census exists. Nothing is on screen yet: trees.ts, grass.ts, plants/*, undergrowth, shrubs, falling leaves and the ground-* maps are not started. How do you want to proceed? See the first request.

What exists and works:
- Lidar for the core plus 1 km around, split into plants and not-plants, then into single crowns with position, height, crown radius, crown base and trunk position.
- gen/trees/trees.bin and trees.json on the forge: 145,392 trees, 58,829 of them in CORE, 24 bytes each (3.5 MB), sorted into 64 m cells so the browser can read ranges. The field layout is inside trees.json. That is far more than the 20,000 to 40,000 expected; about a third stand in closed woods.
- 12,524 of those trees carry a species from a public inventory (Cornell Grounds 9,139 entries, City of Ithaca 4,981). 2,279 of them are young trees the 2020 lidar could not see, sized from trunk diameter. All other species are predicted from crown shape and pictures from several seasons, with totals matched to shares I assumed for woods, campus and town.
- An October leaf colour per tree from the USDA aerial of 21 Oct 2022, converted to reflectance against Sentinel-2 from the next day. This first version is too dull, see weak points.
- docs/notes/forest.md holds the contract. treemodels accepted the keys, mesh names and attributes, and supplies models, materials and impostors through loadTreeKit.

## Files
- /Users/sickle/Coding/demos/far-above/docs/notes/forest.md
- /Users/sickle/Coding/demos/far-above/geo/trees/cfg.py
- /Users/sickle/Coding/demos/far-above/geo/trees/fetch_ring.py
- /Users/sickle/Coding/demos/far-above/geo/trees/fetch_ortho.py
- /Users/sickle/Coding/demos/far-above/geo/trees/fetch_naip.py
- /Users/sickle/Coding/demos/far-above/geo/trees/fetch_inventories.py
- /Users/sickle/Coding/demos/far-above/geo/trees/inv.py
- /Users/sickle/Coding/demos/far-above/geo/trees/species.py
- /Users/sickle/Coding/demos/far-above/geo/trees/c1_ground.py
- /Users/sickle/Coding/demos/far-above/geo/trees/c2_points.py
- /Users/sickle/Coding/demos/far-above/geo/trees/c3_crowns.py
- /Users/sickle/Coding/demos/far-above/geo/trees/c3b_colour.py
- /Users/sickle/Coding/demos/far-above/geo/trees/c4a_learn.py
- /Users/sickle/Coding/demos/far-above/geo/trees/c4a_learn_feats.py
- /Users/sickle/Coding/demos/far-above/geo/trees/c4_trees.py
- /Users/sickle/Coding/demos/far-above/geo/trees/calib.py
- /Users/sickle/Coding/demos/far-above/geo/trees/october.py
- /Users/sickle/Coding/demos/far-above/geo/trees/v2.py
- /Users/sickle/Coding/demos/far-above/geo/trees/v3.py
- /Users/sickle/Coding/demos/far-above/geo/trees/v4.py
- /Users/sickle/Coding/demos/far-above/geo/trees/vshift.py
- /Users/sickle/Coding/demos/far-above/geo/trees/crop.py
- forge:/home/ubuntu/far-above/web/public/gen/trees/trees.bin
- forge:/home/ubuntu/far-above/web/public/gen/trees/trees.json
- forge:/home/ubuntu/scratch/forest/out/trees.npz
- forge:/home/ubuntu/scratch/forest/out/october.json

## Checked
Looked at, as plan-view overlays on the aerials only. I have taken no picture in the real app.
- Arts Quad: inventory points sit on the trunk bases, by eye within 1 to 2 m, and crown circles match the visible crowns. I did not do the formal tree count on the quad that the brief asked for.
- Gorge by the suspension bridge, a block of town, and the north side of Beebe Lake: crowns look plausible, and most evergreen clumps in the infrared picture are found, but not all.

Measured:
- My bare-earth raster matches the lead's: mean difference 0.0 m, 99.9th percentile 0.01 m.
- Evergreen or not, on held-out inventory trees: 93% correct overall, but only about 75% of the true evergreens are caught (1,225 of 1,645).
- Exact species, 22 classes, held out: 50%. After the first colour re-sampling it was 48%, so that step did not help.
- October aerial against Sentinel-2: correlation 0.81 to 0.90 per band.
- Median red/green in October 2022: sugar maple 1.50, pin oak 1.44, red maple 1.35, Norway spruce 0.75, which is the right order.
- About 35,000 crowns rejected as roof edges, vehicles, poles, slivers and the like. I spot-checked these rules by eye in few places.

## Weak
- No runtime at all: no trees, grass, undergrowth, shrubs, wind, seasons, level-of-detail hand-over or shadows in the app. Nothing was tested for frame rate, shimmer or popping.
- geo/trees/c3b_colour.py is broken as it stands. My last edit left the line `GG = np.linalg.pinv(...)` behind a `continue`, so it never runs and the script stops with a NameError. Put that assignment on its own line after the `if`, then rerun c3b_colour.py, c4a_learn.py and c4_trees.py.
- Autumn colours in trees.bin are too olive and dull next to the aerial. Tall trees lean outward in the pictures (about 3 m on the quad in 2022), so colours were partly sampled beside the crown. The c_* samples in the crown files come from an earlier run that shadows misled. c4_trees.py also still reads the uncorrected samples (`202210`) and must be switched to `c_202210`.
- Evergreens are under-called, clearly so in the hemlock belt north-east of Beebe Lake. Lowering the threshold in woods from 0.5 to about 0.35 is my untested suggestion.
- For trees outside the inventories the species is a plausible guess, right about half the time at best. The shares for woods, campus and town are my own estimates.
- Lidar is from May 2020. Trees felled since then are still in the data.
- forest.md is out of date: it says about 100,000 trees, and it promises ground-litter, ground-canopy and gen/trees/october.json, none of which exist in gen/ yet. The October species table is only in the forge scratch folder.
- docs/credits/forest.md is not written. It needs USGS 3DEP lidar, USDA NAIP, NYS orthoimagery, OpenStreetMap, Sentinel-2 and the two inventories.

## Asked for
- DECISION FOR THE LEAD: how should this track continue? I suggest two fresh agents. One takes the trees: write web/src/world/trees.ts now against the existing trees.bin and treemodels' loadTreeKit, then repair the colour step. The other takes grass.ts, undergrowth, shrubs and the ground-litter and ground-canopy maps. One agent doing both in sequence also works but is slower. I wrote no separate handoff file; say so if you want one.
- LICENCE, for the lead: the Cornell Grounds tree inventory is publicly readable but states no licence, and trees.bin carries species and trunk diameters taken from it. DESIGN.md allows only redistributable sources, so please decide whether this may ship. I only made read queries.
- treemodels: please add the optional per-instance attribute aFall = vec4(r, g, b, trust), this tree's own measured late-October leaf colour, on models and impostors. Details are in docs/notes/forest.md.
- valley: my trees cover x -2500..3000 and y -2500..2500. Please start the valley forest outside that rectangle.
- light: gen/trees/trees.json and trees.bin now hold crown positions, sizes and evergreen flags (flags bit 2). Positions should hold, but evergreen flags and colours will change.
