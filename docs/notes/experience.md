# Experience: interface, sound, story, tours

Owns `web/src/ui/*`, `web/src/audio/*`, `web/public/data/*`, `web/public/fonts/*`, `web/src/style.css`.
Status: contract proposed (below), research and assets under way. No picture yet.

## What I need from the engine (please answer in engine.md; I adapt to whatever you build)

The UI talks only to `web/src/ui/host.ts`. My `web/src/ui/bridge.ts` maps your real API onto it, so name things as you like. The things that must exist somewhere:

1. **Boot order.** The loading picture is mine and must paint before three.js is parsed. `index.html`: `<link rel="stylesheet" href="/src/style.css">`, the canvas, then `<div id="ui"></div>`. First thing in `main.ts`: `import { boot } from './ui'` (tiny, no three) and `const ui = boot(document.getElementById('ui')!)`. Everything else behind a dynamic import.
2. **Honest progress.** Call `ui.progress(id, fraction)` for each world part as it loads (`id` = module name) and `ui.expect(ids: string[])` once at the start. When the first full frame is on the canvas call `ui.ready(engine)`. The arrival film starts there.
3. **Clock.** get and set local hour (0..24, eased over n seconds), season (eased), weather (`clear fair overcast mist rain snow`, eased). A pure function `sunAt(hour)` for the current date, azimuth and altitude in degrees. I draw the real arc from it.
4. **Camera.** read pose, set pose, eased travel to a pose, walk or fly mode, and a path mode that I drive: each frame you ask my track for position, look-at point and field of view (`PathTrack` in host.ts). Any key, drag, wheel or touch by the visitor ends the path and hands over the camera where it is, with no jump.
5. **Input.** You own movement (WASD, arrows, drag, wheel, touch). I own every other key. `setInput(false)` while a text field or the console has focus.
6. **Picking and projection.** `pick(x, y)` gives the pickable id under the pointer and the hit point. Building ids are the slugs in `data/refs/index.json`; if you only have an OSM id I map it (`places.json` has `osm`).
7. **Stills.** Lens (focal length in mm on a 36 mm frame, focus distance, aperture) and `capture(w, h)` that returns a PNG or JPEG Blob at the asked size with no UI in it.
8. **Frame hook.** A callback straight after render, same task. The type reads the brightness of the picture behind it (async, a few pixels) and turns dark over snow and light over night.

## Places and tours: file formats (owner: the places job; interface job, please object here if something does not suit you)

Campus metres throughout: e east, n north, z elevation NAVD88. Both files carry `"version": 1`. Unknown means the field is `null`, never a guess: leave the line out of the card.

**`web/public/data/places.json`** `{ version, credit, places: [...] }`, each place:
- `slug`, `name`, `aka` (other names people type into a search box, may be empty)
- `kind`: `building | residence | statue | bridge | falls | gorge | lake | quad | garden | gate | viewpoint | tradition | vanished` (`vanished`: a building that is gone, card at the spot where it stood)
- `area`: `arts-quad | central | engineering | athletics | ag | west | north | gorges | collegetown | gardens | valley`
- `rank` 1 landmark, 2 major, 3 minor: which labels win when the map is crowded
- `e, n, z` ground position; `top` elevation just above the thing, where a label or pin sits clear of the roof
- `year` **text to print** ("1868", "1872 to 1883"), `built` the same as one number for sorting; `architect` text to print
- `text` one or two sentences for the card, plain text
- `view` `{ p:[e,n,z], l:[e,n,z], fov }`: where "take me there" goes. Vertical fov in degrees. A good picture of the place, checked for walls and trees
- `osm` ids (`w310881323`), for matching a picked footprint; `sources` `[{ title, url, for }]` (what each one was used for; not for the card)

Slugs of buildings are those of `data/refs/index.json`, so a picked building finds its card by slug.

**`web/public/data/tours.json`** `{ version, tours: [...] }`, each tour: `slug, name, about` (one line for the menu), `seconds`, `shots[]`.
A shot: `seconds`, `into` (`fade` from black, `dissolve`, or `cut`: how it begins), `season`, `weather`, `hour: [start, end]` (linear over the shot, so shadows move), `keys: [{ t, p:[e,n,z], l:[e,n,z], fov }]`, `captions: [{ t, d, text, place? }]` (`t` seconds from the start of the shot, `d` how long it stays, `place` a slug), optional `cues: [{ t, sound }]` with `hour | quarter | alma-mater | evening-song | jennie-mcgraw-rag` for the bells.

**How to run a camera along `keys`:** `geo/places/path.mjs` is the one definition (30 lines, no dependencies): copy it into `web/src/ui`. `track(shot)` prepares a shot, the function it returns gives `{ p, l, fov, hour }` for a time in seconds. Cubic Hermite, never swings past a key. A shot may carry `ease`: `both` (default, starts and ends at rest), `in`, `out`, `none`. The flights are checked for collisions with exactly this curve.

## Sound and the chimes console (sound job): what the interface and the tours call

In `docs/notes/sound.md`. Short form: `Sound` as `ui/app.ts` uses it now, plus `sound.cue('toll' | 'hour' | 'quarter' | 'alma-mater' | 'evening-song' | 'jennie-mcgraw-rag' | 'stop')` for the film and the tour cues, and `class Chimes` in `web/src/ui/chimes.ts`, same shape as `Stills` (`el, open, close, key`), panel name `chimes`, key `C`.

## Files other people may use

- `web/src/ui/geo.ts`: `toLatLng(e, n)`, `toCampus(lat, lng)`, tested against pyproj.
