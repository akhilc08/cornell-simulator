"""S. T. Olin Chemistry Research Laboratory, 1967. Eight storeys of buff brick with full-height slits, two metal boxes and eight stacks on the roof.

Measured from lidar walls (to about 5 cm) and photographs (kit_ext/sciences_photo.py). x east, y north, z above 258.46. Storey 3.84.
  South front   8 slits west (first at x -23.6, 2.5 apart), centre 13.6 wide standing .33 proud with six big louvres, 6 slits east (2.55 apart).
                Bronze canopy at 9.4 from x -6.5 to 22.8, loading dock at 5.5 under it, double door with the name, three bronze doors, a louvre.
  North front   16 slits 2.54 apart. Both ends step back 1.63: there a wide three-pane window on each of seven floors.
  East end      blank but for one column of seven windows.  West: stair tower 10.85 wide, .., glazed link to Baker belongs to Baker's model.
  Top           concrete band 32.05 to 33.55; metal: long box to 37.75, end boxes to 42.45 flush with the walls, stair tower to 37.85; two rows of four stacks to 46.1.
Guessed: north-east windows (as north-west), east window size, roof services."""
from kit import *
from kit_ext import sciences as sc
from shapely.geometry import Polygon

INFO = dict(slug='olin-chemistry', rotation=2.28, name='Olin Chemistry Research Laboratory', osm=[116671008], year=1967, old=False, corner='se', eye='31.5,-61.6,4,-8,17,60', sun=[215, 38])
BRICK, CONC, METAL = ('brick_buff', (1., .93, .82)), ('concrete_precast', (.90, .84, .75)), ('enamel_panel', '#dbd9d0')
BRONZE, SP, ROOF = ('paint_smooth', '#37302b'), ('spandrel_glass', '#565c63'), ('roof_membrane', (.12, .125, .135))
TOPG, ST = 31.95, 3.84


def slit_(z0, z1=TOPG, w=.52):
    """Full-height slit: vision panes 2.0 high under dark glass, counted down from the top."""
    L = [z for k in range(9) for z in (TOPG - ST * k, TOPG - ST * k - 2.0)]; Y = sorted({z0, z1, *[z for z in L if z0 + .4 < z < z1 - .05]}); vis = lambda z: any(TOPG - ST * k - 2.0 - .01 < z < TOPG - ST * k for k in range(9)); mid = [(a + c) / 2 for a, c in zip(Y[:-1], Y[1:])]
    return sc.Grid([0, w], Y, mull=.09, hmull=.07, cap=.0, hcap=-.01, mat=BRONZE, recess=.13, solid=lambda i, j: None if vis(mid[j]) else SP, lit=.55)


def build(b):
    lod = b.lod; g = b.g; b.style(wall=BRICK, trim=CONC, roof=ROOF, frame=BRONZE, metal='aluminium', door=BRONZE)
    R = [(-25.3, -9.37), (-5.6, -9.37), (-5.6, -9.70), (8.0, -9.70), (8.0, -9.37), (23.23, -9.37), (23.23, 8.43), (19.4, 8.43), (19.4, 10.06), (-21.36, 10.06), (-21.36, 8.43), (-25.3, 8.43), (-25.3, 4.98), (-28.4, 4.98), (-28.4, -5.87), (-25.3, -5.87)]
    m = b.mass(R, top=33.55, name='main'); sw, sm, se = m[0], m[2], m[4]; n = m.at(0, 10.06); X = lambda w, x: (x - w.p0[0]) * (1 if w.d[0] > 0 else -1)
    s0 = slit_(6.1); sw.put(s0, [X(sw, -23.6 + 2.5 * k) for k in range(8)], 6.1); xe = [9.1 + 2.55 * k for k in range(6)]; se.put(slit_(9.75), [X(se, x) for x in xe], 9.75)
    n.put(slit_(1.75), [X(n, -20.0 + 2.54 * k) for k in range(16)], 1.75)
    lv = louvre(3.1, 2.05, step=.115, frame=('metal_dark', (.8, .75, .7)), recess=.1, fw=.05, sill=None); sm.put(lv, X(sm, -1.15), [10.3 + ST * k for k in range(6)])
    wide = sc.Grid([0, .95, 1.95, 2.9], [0, 1.85], mull=.07, mat=BRONZE, recess=.12, lit=.6, sill=None) if 0 else sc.Grid([0, .95, 1.95, 2.9], [0, 1.85], mull=.07, mat=BRONZE, recess=.12, lit=.6)
    for w, x in ((m.at(-23.4, 8.43), -23.42), (m.at(21.3, 8.43), 21.35)): w.put(wide, X(w, x), [7.05 + 3.82 * k for k in range(7)])
    e = m.at(23.23, 0); e.put(sc.Grid([0, .95, 1.9], [0, 1.7], mull=.07, mat=BRONZE, recess=.12, lit=.5), 1.0 + 9.37, [7.2 + 3.82 * k for k in range(7)])
    # under the canopy: door with the name over it, bronze doors, two short slits, louvres
    sm.put(entry(), X(sm, 6.35), 5.52); se.put(slit_(5.9, 8.68), [X(se, x) for x in xe[:2]], 5.9); bd = door(1.12, 3.1, style='flush', leaf_mat=BRONZE, over=99, recess=.1); se.put(bd, [X(se, x) for x in xe[2:5]], 5.52); se.put(louvre(.75, .7, frame=BRONZE, step=.1, sill=None), X(se, xe[5]), 7.9); se.put(louvre(1.6, .55, frame=('metal_dark', (.6, .6, .6)), step=.09, sill=None), X(se, 21.6), 4.6)
    zc = 32.05; m.band('flat', zc, h=1.5, out=.03, mat=CONC, over=True)
    if lod == 0:   # joints of the band, flashing
        for w in m.walls:
            for u in np.arange(1.25, w.L - .4, 2.5): g.box(u - .008, u + .008, zc, 33.55, .02, .034, ('metal_dark', (1, .95, .9)), F=w.F, bevel=0, skip='bud')
    m.roof('flat', parapet=.65, mat=ROOF, cope=('aluminium', '#c9cac6'), cope_h=.05, t=.3, inner=CONC); g.sweep(m.R, [(.03, 0), (.075, 0), (.075, .09), (.0, .09)], ('aluminium', '#dcdcd6'), z=33.5, closed=True) if lod < 2 else None
    for w in m.walls: sc.flecks(b, w, 4.4, v0=b.ground(*w.xy(w.L / 2, .3)) + .1, v1=zc)
    top(b, lod); canopy_(b, sm, lod); dock(b, lod)
    if lod < 2: w = m.at(-28.4, 0); w.downpipe(1.0, 33.0, mat='aluminium')


class entry(openings.Opening):
    """Recessed double door, dark panel above with the building's name."""
    w, h = 2.4, 3.18; margin = .02
    def cuts(s, lod): return [Cut(rect(-1.2, 0, 1.2, 3.18), .28, 0)]
    def draw(s, g, lod):
        z = -.28 if lod < 2 else 0; tan_ = ('paint_smooth', '#8d7d63'); g.plate(rect(-1.2, 2.5, 1.2, 3.18), z - .05, z + .02, BRONZE, bevel=.004); g.plate(rect(-1.2, 0, .02, 2.5), z - .05, z, BRONZE, bevel=.004); g.plate(rect(.02, 0, 1.2, 2.5), z - .05, z, tan_, bevel=.004)
        if lod: return
        for x0, x1 in ((-1.12, -.03), (.05, 1.13)): g.plate(poly(rect(x0, .03, x1, 2.42)).difference(poly(rect(x0 + .06, .09, x1 - .06, 2.36))), z, z + .012, BRONZE, bevel=.002)
        for x in (-.14,): g.tube([(x, .95, z), (x, .95, z + .07), (x, 1.3, z + .07), (x, 1.3, z)], .013, sc.STEEL, n=6)
        for i, t in enumerate(('Olin Chemistry Research Wing', '162 Sciences Drive')):
            for P in parts.glyphs(t, .11, 'sans', .05)[0]: g.plate(shapely.affinity.translate(P, 0, 2.92 - .2 * i), z + .02, z + .026, ('paint_smooth', '#e9e6dc'), bevel=0)


def top(b, lod):
    g = b.g; cap = ('aluminium', '#dcdcd6'); D = ('metal_dark', (1, 1, 1))
    def box_(R, z0, z1, us, vs, name):
        q = b.mass(R, top=z1, bottom=z0, wall=METAL if lod else D, name=name)
        for w in q.walls: sc.skin(b, w, us(w), vs, METAL, out=.025, gap=.012, tint=.012)
        q.roof('flat', parapet=.12, mat=ROOF, cope=cap, cope_h=.05, t=.18, inner=METAL); return q
    lines_ = lambda w: np.arange(.9, w.L, 2.35)
    p = box_(rect(-18.45, -7.03, 16.36, 7.04), 32.7, 37.75, lambda w: np.arange(1.15, w.L, 2.4), [36.9], 'penthouse'); p['S'].put(louvre(.42, 1.7, frame=METAL, step=.1, sill=None, recess=.06), [2.05, 4.45, 29.45, 31.95], 34.5)
    e = box_(rect(16.36, -9.40, 23.26, 8.46), 33.5, 42.45, lines_, [36.45, 39.35, 41.95], 'boxeast'); w = box_(rect(-25.33, -9.40, -18.45, 8.46), 33.5, 42.45, lines_, [36.45, 39.35, 41.95], 'boxwest'); w['E'].put(louvre(3.6, .75, frame=METAL, step=.1, sill=None, recess=.06), 5.2, 38.6)
    box_(rect(-28.43, -5.90, -25.2, 5.01), 33.5, 37.85, lines_, [36.45], 'stairtop'); C = ('paint_smooth', '#cdc7b9')
    for x, Y in ((19.45, (5.9, 1.9, -2.1, -6.1)), (-20.9, (5.5, 1.5, -2.5, -6.5))):
        for i, y in enumerate(Y):
            sc.stack(b, x, y, 42.4, .72, 3.65, C, 'cone')
            if x < 0 and i == 1 and lod == 0:   # caged ladder on one of them
                for dy in (-.2, .2): g.tube([(x + .82, y + dy, 42.5), (x + .82, y + dy, 46.4)], .02, 'iron_black', n=5)
                for z in np.arange(42.8, 46.3, .32): g.tube([(x + .82, y - .2, z), (x + .82, y + .2, z)], .012, 'iron_black', n=4)
                for z in np.arange(43.6, 46.5, .7): g.tube([(x + .8 + .42 * math.sin(a), y + .38 * math.cos(a), z) for a in np.linspace(-.1, math.pi + .1, 9)], .014, 'iron_black', n=4)
    for x, y, r, h in ((1.4, 1.5, .5, .8), (-1.6, 2.1, .7, .9), (-8.1, 2.5, .5, .7), (9.0, 2.6, .45, .7)): g.lathe([(r * .7, 37.6), (r * .7, 37.6 + h * .5), (r, 37.6 + h * .55), (r, 37.6 + h * .8), (r * .4, 37.6 + h), (0, 37.6 + h)], ('paint_smooth', '#d9dbd9'), Frame((x, y, 0)), seg_=[16, 8, 5][lod], bevel=0)
    g.box(-17.5, 11, 2.2, 2.75, 37.6, 38.1, sc.STEEL, skip='d'); g.box(11, 15.9, -2.2, 1.0, 37.6, 38.5, METAL, skip='d')
    if lod == 0:
        for x, y in ((-24.9, -8.9), (22.9, -8.9), (-18.8, 8.1), (16.8, 8.1)): g.tube([(x, y, 42.5), (x, y, 43.6)], .008, 'copper_brown', n=4)


def canopy_(b, w, lod):
    g = b.g; x0, x1, y0, y1 = -6.5, 22.75, -11.55, -9.3; g.box(x0, x1, y0, y1, 8.72, 9.42, BRONZE, skip='b', bevel=.01); g.box(x0 - .03, x1 + .03, y0 - .03, y1, 9.40, 9.47, ('copper_patina', (.8, .85, .85)), skip='b')
    if lod == 0: g.box(x0 + .1, x1 - .1, y0 + .1, y1, 8.70, 8.73, ('stucco', '#8f8a7e'), skip='ub'); [g.lathe([(0, -.03), (.13, -.03), (.13, .02)], ('paint_smooth', '#f4ecd2'), Frame((x, -10.6, 8.7)), seg_=12, bevel=0) for x in (-2, 3.5, 9, 14.5, 20)]
    [b.lamp(x, -10.6, 8.6, .8) for x in (-2, 3.5, 9, 14.5, 20)]


def dock(b, lod):
    g = b.g; C = ('concrete_smooth', (.86, .82, .74)); Z = 5.52
    for x0, x1, y0 in ((-3.9, 7.35, -13.8), (7.35, 18.3, -12.15)): lo = min(b.ground(x, y0 - .4) for x in (x0, x1)) - .5; g.box(x0, x1, y0, -9.3, lo, Z, C, skip='db', bevel=.025, w=.6); b.walk(rect(x0, y0, x1, -9.4), Z, 'concrete')
    g.box(4.15, 6.75, -13.95, -12.0, Z - .02, Z + .02, ('paint_smooth', '#b8931f')); g.box(4.2, 6.7, -13.98, -13.78, 4.98, Z - .02, ('paint_smooth', '#a07c1a'), bevel=.02); [g.box(x - .14, x + .14, -14.0, -13.78, 4.75, 5.2, ('metal_dark', (.5, .5, .5)), bevel=.02) for x in (3.8, 7.05)]
    if lod < 2:
        P = ('metal_dark', (1, .9, .8)); b.railing([(7.6, -12.05, Z), (14.9, -12.05, Z)], h=1.05, step=0, rails=(.52,), post=1.8, mat=P); b.railing([(-3.8, -13.7, Z), (-1.6, -13.7, Z)], h=1.05, step=0, rails=(.52,), post=1.1, mat=P); gz = b.ground(-5.4, -11.5); n = max(2, round((Z - gz) / .17)); b.steps(Frame((-3.9, -11.4, Z), (0, -1, 0), (1, 0, 0)), 1.4, n, (Z - gz) / n, .29, C); b.railing([(-3.9, -12.05, Z), (-3.9 - .29 * n, -12.05, gz)], h=1.0, step=0, rails=(.5,), post=1.2, mat=P)
