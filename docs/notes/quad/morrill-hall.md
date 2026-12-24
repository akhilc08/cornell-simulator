# Morrill Hall: handed over by stone-row-a (22 Dec) to west-a

`art/heroes/morrill-hall.py` builds and stands: 534k / 23k / 2.5k triangles, lidar median +0.09 m, 83% of roof points within 0.3 m, top 21.5. Everything common to Morrill and White is `Twins` in `art/kit_ext/stone_row_a.py`; the hero file holds the numbers (`Z`), colours and what only Morrill has. **To change something for Morrill alone, subclass `sr.Twins` in your own file.** A fix that helps both goes into the module; build both files afterwards.

**Frame.** `rotation=-87.72` in INFO (measure.json says -88.17; the lidar cornices of Morrill, McGraw and White all give 2.27 to 2.30 degrees). Centre of the building at local (0.13, -0.19). Wall faces from the centre: end parts x +-7.55, middle +-6.98, ends y +-25.19, joints y +-9.0.
**Heights above the datum** (lidar peaks): water table top 1.93, door sill 1.95, sills 2.5 / 6.36 / 10.03, window crowns 4.88 / 8.74 / 12.24, cornice bottom 13.17, top 14.06, dormer hoods 15.25 and 16.1, mansard break 16.42, ridge 18.6, chimneys 21.45. Openings: end parts door at their middle, triples 4.38 either side, 1.51 apart; middle 3.17, 5.52, 7.87. Cornice brackets 0.455 apart, cornice 0.87 deep.

**Right, checked against photographs:** counts on all four sides, dormer order (round, big, big, big, round / round, big, round, big, round, big, round), stones over the windows, hexagonal slates one by one, curved main stairs, louvres in the south-west basement, both annexes, lettering.
**Guessed:** which windows have air conditioners (24%, random; photographs show the real ones), annex depth 2.6 m, vents (from aerials), basement of the north end.
**Weak, next to do:**
1. 34k over the 500k budget. `~/scratch/stone-row-a/prof.py morrill-hall` on forge2 prints triangles per source line. Cheapest cuts: `relief()` height, `modillion()`.
2. West wall: in reality the left two thirds are nearly black, the south part olive (photo 03). Only one flat tint per part so far.
3. Dressed stones between the light voussoirs are a little too pale and blue; they are the wall's own green-grey stone.
4. Bronze plaque has one line only. Door hardware, mat, card reader, notices, conduits and creeper on the east side are missing.
5. Coping of the main stair needs joints; treads in 2010 were worn brown stone on the west (photo 003), dark granite now.
6. About 65 small coplanar overlaps (4 m2), mostly at the inner corners of the cornice.
Best cameras: photos/03 (west, frontal), 01 (east, frontal), 09 (east door), 07 (south-west), quad 003, 006, 018, 043. `quad_photo.py cam morrill-hall <number>` gives the `--at` string, but correct its focal length first (see stimson-hall.md).
