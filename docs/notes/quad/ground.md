# Lawn and paths of the Arts Quad (22 December, evening)

**Maps** (forge, `GP=~/opt/ground-venv/bin/python`, about a minute in all):
`$GP geo/ground/quad_width.py; rm ~/scratch/ground2/shared.pkl; $GP geo/ground/surfaces.py -100 0 200 400; $GP geo/ground/quad_albedo.py; $GP geo/ground/tiles.py surf -100 0 200 400; $GP geo/ground/tiles.py albedo -100 0 200 400; $GP geo/ground/mesh.py -100 0 200 400; $GP geo/ground/grids.py`
- `surfaces.py`: `QUAD` (between the two long walks) is lawn everywhere, cross walks are asphalt, meeting corners are rounded. `MULCH` lists the one ring the photographs show. Grown trees keep a hand's breadth of bare earth. The tree step had never run before (integer overflow), so outside these four blocks nothing has rings yet.
- `quad_width.py`: widths from five aerials, median, 2.9 to 4.2 m. `quad_albedo.py`: takes branch shade and old turf edges out of the survey colour; original kept in `albedo_quad0.npy`. **Run it again after `albedo.py`.**
- Look: `quad_look.py [x0 y0 x1 y1 scale year]` -> aerial, outlines, classes. Old maps: forge `~/scratch/groundq/bak`.

**Look:** `uMat` (grass-ground.ts) = winter mat: blades lie flat, matte, little dark between them, brighter in shade and duller in low sun than plain physics gives, fitted by eye to the March photographs. Mown lawn has no blades beyond about 32 m and takes the ground's own light from 4 to 13 m on, otherwise blades stand on it as dark specks. Class 10 (asphalt path) has its own salt film in winter and thinner cracks, campus-wide.

**Snow:** `__fa.setSnow(0..1, seconds)`, `?snow=0`, `"snow"` in docs/views.json. Winter remembers the last amount; a named winter view without `snow` goes back to 0.85. Interface: "Late winter" in the season list, key 4 again in winter.

**Second round:** brown under the oaks was mostly 'thin turf' soil drawn under every dense crown; now only under evergreens. Path rims: crumbs and spilled grit at 10 and 35 cm instead of a line (`crumb`, `spill` in ground-material.ts). The purple shade was the light: see engine.md, "Purple dawn".

**Weak:** the shaded March lawn, most of all near the big oak, is darker than the photograph; mown lawn beyond 32 m is smooth; fewer cracks than in August 2021; 'Late winter' uses the sun of 20 January.
