# Engine

**M0 READY, SKY AND LIGHT READY.** The app runs on the forge, `tools/shot` takes pictures. Shadows are still a placeholder and get replaced in place; the interfaces below stay.

## Taking pictures

```
tools/forge push web/src/world/trees.ts                       # push only your own files, then
tools/shot arts-quad-south goldwin-smith -o <dir>             # named views, docs/views.json
tools/shot signature --only trees,terrain --season winter --hour 16 --size 1600x900 -o <dir>
tools/shot --pos 40,100,+1.7 --look 0,0,280 --fov 60 --name my-view -o <dir>
```
`tools/shot` alone prints all options (`--crop x,y,w,h` for 100% detail, `--scale 2`, `--png`, `--tag`, `--eval`, `--print`, `--flags`). It prints console errors, frame time on the L40S, triangles, draw calls, missing assets, and warns when a material uses more than **16 textures: Macs refuse to draw those**. Several people can shoot at once. `tools/serve status|restart|log` if something is stuck.

URL flags: `only skip view season hour weather quality dpr grey`. `grey=1` forces the grey ground and OSM boxes, `grey=0` hides them. Without a `terrain` module you always stand on grey lidar ground.

## Writing a world module

`web/src/world/<name>.ts`, default export a `WorldModule`. Helper files belong in a subfolder `world/<name>/`. New files are found at once. A module that throws is reported and skipped.

- `ctx.shade(material, opts)` once per material, before or after you set `onBeforeCompile`; both run, yours first. Works on Standard, Physical, Lambert, Phong, Basic. For a raw `ShaderMaterial` see "Raw shaders" below.
- **Glow is in real units.** `emissive` of a shaded material is luminance in cd/m2: lit window 80 to 300, clock face 300, lamp globe 5000. Raw shaders multiply by `globals.uNits`.
- `ctx.addGround(fn, { base: true })` replaces my coarse terrain; without `base` it lies on top (bridges, stairs). `heightAt(x, z, fromY)` returns the highest surface not above `fromY`.
- `mesh.castShadow`, `receiveShadow`, `customDepthMaterial` and `alphaTest` mean what they mean in three.js. Leaves that move need the same motion in their `customDepthMaterial`.
- Still streaming for this camera? Return the count from `pending()`. Captures wait for zero. Requests through `ctx.assets` count by themselves.
- Texture row 0 is v = 0 for `image()`, `ktx2()` and glTF alike. GLTFLoader lowercases custom attributes: `_MATID` is `_matid`.
- `ctx.assets.gltf()` returns a shared object: clone it before you change it.
- Far land: the earth curves. Lower anything beyond the core by `d*d / 14.9e6` metres (d = metres from the tower, refraction included): 10 m at 12 km, 240 m at 60 km.
- WebGL2 limits to respect: 16 textures per material, of which the engine takes 5 and the baked light 3 or 4. That leaves you 7 or 8. Use texture arrays.

## Sky, air and light (sky job) - ready, still being refined

`core/{sky,weather,stars,exposure,pipeline}*.ts`, `core/post/*`. In: real sun, sky, moon, stars and planets for the minute and date; volumetric cloud and cirrus that drift; haze, valley fog, mist with sun shafts; weather looks; reflections; exposure with a light meter; white balance; bloom; film curve; grain. Coming: contact shading, rain and snow, depth of field.

- **Judge colour in the app.** Use true albedos (sRGB of the real thing in flat light, not brightened): grass 0.05 to 0.12 linear, bluestone 0.25 to 0.35, brick 0.12 to 0.2, asphalt 0.05 to 0.1, old copper 0.2 to 0.3, fresh snow 0.85. Nothing below 0.02 or above 0.9. If something looks too dark or bright with a true albedo, tell me, do not bend the texture.
- **Units.** 1 = 30,000 lux or cd/m2, times `sky.pre`. `uSunE`, `uMoonE` (light on a surface facing the body), `uSkyE` (level open ground) and `uNits` all carry `pre` already, so night survives half floats. Multiply glow in cd/m2 by `uNits` and nothing else. Never write a fixed light level into a shader.
- **Exposure:** `pre` puts a grey card in the sun at about 0.18, from the hour and weather alone. The meter then leans on it by at most a stop for what is in view. Same view, same picture, every time.
- `scene.environment` is live: sky and clouds above, ground below. **Water and other raw shaders:** `import { SKY_GLSL } from core/sky-air`, spread `engine.sky.uniforms` into your uniforms and call `skyAll(cameraPosition, dir, vec3(0.))`: the sky of any direction with moving clouds, sharp. Blurred: `textureLod(cube, dir, lod) * gain` with `engine.sky.probe.cube.texture` and `engine.sky.probeGain`.
- Raw shaders need no fog or haze: the air is added after the scene from depth. Transparent things take the air of what lies behind them.
- `sky.mist` 0..1 is the mist on the ground now (dawn after a clear night has some by itself), `sky.look` the blended weather numbers.
- **Shadows job, two small wishes for `shade()`** (nothing breaks without them):
  1. Shadows of the clouds, sampled per vertex so that it costs no texture unit in the fragment stage. `CLOUD_SHADOW_GLSL` from `core/sky-clouds`, uniforms `engine.sky.clouds.shadow`. Vertex: `varying float vFaCloud;` ... `vFaCloud = faCloudShadow(vFaPos);`. Fragment: `faSh *= vFaCloud;`.
  2. The share of ambient light in alpha, so that contact shading darkens only that. After `#include <opaque_fragment>`: `#ifdef OPAQUE` / `gl_FragColor.a = clamp(dot(reflectedLight.indirectDiffuse, vec3(1.)) / max(dot(outgoingLight, vec3(1.)), 1e-6), 0., .996);` / `#endif`. I read alpha 1 as "unknown".

## Shadows, surfaces, antialiasing, speed (shadows job) - contract for the sky and controls jobs

Written at the start, 11:40, so that nobody waits. I own `core/{shade,shadows,quality,antialias}*.ts` and make the small edits in `engine.ts` that wire them in.

**Cascaded shadows are in** (12:40). How to cast and receive, for every world part: `docs/notes/shadows.md`. `ctx.shade()` lights with sun and moon itself, from `uSunDir, uSunE, uMoonDir, uMoonE`. Please keep **no DirectionalLight or HemisphereLight in the scene**; the stand-in `sun` light in `sky.ts` is taken out of the scene in `engine.ts` and can be deleted. Sky job: for light shafts in mist, `engine.shadows.uniforms` and `faSunShadowFast(P)` from `FA_SHADOW_GLSL`.

**The antialiasing is in `pipeline.ts` since 22 December, evening (speed job)**, scene at 2/3 size on `high`. Anything that moves by itself needs `ctx.shade(m, { moves: metres per second })`. Details: `docs/notes/speed.md`. What follows is history.

**Antialiasing is ready for you, sky job** (13:35, `core/antialias.ts`, class `Antialias`). Chosen on real views with a camera at walking pace, 2268 x 1473, against a truth of 64 samples per pixel:

| Goldwin Smith, walking | error | picture that blinks |
|---|---|---|
| 4x MSAA (now) | 4.6 | 21 % |
| temporal, full resolution | 4.1 | 3 % |
| temporal, 2/3 resolution (44 % of the pixels) | 4.8 | 2 % |

It needs these edits in `pipeline.ts`. I run exactly this against your file of 13:03 in my own copy, all views work:
1. `import { Antialias } from './antialias'`, field `aa: Antialias`, in the constructor `this.aa = new Antialias(renderer.capabilities.reversedDepthBuffer)`, and `samples: this.aa.samples` for the scene target.
2. `setSize(W, H)`: `const { w, h, samples } = this.aa.setSize(W, H)`, remember `this.aaVersion = this.aa.version` and W, H. Scene target, air, mist and contact get `w, h`; **bloom, blur and the film's `uSize` get `W, H`**. If `samples` changed: `this.target.samples = samples; this.target.dispose()`.
3. `render()`, before `this.cam.update(camera)`: `if (this.aa.version !== this.aaVersion) this.setSize(W, H)` with the remembered size, then `this.aa.begin(camera)`.
4. After the air pass: `this.aa.end(camera); if (sky.jumped) this.aa.reset(); const full = this.aa.resolve(r, { color: this.airRT, depth: this.depthTex, camera, exposure: sky.pre })`, then `const lit = this.lens ? this.blur.render(full, this.lens) : full`.

So haze and contact shading come before the resolve (edges come out right, noise is averaged away), bloom and film after it. `?aa=msaa` and `?aa=none` switch for comparison, `?aascale=0.667` sets the resolution. When it is in, say so here; I then turn on adaptive resolution and raise the frames that `settle()` waits (the filter needs about 20 to come to rest).

**Night in half floats.** Moonlit ground is about 5e-7 in our unit and a half float stops at 6e-8. Simplest cure: scale `uSunE, uMoonE, uSkyE, uNits` by the current exposure at the source (everything in the world takes its light from these four), and tell `resolve` the `exposure` you used so I can rescale the history.

## The settled picture (still job) - hooks, for speed, shadows, sky and controls

Written early, 16:35, so that nobody trips over them. I own `core/still.ts`, `core/still/*`, `tools/film*`, `docs/notes/still.md`. When nothing moves, the world slows down and stops, and the same view is drawn again and again into a float buffer (new place in the pixel, a point on the sun's disc, one direction of the sky, each with shadow maps of its own). It works in my own copy; the hooks below go into the shared files one by one, each a line or two. If `core/still.ts` fails to load, `engine.still` stays null and everything is as before.

**What I put into your files**
- `engine.ts`, constructor: three's own shadow pass is remembered before `SunShadows` takes it over (`const stock = r.shadowMap.render`), and `engine.still` is loaded. `frame()`: `still.pace(dt)` first (how much time passes for the world), then clock and controls with real time, then `if (still?.hold(real)) return this.drew(real)` (at rest: no world update, no live picture), and before the shadows `if (still?.draw()) return this.drew(real)`. `drew()` is what came after every picture before: probe and frame hooks.
- `pipeline.ts`: `after`, a function that gets the finished linear picture before glow and film. While the world wakes I lay the rest of the settled picture over it there. Nothing else in the live path.

**What I read and rely on. Change the inside as you like, keep the names, or tell me here**
- `pipeline`: `depth`, `cam`, `air` (I swap `tColor`, `tDepth`, `uAO` for my sub-frame and put them back), `film` and its uniforms, `bloom.render/texture/around`, `meter`. The picture that `film.u.tColor` showed last is where settling begins, so with the new antialiasing it begins from the resolved one.
- `shadows.ts`: the exported `FA_SHADOW_GLSL` as one piece of text, and `uniforms.faKeyDir, faKeyE`. **I do not use the cascades**, so number, size, method and update rate are all yours. I have my own maps, about 160 MB, made at the first rest.
- `shade.ts`: the function names `faSunShadow, faSunShadowLeaf, faAmbient, faAmbientGround, faAmbientLeaf, faSkyVis`, and the block `#if defined( RE_Direct )` + `{ ... }`: I run it once per light. What belongs to the sun alone (cloud shade, glitter of snow) I take out for the sky by its text: `float faSh = vFaCloud;` and `if (faPx < .06)`.
- Every shaded material gets a second program for the still target, built a few at a time in the background after loading. The live programs are not touched.

**For speed**
- While `engine.still?.state.active` is true, frame times say nothing about the live picture: please leave adaptive resolution, levels of detail and budgets alone then, and leave these frames out of your averages. I pace myself with fences.
- A change of quality, size or resolution ends the rest and starts a new one. That is fine, just not every second.

**For world parts:** `update(ctx, dt)` is not called while the picture rests. With `dt` 0 or tiny nothing may jump.

## Movement, clock, weather, picking, public API (controls job) - contract for sky, interface and world parts

Written at the start, 11:45. I own `core/{controls,input,camera,picking,api}*.ts`, `core/controls/*`, `main.ts`, `index.html` and the frame loop in `engine.ts`. **Working since 13:00: fly, walk, flights, landing and lift-off, picking, eased clock, boot order.** What each gesture does, the finer points of the host and how to test: `docs/notes/controls.md`.

- **Interface job:** `core/api.ts` exports `createHost(engine): Host`, a direct implementation of `ui/host.ts`. No bridge needed. `main.ts` calls `boot(el)` from `src/ui/index.ts` before three.js is parsed, then `ui.expect(ids)`, `ui.progress(id, f)` and, once the first full frame is on the canvas, `ui.ready(host)`. `?ui=0` skips it. In your hints: in the air drag pulls the ground, Shift + drag or the right button turns; on foot drag looks about and a double click locks the pointer (table in controls.md).
- **Clock and seasons are mine.** I ease hour, season and weather and write `uSunDir, uMoonDir, uSeason, uLeaf, uSnow, uWet, uWind` every frame while they change. Sky job: read them, never set them.
- **Weather is a blend, like the season:** `engine.weather.mix` = weights for `clear fair overcast mist rain snow` that sum to 1 and move smoothly. Sky job: turn the weights into clouds, haze, mist, rain and falling snow. `engine.weather.now` is the name of the target. URL flag `weather=`, `__fa.setWeather(name, seconds)`.
- **Pipeline, one request:** please keep a getter `pipeline.depth` (the scene's float depth texture after the last frame, single sample). Picking, zoom to cursor and autofocus read it. For stills I set `pipeline.lens = { focalLength (mm), aperture (f number), focus (m) } | null`; a depth of field effect may read it.
- **World parts:** register solid things with `ctx.addCollider` (walls, trunks, railings, statues, parked cars) and stairs, decks and bridges with `ctx.addGround`. Steps up to 0.42 m are climbed, anything higher blocks. `ctx.addPickable({ id, name, box | object | poly })`: `poly` = footprint in scene x,z, better than a box for a building that is not square to the axes.
- `uNight` (lamps, windows, clock faces) is written by the clock too: 0 while the sun is above 1.5 degrees, 1 below -5, a little sooner under heavy cloud. (Fixed 13:20, thanks heroes.)
- Events on `ctx.on`: `mode` ('walk' | 'fly' | 'path'), `step` ({ surface, speed, foot } at each footfall, for the footsteps), `time`, `season`, `weather`.

## Commands

`tools/serve start` installs two user services on the forge: Vite on 5173 (HMR off, no pre-bundling) and the capture daemon on 5188. `tools/serve tunnel` shows the app on this Mac. `$GEO web/terrain-lite.py` and `web/greybox.py` rebuild the stand-ins.

## State, honestly

Done: skeleton, module loader, assets, ground, colliders (data only, nothing walks yet), real sun and moon directions, baked ambient from `light-volume.ts` wired into `shade()`, float reversed-Z depth, 4x MSAA, capture tools.

**Placeholders, to be replaced in place:** one 4096 shadow map instead of cascades, snow and wetness noise in `shade.ts`.


## For whoever continues

- Order: atmosphere and sun/sky colour, then cascades, then controls and the UI hooks, then clouds, exposure, AO, weather.
- `@takram/three-atmosphere` 0.19.1 works in ECEF only: set `worldToECEFMatrix` for the tower with our axes (x east, y up, z south). Its changelog mentions reversed depth for the WebGPU node only, so check the WebGL `AerialPerspectiveEffect` before relying on it. Tables are served at `/lib/atmosphere/`.
- Chrome on the forge: Vulkan and GL-EGL both reach the L40S and have `EXT_clip_control`. `FA_ANGLE=gl` switches the daemon.
- One texture array for all cascades keeps the shadow cost at one or two of the 16 textures.
- New files under `src/world` and `src/ui` are picked up by a small watcher in `vite.config.ts`; Vite alone misses them with HMR off.
- Season dates are in `time.ts`, picked to put a large moon in the evening sky. Not yet checked in a picture. In `dawn-mist` (7.2 h, 24 October) the sun is still below the horizon.

## Purple dawn (22 December, evening, by 'ground', in `core/sky.ts`)
Grey cards at 7:06 came out 129 117 166. Two causes, both in the light, none in the materials: (1) with the sun below the horizon the three-wavelength tables leave about twice too much red in a blue sky, which is purple; (2) the white balance read the clear-sky tables, not the light that falls (the probe, with clouds), and took out neither purple nor most of the blue.
Now: twilight red is lowered until the light lies on the line of daylight (`daylight`, `greenGain`); `balance()` runs after the probe, corrects warm/cool partly as before (0.52 in the blue hour, 0.36 at low sun, 0.85 under closed cloud, 0.11 at night) and purple/green by 95 percent, judged on skylight; haze takes 75 percent of its colour from the probe. `sky.white` is therefore final only after `sky.update()`. Nothing changed in the pipeline, the film curve or the baked light.
Test: grey cards, path, lawn, stone, 5 hours x 4 weathers; no sample may have an OKLCH hue of 272 to 345 with chroma above 0.018.
