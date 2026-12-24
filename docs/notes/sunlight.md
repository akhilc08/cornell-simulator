# Colour of low sun (22 Dec, olin)

**What was wrong.** The air tables (Bruneton, `sky-atmosphere.ts`) compute with three wavelengths. Over a long path that leaves too much red for the blue that is left, in the sunlight and in the light of the sky.
Low sun came out salmon instead of gold, the evening sky lilac. At midday the fault is about 2 %.

**What it is now.** `core/sunlight.ts` follows the path through air, ozone and haze and dims 41 wavelengths one by one; `Atmosphere.sun()` uses it. The tables only set the scale, at a sun 35 degrees high, so midday stays.
`skyRed()` is the same sum for scattered light, as a curve over the height of the sun. Below the horizon the older estimate goes on; the horizon keeps its own value (`uAtmLow`) until the sun is 3 degrees under and is back to the old one at 10.

| sun height | red/green of sunlight before | now | brightness |
|---|---|---|---|
| 35.6 | 1.28 | 1.30 | x1.00 |
| 20.4 | 1.40 | 1.36 | x1.00 |
| 12.7 | 1.58 | 1.47 | x1.01 |
| 8.3 (sunny evening, 17:18) | 1.86 | 1.64 | x1.01 |
| 5.3 | 2.32 | 1.94 | x1.00 |

**Comparing with a dated photograph.** The app has one day per season; winter is 20 January. On 6 March 2010 at 16:51 the sun stood 11.9 degrees high, on 20 January at the same hour 1.7. Always add `?date=2010-03-06`
(any day; it holds for all four seasons), or `docs/quadcams.json` and the photograph disagree by up to ten degrees.

**Left alone on purpose.** Film curve, white balance, exposure. In the photographs the blue of the evening sky is stronger still than ours, though our sky light agrees with the calculation: that is the camera's own colour.

**Snow and exposure** (23 Dec, `docs/notes/snow-exposure.patch`). The light meter gave every picture up to 0.6 stops extra while snow lay, also when none was in view. Now it looks for snow in its small picture: no colour of its own, in the light of the sun
or of the sky, and at least as bright as snow in open shade. From 3 % of the middle of the picture the extra comes in, at 30 % it is all there, eased over three seconds. Without snow on the ground the formula is the old one to the last digit.

**Trees in glass** (same patch, `core/arch/reflect.ts`, all glass). The leaf pattern took its sideways place from g x R, which does not change with distance: leaves smeared into bands and blobs. It is now laid out along the wall and away from it, with stated blur, finer clumps and sky between the leaves at the rim.
The stripe repair for mirrored houses moved there from `pane.ts`.

**Testing glass:** a copy of the app without `gen/arch/surround.*` mirrors only sky, and coloured glass looks blue.
