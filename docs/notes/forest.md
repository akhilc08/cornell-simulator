# Trees: every real tree, where it stands, and how it is drawn

**Grass, undergrowth, shrubs, fallen leaves and the ground-litter map: see `docs/notes/grass.md`.** This note is about the trees.

Owner files: `geo/trees/*`, `web/src/world/trees.ts`, `web/src/world/plants/{placement,cells,leaf-fall}*.ts`, `gen/trees/trees.*`.

**Status 22 December, 13:00.** Running in the app: 145,336 trees (59,013 in CORE) in three distance bands, culling, shadows, wind, seasons, falling leaves. Models and impostors come from `loadTreeKit`.

**Extent: every tree with x in -2500..3000 and y in -2500..2500 is mine.** Valley forest starts outside that rectangle.

## `trees.bin` changed on 22 December: please rerun what you made from it
The layout is the same. **Colours are new and much stronger** (the old ones were sampled beside the crowns), evergreen flags and species moved a little, and `cover` now means something else. Affected: `geo/ground-look/masks.py`, `geo/plants/{litter,shrubs}.py`, `web/src/ui/make_map.py`, `geo/places/world.py`, the light bake.

**Arts Quad:** its 297 broadleaf trees are drawn by `web/src/world/quad-trees.ts` (docs/notes/quad/trees.md). `trees.ts` drops them through `withoutQuad()`, matched by position to 0.1 m, so after a new trees.bin the quad list must be rebuilt too.

## Reading it
`gen/trees/trees.json` has `fields` (name -> numpy type, byte offset), `stride`, `units`, `species`, and `start`: trees are sorted into 64 m cells, cell `j * nx + i` holds records `start[c] .. start[c+1]`, row 0 at the south edge.
- `x y z` trunk at ground level, `h` height, `r` mean crown radius, `base` lowest foliage, `dbh` trunk, `cx cy` crown centre from the trunk.
- `fr fg fb` = sqrt(albedo) * 255 of **this tree's own leaves in late October**, measured; `fk` trust. 0 for evergreens and where no picture was good enough.
- `time` how far it had turned against others of its species, `cover` leaves left against others of its species, both -127..127.
- `flags`: 1 species from an inventory, 2 evergreen, 4 pink in April, 8 in closed woods, 16 deciduous conifer, 32 white in April, 64 willow.

In the browser: `loadTrees(ctx.assets)` in `plants/placement.ts`. At run time `__trees.T` has the arrays, `__trees.stats` the counts.

## How the colours were measured (`geo/trees`, all on the forge, each step under two minutes)
`c1_ground` bare earth, `c2_points` plant or not, `c3_crowns` single crowns, then:
1. `calib.py` aerial brightness to reflectance against Sentinel-2 of the next day. Slopes by ratio of spreads: least squares made everything too dull.
2. `c3b_shift.py` tall crowns lean away from the camera in an aerial; finds the lean per 125 m window. Good for both Octobers. **Not usable for spring 2023**: with bare branches it follows the shadows instead, so spring is sampled without it.
3. `c3b_colour.py` samples each crown where it appears. Sunlit pixels are picked by infrared, because picking by brightness prefers pale pixels over red ones. Shade is subtracted.
4. `october.py` takes off grey (gloss, bark, gaps) and raises crown to leaf brightness (factor 2.2, not yet checked against a render).
5. `c3c_gone.py` trees felled since the lidar: lawn is smooth where leaves are rough. The same test brings back 274 grown inventory trees that the lidar missed.
6. `c4a_learn.py` evergreen and species models, tested on held-out 200 m blocks. `c4_trees.py` puts it together and writes `gen/trees/trees.*`.
Look at it: `vlean.py` (lean), `vcol.py` (colours over the aerial), `vever.py` (evergreens over infrared).

## Runtime
- `cells.ts`: bands by distance, 34 m and 230 m at 62 degrees field of view, less for small trees, more for long lenses and higher quality, pulled in when too many triangles are in view. Hand-over is a dissolve over a fifth of the distance; one dither pattern for both levels, so each pixel shows exactly one.
- Shadows: models cast into the fine shadow levels only (`userData.shadow`), a card for every tree into the wide ones, so those never depend on where the camera looks. Trees outside the picture whose shadow falls into it are added through `onBeforeShadow`.
- `leaf-fall.ts`: up to 900 leaves (petals in spring) that let go of real trees within 44 m, in that tree's colour, and land on the real ground.
- URL flags: `treekit=standin` for my stand-in models.

## For treemodels (most urgent first)
1. **Impostors sparkle blue and magenta along every edge** (`signature`, `drone-high`: the bloom then floods the forest). In `impostorShader`, `share = leaf / max(al, 1e-3)` divides by `al` after it was sharpened by the smoothstep, so at soft edges it reaches 3 or 4 and the mixes overshoot. `share = min(leaf / max(al, 1e-3), 1.)` cures it; tried in a private copy, nothing else changes.
2. **Impostors look like cotton balls** from the air: even, round, no dark gaps, soft outline. Light models beside them have all of that. More contrast in the occlusion picture, a ragged alpha (less smoothstep), and more than 128 px per view would help most.
3. Eleven kinds have models but no impostor yet. Until then I show the nearest shape, rescaled (`borrowImpostors` in `placement.ts`), so nothing breaks; they switch over by themselves.
4. **Broad models with a high crown.** On campus lower limbs are pruned: among open trees of 18 to 24 m one in four has its lowest foliage above 27 percent of the height, one in ten above 38 percent. Your broad forms start at 17 to 20 percent, so leaves hang at eye level. An `open` form with base / height about 0.32 for red_oak, sugar_maple, norway_maple, london_plane, linden, honeylocust and ash_walnut would be used at once; placement picks by `base`.
5. Negative `aTree.w` bares a tree in **every** season. My measured "barer than its neighbours" is about October only: please multiply it by the autumn weight.
6. Leaves on one spray share one tone, which looks like cut paper at 10 m.

## Weak
- Evergreens: 79 percent of the known ones are found, 87 percent of the calls are right (held-out blocks). Species outside the inventories: right 53 percent of the time, in the top three 76 percent.
- Trees felled since May 2020 are still there. About 35,000 crowns were thrown out as poles, vehicles, roof edges; checked by eye in a few places only.
- Frame time is not measured yet: the forge's graphics card was shared by everybody.
