# Small things of the Arts Quad (small-things job, 22/23 December)

State shown: 2025. Nothing stands here without a photograph or a flight that shows it. `art/sites/quad-things.py` (benches, shelter, skylights, seat circle, carts, signs, bicycles), `art/sites/arts-quad.py` (Morrill's bays, hydrants, Tjaden's sign, ground under Ezra's paving), `geo/props/place.py` (`SEEN`: the lanterns), `art/props/furniture.py` (their shapes), `geo/ground/burn.py` (walk edges), `art/sites/seats.py` (who can sit where).

## How places were measured
- **Flights** 2018 and 2023 (30 cm, `~/data/ortho`): a post is seen by its shadow. 2018 the sun is in the south-west, 2023 in the south-east: the foot is where both shadows begin. Good to about 0.5 m.
- **Photographs**: camera solved from 8 to 12 building corners (picked in the app's own picture from nearly the same spot, matched by hand). IMG_7820-A (2 May 2025, GPS and focal length in the file) 2 to 7 px; morrill 04 and 05 1 to 3 px (one point 7); stimson 02 3 to 16 px; lincoln 04 and 02 are straightened pictures and fit badly, places from them come from the flights and the steps.
- The lidar's lone points 3.4 to 4.3 m above the paths (14.2, 242.2), (42.8, 240.2), (153.7, 243.3), (142.3, 72.7), (170.3, 50.3), (180.8, 33.8) are twigs: neither flight has a shadow there.

## Lanterns: 4.84 m to the tip
Goldwin Smith's front (109.85, 125.1) (108.7, 156.3) (108.0, 182.9) (106.8, 211.3): photograph, 1 m (last one 1.5). They were not there in the flight of 2023. Corner to Lincoln (110.8, 234.6) (110.4, 243.4) (127.6, 238.8) (134.4, 252.4) (157.7, 261.2) (162.8, 234.3): shadows, 0.5 m. Lincoln's porch (104.9, 270.1), 0.8 m. Morrill (-10.9, 81.6) 1.5 m, (-7.9, 105.0) 0.8 m, (-8.3, 131.7) 1 m. Drive behind the Row, 0.4 to 0.8 m: see `SEEN`. Stimson (166.3, 28.2), 1 m.
Levels (`world/props.ts`): fine 13,006 triangles to 12 m, 783 to 40 m, 75 to 360 m, at night the glass alone to 900 m; nothing outside the picture but what stands within 45 m; shadow maps get the middle one. Their light: `core/lamps.ts` (job 'lights').
No evidence, so none: in front of McGraw, White, Tjaden, Sibley.

## The rest
| What | Where | From | Accuracy |
|---|---|---|---|
| Skylights, 3.4 m, 4 | (124.2, 50.2) (130.6, 50.5) (147.2, 51.05) (153.6, 51.25) | both flights, lidar, stimson 01, 03 | 0.4 m |
| Seat circle: pads, bed | 123.7 to 130.4, 245 to 251 | both flights | 0.4 m; each bench about 1 m, turned by eye |
| White stone, mulch | (122.2, 233.9) | lincoln 02, brown spot in both flights | 1 m |
| Bus shelter 1.5 x 3.1 m | (168.35, 256.4) | both flights | 0.3 m; its inside is guessed |
| Bicycles | x 111.7 to 115.1, y 227.75 | street view 2019, dark row in 2018 | 0.7 m; number of racks guessed |
| Teak benches at Morrill, 2 | bays at y 109 and 127 | morrill 04, 05, street view 2021, flight 2023 | 0.4 m |
| Stimson's walk: 5 benches, steps, chains | x 169 to 172.3, y 7 to 24 | stimson 02 | 0.7 m; third bench on the right and posts beyond y 13 estimated; 3 risers instead of 4, the ground does not rise more |
| Carts | (-17.4 to -20.4, 89.8) | morrill 04, street view 2021 | 1 m; two blue seen, number of dark ones guessed |
| Bench at Olin | (27.9, 63.1) | street view 2021 | 1 m |
| Signs | (-9.0, 114.95), (-21.9, 355.25) | morrill 05, tjaden 01 | 0.4 m, 0.7 m |
| Ezra's paving | was 17 cm under the drawn ground | flight 2023 shows the brick, lidar the height | 3 cm |

Not placed: the posts along x 112 from Goldwin Smith to Stimson (there in 2018 and 2021, gone in the flight of 2023); the chain round the lawn north-east of Stimson (seen, place not to be had).

## The edge of the walks
The ground drew its own, wider walk under the slabs. `burn.py` lets the outlines in `gen/sites/outlines.json` win. `mesh.py`: edges now follow the ground every 25 cm where it bends; an edge that spanned a hollow stood over the lawn as a dark step. Again after any change of paving:
`$GP geo/ground/burn.py -100 0 250 420; $GP geo/ground/tiles.py surf -100 0 250 420; $GP geo/ground/tiles.py albedo -100 0 250 420; $GP geo/ground/mesh.py -100 0 250 420 fine; ` then grids.py, rings.py (delete `*.before-rings` first) and tools/walkmap make.

## Weak
Night, L40S at step 4's own size (1701 x 1105): lamp light 0.5 ms on the two walks, 0.2 at the start, zero line 0.14 (`~/scratch/lampcost4.mjs`). At the limit of what the M5 has left.
The shelter has no glass, only frit dots. Joints and slats of the benches are regular. No leaves or snow on the seats beyond what the shader does. The bed south of Lincoln is a little bare: shrubs belong to the grass job.
