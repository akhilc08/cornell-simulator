# darkroom: the Arts Quad from 6,514 real photographs

## Ready now
- **`docs/quadcams.json` + `data/refs/_quad/cams/<id>.jpg`** (72 cameras, every quad building at least three): levelled, undistorted, 1600 px. `tools/samecam <id>`.
  Placed by one joint adjustment of 2,081 photographs with the lidar in it. Measured: 0.53 px median reprojection; walls of every building within 4 cm of the
  lidar walls; roof line of the lidar within 0 to 3 px of the photographed one in the whole-front views (median over all, close ones included, 4 px, because the
  lidar samples a cornice only every 30 cm). Extra fields: `sun` [azimuth, altitude], `snow`, `trees` (bare, blossom, full leaf), `size`, `photo`.
  15 March pictures say `spring` but have bare trees, no snow and pale winter grass.
- **`data/refs/_quad/<slug>/facade_<side>.jpg`**: straightened fronts with a metre ruler (along the wall, above ground, elevation on the right). 37 sides, and for Uris Library
  18 single walls by name (`facade_porch`, `facade_apse-se`, `facade_west-gable`, `facade_stacks-south`, `facade_west-wing-north`, ...).
  Sharp enough to count courses and window lights: Morrill, McGraw, White (all four long fronts), Tjaden s, Stimson n, Uris single walls. Patchy: Lincoln w (trees), Goldwin Smith w,
  Olin n (ground floor), Uris n and e as whole sides. Not to be measured: tower n, Olin s and e, Lincoln e, Tjaden e left of 10 m. Red brick on Uris is Sage Chapel leaking in.
  `facade_<side>.json` has the plane (lower left corner in campus metres, direction, px per metre, margin 110 px), `_depth.png` the relief.
  Heights and widths are good to a few cm on the wall plane; parts far in front or behind are placed by their depth.
- `data/refs/_quad/<slug>/NNN_from-<side>_<photo>.jpg`: the most informative photographs of each building, best first; `index.json` has camera positions.
- For looking and measuring only. None of these files may ship.

## Time and light
- The clock on McGraw Tower is readable in the pictures and settles the camera's clock: right to the minute in winter time until spring, one hour behind after 14 March, right in August.
- **The memory is 5 March 2010, 14:20 EST: sun azimuth 217.8, altitude 34.2** (session 13:45 to 15:01). Other moments in the archive: 6 March 08:54 to 09:45 (azimuth 123 to 134,
  altitude 24 to 31), 6 March 16:49 to 17:36 (azimuth 251 to 259, altitude 12 to 4). Building shadows from the lidar laid on the photographed snow agree (best at 0 minutes for 5 March).

## Decisions
- March 2010, sun on snow, bare trees. No colour from dusk, April or August goes into the splat.
- On entering the memory `memory.ts` first eases the live world to winter, snow, bare trees and that sun. Klarman and Milstein are missing in it: that is right.
- Easy to leave out: runtime only in `web/src/world/memory.ts`, assets only under `gen/memory/`. No pixel of these photographs goes into the main world.

## Rebuild (machine: tools/darkroom, code: photo/)
- `setup.sh` (environments ~/opt/bin/sp and sf), `stream.sh`, `assemble.py` (photographs), `masks.py` (people, cars, sky), `feats.py extract`, `sfm.py pairs`, `feats.py match`, `sfm.py importdb`
- `gba.py --init <earlier cams.npz>`: cameras, on the GPU, about 5 minutes for 2,600 photographs, writes ~/data/quad/sfm/cams.npz. `check_walls.py` compares walls.
- `facade_all.py <slug> --side ensw`; `quadcams.py sheets | find | export photo/quadcams.txt | check`; `ground.py`, `clock.py`, `clockface.py` for the time of day.

## Weak
- About 560 of the first 2,660 photographs have no pose (dusk, summer). Sibley's north and east, Lincoln's east, Stimson's south, east and west were hardly photographed.
