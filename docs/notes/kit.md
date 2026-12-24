# The landmark kit

**KIT READY** (22 Dec, 12:40). `tools/hero` works end to end. Every part below has been built and looked at. News and bug reports: `docs/notes/kit-log.md`. I test in a separate copy and publish only what still builds every file in `art/heroes`.

## One building = one Python file, `art/heroes/<slug>.py`

Pure Python (numpy, shapely), no Blender. Metres. **x = the building's own east, y = its north, z = height above the datum** (ground at the footprint centre). The footprint's rotation is taken out for you and put back at export, so walls lie on the axes. Add `rotation=0` to INFO to work in campus axes.

```python
from kit import *
INFO = dict(slug='morrill-hall', name='Morrill Hall', osm=[155290563], year=1868, old=True, landmark=True)   # landmark: 150k triangles, else 60k

def build(b):
    b.style(wall='llenroc_rockface', trim='sandstone_buff_smooth', roof='slate_grey', frame=('paint_smooth', '#e9e4d6'))
    m = b.mass(b.footprint(), top=13.2)                 # walls on every edge, foot goes below ground by itself
    win = sash(1.15, 2.5, head='segmental', lights=(2, 2), surround='arch')
    for side in 'WE': w = m[side]; w.put(win, w.bays(9), [1.3, 5.2, 9.0])     # every bay, three storeys
    m['W'].put(door(1.8, 3.1, head='round', surround='arch'), m['W'].L / 2, .4); m['W'].steps(m['W'].L / 2, .4, 2.6)
    m.band('plinth', 1.0); m.band('string', 4.9); m.cornice('bracket')        # cornice before roof
    r = m.roof('mansard', rise=4.2, run=1.6); r.dormers('W', sash(.9, 1.6, head='segmental'), n=9)
    b.chimney(3, 12, 1.2, .8, top=21, on=r)
```

## Seeing it

- `tools/dossier <slug>`: measured plan, sections, footprint, eaves and ridge heights (docs/notes/refs.md). Do this first.
- `tools/hero <slug>`: LOD0 to 2, triangles, warnings with the line of your file, six views, lidar comparison (`check.png`), manifest. On the second machine: `tools/on2 tools/hero <slug>`.
- `--quick` one view, no check. `--at x,y,z,tx,ty,tz[,fov]` your own camera in local metres, repeat for more. `--small` or `--big`. `--sun az,alt`. `--lod 1`. `--eye x,y,tx,ty,tz`. `--remove` takes it out of the manifest.

## Walls and masses

`m = b.mass(ring, top, bottom=None, wall=, tint=, smooth=False)`; `m['W']` longest wall facing west, `m['W2']` second from the left seen from outside, `m[3]` by edge, `m.at(x, y)` nearest. `m.hide('N')` for walls inside another mass. `m.cap(z)` flat lid.
`w.put(opening, u, v)`: bottom centre, u from the left, v = z; lists give every combination. `w.bays(n, left, right)`, `w.L`, `w.F` (frame: x right, y up, z out), `w.xy(u, out)`, `w.hole(ring, depth)`, `w.band(...)`, `w.pilaster(u)`, `w.buttress(u, width, stages=((top, depth), ...))`, `w.bay(u, width, depth, kind='canted|square|bow', corbel=)` returns a mass, `w.arcade(us, span, spring)`, `w.steps(u, v, width)`, `w.downpipe(u, top)`, `w.text('NAME', u, v, h)`.
`m.band(profile, v, h=, out=)`: flat plinth string belt drip torus cavetto ovolo bead watertable coping bold, or your own points. `m.cornice(kind, h=, out=)`: classical dentil modillion bracket corbel block gutter eaves.

## Openings

`sash casement fixed lancet round_arch slit louvre blind` and `door` take (w, h) and: `head` flat round segmental pointed tudor basket circle, `rise`, `lights`, `recess`, `surround` (one or several of lintel arch jack brickarch quoins stone architrave hood cornice pediment ring), `sill`, `trim`, `reveal`, `rough` (rock-faced stones, 0.03), `key` (keystone), `arch_d`, `sw` (width of the surround), `frame`, `frost`, `lit`, `splay`.
`traceried(w, h, n=3, style='geometric|perpendicular|intersecting|plain')`, `mullioned(w, h, n=3, transom=(1.4,), light_head='tudor')`, `Rose(d, petals, rings)`, `curtain(w, h, cols, rows=[...], solid=(0,))`, `ribbon(w, h, module)`. Doors: `style` panel glazed plank metal flush, `leaves`, `over` (height of the fanlight).

## Roofs

`m.roof(kind, pitch)`: gable hip shed flat mansard gambrel cone spire bell dome. `gables=['N', 'S2']`, `ridge='x'`, `overhang`, `verge`, `parapet=.4` (coped gable, `apex='cross'`), `eave='open|gutter|none'`, `pitch={'S': 40, 'else': 55}`. Roofs that cross cut each other. Flat: `parapet=.9` is measured down from the wall top.
`r.dormers(side, win, n= or at=[...], kind='gable|hip|shed|flat|round|wall')`, `r.skylight(side, u, v)`, `b.chimney(x, y, w, d, top, on=r, cap='stone|corbel|pots|flat')`, `b.plant(x, y, on=r)`, `r.z(x, y)`.

## Parts

`b.column(x, y, z, h, d, order)` tuscan doric ionic corinthian romanesque cushion; `b.entablature(path, z, h, order)`, `b.pediment(F, w)`, `b.steps`, `b.balustrade(path, z)`, `b.railing(path3d)`, `b.battlements(ring, z)`, `b.pinnacle`, `b.finial(kind, F)` cross ball spike fleur urn block, `b.vault`, `b.clock(F, r)`, `b.flagpole`, `b.letters(F, text, h, font=)` serif bold text sans grotesk uncial gothic, `cut=True` carved into a panel.
Own shapes: `b.box b.prism b.plate b.sweep b.lathe b.tube b.skin b.ball b.face` (all take `F=Frame(...)`), and `p = b.part()` drawn once, `b.place(p, x, y, z, turn)` many times. `b.lod` is 0, 1 or 2: leave small things out at 1 and 2.
`b.lamp(x, y, z)` glows at dusk, `b.walk(ring, z)` lets people stand there, `b.solid(ring, z0, z1)` blocks them.

## Kept for you

Real recesses, bevels on exposed edges, courses that turn corners, bands that stop at doors, weathering under sills and copings and at the ground, hidden faces removed, two lighter levels from the same calls.

## Formats

GLB per DESIGN.md plus `_LIGHTS` and `_FRAME` on glass (docs/notes/materials.md). `gen/heroes/manifest.json`: `{version, heroes: {slug: {name, osm, pos, box, colliders, walks, clocks, lamps, lods: [{file, tris, kb}], hash}}}`, positions in campus metres; `box`, `clocks` and `lamps` relative to `pos`. A building listed there is hidden in the automatic campus.
