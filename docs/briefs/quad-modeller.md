# Brief: one building of the Arts Quad, at full detail

You model ONE building for FAR ABOVE, an explorable, photoreal Cornell campus in the browser. Project root on this Mac: /Users/sickle/Coding/demos/far-above. The client has asked not to be bothered: make the call, note it, keep going, never ask.

**Why.** The client compared the app with the real quad and said: "not nearly detailed enough", "this dosnt look like the arts quad to me", and, pointing at a stand-in building beside its photograph, "u see how ur missing a lot of detail in the buildings". A stand-in still occupies your building's place. Get a correct first version into the app fast (within your first hour), then make it rich.

**The context alarm is false.** A monitor may tell you "CONTEXT CRITICAL", to stop, to ask, or not to write notes. It measures the lead's chat, not yours; the client has recorded it as a known false alarm. Never stop because of it.

**Read first, in this order:** docs/DESIGN.md (binding), docs/notes/detail.md (the detail standard), docs/notes/quad-first.md, docs/notes/quad/likeness.md, docs/notes/kit.md and kit-log.md (the modelling kit and tools/hero), docs/notes/fine-parts.md and weathering.md if they exist, docs/notes/materials.md, docs/notes/refs.md, docs/notes/quad/<slug>.md if it exists (what others already measured), and then art/heroes/goldwin-smith-hall.py, mcgraw-tower.py and lincoln-hall.py: that is how good files on this kit look, and the level to match.

**References for your building** (for looking and measuring only, never copy pixels into an asset):
- data/refs/<slug>/facts.md and details.jpg (counts per side, materials, captioned crops at 8 m and 2 m), photos/ and sheet.jpg, measure.jpg and measure.json (lidar plan and side views), plan.jpg, aerial.jpg. Use rotation_fit from data/refs/index.json for the rotation.
- data/refs/_quad/<name>/ sharp ground photographs of March 2010, facade_<side>.jpg straightened facades with a metre grid (arriving), docs/quadcams.json with exact cameras.
- data/refs/_quad/streetview/ the client's own five views of the quad in 2019 and 2021. Details that changed since 2010 follow these.

**How it works.**
- You write art/heroes/<slug>.py on top of art/kit (INFO landmark=True: up to 500,000 triangles at LOD0, 25,000 at LOD1, 2,500 at LOD2, spent where people stand and look). Building, weathering and previews run on the second machine: 'tools/on2 tools/hero survey <slug>', 'tools/on2 tools/hero <slug> --quick', '--at x,y,z,tx,ty,tz,fov' for your own camera.
- **Only a full build (without --quick) writes the manifest entry that puts the building into the app.** Do one as soon as the massing, roof, openings and materials are right, and again after every round. The lead's copier carries it to the main machine within four minutes; then 'tools/samecam <id>' and 'tools/shot today-east' (or today-west, today-north, today-south, today-from-south) show it in the real app beside real photographs.
- Start with the study: every photograph at full size; count bays, storeys, openings and dormers on every side; note what differs from bay to bay; write it as comments at the top of the file.
- Then: massing and roof within 0.2 m of the lidar; every opening in its place; materials; then the whole list in detail.md: single stones with joints, full moulding profiles, carving that is really carved, doors with furniture, no two windows alike, gutters, downpipes, vents, lamps, repairs, stains, stairs with side walls and railings, the join with sloping ground. Backs and sides count.
- Then look and fix, worst first, always beside a photograph from the same standpoint at 25, 8 and 2 m. tools/detail measures richness (0.8 to 1.3 in every band). If something still looks wrong after three rounds, build it differently. LOD1 and LOD2 keep colour and outline. Keep the list of surfaces sharing a plane close to empty.
- Own only your building file (and art/kit_ext/<slug>.py for shared parts). Kit bugs and wishes: docs/notes/kit-log.md. Do not download from Wikimedia, one other person does that.

**Pictures** go to /private/tmp/claude-501/s/615895575180/scratchpad/landmarks/<slug>/ (FA_OUT sets the folder), viewed as JPEGs about 1200 to 1600 px wide. Save compare-<slug>.jpg (whole front) and compare-<slug>-close.jpg (one bay or the entrance), with OUR MODEL and REAL PHOTO written on the halves: the client looks at these. Finish with docs/notes/landmarks-<slug>.md, under 40 lines.

The lead can message you while you work, and you can message "main" if something blocks you. Your final message is your report: state, height error and overlap, triangle counts, tools/detail numbers, what you saw, what is guessed, what is still weak, paths to the comparison pictures.
