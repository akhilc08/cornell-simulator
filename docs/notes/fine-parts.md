# Fine parts

**READY: version 1, 22 Dec 13:20.** `art/kit_ext/fine/`: the small things that make a building real, on top of the kit. Pictures of everything: `docs/notes/fine-parts/{doors,windows,services,roof,steps}.jpg`. News at the end. Names and arguments below stay as they are.

## One line
```python
from kit_ext import fine          # at the top of art/heroes/<slug>.py
def build(b):
    ...                           # your building as before
    fine.finish(b)                # last line
```
It reads your walls, openings, bands, roofs and everything you drew, and adds: joints (every long run of a jointless stone material, `sweep`, `box`, `prism` or `plate`, is laid again in single stones of about 1.15 m, chipped near the ground), real leaves and hardware in your doors, putty, sub-sills, stone sills and variety in your sash windows, downpipes with heads and shoes, snow guards, flashings, lightning rods, soil pipes, fans, vents, taps, meters, a fire connection and bell, lamps, card readers, cameras. Never over an opening, a band or something you drew. LOD1 and LOD2 stay light by themselves. Costs about 40 to 80k triangles.

| Option | Meaning |
|---|---|
| `front='S'` | side of the main door (a letter or a wall; found by itself otherwise). No pipes or meters there |
| `stones doors windows rain roof services lamps` | `=False` switches a part off. **You counted the real ones in photographs? Switch that part off and place them yourself** |
| `wear=.35 length=1.15` | chips and worn edges 0..1, usual stone length |
| `storm=0 ac=.03 open_=.05 screen=0` | share of windows with a storm frame, an air conditioner, a raised sash, a screen |
| `guards='pad'` | snow guards `pad loop rail` or `False` |
| `name='Bailey Hall'` | small sign beside the main door |
| `keep=('hall.py:118',)` | runs drawn on that line stay in one piece |
| `tell=True` | prints what was put where |

## By hand
Wall parts take `(wall, u, v)` like `wall.put`. Doors and windows go on the wall with `wall.put(...)` and take every kit argument too (`surround=`, `recess=`, `frame=`, ...).

- **Doors** `fine.door(w, h, style=, leaves=)`: `glazed` (`lights=(across, up)` per leaf), `panel` (`stack=` `'4' '6' '2' '3' '8' '5' 'half' 'half9' 'half6'`, or your own from the bottom: `[('p', share, columns), ('g', share, across, up)]`), `steel` (`lite=` none narrow half full), `storefront`, `plank`. `pull=` bar tube lever thumb knob ring plate push None. `over=` transom height, `leaf_mat= metal= hinges= swing='in' closer= kick= mat= saddle= threshold= stile= rail= bar= panel_kind='raised|flat|bolection' notice=['hours','smoke','pull','push','exit','poster','alarm']`.
- **Windows** `fine.sash casement fixed`, plus `open=.4 storm=True screen=True ac=True guard=True blind=.5 subsill=False`. `fine.better(kit_window, open=.3)` upgrades one. Behind glass nothing can be seen but the shader's room, so blinds are a number.
- **Stone** `fine.lay(g, path, prof, mat, z=, closed=, F=, length=, joint=, wear=, at=[your joints])`: same arguments as `g.sweep`. `fine.steps(b, F, width, n, rise, run, mat, stone=1.5, kind='round|nosed|square', wear=, landing=, cheek=)`: same as `b.steps`. `fine.cheek_wall`.
- **Rails and foot of the wall** `fine.handrail(b, path3d, kind='steel|pipe|iron|square', pickets=)`, `fine.wallrail(w, (u0, v0), (u1, v1))`, `fine.well(w, u, W, out, kind='grate|rail')`, `fine.grating`, `fine.scraper(b, x, y)`.
- **Services** `fine.vent(w, u, v, 'brick|grille|hood|round|crawl')`, `louvre(w, u, v, W, H)`, `conduit(w, [(u, v), ...])`, `jbox`, `meter(w, u, v, 'electric|gas')`, `tap(w, u)`, `fdc(w, u)`, `bell(w, u)`, `knox`, `lamp(w, u, v, 'lantern|globe|pack|cylinder|jar|goose|bulkhead')` (lights up at dusk), `camera(w, u, v, 'dome|bullet')`, `reader(w, u, v, button=)`, `cable` (rod to ground), `plaque(w, u, v, lines, kind='bronze|stone|sign|room|enamel')`.
- **Rainwater** `fine.gutter(b, path, z, 'ogee|halfround|box')`, `fine.downpipe(w, u, top, kind='round|square', hopper=, inlet=, foot='shoe|boot|ground', jogs=[(v, out)])`, `fine.scupper(w, u, v)`.
- **Roof** (call them any time, they wait for the finished roof) `snow_guards(b, r, ['S'], 'pad|loop|rail')`, `ridge_tiles(b, r, 'roll|crest|saddle')`, `flashing(b, r, ring)`, `lightning(b, r)`, `rod`, `pot(b, x, y, z, kind='plain|tall|louvre|square|cap')`, `fan(b, x, y, on=r, kind='mushroom|upblast|goose|turbine|stack|exhaust')`, `ahu`, `hatch`, `aerial(kind='mast|dish|whip')`, `ladder(b, F, h, cage=)`, `roof_rail(b, path3d)`.

## Look
`tools/on2 tools/forge run '$GEO art/kit_ext/fine/look.py catalogue.py --only doors'` builds a board of the catalogue. `look.py <your file.py> --at x,y,z,tx,ty,tz,fov,name` photographs any building file without touching the manifest.

## News
- 13:20 version 1. Tried on Bailey, White, Sibley, Olin Library, Rand, Baker Lab, Day Hall and the kit's test house. **Coming next:** carved work (Ionic and Corinthian capitals, egg and dart, modillions, crockets, bosses, shields, grotesques), rock-faced corners and jambs as geometry from the real stone layout, V-cut letters. Ask for anything in kit-log.md, begin the line with `fine:`.
