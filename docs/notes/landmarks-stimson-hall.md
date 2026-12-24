# Stimson Hall (stimson)

`art/heroes/stimson-hall.py`, no shared file. Rebuild: `tools/on2 tools/hero stimson-hall`, then `tools/on2 tools/weather stimson-hall`.

**Measured.** North front on the exact cameras 2883, 2907 and 4054 laid on the true wall planes (recess y 11.84, ends y 12.76), checked against lidar ledges.
Corrects `quad/stimson-hall.md`: ground-floor sills 2.13 (not 1.83), heads 4.65, water table 1.10 to 1.43 (not 0.9 to 1.1), main windows 6.21 to 9.07,
attic 11.62 to 12.77, end bays 2.68 (not 2.8) centred on +-17.5. `facade_n.jpg` reads ledges up to 0.3 m too high because it drapes them on the wall.
Porch 2.15 deep, floor +0.22. Step walls: front at y 18.0, x 2.0 to 4.9 either side, top 0.73; landing -0.15 (lidar -0.15 to -0.3), three round steps round (0, 18).

**How it is made.** Every rock-faced block is its own geometry on the jointless `sandstone_buff_rock` (`pitched`, laid by `coursed`), rows set by sills and lintels,
stones 0.7 to 2 m long, UV stretched along the bed. Upper floors are dressed blocks. LOD1 and LOD2 use the rock-face texture at scale (.45, .6), and smooth sheets above.
Roof is one envelope of four solids cut at 16.1 into a purple lower and a raised grey-green upper slate.

**Seen in pictures:** north front, west side (q005), south ends, middle projection, east court side (photos/04, 2012 flight), roof, chimneys, vents.
**Inferred:** ground floor and base of the east side between the pipes, west wing's court side, north wall of the court, the wall behind the stair head,
exact widths on the west side (projective fit, about 0.15 m), small services on the back.

**Weak**
- Contrast is above the photograph (`tools/detail` on camera 2883, 1.0 = equal): whole front 1.40 to 1.86, one bay 1.55 to 1.92; target 0.8 to 1.3. The photograph is hazy, but the
  ground floor is also really too dark and olive: `sandstone_buff_rock` is already at tint 1.0. A lighter, greyer version of that texture would fix it.
- Tried and dropped: smooth stone with carved ledges (soft pillows, then two kinds of stone side by side). Rough surface on flat pitched blocks is what works.
- Porch vault too red, the hood and plinths a little too green, a few dark notches where a facet folds under a lintel; white specks along window heads in snow.
- No lamp in the porch: the runtime's lamp ball covers the three real globes (see kit-log.md). It stays dark at dusk.
- The 2025 creeper and the bare 2010 vines are not modelled. Clipped yews, glass pyramids and benches belong to the sites crew.
- 97 coplanar places (10 m2), mostly stone edges meeting the wall behind them. LOD0 is 429k triangles, 5.4 MB; nothing lies between it and LOD1 (7k).
