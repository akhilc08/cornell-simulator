# The detail standard

Binding for everyone, from the client, 22 Dec, 12:35: they looked at the first pictures and said they are **not nearly detailed enough**. Measured with `tools/detail` on Bailey Hall: our plain brick and stone carries about half the contrast of the photograph at every size below a metre. This page overrides lower numbers written anywhere else.

## The test: stand at three distances
Take the render and a photograph of the same thing at the same crop. At **25 m** (a whole front), **8 m** (one bay, one tree, one bench) and **2 m** (what a hand could touch).
- Nothing bigger than 5 cm that the photograph shows from 8 m may be missing. Nothing bigger than 1 cm at 2 m beside a main door, a path or a statue.
- No even, featureless patch larger than a door at 25 m, or larger than a hand at 2 m, unless the photograph has it too.
- `tools/detail render.jpg photo.jpg --a x,y,w,h --b x,y,w,h` on matching crops: 0.8 to 1.3 in every band at 25 m and at 8 m. It is a guide for the eye: reach it with real things, never with noise.
Every report states these numbers and shows the 8 m and 2 m pictures.

## Buildings
**New budgets.** LOD0 (shown within about 60 m): up to 500,000 triangles for an icon (`landmark=True`), 200,000 for the rest. LOD1 25,000, LOD2 2,500. Spend them where people stand: ground floor, entrances, window surrounds, corners, cornices. Not evenly.
- **Stones are single stones.** Copings, sills, string courses, steps, plinths and cornices are laid in lengths of 0.6 to 1.8 m with 4 to 8 mm joints, each piece off by 1 to 3 mm and a hair of rotation, so highlights break. Voussoirs, keystones and quoins stand proud one by one. Rock-faced walls bulge 2 to 6 cm: at corners, jambs and the bottom two metres that is geometry, elsewhere the shader's relief.
- **Mouldings have their full profile**: count the members in the photograph (fillet, ovolo, cavetto, dentils, modillions). Capitals, corbels, crockets, bosses, carved panels and lettering are carved, not suggested.
- **No two windows are the same.** Blinds at different heights, a sash open, curtains, a fan or an air conditioner where photographs show one, stickers on doors. Frames have sash, stile, putty line and sill nosing.
- **Doors** have panels with mouldings, hinges, handles or push bars, closers, kick plates, thresholds, a mat, a card reader, a notice.
- **What model makers forget:** gutters with brackets, downpipes with heads and shoes, vents, louvres, conduits, lightning rods, wall lamps, cameras, fire-department connections, alarm bells, hose bibs, meters, roof hatches, plant, snow guards, ridge tiles, flashings, chimney pots, aerials, gratings over area wells.
- **Repairs and age:** patched brick in a slightly different red, repointed strips, a replaced slate, a cracked step, an iron stain, a bricked-up opening. Streaks start at sill ends, scuppers and ledges. The foot of the wall is darker and greener on the north side.
- **The join with the ground:** drip strip, planting, ivy, gravel, a worn edge, never a clean line of wall meeting lawn.
Ready-made parts for much of this are coming in `art/kit_ext/fine/` (see `docs/notes/fine-parts.md` once it exists) and per-building stains in `docs/notes/weathering.md`. Do not wait for them.

## Ground
At 2 m: aggregate in the concrete, hairline cracks with grass in them, tar repairs, gum, joints with moss, drain grates, manholes, tactile strips, worn turf where people cut the corner, single leaves with a shadow. Paving is laid stone by stone. Path edges are crumbled and overgrown, never a jagged grid step and never a perfect curve.

## Plants
At 2 m a trunk has ridged bark with depth, lichen, a root flare that meets the grass; leaves have veins, bites and different ages. At 25 m sky shows through the crown and branches are visible inside it. No two neighbours alike. Grass is blades, clover, dead stalks and clippings.

## Everything else
Lamps have glass, bolts and a door in the base. Benches have slats, screws and wear. Signs can be read. Cars have door gaps, wipers, tyres with tread, dirt along the sills. Water shows its bed at the edge, foam lines and floating leaves. People have folds, laces, straps.

## Order of work
Right shape first, as before. Then this list, most visible place first. If time runs short, finish fewer things to this standard and say which ones are not there yet.
