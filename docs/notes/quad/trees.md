# The trees of the Arts Quad, one by one (quad-trees)

297 trees (all of the quad except conifers) are models of their own, no copies. `trees.ts` leaves them out (`withoutQuad`), `?quadtrees=0` gives them back to it.

## How a tree is made (`art/trees/quad/`, on the photograph machine, tools/darkroom)
1. `census.py`: true foot of each trunk from lidar and photographs. The inventory points in trees.bin are about 0.4 m west and 0.9 m north of the real trunks (a datum shift, so probably campus-wide).
2. `evidence.py`: up to 48 bare-tree photographs of 2010 vote for each 10 cm cube: something thin and dark from every side? `limbs.py`: a straight stem, then the cheapest ways through dark cubes from every 2020 lidar return to the root. Limbs without returns are left out, so branches cut since 2010 stay cut.
3. `grow.py` + `buds.py`: growth bud by bud into the crown the lidar saw: a scaffold, then the last years' shoots. Nothing below the measured foliage base. `simple.py`: invented limbs where photographs do not help (trunks under 34 cm, far corners).
4. `pack.py` -> `<id>.qt`. `farpack.py` -> `far.qp` (light skeletons of all). `index.py` -> `index.json` (kinds, colours, positions).
- `leafsheet.py`, `twigsheet.py`, `pack_leaf.sh`: single leaves and bare sprays. Bark and far leaf sheets come from the kit.
- `quad.py`: botanical name -> kind, and `HINT` for corrections by eye (stem, girth, base, r, fill).
- Photographs were only measured. No pixel of them is in the app.

## Rebuild
`batch.py --jobs 6 [--from evidence|limbs|grow|pack] [id..]` (about 5 minutes from limbs, 2 from grow). Copy *.qt to gen/trees/quad/ on the main machine, then there `index.py` and `farpack.py`. New trees.bin: new list.json, `census.py`, then the batch.
Check: `contact.py out.jpg <id>..` puts each skeleton beside the photograph that shows it best.

## In the browser (`plants/quad-{trees,mesh,material,worker}.ts`)
- **Levels.** 0 single folded leaves, 1 sprays, 2 and 3 whole boughs. Hand-over at 16, 55 and 110 m (62 degrees field of view), scaled by tree size and, except for the second one, by quality (`DETAIL`). Boughs nearer than about 55 m read as flat painted clumps, so keep the second hand-over on every quality level.
- **Shared buffers** (`Store`), one per part: levels 2 and 3 of all trees from the start, then a pool (`POOL`) for near trees. They live on the card only. What is visible is a list of ranges, drawn with one multi-draw call per part (`many` makes three treat a mesh as a BatchedMesh). Walking uploads only new near trees, half a megabyte a frame. If a pool is full, a tree stays one level coarser: check with `__quad.stores[part].fv`.
- **Kinds** differ only in a data texture (rows 4 to 13) and in the layer of array textures.
- **Shadows** never use what the eye sees: level 1 near, 2 and 3 further out, own list per shadow level. Two thirds of the sprays cast (`sampled`), none right beside the trunk; the wood is 9% thinner to the light.
- **Twigs are blended**, and their colour pass must not write depth: the pipeline adds haze by depth, and a faint twig with its own depth takes it off the hills behind. In seasons without leaves a second pass (`solid`) writes depth only where they cover at least 42% of a pixel; without it the antialiasing takes bare crowns for sky and smears them while one walks.
- **Hand-over** (`vQFade`): +w for one level, w - 1 for the other. Dithered parts read the sign; blended ones take `abs()`. Never move single corners of a triangle out of the picture to hide it, that draws streaks across the sky: discard in the fragment shader.
- **Discard last.** dFdx, fwidth and texture() are undefined once a neighbouring pixel is discarded, and the shared shading uses them too. On OpenGL trees in a hand-over lost all leaves, and in snow turned black; on Vulkan (tools/shot) nothing showed. So a dither only marks the pixel (`qtDrop`, `tkDrop`) and drops it at the end. Check trees on OpenGL.
- **Leaf and bark sheets** are per species, not per season: colour comes from the shader. The first picture uses a quarter of the full size (`trees/small`, also for the other trees; same data without the top level, so nothing changes from a few metres away). Three seconds after `near` the half-size ones follow (`trees/quad/half`), bark first, a few files at a time and one layer a frame; full ones only at `ultra`. `?small=1` holds the small ones to look at them. Before the start on a 50 Mbit/s line: 6.4 MB of tree pictures instead of 20.8. Always a copy of our own: assets.ts empties the shared page copy after its first upload.
- **One build for all seasons.** A change of season uploads nothing; `eye()` and `light()` choose what is drawn. Twigs lie thick to thin, a crown in leaf shows the first of them (`LEAFY_TWIGS`).
- **Start:** `start2.qp` (trees within 120 m or in the start view), then `rest2.qp` as a second set of buffers. Trees in view get their near level first.
- **Snow** lies on the upper half of twigs and limbs (`faSnowCover`), trunks stay dark. **`see.ts`** thins out what stands between camera and student.
- `WRONG` in quad-trees.ts lists trees that photographs disprove, `INSIDE` three that were walls and roof edges of McGraw and Morrill (w0222n1758 lay over McGraw's south-west corner, 2.5 m thick).
- **`slim`** (quad-mesh.ts) caps wood that is thicker than the measured trunk allows; it only touches trees that break the rule (13 of 297).
- **Cost** (23 December). The depth pass of twigs holds only trees with under 30% of their leaves (`BARE`); twigs of leafy crowns thin out with distance (`leafyTwigs`). Tried without a gain, so left out: thinner limits for tubes, drawing near to far after the buildings. Fewer, larger leaves show at once near Lincoln. `?leafpre=1`: leaves leave their depth first and are shaded once; same picture, about -17% for trees on an A10G in a noisy measurement, 255k more triangles in the start view, not yet measured on Apple.
- **Autumn mix** (`art/trees/quad/mixed.py`, after autumn.py): about 17% of the trees green, 6% turning, 6% half bare; maples near the start keep their red. It must start from the index2.json that autumn.py wrote, not from its own result. `oakrows.py` corrects the distant pictures of the red oaks (picture 2 shows an older, 26.7 m tree), `court.py` turns six slim pines into arborvitae. If trees/species.json or trees.bin are made anew, run both again.
- **Light through turned leaves** (`qtTrans`): gold comes from more green, almost no blue and not too much light; more light only washes out to peach in the tone curve. Red leaves (green under about a quarter of red) keep their own factor.
- **Walls:** `repack.py` ends branches 45 cm inside a building outline (gen/greybox.json), with all that grows on them. Never the trunk, and where more than 15% of the visible wood would go too, only what is mostly inside. A building that holds the foot of the tree does not count: Klarman's outline covers beds with real trees.
- A `//` comment inside a shader string on one line swallows the rest of the shader. Use `/* */`.

## Weak
- Bark is a normal map on a smooth tube: no true ridge depth, no knots or pruning scars at 2 m.
- Leaves still flicker while the camera moves sideways in summer (tools/clip today-east, truck: 5.9% of the picture, before 10.6%, guide 0.2%; lawn, wind and parallax are in that number).
- At level 0 trees with tiny leaves (zelkova) are thinner than at level 1: at most 60,000 leaves are drawn.
- Bushes and hedges fade like trees (`seeThrough` in see.ts); creeper and woodland plants do not.
- A few limbs in the Lincoln grove are guesswork: crowns interlock and photographs overlap.

## Data made from the trees (run in this order; every file has a name of its own)
In `web/public/gen`: `autumn.py` (index2.json: peak colours), `carpet.py` (plants/litter-quad.*, terrain-look/masks_a-quad.png: fallen leaves; make the .webp with art/materials/masks.py). Then `repack.py web/public/gen/trees/quad --near` and `node half.mjs web/public/gen/trees art/materials/ktx2cut.mjs`, then `node small.mjs web/public/gen art/materials/ktx2cut.mjs`. `packcheck.mjs` compares the new packs with the old ones. If quad/index.json changes, run all of them again.
