# Tjaden Hall (tjaden)

`art/heroes/tjaden-hall.py` (study at the top) on `art/kit_ext/tjaden.py` (shared parts, use them). Rebuild: `tools/on2 tools/hero tjaden-hall`.

## Measured
- Turned 2.35 degrees. Sizes from about 30 straightened March 2010 photographs; depths and heights by crossing sight lines from two to six standpoints, usually within 2 to 5 cm. Roofs from the 2020 lidar.
- Red Medina **sandstone**, not brick as the first brief said.
- West end: only from photographs 06 and 09 with cameras fitted here, about 0.1 to 0.2 m.

## How it is made
- LOD0: every wall stone, base block, quoin, arch stone and slate is its own piece. The kit wall behind is mortar (`stucco`, tinted). LOD1 and LOD2 use plain textured walls.
- `keep_mortar()` wraps `export.visible` at run time, because the exporter culled mortar between proud stones (black holes). Kit owner: an option for this would be better.
- Stone colours are `sandstone_buff_rock` with strong tints (`STONES`), well outside the 0.8 to 1.15 that materials.md advises: `sandstone_red_rockface` was too orange and too light beside the photographs.

## Guessed
- **All of the north side's walls**: windows, porch, pipes, meter. Only its roof lights, chimney and outline come from aerials and lidar.
- Portraits: only Franklin, Dalton and Berzelius could be read. The others are unnamed heads, not likenesses.
- Slates, stones and blinds follow the photographs in size, colour and share, not one by one.
- Hidden parts of the east wall behind trees, plant on the roof, notices on the door ("CONCERT" is invented).

## Weak
- Buff trim and quoins are paler and yellower than the real, sooty ones in full sun.
- Wall stones are flatter and squarer than real pitched faces, most of all above the ground floor and on the east, west and north.
- No plant in the window, no creeper, no rust or green under the balcony. Weathering job has not run on it.
- LOD1 lacks the figures of the lattice heads and medallions. Change of level not checked in motion.
- About 10 m2 of surfaces still share planes, mostly small pieces at joints; not checked for flicker in motion.
- `tools/hero` gives footprint overlap 0.83. The outline in measure.json is automatic and dented; I trusted walls fitted to photo points instead.

## For others
- **trees**: three small evergreens with big leaves stand against the south front in the app. The 2010 photographs show none there.
- **archshader**: `blind=.01` still shows white panels beside the glass; many windows look whiter than in the photographs.
