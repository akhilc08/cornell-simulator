# Movement, clock, picking, public API (controls job)

Owns `web/src/core/{controls,input,camera,picking,api}*.ts`, `web/src/core/controls/*`, `web/src/main.ts`, `web/index.html`, the frame loop in `engine.ts`, `web/nav.py`, `tools/playtest*`, `tools/play.js`.

## What the visitor does
| | Fly | Walk |
|---|---|---|
| Drag / one finger | take hold of the ground and pull it (the sky: look about) | look about |
| Right button, or Shift / Ctrl / Alt + drag | turn around what is in the middle | look about |
| Wheel, two-finger scroll, pinch | towards or away from what is under the pointer; all the way down lands you | closer look, like binoculars; back past normal lifts off |
| Two fingers sideways (trackpad) | turn around the middle | turn |
| Two fingers (touch) | pinch, twist, pull; both up or down: tilt | pinch: closer look |
| W A S D, arrow up / down | move, faster the higher you are; Shift: three times as fast | walk; Shift: run |
| Arrow left / right | turn | turn |
| Q / E, Page Down / Up | down / up | look down / up |
| Double click, double tap | go there | lock the pointer for looking about (Esc lets go) |
| Touch, lower left | | thumb stick |

## Walking since 22 December
- `controls/walk.ts` moves the body in fixed steps of 1/120 s and draws in between; `follow.ts` is the camera behind the figure, in the same steps. `Controls.even()` evens out uneven frame times. `tools/enter smooth` measures it at 20, 30, 60 and uneven frames.
- `controls/hero.ts` is what the controls tell the figure, `world/life/hero.ts` draws him (gait, feet, jump, riding pose, clothes by weather), `world/life/scooter.ts` the scooter, `controls/ride.ts` how it moves.
- Space jumps (`LEAP`, `UP_G`, `DOWN_G` in walker.ts), E is the scooter, V the view. Scrolling changes the camera's distance; it no longer lifts off.
- **What feet stand on** in the Arts Quad (E -64..160, N -8..440) is `gen/nav/quad.*`: the drawn surfaces seen from above, 12.5 cm cells, with walls and things. `core/ground.ts` WalkMap. **Run `tools/walkmap make` after any change to buildings, paving, stairs, benches or terrain there**, then `check` and `walk`. Without the file everything falls back to the ground functions.
- `world/terrain/fills.ts` fills trenches of the measured ground in front of four doors.

## For the interface (`core/api.ts`, `createHost(engine): Host`)
Everything in `ui/host.ts`. Beyond it, on `host.ctx.on`: `mode`, `tap` ({x, y, button, touch, locked, double}, canvas pixels), `step` ({foot, speed, surface}, at each footfall), `time`, `season`, `weather`.
- `play(track)` starts exactly on `sample(0)`, no blending: cover the cut yourself. `travel(pose)` flows from where the camera is.
- Any key of movement, press or scroll ends a flight; the camera goes on from there with the speed it had. Eye level: walking. Higher: flying. Landing (`setMode('walk')`) is not cut short by keys or looks, only by scrolling.
- `pick()` returns `id: ''` for ground and trees (still with the point), null for sky. While the pointer is locked use the middle of the canvas.
- `engine.controls.walk.stick` is the thumb stick (centre and thumb, canvas pixels) if you want to draw it. `engine.controls.lockOnClick` is off while the interface runs.
- `capture(w, h)` keeps the screen frozen meanwhile. `setLens(null)` gives back the view from before.

## For world parts
- `ctx.addCollider`: real outlines please, not boxes around everything; leave passages open by giving the storey above its own `y0`. Under 2 m2 of footprint it does not stop the flying camera, only walkers.
- `ctx.addGround`: return null outside your stairs. A walker climbs 0.42 m at once, no slope above about 54 degrees, no drop above 1.05 m, never enters `water`.
- `gen/nav/top.bin` (`$GEO web/nav.py`): tallest thing per 4 m cell from the lidar, for flights that clear roofs and crowns.

## Tests
- `tools/playtest walk` walks every mapped footpath and stair (2,500 ways, 150 km, 40 s) and lists where people stick, fall or jolt, with the reason. `roam`: random wanderers. `fly`: random hands in the air. Run it after changing colliders, terrain or stairs.
- `tools/clip <view> --play '...' [--mode fly] [--smooth]`: real keys, or the same script on a simulated clock at a perfect 60 Hz.

## Scooter and people (23 December)
- `ride.ts`: 38 km/h, with Shift 60. A wheel stops before a step above 16.5 cm and before a gap deeper than 20 cm (`stands`, `edge`, `free`). `weave` in `walk.ts` steers round people ahead.
- Nobody can move the visitor: `aside` in `walk.ts` only bends or cuts his own step. People stop or slide past at 0.56 m, and rows open a gap (`move`, `avoid` in `world/life/crowd.ts`).
- `follow.ts`: `lift` raises the camera over low things. Closer than about 0.9 m the figure is left out.

## Builds
- Each build has its own copy of all data (`tools/play-freeze.sh`). `tools/play-build from <build> <files>` repairs a tested build with only these files.
- After changes to buildings, paving, sites or terrain of the quad: `tools/walkmap make`, then `check`.
