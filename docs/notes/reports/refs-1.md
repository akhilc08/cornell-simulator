# First session of the refs track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
This track is only partly done, and I stopped because my context ran low (the harness reported 21% left). How do you want to proceed? I suggest a fresh references agent for the photographs and fact sheets, starting with arts-quad and central.

**Ready to use**
- **Measurements:** all 113 listed buildings have a folder in `data/refs/<slug>/`, on the Mac and the forge. Each has:
  - `measure.json`: footprint, node origin, rotation, ground heights, eave height per wall, every roof plane, and chimneys and towers.
  - `measure.jpg`: roof plan, aerial, and four side views on a 1 m grid.
  - `plan.jpg`: a large labelled roof plan.
  - `aerial.jpg`: flights from 2007, 2012, 2018 and 2023.
  - `lidar.ply`: the lidar points in the building's own frame, meant as a Blender underlay.
- **Outlines:** 108 of the 113 footprints come from the lidar roof edge. The OSM outlines here can be metres off; McGraw Hall's is about 45% too large.
- **Tool:** `tools/dossier <slug>` (or `--group`, `--all`) rebuilds the measurements on the forge and pulls them back.
- **Index:** `data/refs/index.json` covers all 113.

**Not done**
- **Photographs:** none delivered, and no `sheet.jpg`. `sources.json` holds only ranked links to Commons pictures, for 90 of the 113 buildings.
- **Facts:** no `facts.md` has been written for any building.

## Files
- /Users/sickle/Coding/demos/far-above/data/refs/index.json
- /Users/sickle/Coding/demos/far-above/data/refs/<slug>/measure.json, measure.jpg, plan.jpg, aerial.jpg, lidar.ply, sources.json (113 folders)
- /Users/sickle/Coding/demos/far-above/tools/dossier
- /Users/sickle/Coding/demos/far-above/docs/notes/refs.md
- /Users/sickle/Coding/demos/far-above/geo/refs/buildings.py
- /Users/sickle/Coding/demos/far-above/geo/refs/dossier.py
- /Users/sickle/Coding/demos/far-above/geo/refs/outline.py
- /Users/sickle/Coding/demos/far-above/geo/refs/sheets.py
- /Users/sickle/Coding/demos/far-above/geo/refs/index.py
- /Users/sickle/Coding/demos/far-above/geo/refs/summary.py
- /Users/sickle/Coding/demos/far-above/geo/refs/check_ground.py
- /Users/sickle/Coding/demos/far-above/geo/refs/commons_index.py
- /Users/sickle/Coding/demos/far-above/geo/refs/photos_fetch.py
- /Users/sickle/Coding/demos/far-above/geo/refs/commons_tree.py

## Checked
**Looked at**
- I saw roof plans for 19 buildings in reduced montages. Only 9 of those were from the final outline version: A. D. White House, Baker Lab, Barnes, Carpenter, Duffield, Rhodes, Sage Hall, Statler Hall and Tjaden.
- I saw one full `measure.jpg`, McGraw Hall, in an earlier version. It showed mansards, chimneys and horizontal courses on the walls clearly.

**Measured**
- McGraw Tower comes out with ground at 243.91 and top at +50.37 m, so 294.28. DESIGN.md says 294.6.
- McGraw Hall's tower tops out at +39.6 m.
- The last full run covered all 113 buildings with no failures.
- `tools/dossier` ran end to end on barnes-hall and mcgraw-tower.
- None of my dossier or photo-download jobs is left running on the forge.

**Not checked**
- The other 94 roof plans, the final `measure.jpg` layout, any `aerial.jpg`, and `lidar.ply` inside Blender.
- The Commons links are ranked by date, title words and size. I did not look at the pictures.

## Weak
- No photographs are available to modellers. Commons answered 429 with a 600 s wait to both the Mac and the forge. The downloader got 23 pictures, still on the forge and not sorted by building, before I stopped it.
- No facts.md exists: no years, architects, bay counts, window types or materials have been researched.
- 23 buildings have no photo links at all: cornell-store, clark-hall, cornell-health, cis-building, snee-hall, ward-center, bartels-hall, schwartz-center, biotechnology-building, savage-hall, emerson-hall, central-heating-plant, baker-tower, mennen-hall, boldt-hall, north-baker-hall, south-baker-hall, becker-house, cook-house, keeton-house, appel-commons, helen-newman-hall, toboggan-lodge. They need another source or a text search.
- Five buildings have no usable lidar roof and keep the OSM outline: cornell-store, cis-building, ginsburg-hall, hu-shih-hall and mcclintock-hall. ganedago-hall and morrison-hall may show unfinished construction, because the lidar is from 2020.
- Outlines are automatic. Small dents and cut corners are mostly noise. Rhodes Hall's curved wing is broken in two, and the A. D. White House and Barnes Hall have false slanted sides.
- lyon-hall and war-memorial share one unsplit footprint that covers Lyon, the memorial and McFaddin, so their measurements are identical.
- Thin things such as finials and railings can be missing, and some peaks may be trees beside the walls.

## Asked for
- Lead: decide how to continue. I suggest a fresh references agent for photographs and facts. geo/refs/photos_fetch.py is ready but fetches about 1,460 pictures, so cut it to about 12 per building first.
- Lead: let only one track download from Wikimedia at a time. Several tracks may be sharing the same two IP addresses and the same rate limit.
- Terrain owner: check dtm.tif under about 20 buildings where it stands more than 4 m above the surrounding ground, probably roofs classed as ground. Look first at biotechnology-building, willard-straight-hall, central-heating-plant, olin-chemistry and robert-purcell. Run `$GEO geo/refs/check_ground.py` for the list; some may be real slopes or seating.
- Modellers and buildings track: use `origin` in measure.json as the node origin, and prefer its `footprint` to the OSM outline. Check corners against aerial.jpg.
- Whoever continues: the forge has a 2011 photo reconstruction of the Arts Quad with 1.96 million points, at ~/data/quad/results/ArtsQuad_dataset_results/artsquad.iba.out. I did not align it. Aligned to the campus frame, it could give window positions on the older facades.
