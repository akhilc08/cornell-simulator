"""Myron Taylor Hall, 1932, Jackson, Robertson & Adams, Collegiate Gothic law school. With the Foster addition (1989, Shepley Bulfinch) and Hughes Hall (1963, Eggers & Higgins).

Frame turned 2.15 degrees (roof planes). Heights and walls from lidar (0.1 m), openings from photographs with recovered cameras and from the 2007 and 2012 flights, which lean enough to show east and west walls.
  Library      reading room north side: 8 tall windows (3 lights, 5 tiers, flat arches) 3.83 m apart, 8 square ones of 3 lights under them. Gables: great window of 6 lights, medallion. Two chimneys.
               North cross gable: 3 lights in two stages with a carved panel between, slit, small Tudor door on the upper lawn.
  Tower        11.7 x 10.7 m, walls to +37.2, stair turret on the north-east corner +39.3. East and west: archway you can walk through, carved spandrels, 4 arched lights and a shield,
               corbel table, 4 floors of 2 pairs, slits, 2 bowed balconies, 2 belfry arches, small battlements. North and south: 2 windows a floor, belfry arches with stone grilles. 2 piers a side.
  Links        2 arches, slit, 4 single lights, 4 carved panels in the parapet, each side of the tower.
  West range   court side: 5 round-headed windows with carved heads, 3 square ones, 4 wall gables with 3 lights. Car park side: 9 bays in 2 rows, 4 wall gables. Round bay with a metal roof at its south end.
  Foster       ranges on all four sides of flat roofs with 3 glass ridges; entrance tower on College Avenue (4 floors of pairs, 2 belfry openings, portal with 4 lights and an inscription).
  Hughes Hall  bar with two wings; loggia of 8 bays on stone piers towards the court, 4 dormers, 4 pairs of steel windows over it.
  Court        sunken lawn +1.9, wall with groups of 5 small arches, two flights of steps between piers with obelisks, 6 steps up to the archway.
Guessed: cellar windows of the library, south walls of Foster and Hughes, the lower rows on College Avenue behind the shrubs, the west gable of the library below +11."""
from kit import *
from kit.parts import plan
from kit_ext import gothic as go

INFO = dict(slug='myron-taylor-hall', name='Myron Taylor Hall', osm=[400067752, 400067753], year=1932, old=True, landmark=True, rotation=2.15, corner='ne', eye='46,36,-2,32,17,64', sun=[120, 40])
V0 = -12.0; LIME = ('limestone_smooth', (.93, .87, .76)); SLATE = ('slate_mixed', (1.12, 1.06, 1.14)); PAVE = ('bluestone_smooth', (.95, .98, .98)); DARK_ST = ('paint_smooth', '#33363a'); SOF = ('wood_weathered', (.42, .36, .32)); RUB = ('bluestone_smooth', (1.15, 1.0, .82))
YT = 32.43; XT = -7.11                                    # middle of the tower
TX0, TX1, TY0, TY1 = -12.94, -1.28, 27.1, 37.76


def build(b):
    b.style(wall=('llenroc_ashlar', (1.0, .92, .78)), trim=LIME, roof=SLATE, frame=DARK_ST, metal='lead', iron='iron_black', door=('wood_door', (.75, .58, .46)), gutter=('lead', (.8, .82, .85)))
    library(b); links(b); tower(b); west_range(b); foster(b); hughes(b); court(b)


def one(h, w=.62, **k): return go.mull(w, h, 1, **dict(dict(light_head='flat', tooth=(.17, .12, .4)), **k))
def pair(w, h, tr=(), **k): return go.mull(w, h, 2, tr, **dict(dict(light_head='flat', tooth=(.2, .12, .4)), **k))
def steel(w, h, cols=2, rows=4): return casement(w, h, cols, lights=(2 if w / cols < .8 else 3, rows), recess=.17, bar=.014, fw=.04, frame=DARK_ST, sill=LIME, sill_h=.12, sill_out=.04, surround='jack', trim=RUB, arch_d=.2)


def coped_roof(b, m, ring, pitch, z, ends, axis, rise=.35, **k):
    """Gable roof on a ring of its own; ends: walls of m that stand up as coped gables."""
    x0, y0, x1, y1 = bbox(ring); t = math.tan(rad(pitch)); half = ((y1 - y0) if axis == 'x' else (x1 - x0)) / 2; r = go.hat(b, m, ring, pitch, z, (1, 3) if axis == 'x' else (0, 2), **dict(dict(overhang=.4, eave='thin', gutter=True, soffit=SOF), **k))
    for w in ends: w.top = go.slope(w.L, w.L / 2, z + half * t + rise, z + .6, t); go.coped(b, w, w.top, t=.42, kneel=(.12, .12), h=.13, out=.05)
    return r


# ------------------------------------------------------------------ library range
def library(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1, ze = -12.25, 41.92, 4.3, 20.0, 19.06; m = b.mass(rect(x0, y0, x1, y1), ze, v0=V0, name='library'); N, S, E, W = (m[k] for k in 'NSEW'); u = lambda x: x1 - x; v = lambda x: x - x0; c = (y1 - y0) / 2
    coped_roof(b, m, rect(x0 + .3, y0, x1 - .3, y1), 48.1, ze, (E, W), 'x')
    tall = go.Great(2.0, 7.6, 'segmental', .42, splay=.14, depth=.24, groups=(3,), tiers=[(.16, 1.46, 'tudor'), (1.6, 3.2, 'flat'), (3.34, 4.85, 'flat'), (5.0, 6.42, 'flat'), (6.56, 7.5, 'flat')], top=None, slope=.12, thin=.1, bw=.15, tooth=.0, course=.55, hood=False, orders=1); xs = [25.9 - 3.83 * k for k in range(8)]
    N.put(tall, [u(x) for x in xs], 9.9); N.put(go.mull(1.96, 2.0, 3, light_head='tudor', label=True), [u(x) for x in xs], 6.6); N.put(casement(1.7, .95, 3, lights=(2, 2), recess=.2, frame=DARK_ST, surround='jack', trim=RUB, arch_d=.2, sill=LIME), [u(x) for x in xs], 3.4); S.put(go.mull(1.96, 2.0, 3, light_head='flat'), [v(x) for x in xs], 15.75)
    for x in (20.15, 8.66, -2.9): N.downpipe(u(x), 18.6, mat='lead', r=.06)
    N.band('string', 5.4, h=.18, out=.06)
    big = go.Great(4.9, 7.35, rise=1.35, splay=.3, depth=.42, groups=(3, 3), tiers=[(.3, 1.6, 'flat'), (1.72, 3.05, 'tudor'), (3.75, 5.0, 'flat'), (5.1, 6.0, 'tudor')], top='net', y_top=6.05, dy=.42, slope=.25, thin=.1, thick=.2, bw=.2, tooth=.22, course=.5, orders=2)
    for w, z in ((E, 11.95), (W, 11.95)):
        w.put(big, c, z); F = w.F.at(c, 24.35, 0)
        if lod < 2: g.lathe([(.62, -.05), (.62, .05), (.52, .09), (.46, .03), (0, .03)][::-1] if 0 else [(.62, -.02), (.62, .05), (.55, .1), (.48, .1), (.45, .03), (0, .03)], LIME, F, seg_=[36, 12][lod], bevel=0); go.shield(g, F.at(0, 0, .03), .5, .64, LIME, .06, 'book')
        g.plate(rect(c - 2.1, z + 3.18, c + 2.1, z + 3.62), -.44, -.36, LIME, F=w.F, bevel=0) if 0 else None
        for q, a in ((3.95, .55), (-3.95, .55)): w.buttress(c + q, .95, ((9.0, .85), (17.4, .5)), cap=.7)
        w.put(one(2.0, .72, transom=(1.0,)), [c - 5.1, c + 5.1], 13.8)
    E.put(go.mull(3.4, 1.7, 3, light_head='flat', mull=.3), c, 8.2); E.put(pair(1.4, 1.5), c - 5.3, 8.6); E.put(pair(1.4, 1.5), c + 5.3, 8.6); W.put(pair(1.7, 2.6, (1.6,)), [c - 5.2, c, c + 5.2], 5.6); W.put(pair(1.7, 1.8), [c - 5.2, c, c + 5.2], 1.4)
    for (a0, a1, b0, b1), zb, zt, zf, n in (((-10.1, -7.3, 18.2, 20.25), 24.4, 28.1, 14.0, 2), ((37.0, 39.85, 3.7, 6.2), 24.9, 28.65, 14.5, 3)):
        q = rect(a0, b0, a1, b1); b.mass(q, zb, zf, v0=V0, name='chimney foot').is_part = True; g.sweep(q, [(0, 0), (.06, 0), (.06, .1), (-.12, .36)], LIME, z=zb, closed=True, w=.6); go.stack(b, a0 + .16, a1 - .16, b0 + .16, b1 - .16, zb + .2, zt, n)
    # north cross gable
    k = b.mass(rect(31.57, y1 - .1, 41.35, 26.45), 16.45, v0=V0, name='cross gable'); k.hide('S'); n = k['N']; coped_roof(b, k, rect(31.57, 12.2, 41.35, 26.15), 48, 16.45, (n,), 'y', rise=.22, overhang=.3); a = lambda x: 41.35 - x; cx = a(36.6)
    n.put(go.mull(2.3, 2.15, 3, light_head='flat', label=True), cx, 14.45); n.put(go.mull(2.3, 3.45, 3, (1.7,), light_head='tudor', recess=.22), cx, 9.5); n.put(one(1.35, .5), a(36.4), 6.6); n.put(door(1.35, 1.95, head='tudor', style='plank', leaves=1, over=None, recess=.35, splay=.06, surround=('stone', 'hood'), sw=.26), a(33.9), 6.15); n.steps(a(33.9), 6.15, 1.8, rise=.15, landing=.5, mat=PAVE)
    if lod < 2:
        g.plate(rect(cx - 1.35, 12.95, cx + 1.35, 14.3), -.03, .012, LIME, F=n.F, bevel=0)
        if lod == 0: [(g.plate(go.light(cx - .74 + q * .74, .6, 13.02, 13.9, 'tudor', False), .008, .014, LIME, F=n.F, bevel=0, sides=False, tint=arr([.8] * 3)), go.shield(g, n.F.at(cx - .74 + q * .74, 14.02, .01), .2, .26, LIME, .04)) for q in range(3)]
    k['E'].put(go.mull(1.75, 1.5, 3, light_head='flat'), 3.4, [14.3, 10.9]); k['E'].put(one(1.3, .5), 3.4, 7.1); k['W'].put(go.mull(1.75, 1.5, 3, light_head='flat'), 3.2, [14.0, 10.6, 6.9]); quoins(b, n, k['W'], 7.0, 16.4); n.downpipe(.25, 16.2, mat='lead'); b.solid(rect(x0, y0, x1, y1), 0, 27)


def quoins(b, A, B, z0, z1, c=.42):
    """Dressed blocks at the corner where wall A ends and wall B begins, long and short in turn."""
    if b.lod: return
    n = int((z1 - z0) / c); g = b.g
    for i in range(n):
        l, s = (.42, .22) if i % 2 else (.22, .42); y = z0 + i * c; t = openings.tone(g, .05); g.plate(rect(A.L - l, y + .003, A.L + .014, y + c - .003), -.03, .014, LIME, F=A.F, bevel=.006, tint=t); g.plate(rect(-.014, y + .003, s, y + c - .003), -.03, .014, LIME, F=B.F, bevel=.006, tint=t)


# ------------------------------------------------------------------ links beside the tower
def links(b):
    g = b.g; lod = b.lod
    for y0, y1, ys, sl, ar in ((19.95, 27.2, (21.25, 22.4, 24.4, 25.55), 23.35, (21.95, 24.95)), (37.66, 45.5, (39.1, 40.2, 42.2, 43.3), 41.25, (39.8, 42.6))):
        m = b.mass(rect(-11.68, y0, -1.82, y1), 14.0, v0=V0, name='link'); m.hide('N', 'S'); go.hat(b, m, rect(-11.3, y0 - .3, -2.2, y1 + .2), 31.5, 12.95); b.solid(rect(-11.68, y0, -1.82, y1), 0, 14)
        for w in (m['E'], m['W']):
            u = (lambda y: y - y0) if w is m['E'] else (lambda y: y1 - y); w.put(go.mull(.68, 1.8, 1, light_head='tudor', tooth=(.2, .14, .42)), [u(y) for y in ys], 10.2); w.put(one(1.5, .2, tooth=(.1, .1, .5), recess=.12), u(sl), 7.1); w.put(go.Deep(1.9, 3.75, 'pointed', 1.35, splay=.12, depth=2.2, orders=1, bw=.2, tooth=0), [u(y) for y in ar], 2.93)
            w.band('string', 12.92, h=.16, out=.06); w.band('string', 9.98, h=.16, out=.05); go.coped(b, w, [(0, 14.0), (w.L, 14.0)], t=.3, drop=1.1, h=.1, out=.05, ends=False)
            if lod < 2: [go.relief(g, w.F.at(u(y), 13.52, .0), .82, .82, LIME) for y in ys]
            w.downpipe(.35 if (w is m['E']) == (y0 < 30) else w.L - .35, 12.7, mat='lead')
            if lod == 0:   # lantern light inside the passage
                for y in ar: b.lamp(*w.xy(u(y), -1.5), 5.6, .6)


# ------------------------------------------------------------------ the tower
def tower(b):
    g = b.g; lod = b.lod; low = b.mass(rect(TX0, TY0, TX1, TY1), 27.8, v0=V0, name='tower low'); q = .27; up = b.mass(rect(TX0 + q, TY0 + q, TX1 - q, TY1 - q), 37.05, 27.6, v0=V0, name='tower high'); up.roof('flat', parapet=.66, mat=('roof_membrane', '#b9bdb8'), t=.55, cope_h=.05, cope_out=.0); R = rect(TX0, TY0, TX1, TY1); g.sweep(R, [(0, 0), (.05, 0), (.05, .12), (-q, .95), (-q - .02, .95)], LIME, z=27.75, closed=True, w=.6)
    old = low.build
    def no_block(): n = len(b.colliders); old(); del b.colliders[n:]                  # people walk through the arch
    low.build = no_block; b.solid(rect(TX0, TY0, TX1, YT - 1.6), 0, 37); b.solid(rect(TX0, YT + 1.6, TX1, TY1), 0, 37)
    for k in 'EWNS': tower_face(b, low[k], up[k], k)
    # parapet with small merlons, blocks at the corners
    U = rect(TX0 + q, TY0 + q, TX1 - q, TY1 - q); g.sweep(U, [(0, 0), (.05, 0), (.07, .07), (.02, .13), (-.5, .13), (-.5, 0)], LIME, z=37.05, closed=True, w=.6)
    for i, w in enumerate(up.walls):
        L = w.L; F = plan(w, 0, 37.17)
        for a, c, h in ((0, 1.15, .34), (1.15, 2.1, .52), (L - 2.1, L - 1.15, .52), (L - 1.15, L, .34)): g.box(a, c, -.03, .5, 0, h, LIME, F=F, bevel=.03, skip='d', w=.6)
        if lod < 2:
            n = 9; p = (L - 4.2) / n
            for j in range(n): g.box(2.1 + (j + .18) * p, 2.1 + (j + .82) * p, 0, .42, 0, .24, LIME, F=F, bevel=.015, skip='d', w=.6)
    turret(b); passage(b)


def tower_face(b, w, x, k):
    g = b.g; lod = b.lod; c = w.L / 2; cx = x.L / 2; main = k in 'EW'; zb = 12.55 if main else 14.2; p = 3.4 if main else 3.75
    # piers: lower part on the thick wall, upper part on the thin one
    for s in (-1, 1):
        w.buttress(c + s * p, 1.5, ((8.75, .95), (12.25, .74), (27.8, .5)) if main else ((27.8, .5),), cap=.02, v0=None if main else 13.5); zt = 30.1 if s < 0 else 30.9; m = b.mass([x.xy(cx + s * p - .75, .77), x.xy(cx + s * p + .75, .77), x.xy(cx + s * p + .75, 0), x.xy(cx + s * p - .75, 0)], zt, 27.8, v0=V0, name='pier'); m.is_part = True
        g.plate(ccw([(-.8, 0), (.8, 0), (.8, .1), (0, 1.02), (-.8, .1)]), 0, .84, LIME, F=x.F.at(cx + s * p, zt, 0), bevel=.02, w=.55)
        if lod < 2: w.buttress(c + s * (p - .93), .38, ((27.8, .26),), cap=.02, v0=zb); mm = b.mass([x.xy(cx + s * (p - .93) - .19, .53), x.xy(cx + s * (p - .93) + .19, .53), x.xy(cx + s * (p - .93) + .19, 0), x.xy(cx + s * (p - .93) - .19, 0)], 29.3, 27.8, v0=V0, name='pier'); mm.is_part = True; g.box(cx + s * (p - .93) - .22, cx + s * (p - .93) + .22, 28.7, 29.55, 0, .57, LIME, F=x.F, bevel=.02)
    w.buttress(c, .42, ((27.8, .3),), cap=.02, v0=zb); g.box(cx - .22, cx + .22, 27.8, 33.2, 0, .58, LIME, F=x.F, bevel=.03)
    # floors of small windows
    us = [c - 1.68, c - .88, c + .88, c + 1.68] if main else [c - 1.3, c + 1.3]; win = go.small(.5, 1.48); w.put(win, us, [14.5, 18.15, 21.5, 24.88] if main else [18.15, 21.5, 24.88])
    for s in (-1, 1):
        if lod == 0: g.plate(rect(c + s * 1.3 - .13, 26.75, c + s * 1.3 + .13, 27.6), -.02, .03, LIME, F=w.F, bevel=.01); g.plate(rect(c + s * 1.3 - .035, 26.98, c + s * 1.3 + .035, 27.5), .02, .032, ('metal_dark', (.4, .4, .4)), F=w.F, bevel=0)
        x.put(go.Deep(2.1, 4.5, 'basket', .66, splay=.38, depth=1.3 if main else .9, orders=3, back='dark' if main else 'grille', n=2, bw=.12), cx + s * 1.3, 29.86)
        if main: go.balcony(b, x, cx + s * 1.3, 28.6, 2.05, 1.2, .72, LIME)
        else: g.box(cx + s * 1.3 - 1.05, cx + s * 1.3 + 1.05, 29.6, 29.86, 0, .16, LIME, F=x.F, bevel=.03)
        g.box(*sorted((cx + s * 2.35, cx + s * 2.75)), 33.12, 33.3, 0, .1, LIME, F=x.F, bevel=.02) if lod == 0 else None
    go.beast(g, plan(x, cx, 33.2, .3) if 0 else Frame((*x.xy(cx, .28), 33.2), (*x.d, 0), (*(-x.n), 0)), 1.7, LIME)
    if not main: return
    # corbel table and string over the entrance storey
    g.sweep([w.xy(c - 2.72, 0), w.xy(c + 2.72, 0)], [(0, 0), (.2, .02), (.26, .1), (.3, .2), (.42, .24), (.44, .42), (.1, .72), (0, .74)], LIME, z=11.98, w=.7)
    if lod == 0: [g.plate(ccw([(0, 0), (.1, -.0), (.24, .16), (.26, .3), (0, .3)]), -.075, .075, LIME, F=Frame((*w.xy(c + q, 0), 11.75), (*w.n, 0), (0, 0, 1)), back=True, bevel=.012, w=.6) for q in np.linspace(-2.45, 2.45, 17)]
    # four arched lights and a shield between two leaves of stone
    g.plate(sbox(c - 2.3, 9.75, c + 2.3, 11.86).difference(shapely.unary_union([sbox(c + s * 1.28 - .62, 9.84, c + s * 1.28 + .62, 11.62) for s in (-1, 1)])), -.03, .03, LIME, F=w.F, bevel=.01) if lod < 2 else None
    w.put(go.mull(1.24, 1.78, 2, light_head='tudor', surround=None, sill=None, recess=.24, splay=.08), [c - 1.28, c + 1.28], 9.84)
    if lod == 0: g.plate(rect(c - .4, 9.86, c + .4, 11.7), .02, .07, LIME, F=w.F, chamfer=(.03, .03)); go.shield(g, w.F.at(c, 11.2, .07), .44, .58, LIME, .07, 'tower'); [g.box(c + q - .03, c + q + .03, 9.9, 10.8, .06, .14, LIME, F=w.F, bevel=.012) for q in (-.24, -.08, .08, .24)]
    # archway and carved spandrels
    w.put(go.Deep(5.1, 6.05, 'pointed', 2.7, splay=1.0, depth=1.25, orders=4, back=None, bw=.02, surround=False, hood=True), c, 2.93)
    A = Polygon(opening_ring(5.1, 6.05, 'pointed', 2.7, 14) + [c, 2.93]); S = sbox(c - 2.62, 6.3, c + 2.62, 9.72).difference(A)
    if lod < 2:
        for z in polys(S): g.plate(z, -.03, .03, LIME, F=w.F, bevel=.01)
        g.sweep([w.xy(c - 2.62, 0), w.xy(c + 2.62, 0)], [(0, 0), (.09, .02), (.13, .1), (.05, .18), (0, .2)], LIME, z=9.6, w=.65)
    if lod == 0:
        r = g.rng
        for s in (-1, 1):   # figures in low relief climbing towards the point of the arch
            for i, (dx, z) in enumerate(((2.2, 7.7), (1.62, 8.35), (1.0, 8.95), (2.25, 8.9), (1.75, 9.25))): G = w.F.at(c + s * dx, z, .03).turn(s * (-28 if i < 3 else 0)); T = lambda P, q: g.tube([(*p, .01) for p in P], q, LIME, G, n=5); g.ball((0, .26, .015), .075, LIME, G, n=7); T([(0, -.18), (0, .18)], .075); T([(0, .12), (.2 * s, .05 + r.uniform(-.1, .15)), (.3 * s, .18)], .03); T([(0, -.16), (-.12, -.34), (.05, -.5)], .035); T([(0, .1), (-.18 * s, -.02), (-.26 * s, .12)], .03)
    w.band('watertable', 3.75, u0=0, u1=c - 4.2, h=.4, out=.1); w.band('watertable', 3.75, u0=c + 4.2, u1=w.L, h=.4, out=.1)


def turret(b):
    g = b.g; o = arr([TX1 - 1.3, TY1 - 1.05]); r = 1.22; O = lambda q: ngon(*o, q, 8, 22.5 * 0); m = b.mass(O(r), 38.95, 28.2, v0=V0, name='turret'); m.is_part = True; g.sweep(O(r), [(0, 0), (.07, .02), (.09, .1), (.02, .2), (.0, .3), (-.3, .42), (-r, .46)], LIME, z=38.9, closed=True, w=.6, turn=10)
    if b.lod == 2: return
    for p in O(r + .02):   # stone ribs up the corners that show
        if (p - o) @ arr([1, 1]) > -.6: d = unit(p - o); F = Frame((*p, 0), (-d[1], d[0], 0), (0, 0, 1)); g.plate(rect(-.13, 29.6, .13, 38.2), -.06, .09, LIME, F=F, chamfer=(.05, .05), sides=True); g.plate(ccw([(-.17, 28.9), (.17, 28.9), (.13, 29.7), (-.13, 29.7)]), -.06, .13, LIME, F=F, bevel=.02); g.plate(ccw([(-.13, 38.2), (.13, 38.2), (0, 38.62)]), -.06, .09, LIME, F=F, bevel=.01)


def passage(b):
    """The way through: paved floor, stone walls, ribbed vault, iron lantern."""
    if b.lod == 2: return
    g = b.g; xa, xb = TX0 + 1.2, TX1 - 1.2; y0, y1 = YT - 1.62, YT + 1.62; z = 2.93; wl = b.sty['wall']; h = 3.1
    for y, n in ((y0, 1), (y1, -1)): g.face([(xa, y, z), (xb, y, z), (xb, y, z + h), (xa, y, z + h)], wl, n=(0, n, 0), uv=arr([(0, 0), (xb - xa, 0), (xb - xa, h), (0, h)]))
    n = 3; b.vault(xa, y0, xb, y1, z + h, rise=1.75, nx=n, ny=1, kind='groin', mat=('limestone_smooth', (.72, .68, .6)), rib=LIME, head='pointed'); go.flags(g, (xa - 1.3, xb + 1.3, y0, y1), z, .06, PAVE, None, (0, 0, 0, 0)) if b.lod == 0 else g.box(xa - 1.3, xb + 1.3, y0, y1, z - .1, z, PAVE, skip='d'); b.walk(rect(xa - 1.4, y0, xb + 1.4, y1), z)
    F = Frame((XT, YT, 6.35)); go.cage(g, F, .13, .2, .62); g.tube([(XT, YT, 7.4), (XT, YT, 9.2)], .012, 'iron_black') if b.lod == 0 else None; b.lamp(XT, YT, 6.65, 1.2)


# ------------------------------------------------------------------ west range
def west_range(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1, ze = -16.5, -1.33, 49.7, 77.1, 14.88; m = b.mass(rect(x0, y0, x1, y1), ze, v0=V0, name='west range'); N, S, E, W = (m[k] for k in 'NSEW'); ys = [55.65 + 6.17 * k for k in range(4)]; e = lambda y: y - y0; w_ = lambda y: y1 - y; coped_roof(b, m, rect(x0, y0 + .25, x1, y1 - .25), 47.9, ze, (N, S), 'y'); b.solid(rect(x0, y0, x1, y1), -2, 20)
    for w, f, xa, xb in ((E, e, x1 - 5, x1), (W, w_, x0, x0 + 5)):
        T = [(0, ze)]
        for y in sorted(ys, key=f): T += [(f(y) - 1.85, ze), (f(y) - 1.85, 16.45), (f(y), 18.2), (f(y) + 1.85, 16.45), (f(y) + 1.85, ze)]
        w.top = T + [(w.L, ze)]
        for y in ys:
            d = b.mass(rect(xa, y - 1.85, xb, y + 1.85), 16.45, 14.2, v0=V0, name='wall gable'); d.hide('E', 'W'); d.is_dormer = True; go.hat(b, d, rect(xa - (.4 if w is W else 0), y - 1.85, xb + (.4 if w is E else 0), y + 1.85), math.degrees(math.atan(1.75 / 1.85)), 16.45, (1, 3), box=sbox(x0 + .02, -99, x1 - .02, 199), overhang=.12, eave='thin', soffit=SOF)
            if lod == 0: g.sweep(arr([(f(y) + 1.9, 16.42), (f(y), 18.22), (f(y) - 1.9, 16.42)]), [(0, -.2), (.06, -.2), (.06, .05), (0, .05)], LIME, F=w.F, w=.5)
        w.put(go.Great(2.0, 4.15, 'segmental', .4, splay=.13, depth=.22, groups=(3,), tiers=[(.2, 1.25, 'flat'), (1.38, 2.65, 'flat'), (2.78, 4.05, 'tudor')], top=None, slope=.14, bw=.14, tooth=.1, course=.45, hood=False, orders=1), [f(y) for y in ys], 11.85)
        for q in (ys[0] + 2.6, ys[1] + 3.1, ys[2] + 2.6, ys[3] + 2.5): w.downpipe(f(min(q, y1 - .5)), 14.4, mat='lead')
    E.put(go.RoundHead(1.7, 4.1, rows=2, bw=.17), [e(53.6 + 2.05 * k) for k in range(5)], 6.45); E.put(pair(1.75, 3.9, (1.35, 2.62)), [e(y) for y in (67.95, 71.05, 74.1)], 6.45); E.put(pair(1.5, 1.2), [e(y) for y in (67.95, 71.05, 74.1)], 3.45); E.band('string', 5.7, h=.16, out=.05)
    yw = [52.55 + 3.085 * k for k in range(8)]; W.put(pair(1.6, 2.5, (1.55,)), [w_(y) for y in yw], 7.55); W.put(pair(1.6, 2.2, (1.35,)), [w_(y) for y in yw], 1.7); W.band('string', 5.2, h=.18, out=.06); W.band('watertable', .3, h=.4, out=.1)
    # narrower south end with its gable over the link
    s = b.mass(rect(-12.75, 45.4, -1.6, y0 + .1), 14.62, v0=V0, name='south end'); s.hide('N'); coped_roof(b, s, rect(-12.75, 45.6, -1.6, 54), 48, 14.62, (s['S'],), 'y', rise=.25); s['S'].put(go.Great(.95, 2.0, rise=.6, splay=.12, depth=.2, groups=(1,), tiers=[(.12, 1.85, 'flat')], top=None, slope=.08, bw=.12, tooth=0, hood=False, orders=1), s['S'].L / 2, 16.9); s['W'].put(pair(1.5, 2.2, (1.3,)), 2.2, [2.0, 7.55]); b.solid(rect(-12.75, 45.4, -1.6, y0), 0, 18)
    # round bay with a ribbed metal roof
    c = (-.35, 48.35); r = 3.0; O = ngon(*c, r, 12, 0); a = b.mass(O, 13.35, v0=V0, name='round bay', smooth=False); a.is_part = True; sl = one(4.4, .5, tooth=(.18, .18, .5), transom=(2.2,)); [w.put(sl, w.L / 2, 7.0) for w in a.walls if w.n[0] > .3]; a.band('string', 5.7, h=.16, out=.05)
    g.sweep(O, [(0, 0), (.05, .02), (.05, .1), (.02, .14), (.02, .85), (.08, .92), (.14, 1.02), (.14, 1.12), (-.1, 1.18)], LIME, z=12.35, closed=True, turn=5); R = ngon(*c, r + .12, 12, 0)
    g.sweep(R, [(0, 0), (-(r + .1), 1.25)], ('zinc', (1.7, 1.75, 1.8)), z=13.48, closed=True, turn=5, bevel=0)
    if lod == 0: [g.tube([(*p, 13.52), (*(arr(c) + (p - arr(c)) * .04), 14.72)], .035, ('zinc', (1.7, 1.75, 1.8)), n=5) for p in R]; g.lathe([(.16, 0), (.16, .1), (.06, .16), (.05, .34), (0, .4)], ('zinc', (1.7, 1.75, 1.8)), Frame((*c, 14.7)), seg_=10); [go.relief(g, w.F.at(w.L / 2, 12.85, .02), .62, .62, LIME, .04) for w in a.walls if w.n[0] > -.1]
    f = b.mass(rect(-2.2, 46.6, .2, 51.2), 14.6, 12.0, v0=V0, name='bay roof'); f.is_part = True; f.roof('flat', parapet=.12, mat=('roof_membrane', '#c9ccc8'), t=.2, cope=('zinc', (1.7, 1.75, 1.8)))


# ------------------------------------------------------------------ Foster addition
def flat(b, x0, y0, x1, y1, z, zb, par=.12, mat=('roof_membrane', '#5f6264'), cope='zinc', wall=None, name='flat'):
    m = b.mass(rect(x0, y0, x1, y1), z + par, zb, v0=V0, name=name, wall=wall); m.roof('flat', parapet=par, mat=mat, t=.25, cope=cope, cope_h=.06, cope_out=.04); return m


def foster(b):
    g = b.g; lod = b.lod; MW = ('metal_panel_grey', '#8d8f8c')
    # west side
    a = b.mass(rect(-14.0, -39.15, -1.9, -9.3), 11.8, v0=V0, name='foster west'); coped_roof(b, a, rect(-14.0, -38.9, -1.8, -9.3), 48.7, 11.8, (a['S'],), 'y', rise=.2); w = a['W']; v = lambda y: -9.3 - y; b.solid(rect(-14, -39.15, -1.9, -9.3), -5, 16)
    for y in (-11.6, -14.9): w.put(steel(1.9, 1.5, 3), v(y), [1.5, 5.0, 8.5])
    for y in (-22.6, -24.4, -28.6, -30.4, -34.4, -36.4): w.put(steel(1.2, 1.5), v(y), [8.6] if y > -33 else [-.6, 3.0, 6.0, 8.8])
    S = a['S']; S.put(steel(1.3, 1.6), [3.2, 6.05, 8.9], [1.6, 5.2, 8.6]); S.put(one(1.6, .6), 6.05, 13.0)
    flat(b, -5.3, -33.9, -1.85, -22.3, 16.2, 11); flat(b, -6.45, -22.4, 3.8, -10.8, 16.85, 11)
    n = flat(b, -14.3, -9.35, -6.3, 4.35, 12.6, None, .5, cope=None, name='north-west'); n['W'].put(steel(1.9, 1.5, 3), [2.4, 5.6, 9.4, 12.2], [1.4, 5.0, 8.7])
    if lod < 2 or 1: P = Frame((0, 3.6, 0), (1, 0, 0), (0, 0, 1)); g.plate(ccw([(-8.75, 12.6), (-4.85, 12.6), (-4.85, 18.7), (-8.75, 15.25)]), 0, 12.9, MW, F=P, back=True, bevel=0); f = roofs.Face(Polygon(rect(-8.8, -9.35, -4.8, 3.65)), (-8.8, 3.65), (-8.8, -9.35), 15.25, 3.45 / 3.95); g.face([(-8.85, 3.65, 15.24), (-8.85, -9.35, 15.24), (-4.82, -9.35, 18.76), (-4.82, 3.65, 18.76)], SLATE, n=(-.66, 0, .75))
    for r_, zt in ((rect(-16.7, .6, -14.2, 9.3), 13.3), (rect(-15.9, -1.3, -13.5, 1.3), 17.4)): q = b.mass(r_, zt, v0=V0, name='stair'); q.roof('flat', parapet=.4, mat=('roof_membrane', '#6b6e6e'), t=.3); q['W'].put(one(2.2, .5), q['W'].L / 2, [2.4, 8.2])
    # middle: flat roofs, plant screen, glass ridges
    flat(b, -2.0, -10.85, 31.55, 4.35, 15.2, 11); flat(b, 11.0, -9.6, 19.6, .3, 18.4, 15, .2, wall=MW); flat(b, 21.0, -7.8, 24.0, -5.0, 16.7, 15, .1, wall=MW); flat(b, 3.7, -21.1, 30.1, -12.3, 15.45, 11); flat(b, -2.0, -31.3, 31.3, -20.9, 12.5, 8)
    for x in (8.3, 16.6, 24.9): ridge_light(b, x - 2.35, x + 2.35, -20.2, -13.0, 15.5, 17.15)
    flat(b, 7.5, -33.6, 12.8, -26.4, 16.2, 12, .15); flat(b, 24.8, -33.9, 28.4, -26.8, 16.2, 12, .15); b.solid(rect(-2, -34, 31.5, 4.3), 0, 15)
    if lod < 2: b.plant(3.0, -26.0, 3.0, 2.0, 1.5, z=12.5); b.plant(18.6, -25.0, 3.6, 2.2, 1.7, z=12.5); b.plant(27.2, 1.0, 2.0, 1.4, 1.1, z=15.2); b.plant(4.6, -3.4, 2.6, 1.8, 1.3, z=15.2)
    # south range
    s = b.mass(rect(-2.0, -37.55, 31.0, -33.5), 12.2, v0=V0, name='foster south'); r = roofs.make(b, s, 'shed', 47, ring=rect(-2.0, -37.55, 31.0, -33.55), up=2, z=12.2, overhang=.35, verge=0, eave='thin', gutter=True, soffit=SOF); r.gables = set(); s['N'].top = [(0, 16.3), (33, 16.3)]; w = s['S']; b.solid(rect(-2, -37.55, 31, -33.5), 0, 14); us = [3.2, 8.5, 13.8, 19.1, 24.4, 29.6]
    w.put(steel(2.3, 1.55, 3), us, [2.2, 5.6, 9.2]); w.band('string', 5.0, h=.16, out=.05); w.band('string', 8.5, h=.16, out=.05); r.dormers('S', steel(1.1, 1.2), at=[5.9, 13.4, 20.9, 28.4], w=1.9, h=1.5, up=1.0, kind='gable', pitch=45, wall=SLATE, cheek=SLATE, overhang=.15, eave='thin', soffit=SOF)
    # east side, north and south of the entrance tower
    e = b.mass(rect(31.5, -12.4, 38.4, 4.4), 14.88, v0=V0, name='foster east'); e['W'].top = [(0, 17.0), (16.8, 17.0)]; q = go.hat(b, e, rect(29.6, -12.4, 38.4, 4.6), 47.8, 14.88, (0, 2), box=sbox(31.52, -99, 99, 99), overhang=.35, eave='thin', gutter=True, soffit=SOF); w = e['E']; u = lambda y: y + 12.4; wg(b, e, w, u(-2.4), 4.6, 14.88, 18.35, -2.4, 38.4)
    w.put(pair(1.35, 1.6), [u(y) for y in (-4.0, -6.75, -9.5)], [11.4, 8.4, 5.0]); w.put(pair(1.5, 1.8), [u(3.2), u(.9)], [11.2, 8.0, 5.2]); w.put(pair(1.6, 1.5), u(-2.4), 15.0); w.band('string', 7.5, h=.16, out=.05); b.solid(rect(31.5, -12.4, 38.4, 4.4), 0, 16)
    k = b.mass(rect(28.0, -38.1, 38.3, -21.1), 11.78, v0=V0, name='foster south-east'); k['W'].top = [(0, 16.3), (17, 16.3)]; go.hat(b, k, rect(23.9, -37.9, 38.3, -20.9), 47.8, 11.78, (0, 2), box=sbox(28.02, -99, 99, 99), overhang=.35, eave='thin', gutter=True, soffit=SOF); t = math.tan(rad(47.8)); k['S'].top = [(0, 16.32), (3.1, 19.72), (10.3, 11.78)]; go.coped(b, k['S'], [(p, z + .15) for p, z in k['S'].top], t=.4, h=.12, out=.05); w = k['E']; u = lambda y: y + 38.1; b.solid(rect(28, -38.1, 38.3, -21.1), 0, 14)
    w.put(pair(1.35, 1.6), [u(y) for y in (-22.9, -25.0, -27.1, -33.7, -35.9)], [8.6, 5.3, 2.4 + .2]); w.put(pair(1.3, 1.5), u(-30.0), [12.3, 8.6, 5.3]); wg(b, k, w, u(-30.0), 3.9, 11.78, 15.6, -30.0, 38.3); w.band('string', 7.7, h=.16, out=.05); k['S'].put(pair(1.35, 1.6), [2.2, 5.2, 8.2], [8.4, 5.2, 2.2]); k['S'].put(one(1.6, .6), 3.2, 13.4)
    foster_tower(b)


def wg(b, m, w, u, wd, ze, za, y, x, depth=6):
    """Wall gable on an east wall: outline, slopes, coping."""
    T = w.top or [(0, ze), (w.L, ze)]; w.top = [T[0], (u - wd / 2, ze), (u, za), (u + wd / 2, ze), T[-1]]; go.hat(b, m, rect(x - depth, y - wd / 2, x + .5, y + wd / 2), math.degrees(math.atan((za - ze) / (wd / 2))), ze, (1, 3), box=sbox(-99, -99, x - .02, 199))
    b.g.sweep(arr([(u + wd / 2 + .06, ze - .02), (u, za + .03), (u - wd / 2 - .06, ze - .02)]), [(0, -.24), (.06, -.24), (.06, .05), (0, .05)], LIME, F=w.F, w=.5) if b.lod == 0 else None


def ridge_light(b, x0, x1, y0, y1, z0, z1):
    g = b.g; xm = (x0 + x1) / 2; L = math.hypot(xm - x0, z1 - z0 - .3); fr = ('aluminium', '#dfe2e0'); g.box(x0, x1, y0, y1, z0 - .1, z0 + .3, fr, skip='d')
    for s, xa in ((1, x0), (-1, x1)):
        F = Frame((xa, y1 if s > 0 else y0, z0 + .3), (0, -s, 0), (s * (xm - x0) / L, 0, (z1 - z0 - .3) / L)); g.glass(rect(.05, .05, y1 - y0 - .05, L - .03), .03, (y1 - y0, L), F=F, org=(0, 0), lights=(8, 2), lit=.4, bar=.05 if b.lod else 0, frame=.05 if b.lod else 0)
        if b.lod == 0: [g.box(q - .035, q + .035, 0, L, .0, .08, fr, F=F, bevel=.004) for q in np.linspace(.04, y1 - y0 - .04, 9)]; [g.box(0, y1 - y0, q - .03, q + .03, .0, .07, fr, F=F, bevel=.004) for q in (.04, L * .5, L - .04)]
    for y, n in ((y0, -1), (y1, 1)): g.face([(x0, y, z0 + .3), (x1, y, z0 + .3), (xm, y, z1)], fr, n=(0, n, 0))


def foster_tower(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1 = 30.0, 38.72, -21.25, -12.7; zt = 27.75; m = b.mass(rect(x0, y0, x1, y1), zt, v0=V0, name='foster tower'); m.roof('flat', parapet=.75, mat=('roof_membrane', '#7a756a'), t=.45, cope_h=.05, cope_out=0); g.sweep(m.R, [(0, 0), (.05, 0), (.07, .08), (.02, .16), (-.4, .16)], LIME, z=zt, closed=True, w=.6)
    for w in m.walls:
        F = plan(w, 0, zt + .14); L = w.L
        for a, c in ((0, 1.2), (L - 1.2, L)): g.box(a, c, -.02, .42, 0, .3, LIME, F=F, bevel=.025, skip='d', w=.6)
        if lod < 2: [g.box(1.2 + (j + .2) * (L - 2.4) / 9, 1.2 + (j + .8) * (L - 2.4) / 9, 0, .36, 0, .2, LIME, F=F, bevel=.012, skip='d', w=.6) for j in range(9)]
        c = L / 2; k = 'E' if w.n[0] > .5 else 'x'
        for s in (-1, 1): w.buttress(c + s * 2.55, .95, ((7.2, .72), (22.0, .45)) if k == 'E' else ((22.0, .4),), cap=.8, v0=None if k == 'E' else 13)
        w.put(go.Deep(1.15, 2.7, 'basket', .4, splay=.2, depth=.9, orders=2, bw=.14, tooth=.1), [c - .85, c + .85], 22.6); w.put(small2(), [c - .85, c + .85], [18.6, 16.0, 13.4, 10.8] if k == 'E' else [19.0, 16.4])
    o = arr([x1 - .95, y1 - .95]); t = b.mass(ngon(*o, .95, 8, 0), 29.1, 22.5, v0=V0, name='foster turret'); t.is_part = True; g.sweep(t.R, [(0, 0), (.06, .02), (.07, .1), (0, .22), (-.95, .3)], LIME, z=29.05, closed=True, turn=10, w=.6)
    # portal: Tudor arch, inscription, four lights, two lanterns, banners
    w = m['E']; c = w.L / 2; z = b.ground(x1 + 1.5, (y0 + y1) / 2) + .12; P = Polygon(opening_ring(2.1, 2.75, 'tudor', .6, 8) + [c, z])
    w.put(door(2.1, 2.75, head='tudor', rise=.6, leaves=2, style='panel', over=None, recess=1.1, reveal=LIME, leaf_mat=('wood_door', (1.5, 1.0, .55))), c, z); w.put(go.mull(2.5, 1.75, 4, light_head='flat', surround=None, sill=None, recess=.3, splay=.05, mull=.2), c, z + 3.75)
    if lod < 2:
        S = sbox(c - 1.75, z, c + 1.75, z + 5.85).difference(P).difference(sbox(c - 1.25, z + 3.75, c + 1.25, z + 5.5)); [g.plate(q, -.04, .04, LIME, F=w.F, bevel=.012) for q in polys(S)]
        if lod == 0: g.sweep([(c + 1.75, z + 2.4), (c + 1.75, z + 5.85), (c - 1.75, z + 5.85), (c - 1.75, z + 2.4)], [(0, 0), (.1, 0), (.12, .1), (.04, .13), (0, .06)][::-1] if 0 else [(.12, 0), (.12, .06), (.05, .12), (0, .06), (0, 0)], LIME, F=w.F, turn=5); b.letters(w.F.at(c, z + 3.35, .04), 'CORNELL LAW SCHOOL', .16, raised=.004, mat=('metal_dark', (3, 2.6, 2.2)), track=.1); g.plate(rect(c - .85, z + 2.9, c + .85, z + 3.2), .03, .065, LIME, F=w.F, bevel=.01); b.letters(w.F.at(c, z + 3.12, .065), 'IN HONOR OF', .055, raised=.003, mat=('metal_dark', (3, 2.6, 2.2)), font='sans'); b.letters(w.F.at(c, z + 2.99, .065), "JANE M G FOSTER LLB '18", .065, raised=.003, mat=('metal_dark', (3, 2.6, 2.2)), font='sans')
    for s, col in ((-1, '#d9822b'), (1, '#a3202c')):
        go.lantern(b, w.F.at(c + s * 2.05, z + 3.0, .45), h=.66, arm=.55)
        if lod == 0: F = w.F.at(c + s * 2.1, z + 3.6, .45); g.box(-.02, .02, 0, 3.2, .12, .78, ('canvas', col), F=F, bevel=.004); g.tube([(0, 3.28, 0), (0, 3.28, .9)], .02, 'iron_black', F); g.tube([(0, -.05, 0), (0, -.05, .8)], .015, 'iron_black', F); G = Frame(F.p((.022, 1.6, .45)), F.A[1], -F.A[2] if 1 else F.A[2]); b.letters(G, 'Cornell Law School', .3, mat=('canvas', '#f4efe4'), raised=.003, font='text', track=.02)
    # curved forecourt wall with obelisks
    n = [9, 5, 3][lod]; cx, cy, r = x1 + 1.0, (y0 + y1) / 2, 3.4; q = [(cx + r * math.cos(a) * .82, cy + r * math.sin(a)) for a in np.radians(np.linspace(-62, 62, n))]; gz = b.ground(cx + 2.8, cy)
    for p0, p1 in zip(q[:-1], q[1:]): go.garden_wall(b, p0, p1, gz - .4, gz + .95, t=.42, cap=.14, name='forecourt')
    for p in (q[0], q[-1]): g.prism(rect(p[0] - .38, p[1] - .38, p[0] + .38, p[1] + .38), gz - .4, gz + .95, b.sty['wall']); g.box(p[0] - .46, p[0] + .46, p[1] - .46, p[1] + .46, gz + .95, gz + 1.1, LIME, bevel=.03, w=.6); go.obelisk(b, *p, gz + 1.1, 1.3, .55)


def small2(): return casement(.72, 1.5, 1, lights=(2, 3), recess=.24, bar=.016, fw=.05, frame=('wood_door', (.5, .4, .35)), surround='jack', trim=RUB, arch_d=.26, sill=LIME, sill_h=.1)


# ------------------------------------------------------------------ Hughes Hall
def hughes(b):
    g = b.g; lod = b.lod; T = 45; m = b.mass(rect(-50.3, -33.0, -37.7, 1.3), 8.85, v0=V0, name='hughes'); coped_roof(b, m, rect(-50.3, -32.8, -37.7, 1.1), T, 8.85, (m['N'], m['S']), 'y', rise=.2, overhang=.35); b.solid(rect(-50.3, -33, -37.7, 1.3), -10, 10); E, W, N, S = (m[k] for k in 'EWNS'); e = lambda y: y + 33.0; w_ = lambda y: 1.3 - y
    ws = steel(1.05, 1.6, 1, 4); wd = steel(2.2, 2.1, 2, 4); E.put(ws, [e(y) for y in (-15.2, -12.2, -11.0, -2.4)], [1.0, 4.6]); E.put(wd, [e(y) for y in (-7.2,)], [.7, 4.5]); E.put(wd, e(-.6), [.7, 4.5]); W.put(ws, [w_(y) for y in np.linspace(-31, -13, 9)], [-4.6, -1.2, 2.2, 5.6]); N.put(wd, [3.2, 9.4], [-1.8, 1.8, 5.2]); N.put(one(1.5, .6), 6.3, 11.2); S.put(wd, [3.2, 9.4], [-3.0, .8, 4.6]); S.put(one(1.5, .6), 6.3, 11.2)
    # wide shed dormers let into both long slopes
    for y0, y1, s in ((-32.4, -20.7, -1), (-11.6, .4, 1)):
        xa = -44.0 + s * 4.0; xb = -50.35 if s < 0 else -37.65; q = rect(*sorted((xa, xb))[:1], y0, sorted((xa, xb))[1], y1); d = b.mass(q, 10.05, 8.3, v0=V0, name='shed dormer'); d.is_dormer = True; k = 'W' if s < 0 else 'E'; d.hide('E' if s < 0 else 'W'); r = roofs.make(b, d, 'shed', 11.5, ring=q, up=1 if s < 0 else 3, z=10.05, overhang=.3, verge=0, mat=('standing_seam', '#74787b') if s < 0 else None, eave='thin', gutter=True, soffit=SOF); r.gables = set(); f = d[k]; f.put(steel(1.1, .85, 1, 2), f.bays(7), 9.0)
    a = b.mass(rect(-65.5, -10.6, -50.2, .95), 6.0, v0=V0, name='hughes west'); a.hide('E'); r = coped_roof(b, a, rect(-65.25, -10.6, -44, .95), T, 6.0, (a['W'],), 'x', rise=.2, overhang=.35); b.solid(rect(-65.5, -10.6, -50, 1), -11, 9)
    for k in 'NS': f = a[k]; f.put(steel(2.0, 1.6, 2, 3), f.bays(4), [-7.6, -4.2, -.8, 2.8]); dormer(r, b, k, [4.0, 9.6, 15.2] if k == 'N' else [4.0, 9.6, 15.2])
    a['W'].put(steel(1.5, 1.6), a['W'].bays(3), [-7.6, -4.2, -.8, 2.8]); a['W'].put(one(1.4, .6), 5.8, 8.2)
    l = b.mass(rect(-37.8, -32.4, -13.95, -20.8), 6.05, v0=V0, name='hughes link'); l.hide('E', 'W'); r = go.hat(b, l, rect(-44, -32.4, -8, -20.8), T, 6.05, (1, 3), overhang=.38, eave='thin', gutter=True, soffit=SOF); b.solid(rect(-37.8, -32.4, -13.95, -20.8), -5, 9); n, s = l['N'], l['S']; un = lambda x: -13.95 - x
    n.put(steel(1.12, .95, 1, 3), [un(x) + q for x in (-16.1, -22.0, -28.0, -34.3) for q in (-.64, .64)], 4.55); s.put(steel(2.2, 1.7, 3, 3), s.bays(7), [-3.2, .4]); s.put(steel(1.12, 1.2, 1, 3), [q + d for q in (4, 10, 16, 21.5) for d in (-.64, .64)], 4.2); dormer(r, b, 'N', [16.2 - 8 + .0, 22.05 - 8, 28.05 - 8, 34.2 - 8]); dormer(r, b, 'S', [44 - 34.3, 44 - 28.1, 44 - 22.0, 44 - 16.0])
    loggia(b)


def dormer(r, b, side, at): r.dormers(side, casement(1.2, 1.35, 2, lights=(2, 4), recess=.06, fw=.06, bar=.014, frame=DARK_ST, sill=None, surround='stone', sw=.12, trim=('paint_smooth', '#cfcbc0')), at=at, w=2.35, h=1.62, up=.95, kind='hip', pitch=24, wall=SLATE, cheek=SLATE, overhang=.16, eave='thin', soffit=('paint_smooth', '#8c8a84'))


def loggia(b):
    g = b.g; lod = b.lod; xa, xb, y0, y1 = -37.7, -14.0, -20.85, -16.65; m = b.mass(rect(xa, y0, xb, y1), 3.86, 2.95, v0=V0, name='loggia'); m.hide('E', 'W', 'S'); m.roof('flat', parapet=.72, mat=('roof_membrane', '#77756e'), t=.36, cope_h=.1, cope_out=.05); w = m['N']; b.solid(rect(xa, y0, xb, y1 - .7), -1, 4)
    g.box(xa, xb, y1 - .75, y1 + .03, 2.6, 2.97, ('concrete_precast', (.95, .9, .82)), bevel=.015); g.box(xa, xb, y1 - 3.8, y1 - .7, 2.55, 2.6, ('paint_smooth', '#d8d5cc'), skip='u'); p = 3.05; xs = [xb - .9 - p * k for k in range(8)]; GL = ('metal_dark', (1.6, 1.3, 1.1))
    for x in xs + [xa + .3]:
        q = b.mass(rect(x - .42, y1 - .72, x + .42, y1), 2.36, -.4, v0=V0, name='pier'); q.is_part = True; g.box(x - .46, x + .46, y1 - .76, y1 + .04, 2.34, 2.6, LIME, bevel=.02)
    for a, c in zip(xs[:-1], xs[1:]):
        F = Frame((c + .42, y1 - .5, .03), (-1, 0, 0), (0, 0, 1)) if 0 else Frame((a - .42, y1 - .45, .03), (-1, 0, 0), (0, 0, 1)); W = a - c - .84; g.glass(rect(0, 0, W, 2.55), 0, (W, 2.55), F=F, org=(0, 0), lights=(2, 2), lit=.7, bar=.05 if lod else 0, frame=.05 if lod else 0, color=(.05, .045, .04))
        if lod == 0: [g.box(q - .035, q + .035, 0, 2.55, -.03, .07, GL, F=F, bevel=.004) for q in (.035, W / 2, W - .035)]; [g.box(0, W, q - .03, q + .03, -.03, .06, GL, F=F, bevel=.004) for q in (.05, 2.02, 2.5)]
    if lod < 2: g.box(-25.95, -25.0, y1 - .02, y1 + .09, 3.0, 4.08, LIME, bevel=.02); g.box(-26.05, -24.9, y1 - .4, y1 + .14, 4.05, 4.2, LIME, bevel=.02)
    b.walk(rect(xa, y1 - .8, xb, y1 + .1), .03)


# ------------------------------------------------------------------ the court
def court(b):
    g = b.g; lod = b.lod; xw = 31.75; zt = 7.42; za = 2.93; z0 = 1.92
    go.garden_wall(b, (xw, 77.0), (xw, 36.25), 1.0, zt, t=.72, groups=(5.0, 14.6, 24.2, 33.8), name='court wall'); go.garden_wall(b, (xw, 30.2), (xw, 26.4), 1.0, zt, t=.72, name='court wall')
    for y0, y1 in ((35.5, 36.25), (30.25, 31.0)):
        m = b.mass(rect(30.9, y0, 33.65, y1), zt - .16, 1.0, v0=V0, name='pier'); m.is_part = True; g.box(30.82, 33.73, y0 - .07, y1 + .07, zt - .16, zt, LIME, bevel=.04, w=.6); go.obelisk(b, 32.9, (y0 + y1) / 2, zt, 1.55, .64)
        for xa, xb, za_, zb_ in ((30.9, 28.0, 6.1, 5.2), (28.0, 24.4, 5.2, 3.2)):   # parapets beside the steps
            F = Frame((0, y1, 0), (1, 0, 0), (0, 0, 1)); g.plate(ccw([(xa, .8), (xa, za_), (xb, zb_), (xb, .8)]), 0, y1 - y0, b.sty['wall'], F=F, back=True, bevel=.01); g.plate(ccw([(xa + .04, za_), (xa + .04, za_ + .14), (xb - .05, zb_ + .14), (xb - .05, zb_)]), -.06, y1 - y0 + .06, LIME, F=F, back=True, bevel=.02, w=.6)
        if lod == 0: s = 1 if y0 < 33 else -1; yr = (y1 + .1) if y0 < 33 else (y0 - .1); b.railing([(33.6, yr, 6.2), (30.2, yr, 4.05), (28.0, yr, 4.05), (24.7, yr, 2.0)], h=.9, step=0, rails=(), post=2.2)
    FL = lambda x, z: Frame((x, 33.25, z), (0, 1, 0), (-1, 0, 0)) if 0 else Frame((x, 33.25, z), (0, -1, 0), (1, 0, 0)); go.flight(b, FL(33.6, 6.15), 4.5, 13, .1631, .27); go.flight(b, FL(27.95, 4.03), 4.5, 13, .1623, .27); g.box(27.93, 30.12, 31.0, 35.5, 3.8, 4.03, PAVE, skip='d'); b.walk(rect(27.9, 31, 30.15, 35.5), 4.03)
    # steps up to the archway, low walls beside them
    y0, y1 = YT - 3.25, YT + 3.25; F = Frame((2.35, YT, za), (0, 1, 0), (-1, 0, 0)); go.flight(b, F, 6.5, 6, (za - z0) / 6, .36); g.box(TX1 - .1, 2.36, y0 - .3, y1 + .3, za - .5, za, PAVE, skip='d') if lod else go.flags(g, (TX1 - .1, 2.36, y0 - .3, y1 + .3), za, .06, PAVE, None, (0, 0, 0, 0)); b.walk(rect(TX1 - .1, y0, 2.36, y1), za)
    for s in (-1, 1):
        y = YT + s * 3.5; m = b.mass(rect(2.2, *sorted((y, y + s * .45))[:1], 4.75, sorted((y, y + s * .45))[1]), 2.75, 1.0, v0=V0, name='step wall'); m.is_part = True; g.box(2.12, 4.83, *sorted((y - s * .05, y + s * .5)), 2.75, 2.88, LIME, bevel=.03, w=.6)
        ya, yb = sorted((y + s * .45, y + s * 6.6)); m = b.mass(rect(4.3, ya, 4.75, yb), 2.75, 1.0, v0=V0, name='bed wall'); m.is_part = True; g.box(4.22, 4.83, ya, yb, 2.75, 2.88, LIME, bevel=.03, w=.6)
        if lod == 0: b.railing([(2.4, YT + s * 3.1, za), (4.5, YT + s * 3.1, z0)], h=.9, step=0, rails=(.45,), post=1.2)
