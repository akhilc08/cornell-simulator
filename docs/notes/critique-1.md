# Critique 1: fresh eye on the Arts Quad, 23 December

Looked at stills and strips from `playtest-R` (file names below are in that folder), the side-by-sides and the photographs. No browser run. Not every one of the ~200 pictures was opened at full size; the ones named here were cropped to 100 % or viewed whole.
**Seen** = visible in the picture. **Suspect** = my guess at the cause. Sizes: S = hours, M = about a day, L = more.

## 1. Verdict
1. Standing still on a sunny afternoon the place is convincing: layout, stonework, shadows and the lit portico at night are at a professional level.
2. The trees give it away first: leaves and leaf clumps are several times too large, worst on the young trees in front of Goldwin Smith, and in motion they smear into brush strokes.
3. The student gives it away second, because they are in the middle of every picture: helmet hair, an unmoving stance and a scooter lean like a tipped-over plank.
4. The light is strong in sun and weak elsewhere: rain, fog and snow nights have a pale daytime-grey sky over a black lawn, and "Evening" is a white sky, not a sunset.
5. The buildings are the best part; what remains there is material (smooth stone that looks like brushed wood, pink shingles on Lincoln), not shape.

## 2. The twenty worst, by what a visitor notices in five minutes

**1. Leaves far too large.** Seen: `03-first-person` right of centre, the four young trees before Goldwin Smith carry single star shapes about half as wide as the arched windows behind them, so roughly 0.5 to 0.8 m (estimate). `72-sitting-1` top right, `72-sitting-3` left, `50-Sunny-Evening` red tree left: same cut-out look. Real: leaves of 8 to 15 cm merge into fine grain at 30 m (`2021_1245_RY_003`, tree behind the walker). Remedy: cap the leaf or cluster card at about 15 to 20 cm on the quad's own trees and draw more of them; young trees first (few, small, cheap); at distance use cluster textures of many small leaves, never one scaled-up leaf. **M** (young trees alone S).

**2. Foliage smears while moving.** Seen: `45-lap-12` top left, the yellow crown is long diagonal strokes while the dormer beside it is sharp; `45-lap-02` red tree by Lincoln, same; `45-lap-06` upper right, a yellow streak several hundred pixels long hangs in the sky. Real: leaves stay leaves; blur would hit the wall too. Suspect: wrong motion vectors for wind-moved leaves, or cards stretched near the camera. Remedy: switch off wind, temporal filter and near-camera leaf fade one at a time at the lap-12 spot; clamp leaf motion; fade cards nearer than about 2 m. **M**.

**3. Scooter lean.** Seen: `strip-scooter-turn` all frames, `45-lap-07`, `45-lap-09`, `48-mix-04-ride`: body, legs and scooter tilt as one straight line, about 25 to 35 degrees. Real: a rider at this speed leans less, bends knees and hips, keeps the head level. Remedy: cap at about 12 to 15 degrees, take a third of it in the hips, counter-rotate the head, bend the knees. **S**.

**4. The student's head and stance.** Seen: `01-start`, hair is a smooth dark cap with a hard lower rim; `13-sibley-hall-round`, flat grey plates on the crown and a ragged edge; `50-*` front views, arms hang straight, both feet planted, blank stare; the white shoes glow in shade (`50-Sunny-Morning`). Real: strands break the outline, weight on one leg. Remedy: new hair cards with a broken outline and a matt crown, an idle with weight shift and glances, shoes down to a worn light grey. **M** (shoes and stance S).

**5. Bad-weather nights have a daytime sky.** Seen and measured (mean sRGB, sky / lawn): `50-Rainy-Night` 153,151,156 / 22,22,16; `50-Foggy-Night` 138 / 30; `50-Snowy-Night` 130 / 104; clear `50-Sunny-Night` 4,32,63 / 22. The cloud is bright, but lights nothing. Real: overcast night is dark, warm grey near the town; there is no reference photograph for rain. Remedy: overcast and fog sky at night to about a fifth of its light, slightly warm at the horizon, more fog glow round lamps. **S**.

**6. Evening is not an evening.** Seen: `50-Sunny-Evening`, `71-0-Evening-08000`: upper sky and cloud near white (mean 198,206,219), lawn nearly black (49,50,27). Real: `IMG_1618-A` blue-violet cloud, a yellow band only at the horizon, windows lit. Remedy: sun lower, expose for the sky, let cloud undersides take colour, switch the first windows and the portico on. Do not bring back the all-over pink (likeness 32). **M**.

**7. Snow looks like cut paper.** Seen: `50-Snowy-Afternoon` crop at the feet: smooth grey-white, no footprint, only a faint shade under the boots, a pale halo round the body; banks with the same torn wavy rim everywhere, dotted holes on the slope (`50-Snowy-Evening`, lower right). Real: `IMG_5582-A`, `IMG_5511-A`: soft edges, trodden and grey beside paths. Remedy: sink boots 3 to 5 cm with a print decal, grain and slow drifts in the normals, vary the banks, remove the halo (suspect: contact shade or sharpening), fill the dots. **M**.

**8. Dark outline round every lawn.** Seen: `03-first-person`, `40-people-2`, `44-past-white-0`: an even dark-brown broken line on both sides of each path, like ink. Real: `detail-south-quad-03`, `detail-north-quad-05`: grass thins into sand and straw over 10 to 30 cm, no line. Remedy: raise the lawn edge to path level, lighten the soil, vary its width from 0 to 30 cm, let blades and leaves cross. The planned softer slab edge at Goldwin Smith should cover all asphalt paths. **M**.

**9. Mid-distance grass turns into dark ticks.** Seen: `40-people-2` left lawn, `03-first-person` right foreground, `72-sitting-1` lawn: separate dark V-shaped tufts on a smooth green sheet; `50-Sunny-Morning` right: a hard-edged pale zone of tufts. Real: a short, even nap. Remedy: tuft colour equal to the ground below, shorter and denser with distance, no own dark shade past about 10 m. **M**.

**10. Every tree at full peak colour.** Seen: `45-lap-02`, `-09`, `-10`: solid orange, red and yellow balls with even, full crowns. Real: `Arts-Quad-view-07`, `2023_1270_NH_039`: green, yellow and rust side by side, sky through the crown, limbs visible. Remedy: per tree, 20 to 30 % still green, some half bare, less saturated red, brown inside the crown. **S to M**.

**11. Smooth stone looks like brushed wood.** Seen: `60-wall-white-hall`, sill band and quoins; `12-tjaden-hall`, steps; `46-into-102`, Goldwin Smith's ashlar: fine parallel streaks along every block. Real: `2019_1593_067`: granular, pitted, stained, treads worn dark. Remedy: replace the streaked texture with isotropic grain, rotate and offset per block. **S to M**.

**12. Camera at doors and walls.** Seen: `10-mcgraw-hall`, `14-lincoln-hall`: the backpack fills the frame and hides the door; `11-`, `12-`, `15-white/tjaden/goldwin-smith-hall-round`: head cut off. A visitor walks up to a door in the first minute. Remedy: keep the head in the frame when the camera is pushed in, move it over the shoulder, fade the student below about 1.2 m. **S to M**.

**13. Crowd.** Seen: the woman in the white headscarf is in all three `40-people` pictures; `45-lap-06`, four people overlap in one clump before the portico; `49-white-night-120` and `-240`, somebody strides over the statue's plinth. Real: ones and twos, spaced, round the monument. Remedy: no repeated model within about 60 m or in the last minute, 0.8 m personal space, plinth out of the walking map. **S to M**.

**14. Puddles on the grass.** Seen: `50-Rainy-Morning` right centre and far left: white mirror patches in the open lawn with dark ticks standing in them, and path puddles with map-like borders. Real: lawn turns dark and soggy; water stands in path dips. Remedy: no mirrors on lawn, softer damp border on paths, Fresnel falling off when looking down. **S**.

**15. Shade is blue.** Seen: `17-olin-library`, `43-ledge-0`, `49-white-day-300`: paving, asphalt and Goldwin Smith's stone in shade read slate-blue. Real: grey with a slight cool cast (`detail-south-quad-03`). Remedy: less saturated sky fill, more bounce from lawn and walls; check on a neutral grey card. **S**.

**16. Lincoln's shingles are pink in sun.** Seen: `72-sitting-1` top. Real: deep brick red (`lincoln-hall/photos/02`, June 2025). Remedy: darker, more saturated base colour, less sheen; compare from that photograph's place. **S**.

**17. A dark hole in the walk at Lincoln.** Seen: `45-lap-03` lower left: a sharp dark sliver, about a slab long, between the joints. `50-Sunny-Morning` right also has pale square patches on the asphalt. Suspect: ground surface comes through the slab. Remedy: lift the slab or lower the ground there, then search all laid walks for the same. **S**.

**18. Olin's glass front.** Seen: `43-ledge-2`, `-3`: blind slats have saw-tooth edges at arm's length; the neighbouring panes are blank pale sheets; the forecourt looks like blue gravel. Real: dark glass with reflections and shelves (`olin-entrance.jpg`). Remedy: filter the slat pattern analytically, add reflection and dirt to the panes, finer paving. **S to M**.

**19. Night colour.** Seen: `50-Sunny-Night`: unlit crowns are bright orange and red against black grass, like day-for-night film; in `72-night-walk-south` the student stands on a brightly lit walk, near black, with no clear shadow. Real: `IMG_1618-A`: trees away from lamps are dark shapes. Remedy: lower leaf light and saturation where no lamp reaches; give people the lamp light the ground already has (at least the nearest lamp) and a soft shadow. **M**.

**20. Interface over the picture.** Seen: `01-start`: the help bar covers the student's feet, just where one checks whether they stand; night: the button boxes disappear and only text floats (`50-Sunny-Night`); "Climate: Sunny" beside "Time: Night"; `00-first` is a very coarse blur. Remedy: help at the bottom left, a thin edge on buttons, "Weather: Clear", a sharper loading picture. **S**.

### Confirmed, known already
- Brown smudged trees above Goldwin Smith's roof (likeness 22): plain in `03-first-person`, right. I would move this up: it is in the first look east.
- Damaged letters on Goldwin Smith's frieze (`49-white-day-300`). In NEXT BUILD.
- Shoes through steps, worst at Morrill: log says up to 0.49 m for 30 frames.
- No parked cars, no birds. Not visible in any picture.
- Slab edge at Goldwin Smith at night: accepted as no fault of light.

## 3. Do not touch
1. Goldwin Smith's portico and the lantern walk at night (`72-night-portico-front`, `72-night-walk-north`).
2. The rough stone walls with their sills, gutters and windows (`35-off-at-the-wall`, `10-mcgraw-hall-wall`).
3. Tree shadow on walls and paving in sun (`72-sitting-0`, `45-lap-04`).
4. Leaf carpet close up, along walls and under crowns (`11-white-hall-wall`, `48-mix-04-ride`).
5. The layout and roof line of the quad, and A. D. White's bronze (`49-white-day-000`, side-by-sides).

## 4. Most for the least work
1. Young trees at Goldwin Smith with real leaf size, plus some green and half-bare trees (points 1, 10).
2. The scooter lean, white shoes and idle stance (points 3, 4).
3. Night sky in rain, fog and snow, and bluish shade (points 5, 15): mostly values.
Point 2 matters as much as any of these, but its cause must be found first.

## 5. Could not judge
- Real motion: strips are six frames each. Flicker, popping, gait rhythm, foot sliding and frame rate need a running view.
- Sound, spring and summer, Tjaden and White north, Olin south.
- Rain against reality: no reference.
- Leaf size and lean angle are estimates from pictures, not measured in the scene.
- Views I would like: from (95, 150) to the east at 1.7 m, for the young trees and the roof line; from the 2024 photograph `goldwin-smith-hall/photos/05`, to see whether the white laboratory roofs behind Goldwin Smith are there; Lincoln from `lincoln-hall/photos/02`; the `45-lap-12` spot at rest and moving; a person under a lantern from the front at night; footprints after ten steps in snow.
