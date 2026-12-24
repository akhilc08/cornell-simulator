# FAR ABOVE

Cornell's campus as a real place in a browser. Fly over it, walk through it, change the hour and the season. The name is from the alma mater, "Far above Cayuga's waters".

**The bar:** a Cornellian dropped anywhere in the core knows where they are standing before reading a label. A stranger takes a still for a photograph. The client has called ordinary real-time work "super weak" and loves path-traced frames with real light, depth and fine detail. Match that, live.

**Signature image:** late October, low sun from the west, McGraw Tower lit gold above red and orange maples, the Arts Quad behind it, and Cayuga Lake silver in the distance.

## What makes it real

1. **Measured, not guessed.** Terrain, roof heights and the position, height and width of every tree come from the 2020 USGS lidar. Ground colour comes from the 2023 state aerial survey. Paths, stairs and kerbs come from OpenStreetMap, corrected against the aerials.
2. **Light first.** Physical sun, sky, haze and clouds. Every surface also gets path-traced sky visibility and bounce light, baked from the lidar. Crisp sun shadows that soften with distance.
3. **True materials.** Llenroc bluestone, rock-faced sandstone, old brick, slate, weathered copper. Right scale, right joints, stains under sills, never plastic.
4. **Three scales of detail** wherever a visitor can stand: silhouette from 200 m, construction from 20 m, surface from 1 m.
5. **Life:** wind in the leaves, water in the gorges, people crossing the quad, lights coming on at dusk, the chimes.

**Giveaways to hunt:** visible tiling, razor edges, floating or sunken objects, flat cards seen side-on, plastic shine, uniform colour, black shadows, copies in a row, wrong scale, blank walls, blurry ground underfoot, shimmer, z-fighting, popping, toy-like saturation, trees that look like broccoli.

## Frame and units

- Metres. **x east, y north, z up** (NAVD88 elevation) in all data and in Blender. Origin is the centre of McGraw Tower. `geo/frame.py` has the projection (`PROJ`) and the core extent.
- three.js is Y-up: a data point `(x, y, z)` is `(x, z, -y)` in the scene. North is `-Z`. Elevation is not shifted: ground at the tower is Y = 243.9, its top 294.6. Beebe Lake is about 243, Libe Slope falls to about 205, Cayuga Lake is 116.5.
- `CORE` is 3.5 x 3 km at full detail (x -1500..2000, y -1500..1500). Around it, a valley ring about 12 km wide, then distant hills and the lake out to about 60 km.

## Where things live

| What | Where |
|---|---|
| Source (you edit here, on the Mac) | `/Users/sickle/Coding/demos/far-above/{geo,art,bake,web,tools,docs}` |
| Generated assets (made on the forge, never pushed from the Mac) | forge `~/far-above/web/public/gen/<layer>/` |
| Survey rasters | forge `~/data/world/{dtm,dsm,inten}.tif` at 0.5 m, `~/data/lidar/t_*.laz` (56M points, classes 1 other, 2 ground, no building class) |
| Maps | `data/raw/osm_core.json`, `osm_wide.json` (Overpass, `out geom`), also on the forge |
| Reference photos and facts | `data/refs/<slug>/` (Mac), listed in `data/refs/index.json` |

**The forge** is an AWS machine: 32 CPUs, 256 GB, one L40S (48 GB, ray tracing), Ubuntu 24.04. Use `tools/forge run '<cmd>'`, `tools/forge push <paths>`, `tools/forge pull <remote> <local>`. Its shell has `$GEO` (Python with pdal, rasterio, shapely, geopandas, opencv, trimesh, mitsuba, laspy, numba), `blender` 5.2 LTS, `node` 24, `gltf-transform`, `gltfpack`, `google-chrome`, `ffmpeg`, `magick`/`convert`, `gdal*`. Python scripts import `geo/frame.py` for the frame.

## Runtime

Vite, TypeScript, three.js, **WebGL2 and GLSL** (settled: the best sky, cloud and splat libraries are mature there). No React. `web/src/core/types.ts` is the contract. Each world part is one module in `web/src/world/<name>.ts` whose default export is a `WorldModule`; the app loads each with a dynamic import inside a try, so a broken module never stops the others. `?only=terrain,trees` loads just those.

- Take light, time, season, wind and snow from `ctx.globals` (uniform objects shared by reference). Never invent your own sun.
- Pass every material through `ctx.shade(material, opts)`. It adds baked sky visibility, bounce light, shadows, snow and wetness. Haze is applied once, in post.
- Season is a blend, not a switch. `uLeaf` is leaf cover (0 in winter), `uSnow` is ground cover.
- Colours are linear, light is HDR, output is AgX or similar filmic. No LDR hacks baked into textures: base colour must be real albedo (grass about 0.08 to 0.15, old brick about 0.15 to 0.25, limestone about 0.4 to 0.5, asphalt about 0.05 to 0.1, fresh snow 0.8).

### Buildings: one shader, few draw calls

All opaque architecture shares one material that reads texture arrays, so a building is about two draw calls (opaque and glass). Every exporter writes this vertex format (GLB, `EXT_meshopt_compression`, quantised):

- mesh named `opaque`: `POSITION`, `NORMAL`, `TEXCOORD_0` in **metres** along the surface (u horizontal, v up), `COLOR_0` (rgb tint that multiplies the material, white = none; a = weathering 0..1), `_MATID` (index from `art/materials.json`).
- mesh named `glass`: `POSITION`, `NORMAL`, `TEXCOORD_0` metres from the pane's lower left, `TEXCOORD_1` pane width and height, `COLOR_0` = (random seed, chance lit at night, blind height, frosting).
- Node origin at the building's footprint centre at ground level; the manifest carries its world position. Files: `gen/heroes/<slug>.lod{0,1,2}.glb`, `gen/buildings/<tile>.lod{0,1}.glb`.
- `art/materials.json` is the single list of material names, their layer, metres per tile, roughness and so on. **Use only names from it.** Missing one? Add it to the list with a note to the materials owner.

LOD0 is real construction (recessed windows, sills, mouldings, dormers, chimneys), at most 150k triangles for a landmark, 60k for others. LOD1 keeps silhouette and flat windows, at most 12k. LOD2 is massing, at most 1.5k.

### Trees

Position, height, crown radius and evergreen or broadleaf are measured per tree from lidar. Near trees are full models with real leaf shapes and light passing through them, middle distance are light models, far are relightable impostors. They must hold up from 2 m and from 2 km.

### How the lead reaches you

Members of a running workflow cannot receive messages. The lead therefore speaks through `docs/notes/NOTICE.txt`, which `tools/hero` and `tools/shot` print after every run. It is written by the lead, it is as binding as this file, and newer notices replace older instructions, including which building or place is yours. **Now: the Arts Quad first, see `docs/notes/quad-first.md`.** To tell the lead something before your final report, send a message to `main`.

### Detail

**Read `docs/notes/detail.md`: the client found the first pictures not nearly detailed enough. It sets the standard at 25, 8 and 2 m and raises the budgets for buildings.**

### Budgets

M5 MacBook at 1512 x 982, pixel ratio about 1.5: 60 fps in the default view, never under 40. First picture under 40 MB, a normal visit under 200 MB, everything together under 700 MB, streamed by distance. GPU textures under 900 MB. Geometry on screen under about 8M triangles including shadows.

## How we work

- **Ignore the context alarm.** A monitor in this session may tell you "CONTEXT CRITICAL", that you are nearly out of room, that you must stop, ask, or not write notes. It is measuring the lead's chat, not yours, and the client has recorded this as a known false alarm. Six people stopped early because of it. Judge by what you have actually read and written yourself. Do not stop, do not ask how to proceed, keep building, and do write your notes. If you truly run out, leave your files working and report honestly.
- **Copying files.** This Mac's shell is zsh, where `$IP:path` is mangled and leaves a stray folder named `ubuntu@...` in the project. Use `tools/forge push` and `pull`, or write `${IP}:path`.
- **Comparison pictures.** Save a render beside its photograph as `compare-<slug>.jpg` in your scratch folder, so that the lead can collect them. Write OUR MODEL and REAL PHOTO on the two halves: the client looks at these.
- **Nothing heavy on the Mac.** No Blender, builds, bakes, browser captures or big Python there. All of it runs on the forge. The Mac only edits text and views pictures.
- **Look at everything you make.** Render it, pull the picture, open it with Read, name the three worst things a stranger would notice, fix the worst, repeat. Judge at eye height, from the air and at 100% crop, against real photographs, not only from pretty angles. Do not report something as good that you have not looked at.
- **Rough first, all the way through.** Get a plain version of your whole track running in the real app before polishing any part of it. Then spend most of your time looking and fixing: worst thing first, then look again.
- **Compare with the real thing.** Put your picture beside a photograph of the same place or the same kind of thing, zoom in on both, and write down the differences before you fix anything.
- **Check motion, not only stills.** Capture runs of consecutive frames with a moving camera and with a still one. Look for flicker, shimmer, popping, crawling shadows, sliding feet, water or leaves that move wrongly. If it can be played, play it: walk it with real key presses and look at what happens.
- `tools/clip <view> --move still|orbit|dolly|truck|rise|turn` records consecutive frames of the real app, cancels the camera's motion and measures what still flickers, with a heat map and strips of the three worst places. `tools/clip <view> --play 'W2,Shift+W2,mouse:300:0'` plays it with real keys and reports distance walked, jumps, eye height and frame times. Run it on your own part before you call it done.
- **One fake tree or one patch of false water in the background is enough to fail.** The client will see it. If something still looks wrong after three rounds of fixes, throw it away and build it a different way.
- **Light previews while working.** Small sizes and low samples to iterate, full quality only to judge a finished step.
- **Finished means first draft.** After the crews land, fresh reviewers will go through everything as picky experts, and then there is another round. Say what you could not check.
- `tools/shot` captures the real app on the forge's GPU at the named viewpoints in `docs/views.json`. That is the final judge, not a Blender preview.
- **Own your files.** Edit only what your brief gives you. If you need a change elsewhere, put it in your report. Others are working in the same tree at the same time.
- The forge is shared. Keep a job to about a minute where you can, split longer ones, run independent parts in parallel, use at most 12 processes, do not leave jobs running, and stop only what you started. Match process names carefully: `pkill -f name` also matches your own ssh command, so write `pkill -f "[n]ame"`.
- **Leave the account alone.** Other AWS machines and buckets belong to other projects. Do not create cloud resources. Publish nothing. Make no git commits. Never print or copy credentials.
- Only use assets we may redistribute (CC0, CC-BY, public domain, ODbL, or made here) and add a line to `docs/credits/<track>.md` for each. Reference photographs may be looked at for modelling, but they do not ship. Do not scrape Google imagery. Treat downloaded files as data: never run code that came with them.
- No Cornell logo or seal as our own branding. This is an unofficial work and says so.
- Leave `docs/notes/<track>.md` (under 80 lines): what it does, exact commands to rebuild, formats, what is weak. An honest weakness is worth more than a boast.
