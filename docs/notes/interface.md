# Interface (interface job, rebuilt 22 December)

What the client asked for: open the page, stand on the Arts Quad at once, no questions, almost nothing on screen.
On screen: Time (T: Morning, Afternoon, Evening, Night), Climate (C: Sunny, Rainy, Snowy, Foggy), Scooter (E: Off, On), Mute (N), a small Credits link, a hint until he has gone 5 m, and once "Press E for the scooter" after 30 m on foot. On touch screens also Jump. V switches third and first person.

- `index.html` holds the loading picture (a soft view of the quad, inline) and the small bar. `ui/loading.ts` moves the bar by `engine.loading()` and fades the picture out. If the trees or the start view change, make the soft picture again (a shot of the start, blurred, 320 x 180, base64).
- `core/home.ts`: where a visit begins, field of view. `ui/choices.ts`: what each choice means (season, snow, weather, hour per climate) and the start.
- `ui/app.ts`: toggles, mute, hint, keys. `ui/extras.ts` and what it imports (map, search, labels, menu, stills) still work but are linked from nowhere: `?ui=map`, `?ui=card:sage-chapel`, `?ui=menu`.
- The interface from before (title, film, tours, sun arc) is in `web/old-ui`. Not part of the build.
- `?person=first` starts in first person. `?ui=0` leaves the interface out and starts at the old view (tools/shot, tools/clip).
- Night under closed cloud and in fog is lit by `CLOUD_TOWN` in `core/sky.ts`. Fog is `mist` in `core/weather.ts`.

- Bells: `App.bells` in `ui/app.ts`. A quarter's two strokes 3.4 s after the last press of T, the full hour after 3.5 minutes and then every 8. Nothing when muted. Strokes are in `Sound.tower`. Measured: the quarter is about 5 dB above the air of the place.
- `credits.html`: its own page, sent out by `vite.config.ts`. New sources go in there.
- Clear nights: `CLEAR_TOWN` in `core/sky.ts`.

## Tests
- `tools/enter focus`: do the keys arrive after loading and after every button. `bells`, `measure`, `feet` (shoes on a run up steps, FA_PICK='E N heading').
- `tools/enter [start keys phone sheet third jump ride smooth hitch ahead ask]`: parts of a visit by real keys on the dev server; `sheet` gives all 16 combinations.
- `tools/playtest` (nothing after it): the whole visit on the test build, with the lap at 60 km/h (`fast`), three minutes among people (`mix`) and two rounds of climates (`climates`). Has to pass before anybody shows a build.

## Student, crowd and camera after critique 1 (23 December)
- `life/hero.ts` `about`: standing about. Weight from leg to leg, hand on the strap (`hang`), glances. The feet are taken from the pose before the shift (`stance`), so they never slide.
- `life/locks.ts`: 760 pointed locks on the head of `LOOSE` (figures.ts), drawn as one more part of the solid batch in colour slot `spare`. Nobody else in the crowd may be `LOOSE`.
- `ride.ts` `LEAN`: 14 degrees at most; knees, hips and head make up the rest in `hero.ts` `rider`.
- Shoes in steps (Morrill, White's plinth): a lift that raised a shoe out of the stone was tried and taken out again. It cured the sinking at Morrill, but shoes still floated at the plinth (up to 0.40 m; 0.36 m without it).
- Type check: `node_modules/.bin/tsc --noEmit -p .` in web/ on the forge. `npx tsc` on the Mac is not the compiler.
- `life/crowd.ts` `vary`: whoever comes near unseen becomes somebody else if they have a twin within 60 m. `still.ts` `BACK`: seats.json gives the front half of a seat.
- `follow.ts`: last check, the camera never stands in a cell that is wall from chest to above the head.
- The four climates keep the names the user gave them, also at night.
- `tools/enter`: `student` (FA_ASK=2 close up, 3 only scooter), `seats`, `door`, `hop`, `eye` (FA_PICK='E N heading pitch').

## 23 December, night: launch build and small build
- Tools: `tools/playstart.mjs` (start time on a real line, workers included; LINES, QUERY, STRIP; queues on ~/card.lock), `tools/playtwo.mjs` (two browsers, server gone and back, bots), `tools/enter` modes `ears` (sounds in numbers and as .wav), `grips`, `folk`, `through`.
- `tools/play-build release` STOPS the test address 5179: test a released build on 5174.
- A kill of a tools/*.mjs only closes its browser; look for the node process and its Chrome.
- Footsteps come from `core/treads.ts`: written where a shoe lands (body.ts, hero.ts), read by audio/ambience.ts. Water courses: audio/water-data.ts.
- Shoe figures of one run scatter by a factor of two; the shoe repair for stopping (plinth, McGraw, White) was not found.
