# Speed (performance job)

Target: M5 MacBook, 10-core GPU, 1512 x 982 at pixel ratio 1.5: 60 fps in the normal view, never under 40; 40 MB before the first picture, 200 MB a visit, textures under 900 MB.

## Measuring
`tools/perf [views] [--stroll] [--visit] [--full]` (about a minute; add `tools/on2` in front for machine 2, which lacks some layers). `tools/perf --compare a.json b.json` puts two runs side by side.
- A stopper keeps the card busy while the page hands over the frame, otherwise a query also counts waiting for the page (that made everything look twice as slow). Low fifth of many short queries, so other people's work drops out. "card shared 1.1x" = clean, above 1.5x = measure again.
- Runs on OpenGL, not Vulkan like tools/shot: Chrome 159 on Vulkan loses the context at the first timer query.
- tools/shot's "ms/frame" is page plus card plus everybody else. Do not judge speed by it.

## The M5
First readout (build 1223-001200, Chromium on an M5, 2337 x 1554): 58 fps, page 4.0 ms, card "40.8 ms", step 6 of 6, scene 982 x 653, 3.5M triangles, 370 calls. So the page is fast there and **the card is the limit**. 40.8 ms does not fit 58 fps; probably Metal counts overlapping work (not checked). The readout now lists card time per part: ask for it again.
Earlier words: 20 to 40 fps, then "a little better", then "holding 60 but weird and blurry especially on the character". Conversions from benchmark figures proved too kind: do not use them.

Second readout (build 1223-030630, 1558 x 1036 at 2): 59 fps, page 3.7 ms, step 5, 372 calls. Timer queries on Metal show 7 to 10 ms for **every** small pass, whatever it does: they say nothing. Ask for `?measure=1` instead (`core/measure.ts`): it draws whole frames in a row, waits once, divides, then leaves out one part after the other. It also chooses the biggest scene under 13.5 ms and remembers it in the browser ('far-above sharp').

**`?measure=1` on 1223-050645 (23 December, M5, Metal, 1558 x 1036 at 2):** 20.1 ms at picture 1.5 / scene 0.5, and the running game showed 20.2: the card is the limit. Fit over seven settings: **about 8.9 ms fixed + 1.35 per million picture pixels + 7.2 per million scene pixels.** Left out one by one, of 20.7 ms: trees 4.5, grass 2.5, landmarks 2.0, ground 1.3, shadow maps 1.2, glow 0.3, contact shade nothing. So passes are cheap; triangles and shading are not. How the 8.9 divide is not known: the next measurement also draws the scene almost without pixels.
Triangles in the start view at step 4, counted on the real build: 3.59M in the picture (other buildings 600k, grass 750k, quad trees 655k with the depth pass of the twigs, lamp posts 344k), 0.55M in shadow maps; beside a landmark 0.5M more for each fine model, and again in the shadow maps. Repair build: 3.02M. How many ms a million triangles cost there has not been measured. **Count finished builds, not a copy:** mine had a newer lamp file and said 510k. A finished build can only be served once; link its dist and data into a folder of your own and serve that (`~/scratch/speed/rel`). Tool: `tris.mjs`. Replay of the M5 from the fit: `m5.mjs <url> <fixed ms> <seconds>`.
Steps from the repair build on: 5 = picture 1.25, scene .5; 6 = 1.25, .45; 7 = 1.1, .5. A plain M5 starts at the sharpest step the fit allows (`m5()` in quality.ts; change FIXED when the fixed part changes) and does not try a higher one. What a visit leaves to the next: `core/step-memory.ts`. Test both without a browser after every change: `histories.mjs <web/src>` plays made-up visits through the real code.

## State, 23 December 00:12 (forge, play build, real keys, third person, quad)
60 fps, page about 10 ms, card about 7 ms with others working, about 530 calls, 9M triangles. Card memory about 2.0 GB of textures and 0.6 GB of buffers: **far over the 0.9 GB budget**. Before the first picture 220 MB: over the 40 MB budget.
Same views in tools/perf: 17 to 19M triangles and 1,870 calls before, about 8.6M and 600 to 700 with the middle levels on (they are off again, so a little more now).

## Tools for the client's machine
- `tools/play-build` makes a TEST build at port 5179 and leaves the client's build alone; `release` gives it to the client, only after tools/playtest and the lead's word; `open` makes the tunnel to http://localhost:5174, `back` returns to the build before. If a build fails the old one stays.
- `core/readout.ts` = `?fps=1`. `?nohide=1` draws hidden things too, `?still=1` turns settling on, `?quality=high` stops the ladder.

## How it holds the frame rate
- `core/quality.ts`: seven steps (0 to 6), judged by the time between frames only; hitches over 48 ms do not count unless there are many. Plain Apple M chips and other small ones begin at step 4. Down within about a second, up after 12 good seconds, a failed step not again for ten minutes. Since build 1223-043328 the picture is 1.5 x CSS pixels at steps 0 to 4, gathered from a scene of about half its width: with the sharpening set to the width of a *scene* pixel (`uReach`) that is clearly crisper than 1.25 from the same scene. `?sharp=1` holds step 4, `?sharp=2` holds a scene of 0.67. While files arrive, being late has to last 5 s before a step is given up.
- Steps never change the size of the shadow maps (that is chosen once, at the start). The "worst page 73 ms, shadows" in the second M5 readout was very likely a frame behind the loading picture: there the first use of each shadow shader takes 30 to 220 ms on the forge, while walking 17 ms at most. The readout counts from the first step on since 23 December.
- `core/ahead.ts`: where a rider will be in 2.5 s. For deciding what to **load**, never what to show.
- Grass (`grass-field.ts`): the first 5.5 m are the same at every step (`share` thins them a little), `reach` only pulls in the far edge, where blades sink into the lawn. The map of the ground is filled a millisecond per frame.
- `core/engine.ts`: at most 60 a second, so that a 120 Hz screen does not alternate between 8 and 17 ms.
- `core/hidden.ts`: what left no pixel in the picture sits out ten frames. `core/uploads.ts`: shared tables go to a shader only when they changed (page time 24 to 12 ms). New shared arrays: `shareTables(uniforms)`.
- `core/assets.ts`: `LATER` files wait for the first picture (nothing in it may be awaited by a module's load()); the page's copy of a texture goes after upload.

## Done
1. `water.ts`: the mirror is drawn only while its water is in the picture (occlusion query).
2. Temporal antialiasing in `pipeline.ts`, scene at 2/3 size (`high`). Flicker in tools/clip about halved.
3. `core/motion.ts`: people and the scooter tell the antialiasing exactly where each point was in the last picture, packed into the alpha of the scene target. `Figures.person()` does it for everybody near. A new moving thing: see scooter.ts. Whatever copies that target must keep alpha bit for bit.
   For everything else that moves: `ctx.shade(m, { moves })`: metres per second in a fresh breeze, negative = always. **Set it on anything that moves by itself**, or it leaves a comb-like ghost. Leaves have it already.
4. Shadow maps: innermost every frame, then 30, 15 and 2 a second, far ones on change. So everything but the innermost map is some frames old. What moves with the visitor gets `userData.shadow = { own: true }` and is drawn into the innermost alone, and the shader counts what stands up to 2.2 m above a point from that map even where it takes a tree's soft shadow from a coarser one. Without that a rider's shadow had bright holes next to tree shadows.
5. Waves are computed only while water is drawn; glow starts at a quarter of the size; sharpening is part of the film pass (`film-sharp`).
6. Valley and terrain drawn after what hides them; the valley uses conservative depth (1.5 to 0.1 ms on the quad). No `discard` in that shader: it switches the early test off.

## Quad trees, share of the picture (tools/perf, main view plus shadows weighted by how often a level is drawn)
| view | before | now |
|---|---|---|
| close-tree | 5.68M in 214 calls | 1.03M in 9 |
| arts-quad-south | 3.69M in 227 | 0.93M in 10 |
| today-west | 2.32M in 156 | 0.30M in 4 |
| stone-row | 3.81M in 191 | 0.73M in 9 |
| close-tree, winter | 4.26M in 204 | 0.62M in 4 |
| winter-quad, winter | 3.87M in 234 | 0.63M in 4 |
| close-tree, `low` | 3.35M in 142 | 1.04M in 8 |
| arts-quad-south, `low` | 1.97M in 185 | 0.54M in 8 |

## Rules that follow
- Dear shaders get a high `renderOrder`. Bright things: never clamp HDR channel by channel. Texture gradients: multiply by `uSharp`. Sizes in pixels: the scene target's height, not the canvas's.

## Weak
- Faint weave on plain stone under moving leaf shadows (seen at 3x). Glow of far lamps a little smaller than with MSAA. Leaves a metre from the eye have slightly rough edges while they swing.
- Trees whose model and impostor differ in height look half transparent during the hand-over (before: coarse dots).
- Thin bare branches turn into dotted lines while moving.
- Landmark middle levels (`art/kit/mids.mjs`, result `gen/heroes/mids.off.json`): switched off, they smear courses and lettering at 60 m. heroes.ts uses `mids.json` as soon as it exists. Measured contrast said "identical": look at the picture. A true middle level has to come from the exporter (art/kit), without single stones and bevels.
- Sound is left out of the play build while `src/audio/index.ts` needs `hillImpulse` from `bells.ts`.

## Next, by gain
1. Card memory: wall textures 450 MB (107 layers at 1024, few of them near), shadow maps 200, ground pages 165, tree impostors 137, buffers 600.
2. (done) Grass: 1.3M triangles of blades in the start view at full level (was 2.2M). 3. First picture: normal-256, impostors, bridges.glb, atmosphere table, terrain and valley base in small versions; `engine.near` for 'interface'. 4. A single 213 ms frame seen once after 21 s of running, cause unknown.

## Traps
- A `//` comment put into the middle of a shader or code line swallows the rest of it. It broke my builds several times on 23 December, the shared server included. Use `/* */` there, look at a picture before pushing.
- Test pages: wait for `engine.controls.input.enabled` before pressing keys. A key pressed behind the loading picture never counts.
- `assets.ktx2()` and landmark meshes lose the page's copy after upload. Whoever reads `mipmaps` or attribute arrays later, or shares a texture with somebody who already drew it, finds them empty. A tree lost all its leaves that way. Take a copy of your own.
- A page that begins at step 4 (`?step=4`, every plain Apple M chip) loads differently from one that begins at 0. Nothing may be decided for good by `ctx.quality` while loading. Test with `?step=4`.
- `pgrep -f name` on the forge also finds the command that asks. Write `[n]ame`.

- **`gen/` is live for every build, the client's too.** A build holds only code; the files it reads are the ones lying there now. Never change or extend a file that a released build reads in a way its code does not expect: give new code a new file name. (23 December: I extended `gen/half/list.json` during a playtest. New code reads `gen/half/all.json`.)

## Nothing big in one frame
Files and textures go to the card in pieces once somebody walks: `sendLayers` in `core/uploads.ts` for arrays, strips in `core/light-volume.ts`, rows in `plants/grass-window.ts`. Hidden things build their shaders behind the loading picture (`Engine.warmUp`): a new effect only has to be in the scene, invisible, when loading ends.

## Loading (23 December, 02:30 UTC)
The client plays through a tunnel. Test every change of loading with `netvisit.mjs` (scratch folder `speed/bin`): it holds the network back in the browser and saves the first picture. On the forge's own disk nothing of this shows.
First visit at step 4, 23 December 03:50 UTC, quad trees counted: 50 Mbit/s walk after 35 s (was 62), 193 MB before the start, 24 of them development files.
- **Before the start** comes what `Engine.unready()` asks for: terrain, trees, people with hair and skin, near buildings. No time limit but 2 minutes. A module that is needed for the first picture must count its missing things in `pending()`; heroes and valley are left out because they only get finer.
- **After it**: files matching `LATER` in `assets.ts` (nothing in it may be awaited by a module's load(), or the start waits for ever), then the modules in `FAR` in `engine.ts` (bridges, gorge, town, water), prepared in a room nobody sees (`behind`).
- **Walls**: `gen/tex/w/<material>.bin`, nearest first. Run `node art/materials/split.mjs` after `pack.py`, or the page falls back to the big files.
- **Small machines** get `gen/half/`: run `node art/materials/halve.mjs` after bark, impostors or valley pictures change. Ground masks: `art/materials/masks.py` after `gen/terrain-look/*.png` change. **A forgotten run shows the old picture.**
- Open: bumpy first 2 seconds in a fresh browser; dark smudge on McGraw's left wing is in the baked sky map (`bake/`), not in the shaders.
- Scripts to run again when their source changes: people's pictures `art/materials/stages.mjs`, sky table `skytable.py`, ground pages `surf.py`, leaves on the ground `halve.py`, lists `gen/half/all.json`. `gen/start.json` ({low, high} bytes before the start) does not exist yet; the progress number uses estimates.

## Checks before a push
`errs.mjs <url>` (scratch folder `speed/bin`): lists shaders that did not compile, with the line, and WebGL errors. three.js does not say so by itself here. `held.mjs` holds the kept shadow maps still and walks on: shows what depends on old maps. `free.sh && ...` waits for a running playtest; on 23 December I ran tests into one and its timing was worthless.
A corner of a triangle thrown out of the picture in the vertex shader (`gl_Position = vec4(2., 2., 2., 1.)`) is safe only if all corners go; otherwise it draws a streak across the sky.

## After the start, and reading back (23 December, 07:45 UTC)
- **The cluster five seconds after the start** came from everything in `LATER` starting in the same instant. `POLITE` in `core/assets.ts` now comes in single file, 110 ms apart; bridges, gorge, town and water wait for `assets.quiet()`, and their geometry goes over in pieces (`sendGeometry` in `Engine.behind`). Second machine: frames over 50 ms from about 14 to 3 to 6. Walls, landmarks and trees must never queue. Log: `cluster.mjs <url> <seconds>` lists what was handed to the card before each slow frame.
- **`getBufferSubData` of 25 to 60 ms is a symptom, not a cause**: there the page notices that the card's process is behind. Letting the light meter read a quarter as often gained nothing (12 % late frames against 6 %, in turns within one page). Do not repeat.
- **Small differences on a shared machine: only in turns within one page** (`meter.mjs` as a pattern). Two separate runs once said "24 late frames against 2" and the next pair the opposite; a weather map was being baked on the same card.
- **Hidden things** (`core/hidden.ts`): from 8,000 triangles on asked with a box after everything solid. A mesh that has given up its arrays does not know its bounds: put them into `mesh.userData.bounds` (world), as heroes.ts does, or it vanishes. Test after every change: `corner.mjs <url>` draws the same moment with and without what is left out and counts the pixels.
- A complete copy of the page runs on the second machine: `~/scratch/speed2`, port 5614, sent there with `to2.sh`.
- **Before the start, 23 December 07:45 UTC, step 4:** 174 MB without the dev server's code (199 with it). Leaf pictures of the quad's trees 14.8 (100 files), of the others 5.8; valley 24; impostors 8.2; `tex/normal-256` 7.0. Halving that last one looks the same in the first picture, but breaks the walls 15 s later: `drop` in `core/arch/set.ts` counts on 256, and colour and relief share one level per material (`archWait`). Not worth it for 5 MB.
- **Walking up to a landmark (23 December, 08:10 UTC):** a weather map (2048 x 2304 and more) went to the card in the frame that first drew it, 137 and 378 ms on the busy second machine. Use `sendPicture` in `core/uploads.ts` for any single compressed picture that arrives while somebody walks. Checked with `strips.mjs`: every value on every level is the same as in the file.
- **Shadow shaders** are not built by `renderer.compile(scene)`. `Engine.warmShadows` does it behind the loading picture, with `side` and `alphaTest` taken over from the visible material as three.js does; without that it builds a variant nobody uses. `depthkeys.mjs` lists late ones and says where their keys differ.
- **Valley heights cannot be packed much better:** choosing, among all codes that become the same half float on the card, the one nearest to the prediction changes no bit there and saves 0.4 of 9.9 MB. Plain deflate over everything before the start that is not packed yet: 3.5 MB, spread over 14 files and more. So below about 160 MB the next steps are fewer things before the start (leaf pictures of other seasons, impostors 8.2, people 8.8 plus 5.4 pictures), not better packing.

## Soft shadows of leaves (23 December, docs/notes/shadow-dots.patch, not in a build yet)
- Coarser shadow maps hold **other shapes**: trees throw their shadow into them from lighter, denser models. Every hard switch between two maps draws its outline on the ground (stairs as wide as a cell of the blocker map). `has[]` in `faShFrom` was such a switch, added on the night of 22 December, and is gone; `near` alone keeps the student's shadow whole.
- Going to the coarser map earlier (6 texels) closes whole shadows; staying longer on the finest (26) makes stairs too, because the search for blockers reaches only three cells. 10 stays.
- Few lookups on a wide disc draw a grid of dots under trees. The disc is now turned by chance per pixel and picture; the gathering of pictures fills it. With 8 lookups that left a grain while walking; with **16 at every step** (LEVELS in quality.ts) it is hardly seen: 6.2 of 255 against 9.4, and 7.7 for the old dots. Four fixed sets dealt out over 2 x 2 pixels and four pictures were the worst of all (14.9): the memory weighs pictures by their jitter, which repeats in the same rhythm. Cost of 16 against 8: not measurable on the A10G at ten times the pixels of step 5. No light leaks at five walls (`leaks.mjs`).
- `FA_SHADOW_GLSL` is also used in **vertex** shaders (spray, creek): no `gl_FragCoord` in it. `FA_PIXEL` is defined for fragment shaders in core/shade.ts.
- Tests: `dots.mjs`, `shade.mjs`, `held.mjs` (kept maps frozen: is the student's shadow whole?).

## After the release of 1223-085958 (Dec 23, 10:00 UTC on)
- Card time by timer query (`gputime.mjs`, `gpupair.mjs` in ~/scratch/speed on the forge): whole frames, old and new in turns; counts the card alone, not the page. L40S, step 5: soft shadows (sixteen lookups to about 11 m, eight from about 17 m) -0.16 to +0.12 ms; ground shader (docs/handover/ground-critique) -0.37 to +0.38 ms, dry and rain. Both within the scatter. For the M5 only an estimate exists: shadows 0 to 0.3 ms, up to about 0.6 under dense trees.
- In the shared source: leaf-smear, shadow-dots, snow-halo. glide-memory comes with four-lights (a978e3efe2e2a2d55).
- Halo round the student in snow: `localGain` in core/post/film.ts lifts what lies in shade, by a wide mean that leaves bright things out. On snow that mean is the student alone. Now what is much brighter than the mean gets no lift where the mean speaks for little of its surroundings (second channel). Dark places are untouched. It also took a pale edge out of the sky above roofs.
- Smaller leaves: three settings (full, young, none) wait for the user's next `?measure=1`; "young" goes in if it does not come in time.
- `vite preview` refuses a second server for the same build (a lock). Do not bypass it: copy dist into a folder of your own, public by links.
- Memory, second machine, 14 rides at Olin and Lincoln: page 64 to 65 MB, card 2,822 MB per browser, no growth, no lost context. (`memrides.mjs`; card memory per browser through `nvidia-smi -q -x`, since others use that machine too.) A "lost page" at Olin was my own `timeout` closing the browser: "Attempted to use detached Frame" is what puppeteer says then.
- `sendGeometry` left its helper geometries behind, about 20 per ride and one per array of every building: each kept a vertex array on the card, which holds the data of cleared buildings. Now freed without their arrays (geometries 4,297 -> 2,342). `leakfind.mjs` lists geometries that are on the card and in no scene. Not in 1223-114642.
- Tried and dropped: unpacking the near tree models straight from the arrays and in a queue (`tree-material.ts`). Same numbers in 420 parts, but no fewer slow frames in two rounds of seven starts (`begin.mjs`, second machine).
- Still without a cause: the bench (up to 200 ms) and Goldwin Smith at night. On the second machine the page mostly waits there for the card and no function stands out; it needs a trace of the graphics process on the quiet main card (`slowtrace2.mjs`, sections `people,evening`). Same for the second lap at E 82 N 121, where the bronze shader is a likely cause.
- Reading back from the card (`picking.ts`, light meter) blocks for 15 to 143 ms on the second machine. Look at "probe" in the next `?measure=1` of the M5 before changing anything.
- `Steady.update` (brightness held during a glide), second machine: 96 places in one pixel 0.12 to 0.18 ms, 504 places in one pixel 1.3 to 1.6, 504 places in three passes 0.05. Long loops in a single pixel cannot be shared out over the card: many small pixels first, then one that reads the result. (`steadytime2.mjs`)
- Geometry that goes to the card in one lump when it is first drawn (town past Lincoln 21.5 MB, jumps at night 5 to 8 MB): trial in `docs/notes/upload-lumps.patch` (Scout, cut arrays, bronze in strips). It brings a frame down to about 4 MB, same bytes on the card, but three rounds on the quiet L40S show no clear benefit: E 8 N 270 to 320 one frame of 83 ms in three old rides, none over 50 in three new; night at Goldwin Smith no difference, and by scooter there was nothing over 50 ms before either. Not in the shared source.
- **Distances in `heroes.ts` are not metres.** `REACH` is compared with distance x lens / DETAIL. On steps 4 to 6 (quality low, 0.45) with the walking lens that is distance x 3.2: 110 means 34 m, 75 means 23 m, 230 means 71 m.
- Olin's middle level (134,000 instead of 413,000 triangles), L40S, step 5: at 31 m 2.07M instead of 2.88M triangles in the frame, card time the same (6.24 / 6.23 ms); at 54 m 2.99M instead of 2.89M (6.57 / 6.25), at 69 m 2.79M instead of 2.50M (6.10 / 5.94), but there it looks much better than the coarse level. It throws its shadow with the light model. `mids.json` may carry `from` per building.
- Light shadow models of five buildings: 0 to 0.06 ms on the L40S, within the scatter.
- Olin's middle level is live in gen/heroes (`mids.json` counts only for the Olin with hash 18456a86; after a rebuild of Olin the page falls back to two levels by itself, and the middle one has to be made again). Switches on step 5 at about 17 to 23 m and 54 to 63 m. By day neither shows. At night four or five lit windows of the coarse level fade out at the farther switch: the finer levels light other windows (a3b6006c9d302f281 knows).
- A test folder made of links to gen/: `cp` onto a link writes into the live file. Remove the link first, or copy with `--remove-destination`. An old, unused olin-library.mid.glb was overwritten that way.
- **Correction to Olin's middle level:** the times above (31, 54, 69 m) were taken from the south side by mistake (north is the SMALLER z). From the lawn, L40S, step 5, without / with it: 35 m 4.83 / 5.15 ms, 58 m 5.08 / 5.16, 73 m 5.21 / 5.31. The saving between 23 and 34 m has only been measured from the south side.
- Window panes (`core/arch`, a3b6006c9d302f281): search with a random start, up to four more lookups for mirrored trees: -0.28 to +0.11 ms at four places on the L40S, within the scatter. Not timed right in front of a lit window.
- **Large buildings vanished right in front of the eye** (`core/hidden.ts`, in 1223-085958 and 1223-114642): with the camera some 10 cm outside the box that is asked, the near plane cuts its front away and its back faces are not drawn, so the card says "nothing seen". 27 of 192 places round eight landmarks. Now the exception for the eye reaches as far as the corners of the near plane plus 0.25 m. After every change to hidden.ts: `boxwalk.mjs <url> <name>` (the reported place, then the thin layer round eight buildings). It costs nothing and as much is hidden as before.

## The M5 measurement of 1223-153103 (docs/notes/m5-measure-1223-153103.txt)
- Limit are the programs per point, not pixels: almost without pixels 14.8 of 16.9 ms; trees 5.5, grass 2.8. Counted at the start, step 5: quad's trees 390,000 triangles in 206 draws, lawn 320,000. Ground, landmarks, valley and shrubs have as many points and cost far less. **The L40S and the A10G show nothing of this** (vertex work costs them nothing measurable): only an Apple chip can tell what a saving there brings.
- Lawn: `wNoise` out of a 256 x 256 picture instead of 28 of about 37 hashes a corner. Trees: ten numbers that are the same for a whole tree are looked up by the pixel instead of handed on from each corner (0 of 6.8 million numbers differ, `treesame2.mjs`). `#define OLD_WAY` on the materials gives the old way back; `?measure=1` compares both in turns.
- `?measure=1` started ten seconds after the start with half the data still on its way: the same setting read 23.1 ms there and 16.9 a minute later. Now it waits for the last file, warms up until three readings agree, goes through the sizes there and back with the same setting in between, and does not choose a step if that drifts by more than 12 %.
- Start: 911 files (725 of data, 188 MB) before one can walk. `cache-control: no-cache` asks for each of them on every visit: 6 s at 80 ms a question. `visits.mjs <url> <delay>`.
- `hidden.ts`: what left the scene kept hooks with a deleted query ("beginQuery: attempt to use a deleted object"), and what was hidden when it left stayed unseen after coming back (25 of 87 in `hiddenback.mjs`, now none).
- Not done: fewer bark triangles inside full crowns, wind worked out per tree instead of per corner, long grass compared in daylight. Wait for the next `?measure=1`.

## Loading less and a faster start (Dec 23; piece handed to 'interface' for the build after 1223-181938)
Where the time went (`timeline.mjs` + `timeread.py`, `window.py`, `waits.py`, `longtasks.py`, second machine, real build, full cache): the main thread was busy for 12.0 of 12.5 s; workers and card waited for it.
- **Pure waste, gone:** placeholder wall textures (2.1 s, now one dot per material; the full ones only when files are missing), whole frames drawn behind the cover (2 to 3.6 s: `engine.covered`), the valley's pictures enlarged on the page (0.9 s, now in its worker), shadow maps built three times (0.36 s, now when first needed), unpacking on the page (0.35 s, `core/unpack.ts`), a first frame that demanded shaders the driver was still building (0.7 s).
- **`terrain-lite.bin` is no longer read:** it was every second point of `ground/height.bin`, and everything waited for its 5.3 MB. Still the fallback, and tools read it.
- **Ground:** all tiles are asked for at once behind the cover (limits 6 and 8 only while walking), and before the material is there.
- **`gen/first/`:** small copies for the first picture, `all.json` says how many levels each lacks. `assets.small(path)` answers only until 'near' and only on low steps (`lean`). The usual files follow and open slowly (`stagedArray(r, low, up)`, `GroundPages.sharpen`, `second()` in arch/set.ts). `ground/surf` holds class numbers: never average, enlarge with whole dots. If a texture in gen changes, make gen/first anew (`first.mjs`, `first.py`, `skylo.mjs`, `first-sky.py`, 5 to 10 min). Without the folder the page loads as before, only more.
- **Behind the first picture, each at its own time** (`behindFirst(ctx, ms)`; all at once made 5 to 7 slow frames in the first second): valley (dithered in, `vShow`), sharper ground 0.6 s, people's pictures 1.0, leaves on the lawn 1.5, map of roofs for the camera 2.0, upper sky table 2.6, inscriptions 2.9, ivy 3.2, wild plants 3.8, reflections of the surroundings 4.6.
- **Wall materials by need** (`core/arch/near.ts`): every shape says on arrival which materials it uses and where (`extents.ts` in the workers). Fetched within the distance from which the coarse copy could be told from the fine one, plus 50 m. The finest level of a landmark waits, unseen, until its materials are sharp (5 s at most). The list MUST come from the finest shapes: the coarse ones lack up to 66 % (Olin Chemistry). 31 instead of 62 MB at the start.
- **Fine valley (42 MB)** only for those on their way out of the quad, on the scooter or looking from above. It is NOT invisible: from the slope mounds turn into single trees. It now comes in groups, the west first, and fades in over 2 s (`vNew`, `vCome`). The releases up to 1223-181938 let it jump in patch by patch for whoever rides out in the first minute.
- **People's finest level (23 MB)** on low steps only when somebody is within 3.4 m (`Figures.close`; real people report themselves 8.6 m closer).
- Switches to compare: `?first=0` no small copies, `?walls=all`, `?valley=all`, `?people=all` everything at once as before, `?covered=1` frames behind the cover.
- **Shadow maps must exist before anything is drawn:** the lawn photographs the ground (`grass-window.ts`) before the first picture. Without maps the draw fails (`GL_INVALID_OPERATION ... sampler type`), seen only on slower lines (30 Mbit/s, `glerr.mjs`). In 1223-210120; repaired in 1223-210816: `void this.shadows.sample` in `engine.start`. Look for WebGL errors on a slow line too, not only on an open one.
- **Tried and taken out:** `light/sky-lo.ktx2` at half size (2 instead of 7 MB). Snow, rain and night began about 13 to 20 % too dark until the fine set came (snow 146 instead of 167 of 255). By day in the sun it did not show: always look at the start in snow and at night.
- `pipeline.settling`: the light meter measures in every frame drawn behind the cover. Added while looking for that darkness; it was not the cause.
- Moving off at once, ten seconds, second machine: 3 to 5 frames over 50 ms instead of 1 to 3, worst 100 ms in both (`off.mjs`).
- Not tested at the hand-over: with multiplayer on, 25 Mbit/s, `playstart`, the M5.
- Not done, because the user finds it fast enough: far trees in a second file (`gen/first/trees/trees-near`, 0.2 instead of 3.5 MB, made and checked by a6261f27c0924fc40, tools in ~/scratch/artifact/pk on the second machine), people other than the student later, packs (one worker that hands the files over: about 1 s less by first signs).
