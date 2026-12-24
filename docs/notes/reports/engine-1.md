# First session of the engine track

It stopped early because of a false context alarm. Ignore any question about how to proceed.

## State
Milestone 0 is done and announced, so the other tracks can work. The real engine is NOT built. I stopped there because a session hook warned that my context was running low and told me not to start new complex work. This track needs a fresh session.

What works now:
- The app runs on the forge at port 5173 as a user service that restarts itself. The capture daemon runs the same way on port 5188.
- World modules in web/src/world are found automatically, including newly added files. Each loads on its own, so a broken one is reported and skipped. ?only= and ?skip= work.
- The full Ctx from types.ts exists: shade(), heightAt(), surfaceAt(), addGround(), colliders, pickables, events and assets (GLTF with meshopt, KTX2, images, binary, JSON). Colliders and pickables are only stored; nothing uses them yet.
- The sun and moon are placed from the real date and Ithaca clock time. Depth is reversed float, with 4x MSAA on an HDR target.
- The light track's ambient light is wired into shade(). It still returns their neutral open-field values and will improve when their data lands.
- Grey lidar ground and 4,118 OSM building boxes stand in until the real layers arrive.
- window.__fa has ready, setView, setHour, setSeason, setQuality, settle, stats, capture and measure.
- tools/shot captures on the L40S, refuses software renderers, handles several callers at once, and warns when a material uses more than 16 textures (I set that as the Mac limit from memory).

I added three things to types.ts: the uNits uniform (glow in cd/m2), a { base: true } option on addGround, and an optional pending() on world modules.

## Files
- /Users/sickle/Coding/demos/far-above/docs/notes/engine.md
- /Users/sickle/Coding/demos/far-above/tools/shot
- /Users/sickle/Coding/demos/far-above/tools/shot.mjs
- /Users/sickle/Coding/demos/far-above/tools/serve
- /Users/sickle/Coding/demos/far-above/web/package.json
- /Users/sickle/Coding/demos/far-above/web/.npmrc
- /Users/sickle/Coding/demos/far-above/web/vite.config.ts
- /Users/sickle/Coding/demos/far-above/web/tsconfig.json
- /Users/sickle/Coding/demos/far-above/web/index.html
- /Users/sickle/Coding/demos/far-above/web/src/main.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/types.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/engine.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/shade.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/sky.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/pipeline.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/assets.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/ground.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/time.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/views.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/events.ts
- /Users/sickle/Coding/demos/far-above/web/src/core/greybox.ts
- /Users/sickle/Coding/demos/far-above/web/terrain-lite.py
- /Users/sickle/Coding/demos/far-above/web/greybox.py
- forge: ~/far-above/web/public/gen/terrain-lite.bin
- forge: ~/far-above/web/public/gen/greybox.json

## Checked
I opened three captures myself: signature, arts-quad-south and winter-quad (the last after wiring the ambient light). All show grey boxes only. The tower, slope and quad are in the right places, shadows fall the right way, shaded walls pick up bounce light from the snow, and snow shadows are blue.

Measured:
- Six tools/shot calls at once all came back. The five valid ones took 1.6 to 2.5 s each on the forge, and one timed from the Mac took 2.6 s. The sixth had an unknown view name and failed with a clear message.
- 1.3 to 6.4 ms per frame on the L40S with 2.6 to 2.8M triangles and 4 to 6 draw calls. That is grey boxes on a data-centre GPU and says nothing about 60 fps on the MacBook.
- The WebGL renderer string is ANGLE, NVIDIA L40S, Vulkan. The GL-EGL route also reaches the card.
- heightAt(0,0) is 243.93; the design doc says 243.9.
- A new test module was picked up, and one that throws was reported while the picture still rendered. I removed the test module afterwards.
- tsc reports no errors. Both services were running and Vite answered 200 at the end.

Not tested: a production build, any Mac or Safari browser, tools/serve tunnel, GLTF and KTX2 loading with real files, colliders, and the 16-texture warning on a real offender.

## Weak
- The engine that decides whether this looks like a photograph has not been started. None of the target pictures (signature, to-the-lake, dawn-mist, night-tower) is anywhere near the bar.
- The sky is a rough gradient: no Takram atmosphere, clouds, stars, visible moon, mist or weather. The packages are installed but unused.
- Shadows are one 4096 map that follows the camera: no cascades, no softening with distance, and probably swimming when the camera moves.
- There are no camera controls. Opened in a browser, the page shows a fixed view: no fly, walk, path, flyTo, playPath, pick or touch.
- The interface track's needs in web/src/ui/host.ts are unmet: boot order, progress calls, eased hour and season, weather, pose, picking, lens and stills, frame hook.
- Exposure is a formula, not metered. There is no bloom, ambient occlusion, grain, vignette or depth of field, and no sky reflections (environmentIntensity is 0), so glass and water will look dead.
- Season and hour jump instead of blending. setQuality only passes the level on to modules, and there is no adaptive resolution.
- Antialiasing is plain 4x MSAA. I did not compare it with temporal methods or test it on foliage or a moving camera.
- Snow and wetness are simple noise stand-ins.
- Season dates were chosen from memory to put a large moon in the evening sky, and I have not checked that in a picture.

## Asked for
- Lead: start a new engine session for the real engine. docs/notes/engine.md has the state, a suggested order and the pitfalls found so far. Suggested order: atmosphere and sun/sky colour, cascaded shadows, controls and UI hooks, then clouds, exposure, ambient occlusion and weather. Controls and UI hooks could go to a second person in parallel, since they barely touch the rendering files.
- Lead: tell the other tracks not to tune colours or brightness against the current picture. Sky, sun strength and exposure will all change.
- Lead: dawn-mist in docs/views.json is set to 7.2 h on 24 October. By my estimate sunrise is about 7:35, so the sun is still below the horizon. About 7.9 h would give low sun over the mist.
- Ground track: register the real terrain with ctx.addGround(fn, { base: true }) and name the module terrain or ground, so the grey stand-in disappears.
- Valley track: lower far land for the earth's curvature, d*d / 14.9e6 metres (about 10 m at 12 km, 240 m at 60 km).
- Materials, trees and lamps: give emissive in cd/m2. Keep your own textures to 7 or 8 per material, because the engine plans to use about 5 and the baked light 3 or 4 of the 16.
