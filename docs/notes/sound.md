# Sound and the chimes (sound job)

Owns `web/src/audio/*`, `web/src/ui/chimes.ts`, `web/public/audio/*`. Written at the start, 12:50; the names below stay.

## Contract for the interface, tours and controls jobs

`web/src/audio/index.ts` exports `class Sound`. `ui/app.ts` already uses it the right way:
- `new Sound()`, `attach(host)`, `wake()` (from a click or key: browsers keep a page silent until then), `update(dt)` every frame, `setOn(false)` = mute. Everything else runs by itself: footsteps come from the engine's `step` event, ambience from pose, season, hour, weather and wind, the clock strikes when the visitor's hour passes a quarter.
- `sound.cue(name)`: one line for the film and the tours. `toll` (one stroke of the great bell, for the dark at the start of the film), `hour`, `quarter`, `alma-mater`, `evening-song`, `jennie-mcgraw-rag` (the names in `tours.json`), `stop`.
- `sound.chime.onStrike` / `sound.onStrike(key)`: called when a bell sounds, for anything that wants to move with it.

**Console: `web/src/ui/chimes.ts`** exports `class Chimes`, same shape as `Stills`: `new Chimes(app)`, `.el`, `.open()`, `.close()`, `.key(e): boolean`. Interface job, please wire it like the others: append `chimes.el`, nav word `Chimes` (or a line in McGraw Tower's card), panel name `chimes`, key `C`, state `?ui=chimes`, and offer keys to `chimes.key(e)` first while it is open.
