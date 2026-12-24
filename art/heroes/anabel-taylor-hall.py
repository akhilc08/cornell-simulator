"""Anabel Taylor Hall, 1952, Starrett & Van Vleck. Interfaith centre on the north side of the law school court: chapel, tower and two ranges round three sides.

Frame turned 2.12 degrees (roof planes), not 1.78. All roofs 48 degrees. Heights from lidar, openings from photographs with recovered cameras (0.2 m).
  East front    tower between four octagonal turrets (south-east one 0.7 m higher), 2 tall windows under one string, stone shaft with crockets up the middle pier, 2 small lights,
                portal: arch of 5 orders, 2 medallions, name in uncials, blind balustrade behind a banner, oak doors; 4 buttresses with stone gables in two heights.
                Chapel: 4 windows of 2 lights with a quatrefoil, chancel one step lower with 1 narrow window, five-sided apse with 3 windows and 4 buttresses.
                North-east block: gable with a square bay (4 lights in 3 tiers), 2 lights over it, slit.
  Court side    chapel windows repeated over a row of 4 low ones, round stair with a slate cone, canted stair tower with 3 windows of 3 lights, 3 bays of the range (3 lights), one gabled dormer,
                canted bay (4 lights) in the south-west corner, south-west wing with gable, cloister of 5 arches to Myron Taylor Hall.
  North, west   seen only in aerials and lidar: two gabled wings, two flat links, chimney on the gable of the north-east block, 3 rows of paired windows on the west.
Guessed: window rows on the north and west sides. The outline in measure.json also takes in the north end of Myron Taylor Hall, which is modelled there."""
from kit import *
from kit.parts import plan
from kit_ext import gothic as go

INFO = dict(slug='anabel-taylor-hall', name='Anabel Taylor Hall', osm=[400067755], year=1952, old=True, landmark=True, rotation=2.12, corner='se', eye='46,-6,24,3,13,60', sun=[125, 40])
V0 = -6.0; T48 = math.tan(rad(48)); YA = 2.35; XC = 19.79
LIME = ('limestone_smooth', (.95, .89, .77)); SLATE = ('slate_mixed', (1.15, 1.06, 1.16)); SOF = ('wood_weathered', (.42, .36, .32)); STEEL = ('paint_smooth', '#3a3c3e'); PAVE = ('bluestone_smooth', (.95, .98, .98))


def build(b):
    b.style(wall=('llenroc_ashlar', (1.02, .94, .80)), trim=LIME, roof=SLATE, frame=STEEL, metal='lead', iron='iron_black', door=('wood_door', (1.1, .8, .5)), gutter=('lead', (.75, .8, .82)))
    chapel(b); tower(b); north_east(b); north_range(b); west_wings(b); cloister(b)


def pair(w, h, n=2, tr=(), **k): return go.mull(w, h, n, tr, **dict(dict(light_head='flat', tooth=(.22, .13, .42)), **k))
def coped_end(b, w, half, z, rise=.22, **k): w.top = go.slope(w.L, w.L / 2, z + half * T48 + rise, z + .45, T48); return go.coped(b, w, w.top, **dict(dict(t=.42, h=.13, out=.05, kneel=(.08, .08)), **k))
def eave(b): return dict(overhang=.42, eave='thin', gutter=True, soffit=SOF)


# ------------------------------------------------------------------ chapel, chancel, apse
def chapel(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1, ze = 14.32, 25.17, -17.0, -.5, 13.22; m = b.mass(rect(x0, y0, x1, y1), ze, v0=V0, name='chapel'); m['N'].off(); E, W, S = m['E'], m['W'], m['S']; b.solid(rect(x0, y0, x1, y1), -1, 16); go.hat(b, m, rect(x0, y0 + .3, x1, 1.5), 48.4, ze, **eave(b)); coped_end(b, S, (x1 - x0) / 2, ze)
    win = go.Great(1.56, 5.75, rise=.95, splay=.2, depth=.42, groups=(2,), tiers=[(.55, 4.55, 'pointed')], top='foil', per=1, slope=.42, thin=.09, bw=.17, tooth=.13, course=.5, orders=2, hood=False, leads=(.12, .12)); ys = [-14.95 + 3.6 * k for k in range(4)]; E.put(win, [y - y0 for y in ys], 6.4); W.put(win, [y1 - y for y in ys], 6.4)
    if lod == 0:   # iron saddle bars across the lights
        for w, f in ((E, lambda y: y - y0), (W, lambda y: y1 - y)): [g.box(f(y) - .54, f(y) + .54, 6.4 + q - .012, 6.4 + q + .012, -.5, -.47, 'iron_black', F=w.F, bevel=0) for y in ys for q in (1.35, 2.15, 2.95, 3.75, 4.5)]
    E.band('cavetto', 12.86, h=.22, out=.12); W.band('cavetto', 12.86, h=.22, out=.12); W.put(pair(1.35, 1.5), [y1 - y for y in ys[1:]] + [y1 - ys[0]], 1.0)
    for w, u in ((E, (-1.0) - y0 - .25), (E, .75), (W, 1.9), (W, W.L - .75)): w.downpipe(u, 12.75, mat=('lead', (.8, .84, .86)), r=.06)
    # chancel, 1.7 m lower
    a0, a1, c0 = 15.28, 24.27, -23.22; zc = 12.66; c = b.mass(rect(a0, c0, a1, y0 + .1), zc, v0=V0, name='chancel'); c['N'].off(); go.hat(b, c, rect(a0, c0 + .3, a1, -15), 48.3, zc, **eave(b)); coped_end(b, c['S'], (a1 - a0) / 2, zc); b.solid(rect(a0, c0, a1, y0), -1, 15); slim = go.Great(1.0, 4.5, rise=.7, splay=.2, depth=.42, groups=(1,), tiers=[(.5, 3.7, 'pointed')], top='foil', per=1, slope=.36, bw=.15, tooth=.12, course=.5, orders=2, hood=False, leads=(.12, .12))
    c['E'].put(slim, -19.9 - c0, 7.0); c['W'].put(slim, (y0 + .1) + 19.9, 7.0)
    for w, f in ((c['E'], lambda y: y - c0), (c['W'], lambda y: y0 + .1 - y)): w.downpipe(f(-21.9), 12.2, mat=('lead', (.8, .84, .86)), r=.06); w.band('cavetto', 12.3, h=.2, out=.1)
    for k, w, f in (('E', E, lambda y: y - y0), ('W', W, lambda y: y1 - y)): go.gabled(b, w, f(-16.45), 1.0, ((11.3, .95), (13.2, .72)), rise=1.0)
    for w, f in ((c['E'], lambda y: y - c0), (c['W'], lambda y: y0 + .1 - y)): go.gabled(b, w, f(-22.68), 1.0, ((10.8, .95), (12.5, .72)), rise=.95)
    # apse: five sides of an octagon
    ap = 3.45; R = ngon(XC, c0, ap, 8, 0); q = [p for p in R if p[1] < c0 - .1]; O = [(XC - ap, c0 + .1)] + sorted(q, key=lambda p: p[0]) + [(XC + ap, c0 + .1)]; s = b.mass(O, 12.1, v0=V0, name='apse'); b.solid(O, 0, 12); faces = [w for w in s.walls if w.n[1] < -.3]; aw = go.Great(1.02, 4.05, rise=.7, splay=.2, depth=.4, groups=(1,), tiers=[(.45, 3.25, 'pointed')], top='foil', per=1, slope=.32, bw=.15, tooth=.12, course=.48, orders=2, hood=False, leads=(.12, .12))
    for w in s.walls:
        if w.n[1] > .9: w.off()
        elif w in faces: w.put(aw, w.L / 2, 6.9)
    s.band('string', 11.4, h=.22, out=.09); P = arr(O)[::1]; path = [p for p in O]; g.sweep(path, [(0, 0), (.06, 0), (.1, .06), (.1, .14), (0, .2)], LIME, z=12.05, turn=10, w=.55)
    tip = (XC, c0 + .25, 16.0); E_ = offset(arr(O), .16, closed=False); [g.face([(*p, 12.2), (*q_, 12.2), tip], SLATE, n=(*(arr([(p + q_)[0] / 2 - XC, (p + q_)[1] / 2 - c0 - .2])), 2.2)) for p, q_ in zip(E_[:-1], E_[1:])]
    if lod < 2: [g.tube([(*p, 12.23), (tip[0], tip[1], tip[2] + .03)], .045, 'lead', n=6) for p in E_[1:-1]]
    for p in O[1:-1]:   # buttresses on the corners
        n = unit(arr(p) - [XC, c0]); d = arr([-n[1], n[0]]); lo = None
        for t, dd in ((8.6, .75), (10.4, .55)):
            M = b.mass([arr(p) + n * dd - d * .36, arr(p) + n * dd + d * .36, arr(p) + d * .36 - n * .25, arr(p) - d * .36 - n * .25], t, lo, v0=V0, name='buttress'); M.is_part = True; lo = t; nx = .55 if t < 9 else -.02; g.plate(arr([(nx - .05, 0), (dd + .05, 0), (dd + .05, .1), (nx, .1 + (dd - nx) * 1.3), (nx - .05, .1 + (dd - nx) * 1.3)]), -.41, .41, LIME, F=Frame((*p, t), (*n, 0), (0, 0, 1)), back=True, bevel=.012, w=.55)
    # round stair in the angle of chapel and chancel, on the court side
    cx, cy, r = 14.35, -17.7, 1.55; O = ngon(cx, cy, r, 12, 0); t = b.mass(O, 7.35, v0=V0, name='stair'); [w.put(go.mull(.42, 1.1, 1, light_head='flat', tooth=(.12, .08, .4)), w.L / 2, 5.0) for w in t.walls if w.n[0] < -.85 or (w.n[1] < -.85)]; g.sweep(O, [(0, 0), (.06, .02), (.09, .12), (.09, .3), (.14, .36), (.14, .46), (0, .5)], LIME, z=6.95, closed=True, turn=12, w=.5); g.sweep(ngon(cx, cy, r + .14, 12, 0), [(0, 0), (-(r + .12), 1.65)], SLATE, z=7.42, closed=True, turn=16, bevel=0)


# ------------------------------------------------------------------ tower
def tower(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1 = 15.72, 23.85, -1.45, 6.05; zp = 25.72; m = b.mass(rect(x0, y0, x1, y1), zp, v0=V0, name='tower'); m.roof('flat', parapet=2.15, mat='roof_gravel', t=.5, cope_h=.12, cope_out=.05); E, S, W, N = m['E'], m['S'], m['W'], m['N']; u = YA - y0; m.band('string', 23.05, h=.26, out=.12)
    Tz = [((23.2, -1.05), 26.5), ((23.2, 5.65), 25.95), ((16.3, 5.65), 25.95), ((16.3, -1.05), 25.95)]
    for (cx, cy), zt in Tz:
        o = ngon(cx, cy, 1.24, 8, 0); q = b.mass(o, zt, v0=V0, name='turret'); q.band('string', 23.05, h=.26, out=.12); g.sweep(o, [(0, 0), (.05, .0), (.05, .1), (-.35, .2), (-1.2, .24)], LIME, z=zt - .02, closed=True, turn=10, w=.6)
    # little carved bosses under the string
    if lod == 0: [go.rosette(g, w.F.at(q, 22.98, .02), .13, LIME) for w in (E, S, W, N) for q in np.linspace(1.75, w.L - 1.75, 8)]
    # the two tall windows of the front, their sills and the middle pier with its shaft
    tall = go.Great(1.06, 6.9, rise=.62, splay=.26, depth=.6, groups=(1,), tiers=[(2.05, 4.85, 'pointed')], top='foil', per=2, slope=.05, bw=.17, tooth=.12, course=.5, orders=3, hood=False, leads=(.12, .12)); us = [u - 1.33, u + 1.33]; E.put(tall, us, 14.95); W.put(tall, [W.L / 2 - 1.33, W.L / 2 + 1.33], 14.95)
    sm = go.Great(.62, 1.85, rise=.42, splay=.15, depth=.35, groups=(1,), tiers=[(.12, 1.3, 'pointed')], top='foil', per=1, slope=.1, bw=.12, tooth=.08, course=.4, orders=2, hood=False, leads=(.12, .12)); E.put(sm, us, 11.25)
    for w, c in ((E, us), (W, [W.L / 2 - 1.33, W.L / 2 + 1.33])):
        for q in c if lod < 2 else (): g.plate(sbox(q - .29, 15.0, q + .29, 16.95).difference(Polygon(opening_ring(.42, 1.5, 'tudor', .14, 5) + [q, 15.05])), -.66, -.56, LIME, F=w.F, bevel=.01); g.plate(rect(q - .22, 15.0, q + .22, 16.6), -.7, -.66, b.sty['wall'], F=w.F, sides=False, bevel=0); g.box(q - .3, q + .3, 16.82, 16.98, -.62, -.42, LIME, F=w.F, bevel=.02)
    for a, c in ((1.32, u - .36), (u + .36, E.L - 1.3)): g.sweep([E.xy(a), E.xy(c)], [(0, -.02), (.42, 0), (.42, .14), (.36, .2), (.02, .82), (0, .82)], LIME, z=14.05, w=.78)
    E.buttress(u, .7, ((14.4, .62), (19.6, .42)), cap=.05); S.buttress(S.L / 2 + .2, .7, ((25.0, .3),), cap=.2, v0=13); N.buttress(N.L / 2, .7, ((25.0, .3),), cap=.2, v0=15); W.buttress(W.L / 2, .7, ((25.0, .3),), cap=.2, v0=13)
    F = plan(E, u, 0)
    if lod < 2:
        g.box(-.42, .42, -.5, .05, 19.6, 20.25, LIME, F=F, bevel=.02); g.box(-.47, .47, -.55, .05, 20.12, 20.28, LIME, F=F, bevel=.03); g.prism(ngon(0, -.24, .2, 8, 0), 20.25, 23.2, LIME, F=F); g.sweep(ngon(0, -.24, .22, 8, 0), [(0, 0), (-.17, 2.4)], LIME, F=F, z=23.2, closed=True, bevel=0)
        if lod == 0: go.rosette(g, E.F.at(u, 19.92, .5), .2, LIME); [g.plate(ccw([(-.3 * s, 22.9), (0, 23.6), (.3 * s, 22.9)]) if 0 else ccw([(-.24, 22.9), (.24, 22.9), (0, 23.7)]), .4, .5, LIME, F=E.F.at(u, 0, 0), bevel=.01) for s in (1,)]; [g.ball((s * .17 * (1 - k / 7), -.46 + .03 * k, 23.55 + .3 * k), .055, LIME, F, n=6) for k in range(6) for s in (-1, 1)]; g.ball((0, -.2, 25.65), .1, LIME, F, n=8)
    for w, c in ((S, [S.L / 2 - 1.25, S.L / 2 + 1.65]), (N, [N.L / 2 - 1.45, N.L / 2 + 1.45])): w.put(go.Great(.72, 2.0, rise=.5, splay=.16, depth=.35, groups=(1,), tiers=[(.12, 1.4, 'pointed')], top='foil', per=1, slope=.1, bw=.13, tooth=.1, course=.4, orders=2, hood=False, leads=(.12, .12)), c, 19.6)
    b.plant(18.2, 1.0, 2.2, 1.6, 1.1, z=23.57); b.plant(20.6, 3.4, 1.4, 1.4, 1.5, z=23.57, kind='fan'); b.solid(rect(x0, y0, x1, y1), 0, 26)
    portal(b, E, u)


def portal(b, E, u):
    g = b.g; lod = b.lod; xf = 25.4; zf = 4.17; y0, y1 = YA - 3.0, YA + 3.0; m = b.mass(rect(23.8, y0, xf, y1), 10.35, v0=V0, name='portal'); m['W'].off(); w = m['E']; c = w.L / 2; H = 10.95
    w.put(go.Portal2((4.1, 4.98, 2.35), (2.7, 3.58, 1.6), D=1.3, door=go.OakDoor(2.7, 3.58, 1.6)), c, zf); g.box(-1, 1, -1, 1, 0, .01, LIME) if 0 else None
    go.flags(g, (24.05, xf + .1, YA - 1.75, YA + 1.75), zf, .06, PAVE, None, (0, 0, 0, 0)) if lod == 0 else g.box(24.05, xf + .1, YA - 1.75, YA + 1.75, zf - .06, zf, PAVE, skip='d')
    A = Polygon(opening_ring(4.1, 4.98, 'pointed', 2.35, 14) + [c, zf]); S = sbox(c - 2.2, zf, c + 2.2, 9.24).difference(A)
    if lod < 2:
        for q in polys(S): g.plate(q, -.04, .03, LIME, F=w.F, bevel=.01)
        for s in (-1, 1):   # medallions
            F = w.F.at(c + s * 1.72, 8.68, .03); g.lathe([(.46, 0), (.46, .07), (.38, .1), (.35, .05), (.0, .05)], LIME, F, seg_=[32, 10][lod], bevel=0)
            if lod == 0: g.plate(Polygon(circle(0, 0, .36, 28)).difference(foil6(.34)), .04, .085, LIME, F=F, bevel=.008); g.lathe([(.23, .05), (.23, .1), (.19, .1), (.19, .06)], LIME, F, seg_=28, bevel=0); go.shield(g, F.at(0, 0, .05), .22, .27, LIME, .04, 'book') if s < 0 else g.lathe([(.18, .06), (.12, .1), (0, .115)], LIME, F, seg_=20, bevel=0, smooth=70)
            if lod == 0:
                for i, (dx, dy) in enumerate(((.62, .1), (.95, .28), (.35, -.62), (.12, -.95))): g.tube([(-s * (dx - .16) , dy - .1, .02), (-s * dx, dy + .04, .05), (-s * (dx + .2), dy + .02, .02)], .055, LIME, F, n=6)
        g.box(c - 2.2, c + 2.2, 9.24, 9.72, -.04, .05, LIME, F=w.F, bevel=.01); g.sweep([w.xy(c - 2.25), w.xy(c + 2.25)], [(0, 0), (.1, .02), (.16, .1), (.12, .16), (0, .2)], LIME, z=9.72, w=.75)
        # blind balustrade, coping with an ogee in the middle
        g.box(c - 2.2, c + 2.2, 9.9, H - .12, -.25, -.02, LIME, F=w.F, skip='', bevel=.01); g.sweep([w.xy(0), w.xy(c - .5)], [(-.3, 0), (.1, 0), (.14, .06), (.08, .14), (-.3, .16)], LIME, z=H - .14, w=.75); g.sweep([w.xy(c + .5), w.xy(w.L)], [(-.3, 0), (.1, 0), (.14, .06), (.08, .14), (-.3, .16)], LIME, z=H - .14, w=.75); t = np.linspace(-1, 1, 13); g.sweep(np.stack([c - t * .5, H - .06 + .28 * np.cos(t * math.pi / 2) ** 1.5], 1), [(-.08, -.3), (.08, -.3), (.08, .12), (-.08, .12), (-.08, -.3)], LIME, F=w.F, turn=60)
        if lod == 0: [g.plate(go.light(c - 1.96 + .28 * k, .2, 9.96, 10.62, 'pointed', False), -.02, -.012, LIME, F=w.F, bevel=0, sides=False, tint=arr([.7] * 3)) for k in range(15)]; go.rosette(g, w.F.at(c, H + .12, .08), .17, LIME); g.ball((c, H + .42, .0), .1, LIME, w.F, n=8)
        for s in (-1, 1):   # stone caps on the rubble strips beside the field
            x = c + s * 2.62
            for z0, z1, e in ((9.6, 10.0, .04), (10.3, 10.95, .02), (10.95, 11.05, .09)): g.box(x - .4 - e, x + .4 + e, z0, z1, -.6, .03 + e, LIME, F=w.F, bevel=.02)
    if lod == 0:
        b.letters(w.F.at(c, 9.49, .05), 'ANABEL TAYLOR HALL', .3, raised=.022, font='uncial', track=.12, mat=LIME); [b.letters(w.F.at(c - 1.9, z, .05), q, .085, raised=.015, font='uncial', track=.06, mat=LIME) for z, q in ((9.56, 'ERECTED AND'), (9.42, 'DEDICATED'))]; r = g.rng
        for z in (9.56, 9.42):   # worn lines at the right end, not legible in any photograph
            q = c + 1.6
            while q < c + 2.12: k = r.uniform(.02, .05); g.box(q, q + k * .6, z - .04, z + .04, .05, .063, LIME, F=w.F, bevel=.002); q += k + .015
        banner(b, w, c)
    # buttresses with stone gables: tall pair on the tower, low pair in front
    for s in (-1, 1): go.gabled(b, E, u + s * 3.45, 1.4, ((15.2, 1.4),), rise=1.35); go.gabled(b, E, u + s * 3.65, 1.4, ((5.35, 2.38), (11.1, 2.2)), rise=1.3)


def foil6(r): return openings.foil(0, 0, r, 6, 0)


def banner(b, w, c):
    """Red cloth with eight signs of faith and two lines of text."""
    g = b.g; red, wh = ('canvas', '#c9354f'), ('canvas', '#f7f2ee'); F = w.F.at(c, 9.95, .13); g.plate(rect(-2.12, 0, 2.12, .92), 0, .012, red, F=F, back=True, bevel=0); T = lambda t, y, h: b.letters(F.at(0, y, .012), t, h, mat=wh, raised=.002, font='serif', track=.16); T('FOSTERING INTERFAITH COMMUNITY SINCE 1929', .81, .062); T('CORNELL UNITED RELIGIOUS WORK', .11, .068); P = lambda q, x: g.plate(shapely.affinity.translate(q, x, .46), .011, .015, wh, F=F, bevel=0); C = lambda r, n=20, x=0, y=0: Polygon(circle(x, y, r, n)); star = lambda n, r, k: Polygon([(math.cos(i * math.pi / n + math.pi / 2) * r * (1 if i % 2 == 0 else k), math.sin(i * math.pi / n + math.pi / 2) * r * (1 if i % 2 == 0 else k)) for i in range(2 * n)]); X = np.linspace(-1.68, 1.68, 8); L = lambda a, e, t=.018: shapely.LineString([a, e]).buffer(t / 2, cap_style=2)
    P(star(9, .16, .74).difference(C(.075)), X[0]); tr = lambda f: Polygon([(.15 * math.cos(f + k * TAU_ / 3), .15 * math.sin(f + k * TAU_ / 3)) for k in range(3)]); P(shapely.unary_union([t.difference(t.buffer(-.022)) for t in (tr(math.pi / 2), tr(-math.pi / 2))]), X[1]); P(C(.15).difference(C(.125, 20, .055)), X[2]); P(shapely.affinity.translate(star(5, .05, .4), .11, 0), X[2]); P(C(.115), X[3]); [P(C(.115, 20, s * .2).difference(C(.12, 20, s * .115)), X[3]) for s in (-1, 1)]; P(C(.15).difference(C(.132)), X[4]); P(shapely.unary_union([Polygon([(-.08, 0), (.08, 0), (.04, -.06), (-.04, -.06)]), L((0, -.12), (0, -.05)), C(.03, 10, 0, .05)]), X[4]); P(shapely.unary_union([C(.12).difference(C(.095)), C(.03)] + [L((0, 0), (.16 * math.cos(k), .16 * math.sin(k))) for k in np.arange(8) * math.pi / 4]), X[5]); P(shapely.unary_union([sbox(-.02, -.16, .02, .15), sbox(-.09, .03, .09, .07)]), X[6]); P(shapely.unary_union([C(.07, 14, -.04, .05).difference(C(.045, 14, -.04, .05)).difference(sbox(-.2, .0, -.04, .1)), C(.08, 14, -.04, -.06).difference(C(.054, 14, -.04, -.06)).difference(sbox(-.2, -.06, -.04, .1)), C(.06, 14, .09, -.02).difference(C(.036, 14, .09, -.02)), C(.018, 8, .06, .15)]), X[7])


TAU_ = 2 * math.pi


# ------------------------------------------------------------------ north-east block
def north_east(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1, ze = 12.6, 26.95, 8.35, 17.55, 11.55; yc = (y0 + y1) / 2; m = b.mass(rect(x0, y0, x1, y1), ze, v0=V0, name='north-east'); b.solid(rect(x0, y0, x1, y1), -1, 14); go.hat(b, m, rect(x0 - 2, y0, x1 - .3, y1), 48, ze, (1, 3), **eave(b)); E, N, S, W = (m[k] for k in 'ENSW'); T = go.slope(E.L, E.L / 2, 17.1, 13.4, T48); E.top = T; go.coped(b, E, T, t=.5, h=.14, out=.05, kneel=(.0, .1)); W.top = [(0, ze), (W.L / 2, ze + 5.1), (W.L, ze)]
    if lod < 2: g.box(E.L - .9, E.L + .1, 13.05, 13.75, -.5, .1, LIME, F=E.F, bevel=.03); go.rosette(g, E.F.at(E.L - .4, 13.35, .1), .16, LIME); E.band('string', 12.45, u0=5.9, h=.14, out=.06); E.band('string', 12.45, u0=0, u1=3.3, h=.14, out=.06)
    # square bay: four lights in three tiers, flat stone roof; two lights over it, a slit
    d = b.mass(rect(x1 - .1, yc - 2.35, x1 + .55, yc + 2.35), 9.35, v0=V0, name='bay'); d['W'].off(); f = d['E']; f.put(go.mull(3.7, 4.05, 4, (1.4, 2.72), light_head='tudor', recess=.22, tooth=(.28, .2, .45)), f.L / 2, 5.05); d.cap(9.35, LIME); d.band('string', 9.2, h=.24, out=.1); E.put(pair(1.9, 1.5, 2, light_head='tudor', label=True), yc - y0, 10.95); E.put(go.mull(.4, 1.25, 1, light_head='flat', tooth=(.12, .08, .4)), yc - y0, 14.1)
    E.buttress(E.L - .55, .9, ((10.3, .55),), cap=.35); E.buttress(.55, .9, ((10.3, .55),), cap=.35)
    N.put(pair(1.7, 1.75, 3), [1.6, 12.9], [8.7, 5.2]); S.put(pair(1.5, 1.6), S.L - 1.6, [8.9, 5.3]); W.put(pair(1.6, 1.6), 5.6, [8.9])
    for w, q in ((N, .35), (S, S.L - .3)): w.downpipe(q, 11.1, mat=('lead', (.8, .84, .86)), r=.06)
    # chimney gable on the north
    k = b.mass(rect(16.3, y1 - .1, 23.45, 19.8), 10.95, v0=V0, name='chimney gable'); k['S'].off(); go.hat(b, k, rect(16.3, 13.4, 23.45, 19.6), 47, 10.95, **eave(b)); coped_end(b, k['N'], 3.55, 10.95); k['N'].put(pair(1.3, 1.6), [1.35, 5.8], [7.4, 4.6]); q = b.mass(rect(18.7, 18.75, 21.05, 19.95), 15.9, v0=V0, name='chimney foot'); q.is_part = True; g.sweep(rect(18.7, 18.75, 21.05, 19.95), [(0, 0), (.06, 0), (.06, .1), (-.12, .34)], LIME, z=15.9, closed=True, w=.6); go.stack(b, 18.85, 20.9, 18.88, 19.82, 16.1, 17.95, 3)
    # flat link beside it
    l = b.mass(rect(8.35, 14.4, x0 + .05, 17.85), 8.3, v0=V0, name='link'); l['S'].off(); l.roof('flat', parapet=.45, mat='roof_membrane', t=.35); l['N'].put(pair(1.7, 1.6, 3), l['N'].L / 2, 5.4); l['N'].put(door(1.4, 2.3, head='tudor', leaves=2, style='glazed', rows=4, over=None, surround=('stone', 'hood'), sw=.2), l['N'].L / 2, b.ground(10.5, 18.6) + .12); l['W'].put(pair(1.2, 1.5), 1.7, 5.4)


# ------------------------------------------------------------------ north range
def north_range(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1 = -26.27, 15.9, .2, 14.42; ze = 10.88; m = b.mass(rect(x0, y0, x1, y1), ze, v0=V0, name='north range'); m['E'].off(); S, N, W = m['S'], m['N'], m['W']; b.solid(rect(x0, y0, x1, y1), -4, 14); r = roofs.make(b, m, 'gable', 48, ring=rect(x0, y0, x1 + 2, y1), gables=[1], verge=0, **eave(b)); r.gables = set(); s = lambda x: x - x0; n = lambda x: x1 - x
    three = pair(2.05, 1.72, 3); xs = [-7.0, -2.3, 2.1, 6.6]; S.put(three, [s(x) for x in xs], 8.75); S.put(pair(2.05, 2.35, 3, (1.25,)), [s(x) for x in (-7.0, 2.1, 6.6)], 5.3); S.put(go.mull(.6, .8, 1, light_head='flat', tooth=(.12, .1, .4)), s(-1.8), 6.9); S.put(three, [s(x) for x in (-7.0, 2.1, 6.6)], 2.3); S.put(door(1.5, 2.3, head='tudor', leaves=2, style='glazed', rows=4, over=None, surround='stone', sw=.2), s(-2.3), .1)
    r.dormers('S', pair(1.7, 1.3, 3, surround=('stone',), sw=.12, sill=None, recess=.12), at=[s(6.25) + .42], w=2.5, h=1.95, up=.15, kind='gable', pitch=46, wall=b.sty['wall'], cheek=SLATE, overhang=.1, eave='thin', soffit=SOF); xn = [-7.8 + 3.1 * k for k in range(5)]; N.put(pair(1.5, 1.65), [n(x) for x in xn], [8.6, 5.1, 1.75]); r.dormers('N', pair(1.7, 1.3, 3, surround=('stone',), sw=.12, sill=None, recess=.12), at=[x1 + 2 - x + .42 for x in (-1.6, 9.4)], w=2.5, h=1.95, up=.15, kind='gable', pitch=46, wall=b.sty['wall'], cheek=SLATE, overhang=.1, eave='thin', soffit=SOF)
    for x in (-9.3, 4.4): S.downpipe(s(x), 10.5, mat=('lead', (.8, .84, .86)), r=.06)
    for x in (-9.6, 7.9): N.downpipe(n(x), 10.5, mat=('lead', (.8, .84, .86)), r=.06)
    # west end: hipped, with a gable in the middle
    c = (y1 - y0) / 2; W.top = [(0, ze), (c - 4.6, ze), (c, 16.5), (c + 4.6, ze), (W.L, ze)]; go.hat(b, m, rect(x0 - .5, y0 + c - 4.6, -18, y0 + c + 4.6), math.degrees(math.atan((16.5 - ze) / 4.6)), ze, (1, 3), box=sbox(x0 + .02, -99, 99, 99)); g.sweep(arr([(c + 4.7, ze - .05), (c, 16.56), (c - 4.7, ze - .05)]), [(0, -.3), (.06, -.3), (.06, .06), (0, .06)], LIME, F=W.F, w=.5) if lod == 0 else None
    W.put(pair(1.7, 1.8, 3), [2.4, 5.55, 8.7, 11.85], [8.2, 4.7, 1.2]); W.put(pair(1.3, 1.6), [2.4, 5.55, 8.7, 11.85], -2.3); W.put(pair(1.7, 1.7, 3, label=True), c, 12.0)
    # canted stair tower in the corner by the chapel
    q = b.mass([(9.75, y0 + .05), (9.75, -1.0), (10.95, -2.2), (14.4, -2.2), (14.4, y0 + .05)], 12.9, v0=V0, name='stair tower'); q['N'].off(); q['E'].off(); q.roof('flat', parapet=.5, mat='roof_membrane', t=.35, cope_h=.12); q.band('string', 12.1, h=.2, out=.08); q.band('string', 10.55, h=.16, out=.06); f = q['S']; f.put(pair(1.75, 1.35, 3), 1.75, 10.72); f.put(pair(1.75, 1.35, 3), 1.75, 8.35); f.put(pair(1.75, 2.2, 3, (1.1,)), 1.75, 4.6); f.put(pair(1.75, 1.4, 3), 1.75, 1.6); g.plate(rect(.8, 6.95, 2.7, 8.2), -.03, .015, LIME, F=f.F, bevel=.006) if lod < 2 else None


# ------------------------------------------------------------------ wings on the west
def west_wings(b):
    g = b.g; lod = b.lod; x0, x1, y0, ze = -24.36, -14.38, -10.54, 8.28; m = b.mass(rect(x0, y0, x1, .3), ze, v0=V0, name='south-west wing'); m['N'].off(); S, E, W = m['S'], m['E'], m['W']; b.solid(rect(x0, y0, x1, .3), -4, 11); go.hat(b, m, rect(x0, y0 + .3, x1, 6), 48.1, ze, **eave(b)); coped_end(b, S, (x1 - x0) / 2, ze); S.put(pair(1.0, 1.05, light_head='tudor'), S.L / 2, 10.4); S.put(pair(1.35, 1.75), [2.0, S.L - 1.6], 5.6); S.put(pair(1.35, 1.75), S.L - 1.4, 1.5); W.put(pair(1.6, 1.75), [1.9, 5.4, 8.9], [5.6, 2.0]); W.put(pair(1.3, 1.5), [1.9, 5.4, 8.9], -1.9); E.put(pair(1.3, 1.75), 1.75, [5.6, 1.7])
    k = b.mass([(-14.6, .3), (-14.6, -6.91), (-11.45, -6.91), (-10.17, -5.6), (-10.17, .3)], 10.95, v0=V0, name='corner bay'); k['N'].off(); k['W'].off(); k.roof('flat', parapet=.42, mat=('roof_membrane', '#cfd0cb'), t=.35, cope_h=.12); k.band('string', 9.9, h=.18, out=.07); f = k['S']; f.put(pair(2.3, 1.55, 4), f.L / 2, 8.1); f.put(pair(2.3, 2.3, 4, (1.2,)), f.L / 2, 4.5); f.put(pair(2.3, 1.7, 4), f.L / 2, 1.3); e = k['E']; e.put(pair(1.9, 1.55, 3), e.L / 2, 8.1); e.put(pair(1.9, 2.3, 3, (1.2,)), e.L / 2, 4.5); e.put(pair(1.9, 1.7, 3), e.L / 2, 1.3); b.solid(rect(-14.6, -6.9, -10.2, 0), -1, 11)
    # north-west wing with a flat annexe
    n = b.mass(rect(-23.25, 14.3, -13.75, 18.25), 8.35, v0=V0, name='north-west wing'); n['S'].off(); go.hat(b, n, rect(-23.25, 9.5, -13.75, 17.95), 47.9, 8.35, **eave(b)); coped_end(b, n['N'], 4.75, 8.35); w = n['N']; w.put(pair(1.0, 1.05, light_head='tudor'), w.L / 2, 10.5); w.put(pair(1.5, 1.7), [2.2, w.L / 2, w.L - 2.2], [5.4, 2.0]); n['W'].put(pair(1.3, 1.7), 2.0, [5.4, 2.0]); b.solid(rect(-23.25, 14.3, -13.75, 18.25), -3, 11)
    a = b.mass(rect(-13.8, 14.3, -10.86, 18.2), 8.5, v0=V0, name='annexe'); a['S'].off(); a['W'].off(); a.roof('flat', parapet=.62, mat='roof_membrane', t=.35); a['N'].put(pair(1.4, 1.6), 1.45, [5.5, 2.0]); a['E'].put(door(1.2, 2.3, leaves=1, style='panel', over=None, surround='stone', sw=.18), 2.2, b.ground(-10, 16.4) + .1)


def cloister(b):
    g = b.g; lod = b.lod; x0, x1, y0, y1 = -21.15, -17.75, -28.75, -10.4; m = b.mass(rect(x0, y0, x1, y1), 4.0, v0=V0, name='cloister'); m.hide('N', 'S'); go.hat(b, m, rect(x0, y0, x1, y1), 45.5, 4.0, overhang=.3, eave='thin', gutter=True, soffit=SOF); E, W = m['E'], m['W']; f = E.bays(5); E.put(go.Deep(1.75, 2.85, 'pointed', 1.0, splay=.1, depth=1.6, orders=1, bw=.2, tooth=0), f, .08); W.put(pair(1.4, 1.5), W.bays(5), 1.4); b.solid(rect(x0, y0, x1 - .9, y1), -1, 4); [E.buttress(q, .5, ((2.6, .4),), cap=.3) for q in (f[:-1] + f[1:]) / 2]
    s = b.mass(rect(-28.3, -28.75, x0 + .05, -23.9), 9.2, v0=V0, name='link to Myron Taylor'); s['S'].off(); s.roof('flat', parapet=.45, mat='roof_membrane', t=.35); s['N'].put(pair(1.5, 1.7), [2.0, 5.2], [5.6, 1.9]); s['W'].put(pair(1.4, 1.7), 2.4, [5.6, 1.9, -1.8]); b.solid(rect(-28.3, -28.75, x0, -23.9), -4, 9)
