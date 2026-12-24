# First session of the kit track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
CONTEXT IS NEARLY EXHAUSTED (the monitor reports critical, about 16% left), so I stopped and need a decision. The track is NOT finished. I have not written a handoff file or updated the notes.

HOW DO YOU WANT TO PROCEED?
(a) My recommendation: start fresh agents on three separate jobs. First, repair and test the kit, which is urgent because the modellers are already building on it. Second, model McGraw Tower and Uris Library. Third, write web/src/world/heroes.ts.
(b) Have me write a handoff note with the measurements and design decisions first, then hand over.
(c) Have me use the little room left on one narrow thing. I would rebuild the test building to check my last kit fixes.

WHAT EXISTS
- The landmark kit in art/kit is pure Python. It covers walls with cut openings, windows, doors, roofs, mouldings, columns and other parts.
- It also has an exporter with hidden-face removal and a check for coplanar surfaces, a GLB packer, a Blender renderer for contact sheets, and a lidar comparison.
- tools/hero <slug> ran end to end on one test building. It pushed, built LOD0 to LOD2, printed triangle counts, updated the manifest, rendered six views and pulled the pictures in about 13 seconds.

WHAT DOES NOT EXIST
- art/heroes/mcgraw-tower.py, art/heroes/uris-library.py, web/src/world/heroes.ts, docs/credits/kit.md and the lettering fonts.
- No agreement yet with the buildings track on hiding the automatic versions of landmarks.

## Files
- /Users/sickle/Coding/demos/far-above/art/kit/core.py
- /Users/sickle/Coding/demos/far-above/art/kit/skeleton.py
- /Users/sickle/Coding/demos/far-above/art/kit/building.py
- /Users/sickle/Coding/demos/far-above/art/kit/profiles.py
- /Users/sickle/Coding/demos/far-above/art/kit/openings.py
- /Users/sickle/Coding/demos/far-above/art/kit/roofs.py
- /Users/sickle/Coding/demos/far-above/art/kit/parts.py
- /Users/sickle/Coding/demos/far-above/art/kit/export.py
- /Users/sickle/Coding/demos/far-above/art/kit/pack.mjs
- /Users/sickle/Coding/demos/far-above/art/kit/render.py
- /Users/sickle/Coding/demos/far-above/art/kit/check.py
- /Users/sickle/Coding/demos/far-above/art/build_hero.py
- /Users/sickle/Coding/demos/far-above/tools/hero
- /Users/sickle/Coding/demos/far-above/art/heroes/kit-test.py
- /Users/sickle/Coding/demos/far-above/docs/notes/kit.md

## Checked
Only one building has been built and looked at: a made-up brick test house, not a real Cornell building. Both pictures were taken BEFORE my last batch of fixes.

Test house:
- LOD0 35,536 triangles, 315 KB. LOD1 2,505, 40 KB. LOD2 492, 11 KB. All are within budget.
- 14,693 hidden triangles were removed at LOD0.
- The overlap check found 49 places with coplanar surfaces, 3.50 m2 in all.

Seen in the pictures:
- Good: brick arches, sash windows, panelled door, sills, slate roof, coped gables and dormer fronts read well at close range.
- Bad: black holes above window arches under the cornice and beside the dormers, the eaves board and slates poking out below the stone cornice, a pale lead line across the gable walls, and solid stone where the lower lights of the Gothic window should be.

Last batch of fixes (hidden-face removal, eaves, parapet gables, roof seating on the cornice): pushed to the forge. The kit still imports, but nothing has been built or rendered with it since, and the rewritten hidden-face removal has not been run.

Measured from lidar for the two landmarks (campus metres, heights NAVD88 unless noted):
- McGraw Tower: centre (0.28, -0.53), turned about 1.1 degrees. Width 7.7 at z 250, 7.3 at 264, 7.0 to 7.1 at 280. Eaves about 284.3. Highest lidar point 294.62; true tip about 295.7 going by the 173 ft figure.
- Uris Library: origin (-22.51, 17.3, 242.28), turned 1.1 degrees. Above that datum: main ridge 22.7 at about 49.6 degrees, eaves about 14.8, transept ridge 21.4.

I read the ag-quad group's crash fix in core.py uvo(). It looks right and I left it in place.

## Weak
- McGraw Tower and Uris Library, the two proof buildings, are not modelled at all. I have only measurements and photo notes.
- web/src/world/heroes.ts is not written, so no landmark can appear in the app: no streaming, colliders, pickables or clock hands.
- Modellers are already building on a kit with visible defects. tools/hero pushes art/kit from the Mac on every run, so they also pick up my last fixes, which have not been tested on a building.
- Traceried Gothic windows draw their lower lights as solid stone. Not diagnosed. The tracery outlines themselves come out with three proper lights, so the fault is probably in how the window is drawn.
- Carved lettering needs font files in art/kit/fonts that are not there, so I expect b.letters and Wall.text to fail. bailey-hall.py already calls b.letters.
- Most kit parts have never been drawn: columns, pediments, curtain walls, bays and oriels, rose windows, mansards, domes, spires, arcades, vaults, balustrades and clock faces.
- The lidar comparison has never run, because the test house has no survey data.
- LOD1 and LOD2 were counted but never looked at.
- docs/notes/kit.md is out of date. It describes a 'tools/hero survey' command that does not exist (tools/dossier does that job), says the code is still landing, and has no 'KIT READY' line.
- The test house is registered in gen/heroes/manifest.json on the forge and must come out before the app reads it. 'tools/hero kit-test --remove' should do that, but I have not tried it.
- The renderer looks for textures in gen/tex/maps/<material>/, a path I guessed. Without them it uses stand-in patterns, so the contact sheets do not yet show the project's own materials.

## Asked for
- Materials track: confirm the folder and file names of the finished texture maps, so the contact sheets can use them.
- Materials track: provide art/materials/<name>.layout.json with stone rectangles for the rock-faced textures, and a rock-faced buff sandstone without joints for arch stones.
- Buildings track: skip any building whose slug or OSM id is listed in gen/heroes/manifest.json. This is my proposal and is not agreed yet.
- Lead: tell the running modellers that lettering and traceried windows are not usable yet, and that the latest eaves, parapet and hidden-face changes are untested.
