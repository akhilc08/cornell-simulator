# Olin Library (art/heroes/olin-library.py)

State 22 Dec, 18:30: second version, full build with weathering, copied to the main machine. Rebuild: `tools/on2 tools/hero olin-library`, `tools/on2 tools/weather olin-library`, `tools/sync-heroes`.

**Numbers.** LOD0 about 326,000 triangles (limit 500,000), LOD1 12,900 (25,000), LOD2 1,800 (2,500). Lidar: median +0.02 m, typical error 0.05 m, overlap 0.886 (terrace, stair and overhang count against it).
Eave off: south side 2.9 (lidar) against 4.0, not explained. 111 places with coplanar overlap, 15.6 m2: roof caps at the four corners and floor bands inside the notches; nothing seen flickering.

**Measured** on my own straightened photographs from the darkroom's 2,074 cameras. Corners from two photographs agree to 1 to 3 cm. The list of counts and heights is at the top of the building file.

**Decisions**
- Year: the client's pictures (2019, 2021). So grey steel north door with notices (a bronze one came about 2022), old terrace with two rows of six concrete benches (redone by 2023).
- LOD1 has every slot as a real recess. At 160 m, the client's view, the quad sees LOD1, and slots drawn by the glass shader vanished there.
- Library rooms: the file writes the glass attribute `_ROOM` itself (own copy of `kit.export.write`, first function block). Drop it when the kit can do it.
- The reading counter and the things on it are opaque strips a few mm in front of the pane, because the glass shader paints its room over anything behind it. The opening is stated 2.69 m high so that the shader takes the stacks with strip lights, not the reading room, whose picture tears.

**Guessed.** South podium wall east of x 0 and its curtains; the south row of benches' exact place; fourth terrace lamp (seen in one photograph only); which windows have blinds; positions of rust and of the flood lights along the walls.

**Weak**
- Behind the plate glass the rooms are the shader's stock pictures: one per bay, too bright by day, furniture edges tear at a slant. The real one is a single dark, deep hall.
- Stone looks greener and darker than the photographs on the shaded north side in summer (tint already at its limit; the rest is light and weathering).
- Top-storey glass mirrors the sky; in photographs it is dark with yellow strip lights.
- Carved heads on the stair wall are simple. No litter bins, no hedges: those belong to props and sites.

## Fourth version, 22 to 23 Dec: NOT RELEASED, waits for the lead's word (takes in the third)
In the app is still the second version (18:29, hash 91a2d780). Numbers: LOD0 408,000, LOD1 20,100, LOD2 1,800. No lidar check since the second (massing unchanged). To release: `tools/on2 tools/hero olin-library`, `tools/on2 tools/weather olin-library`, copy.
- **Where the notes above are out of date:** terrace is the present one, the counter is real, slots are lit 1 in 30, the ground-floor rooms are real, top storey too.
- **Hall, lobby, terrace storey and top storey** are lit rooms (`see.room`) behind see-through sheets (`see.clear`). The two curtained east bays have a real curtain, lit from the room.
- **Piers and stair walls** (23 Dec): the kit's rock-faced sandstone at full brightness with `quarry.proud`, not modelled blocks: those had soft normals and were smooth pillows in full sun. Brightness to the slab about 0.68 to 0.72 (photo 0.68), red to blue relative to the slab 1.49 (1.58). Stones are a little smaller than the real ones.
- **West slab:** ends in a strip of asphalt sloping to the app's path, no step. A thin line of bare earth along the path's edge is the app's ground.
- **Guessed:** plan of the hall (interiors show what is there, not where), people, books, lobby depth, rails on the south walk, one lamp. South side of the podium: still no reference.
- **Weak:** at noon the strip lights in the hall are fainter than in the photograph (taken in low winter light). The few lit slots in the box are painted glass and stay near white.
