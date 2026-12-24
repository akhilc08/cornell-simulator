# Before you push a change to the light: tools/shader-check.mjs

For everyone who touches `core/shade.ts`, `core/light-volume.ts`, `core/lamps.ts`, `core/shadows*.ts`, `core/still/*` or a material that goes through `ctx.shade()`.

    node tools/shader-check.mjs http://127.0.0.1:5173/ [folder for pictures]

Run it on a machine with a card; it takes about two minutes. It ends with "Everything compiles, live and settled." and exit code 0, or it names every program that does not compile, with the compiler's own words, and ends with 1.

## Why it exists

A material has two programs: the live one, and a second one for the picture that settles into a photograph (`?still=1`, `core/still.ts`). The second is built only once the camera has rested, and outside captures the page never asks whether a shader compiled, because asking makes it wait. On 23 December the still programs of 25 materials were broken by one repeated declaration, and nobody noticed for hours.

## Three things to know

1. `core/still/variant.ts` is added BELOW the live code of `light-volume.ts`. Whatever that declares (`faLampPart`, `faLeafLamp`, `faLeafHold`, ...) is known there already and must not be declared again. A new version of `faAmbient`, `faAmbientGround` or `faAmbientLeaf` has to be written there too, or the settled picture is lit differently.
2. The settled picture takes the light of the sky from the PICTURE of the sky. Light that reaches the ground without being in that picture has to be handed over separately: the town's light at night does so through `sky.town` (uniform `stTown`). Whoever adds light to `sky.sh` or `uSkyE` only will find the settled picture too dark.
3. That everything compiles does not mean that it looks right. Give a folder and look at the six pictures: day, dusk, night by a lamp, snow, snow at night, behind glass.

## Also keep together

`localGain()` in `post/film.ts` and `mean()` in `post/steady.ts` reckon with the same rule. If one changes, the brightness that is held during a change of weather or hour starts to drift.

## Filming with the settled picture

- Hold the page at full quality (step 0, "high"). At step 5 ("low") the crowns lose part of their own shadow in the settled picture, and against the evening sun the maple before McGraw comes out pale (225, 138, 75 instead of 182, 97, 35). A busy card is enough to push the page down there by itself. To hold it: `const q = __fa.engine.quality; Object.defineProperty(q, 'good', { get: () => 0, set() {} }); q.bad.fill(1e9); q.go(0, 1e9)`.
- At full quality settled and live agree, except that crowns in the shade are about a tenth brighter when settled: there every leaf gets its own share of the sky.
- After a change of hour or weather wait until the live picture stands still (about nine seconds) before it may settle.
