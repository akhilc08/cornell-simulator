# The Arts Quad first

From the client, 22 Dec, 12:44: "some of it still looks a little weak, maybe u just start with the arts quad? try to get full detail?" So: **one place, finished to the last door handle, before the rest of the campus gets more than a rough version.** The quad is x -50..176, y -10..390 in campus metres: McGraw Tower and Olin in the south, Sibley in the north, the Stone Row in the west, Goldwin Smith and Lincoln in the east. The standard is `docs/notes/detail.md`. The benchmark for quality is the clock and belfry of McGraw Tower as modelled in `art/heroes/mcgraw-tower.py`.

## One person per building
| Building | Who (crew name) | |
|---|---|---|
| McGraw Tower | tower | stays; finish it in the real app: warmer, darker, weathered stone, stone ring round the clock, hands |
| Uris Library | uris | new modeller; tower hands over fits and measurements |
| Olin Library | olin | new modeller takes over the first version; quad-south goes on with Sage Chapel and Day Hall |
| Goldwin Smith Hall | quad-east | stays (Klarman after it) |
| Stimson Hall | stimson | new modeller |
| Lincoln Hall | brick | new owner |
| Sibley Hall | stone-row-b | stays |
| Tjaden Hall | tjaden | new modeller |
| White Hall | white | new modeller, builds on the shared Stone Row module |
| McGraw Hall | stone-row-a | stays, and publishes the shared Stone Row module `art/kit_ext/stone_row_a.py` early |
| Morrill Hall | west-a | new owner, builds on the shared Stone Row module |
| Milstein and Rand | icons | the sides that show from the quad, once the museum's shape stands |

Running crews cannot receive messages, so this page and the notice are the assignment itself; do not wait for anything else.

If you started on a building that has a new owner: leave the file in a working state now, write what you know in `docs/notes/quad/<slug>.md`, and let go of it. If your own building is outside the quad: leave it in a working state, note where you are, and come back to it after the quad.

## Everybody else: your quad part first
- **kit**: `web/src/world/heroes.ts` before anything else. No landmark shows in the app until it exists.
- **textures, archshader**: the walls of these twelve buildings at 2 m: rock-faced bluestone (Stone Row), buff rock-faced sandstone (tower, Uris), the stone of Goldwin Smith, Sibley and Lincoln, Tjaden's brick, Olin's panels, slate roofs; then lawn, asphalt and concrete walks.
- **light**: the quad at the finest resolution first, from the real models as they land.
- **sky, shadows, controls**: tune and judge on the quad views. Walking the quad must feel perfect.
- **ground-data**: fitted path edges, crossings, kerbs, steps, area walls and lawn heights of the quad, called final before other tiles.
- **ground-look, grass**: lawn, path edges and walks of the quad at 2 m. The path edge is the weakest thing in the first close-ups: it looks soft and blurred.
- **trees, treemodels**: the quad's own trees one by one: right species, height and crown from the lidar, bare outlines from the March 2010 photographs. The thirty biggest are individual models, not copies, and hold at 2 m: ridged bark, root flare, twigs.
- **monuments**: the two statues, then benches, lamps and boards on the quad.
- **weathering, fine-parts**: these twelve buildings first, with their real doors.
- **sites-a**: the middle, west and north of the quad. **sites-b**: joins in: the south and east edge (terraces of the tower, Uris and Olin, Goldwin Smith's front, the Stimson corner). Other places later.
- **people**: students on the quad's paths, steps and grass.
- **refs**: `facts.md` for these twelve buildings now.
- **darkroom**: camera poses and straightened facades of the quad come before the splat (see below).
- **facades, town, valley, water, vehicles, interface, sound, places**: carry on, but what shows or sounds on the quad first, and heavy jobs on the second machine (`tools/on2`), because the main one is overloaded and the quad needs it.
- **ag-quad-a**: bring Bailey Hall to the full standard, since the client looked at it, then report.

## How we judge it: the same camera as a real photograph
`tools/samecam <id>...` renders the app from the place, direction, lens, season and hour of a real photograph, puts the two side by side and prints `tools/detail`. The list is `docs/quadcams.json` (made by darkroom, levelled and undistorted photographs in `data/refs/_quad/cams/`). `tools/samecam --list` shows what there is. The quad is done when a stranger has to look twice to say which half is the photograph.
