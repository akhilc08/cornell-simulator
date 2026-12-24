# Likeness of the Arts Quad, measured against the client's own references

The client said "this dosnt look like the arts quad to me" and brought five views of the quad as it is today (`data/refs/_quad/streetview`, March 2019 and August 2021). The app has been rendered from exactly the same spots: side by side in `/Users/sickle/Coding/demos/far-above/screenshots/side-by-side/*.jpg`. See for yourself with `tools/shot today-west` (also today-north, today-east, today-south, today-from-south).

**Right already:** layout, distances and roof lines of the whole quad; McGraw Hall, Morrill, White, Sibley and the tower are recognised at once. Do not lose this.

## Wrong, worst first
1. **Trees (quad-trees, treemodels, trees).** The real oaks are broad: 20 to 25 m wide, trunk about 1 to 1.4 m thick, the first huge limbs leave the trunk at 2 to 5 m and sweep outwards and up, and thousands of fine twigs fill the crown to a soft edge. Ours are thin, straight poles with a leader like a spruce, few limbs, gaps, and loose twig sticks floating in the sky. This is the biggest difference in every view.
2. **Purple and blue sparkles (trees).** Bright magenta and blue points with white cores on small and distant trees, summer and winter. Gone with `--skip trees`, there with any other module off. Something in the far band or the small species writes huge values.
3. **Dotted trees (trees).** Mid-distance trees are drawn with a visible screen-door pattern. The hand-over between levels must not be seen.
4. **Leaves near the camera (treemodels).** Clusters look like stretched, streaky cards, half of them pale grey on the back. See today-from-south, upper left.
5. **Paths (ground-data, ground-look).** The real ones are worn asphalt, 3 to 3.5 m wide, widening where they meet, light blue-grey when dry in winter and pale beige-grey in summer, almost flush with the lawn, with a strip of bare earth, sand and thin grass along both edges. Ours are about 2 m wide, nearly black in winter, concrete-like in summer with one huge invented crack, and end in a torn dark step.
6. **Lawn (grass, ground-look).** August: fresh, bright green with faint mowing stripes, clippings and lighter tips. Ours is dark and olive. March: a mix of straw, olive and moss green, flattened, with single oak leaves lying on it.
7. **Lamps.** There are no lamps out on the lawns. 57 of our 62 on the quad were guesses at regular spacing and have been taken out by the lead. Never place a thing without evidence on the quad.
8. **Late winter without snow (controls, trees, grass).** March on the quad is bare trees and straw-coloured grass. We only have winter with deep snow. Please make snow a separate amount (`setSnow(0..1)`, and in the interface).
9. **People (people).** Some are pure black silhouettes in full daylight. In the references people sit and lie on the grass, walk in ones and twos with backpacks, and work at tables under Goldwin Smith's front.
10. **Small things that are really there:** a red hydrant with a white cap on the lawn east of Morrill, dark hydrants near McGraw Hall, red picnic tables and benches in front of the Stone Row, mulch rings round young trees, two small conifers in front of Goldwin Smith, round bistro tables with chairs beside its portico, the bronze of A. D. White on its pale stone block.
11. **Buildings still missing (their modellers are at work):** Goldwin Smith's portico, Olin, Uris, Lincoln (buff-brown stone with red gables, not red brick), Tjaden (its stand-in is a red block twice too tall), Stimson.
12. **Entrances of the Stone Row:** the wide stone stairs with side walls and railings in front of the doors are missing or too small.
13. **Big oak beside the path south-east of Morrill (22.4, 87.0):** our list says 66 cm, the photograph shows about 1.1 m. The inventory's trunk sizes may be old: check them against the photographs.

## Added 13:25 (second look, late winter without snow)
14. **Far trees are now brown smudges (trees, treemodels).** The dot pattern is gone, but from about 60 m on trees turn into blurred clouds without a single branch: the far pictures are too coarse or blended too softly. In the references one can count limbs at 100 m. Keep real geometry further out for the quad's own trees and give the impostors enough pixels.
15. **March grass (grass, ground-look).** Ours is dark amber and stands up like a meadow. The real lawn is short and pressed flat, straw mixed with olive and moss green, clearly lighter.
16. **Cracks (ground-look).** Wide black cracks run along every path. The real asphalt has a few hairlines and some darker patches.
17. **life.ts fails to load:** `TypeError: gm.ground is not iterable` (people).
Late winter in the shots: `--eval` sets the snow to 0, see tools/shot today-west in the lead's scripts; `setSnow` is still wanted from controls.

## Added 16:35 (third look, picture of 13:46)
Much closer: Goldwin Smith's real front, McGraw Hall's doorway, the broad oak in today-east, the trunk in close-tree. Now the worst:
18. **Fine twigs are pinkish lilac** against the sky (quad-trees). Real ones are grey-brown, dark against the light and golden in low sun.
19. **A large, almost black bed under the big oak** in today-east and stone-row (grass, ground-look, sites-a). In the reference grass runs right up to the trunk; only young trees have a small mulch ring.
20. **March lawn** is still far too dark, with violet blades in the shade (grass).
21. **Goldwin Smith's stone** is too pale and pinkish in low sun; the real one glows golden yellow (quad-east, textures).
22. **Blurred stumps stand above Goldwin Smith's roof** in today-east: far trees or chimneys drawn as smudges (trees).
23. **Lincoln Hall** (brick): full build done by the lead at 16:30 so that it shows. 645,000 triangles, over the budget of 500,000; 475 places where surfaces share a plane; several eaves up to 8 m off in the lidar check on the west and north sides, please look at those first.

## Added 22 December, evening (second reference set, `data/refs/_quad/codex-2`, looking and measuring only)
For the version AFTER the one now in playtest. File names are in that folder; browse with contact-01..04.jpg.
24. **Fallen leaves in autumn (grass, ground-look).** Under the crowns the lawn is a near-closed carpet of orange-brown leaves, thinning outwards, with some on the paths (`autumn/.../2021_1245_RY_003.jpeg`, `night-weather/.../IMG_7910-A.jpg`). Ours has single leaves.
25. **Autumn crowns** are orange to rust, bright where the sun shines through, with big dark limbs visible inside (IMG_7910-A, 2023_1270_NH_039).
26. **Night and dusk (light).** Tower: clock faces and belfry glow warm yellow. Olin's ground floor is a continuous lit band, upper windows partly lit. Goldwin Smith's portico is lit warm from below, behind the columns. Uris and Sibley have warm windows (IMG_1600-A, 1618-A, 1623-A, 1124-A, 2768-A).
27. **Snow (weather).** It lies on the top of every branch and twig, trunks stay dark; paths are cleared and wet-dark or packed grey (IMG_5582-A, 5511-A).
28. **Uris west side:** glass stair, red stone base course, window stack, turrets (`uris-library/google/`).
29. **Olin:** west doors and pavers, and what is behind the glass (`olin-library/public-reference/`; the interiors are from 2025).
30. **McGraw Hall:** stone newel with a ball, moulded panel, dark worn treads (`2019_1593_067.jpeg`).
31. **Lincoln:** two sharp photographs of June 2025: rough red-brown stone below, red shingle gables, brick addition (`lincoln-hall/licensed/`).
Still without any reference: Tjaden north, White north, Stimson close, Olin south, rain.
32. **Evening sky (light, sky)** is pink to purple over the whole picture and tints the walls (olin-evening.jpg in screenshots/side-by-side). The photographs show blue-grey clouds with a yellow-orange strip at the horizon only, and dark neutral walls.
33. **Dark soft smudge on McGraw Hall's left wing**, left of the small orange tree (passed to 'speed').
