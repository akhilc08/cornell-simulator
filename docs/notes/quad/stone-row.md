# The Old Stone Row: what McGraw, Morrill and White share

Owners: McGraw Hall `stone-row-a`, Morrill Hall `west-a`, White Hall `white`. Write here what you change in a shared file, newest last. **Add, do not alter:** a new function or a new argument with the old value as its default never breaks the other two. After a change to a function somebody else calls, build that building as well (`tools/on2 tools/hero <slug> --quick`).

| File | Owner | Used by |
|---|---|---|
| `art/kit_ext/stone_row_a.py` (`sr`) | stone-row-a | all three |
| `art/kit_ext/twins_fine.py` (`tf`, `FineTwins`: measured cornice, bracket, chimney, stair, lantern, `stains`) | west-a | Morrill, White |
| `art/kit_ext/row_stairs.py` (`rs`, side stairs with the passage under the landing, hatches, granite piers, rails) | white | White; written so that Morrill can take it with one line |

## Seen in photographs, true for White, please check on yours
1. **There is a passage under the landing of every stair.** In each cheek wall, next to the house, a basement opening looks sideways: rock-faced lintel and jambs standing proud of the cheek, about 0.5 m clear at the main stairs, wider at the side stairs, a brown door with a lamp in the house wall behind. Best views: White photos/04, `_quad/cams/4867`, `5378`, `_quad/white/006`. All six stairs of White, both sides wherever a photograph shows both.
2. **The main stairs of White have no handrails** (photos/04, q032, q000). The side stairs have two each: square verdigris posts on foot plates, flat dark rail.
3. **The big flat box over White in the client's two views is the Johnson Museum behind it**, not plant on the roof: right bearing (315.8 against 315.5 degrees), right height, its strip window and slot can be seen; the 2020 lidar has nothing over White's ridge but the two chimneys. Do not model it.

## Changes
- 22 Dec, white: White moves from `sr.Twins` to `tf.FineTwins`. Nothing changed in `sr` or `tf`. New file `row_stairs.py`.
