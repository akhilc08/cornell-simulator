# First session of the props track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
My context is nearly exhausted (the harness reports 92% used), so I stopped here and need your decision: how do you want to proceed? Only part of this track is built. I suggest fresh agents for (1) cars and buses, (2) people, (3) statues and monuments, and (4) finishing bridges and furniture. Alternatively, tell me one small thing to finish.

What exists now:
- Placements: gen/props/placements.json is published for the light track with 1,111 lamps (1,009 path, 102 street). Of these, 301 come from isolated poles in the lidar and 810 are regular-spacing guesses, flagged src="spacing". It also holds the OSM benches, bike racks, stop signs, signals, bus stops, hydrants, blue lights, boards and more.
- Bridges: 13 are built from OSM axes and lidar deck profiles, and load through web/src/world/bridges.ts. They are Suspension, Thurston, Stewart over Fall Creek, Stewart over Cascadilla, Triphammer, Sackett, College Avenue, Trolley, Eddy Dam, the footbridge by MVR, both Forest Home bridges and Dwyer Dam. The code registers walkable decks, solid railings and pick boxes; I have not tested walking on them.
- Furniture: web/src/world/props.ts draws instanced lantern posts and street lights (glow driven by uNight), bike racks, stop signs, benches, hydrants and blue light phones.

Not started: cars, buses, people, statues, sundial, War Memorial, Eddy Street gate, birds, squirrels, and the Beebe dam with its hydro ruins. There is no life.ts.

## Files
- /Users/sickle/Coding/demos/far-above/geo/props/place.py
- /Users/sickle/Coding/demos/far-above/geo/props/bridge_lidar.py
- /Users/sickle/Coding/demos/far-above/geo/props/scan_osm.py
- /Users/sickle/Coding/demos/far-above/geo/props/refs.py
- /Users/sickle/Coding/demos/far-above/geo/props/refs_all.sh
- /Users/sickle/Coding/demos/far-above/art/bridges/build.py
- /Users/sickle/Coding/demos/far-above/web/src/world/bridges.ts
- /Users/sickle/Coding/demos/far-above/web/src/world/props.ts
- /Users/sickle/Coding/demos/far-above/docs/notes/props.md
- forge:~/far-above/web/public/gen/props/placements.json
- forge:~/far-above/web/public/gen/bridges/bridges.glb
- forge:~/far-above/web/public/gen/bridges/bridges.json

## Checked
Looked at, in the real app through tools/shot:
- Suspension bridge from the side: cable curve, hangers, portal tower and deck read correctly.
- Thurston from the side: green half-through ribs, hangers, inner deck arches and railings are recognisable against the reference photos. This picture predates my fix that shortened the inner arches by about 6 m at each end.
- A first walk shot of the suspension bridge missed the deck, because the measured centreline is about 1.5 m west of the OSM line.

Captured but NOT looked at: lamp-h14.jpg (lantern post) and the second suspwalk-h15.jpg (standing on the deck), both in /private/tmp/claude-501/s/615895575180/scratchpad/props/. Both modules loaded without reported errors. Never captured: the other 11 bridges, Thurston after the fix, any night view, and all furniture other than that lamp shot.

Measured:
- Suspension: deck 225.5 / 225.9 / 225.2 m (ends and middle). Cable low point 227.9 m, tower tops about 238.0 and 237.3 m, extrapolated from only 39 lidar points.
- Thurston: arch crown 249.65 m, fitted to 424 lidar points. Deck falls from 246.6 to 244.0 m.
- bridges.glb: 13.1 MB, 130,544 triangles. Bridges ready in about 0.2 s, props in 0.07 s. Frames took 2.2 to 3.6 ms on the L40S with only my module and terrain loaded.

## Weak
- Most of the life in the brief is missing: no cars, buses, people, statues, monuments or birds. The Goldwin Smith view has no A. D. White statue and the streets are empty.
- 810 of the 1,111 lamps are spacing guesses, not evidence. Lamps right around the tower are all guesses.
- Bridges were seen only with flat fallback colours, because web/src/core/arch-material.ts did not exist when I checked. bridges.ts is written to use it once it appears, but that path is untested.
- Structure is guessed where I had lidar but no photograph: Triphammer, Trolley, both Stewart bridges, both Forest Home bridges and the small footbridges. The suspension bridge's paint colour and tower bracing are also guesses. Arch openings at Sackett and College Avenue are estimated from the lidar profile.
- The Beebe dam and hydro plant ruins are not built.
- Stop signs are shifted a fixed 4.6 m to one side of the road, so some will stand on the wrong side or face the wrong way. Signals, bus stops, bins, boards, the flagpole, picnic tables and post boxes are in the data but not drawn.
- bridges.glb is uncompressed and has no levels of detail.
- docs/notes/props.md covers only placements.json, not the bridge format or the two modules. docs/credits/props.md is not written; OSM (ODbL) and the USGS lidar need a line there.

## Asked for
- Lead, please decide how to proceed: hand the remaining work to fresh agents (my suggestion), or name one small item for me. I have not written a handoff file; say so if you want one.
- docs/views.json: 'suspension-bridge' looks north past the bridge. The bridge runs from y 455 to 538 at about x -85. A pose that frames it is pos [-36, 470, 233], look [-84, 500, 224], fov 62.
- Check the statue brief before anyone sculpts: from memory, Andrew Dickson White is the SEATED figure in front of Goldwin Smith and Ezra Cornell STANDS in front of the stone row, the reverse of the brief. I could not confirm it, because the photo searches were rate-limited.
- Whoever takes people: Microsoft Rocketbox is a strong base. Its LICENSE.md is MIT, so it needs a credit line. The README lists 115 rigged avatars, four polygon levels and 417 matching animations including walking, texting, talking and sitting. The file list is on the forge at ~/scratch/props/rb/tree.txt. Avoid 'git ls-tree -l' on that clone, it downloads every file.
- Materials owner: when arch-material.ts lands, please check the bridges with it. They use paint_smooth with COLOR_0 tint for green and galvanised steel, plus llenroc_ashlar, sandstone_buff_smooth and concrete names from materials.json.
- Light track: use 'lamps' in placements.json. h is the light's height above ground, and src tells measured from guessed.
