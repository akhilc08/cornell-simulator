"""Space Sciences Building, 1966, two floors added in 1987. A dark glass box hung between two brick service towers.

Counted and measured from photographs (kit_ext/sciences_photo.py) and lidar. x east, y north, z above 263.15.
  Glass box     x -14.4 to 13.4, y -12.45 to 12.35. Concrete floor bands at 3.05-3.95, 7.25-8.0, 11.3-12.05 (this one missing between u 9.6 and 18.0).
                Three old floors: thin bronze fins at uneven steps, wide at the corners, narrow between. New floors: grid of 18 columns, the same uneven rhythm from left to right on
                both fronts (1.85 1.85 1.2 1.15 2.15 1.25 1.1 1.85 1.2 1.15 1.8 1.1 1.2 2.1 1.1 1.25 1.8 1.9), rows .75 pale, .95 dark, 1.15 window, 1.0 dark. Concrete roof edge 23.25-24.1.
  East tower    x 9.5 to 17.8, y -7.9 to 8.0, top 28.05: ribbon window 20.7-23.4, two slots, tile course 15.6-16.5, four louvres, name. Returns: louvre, two louvred windows.
  West tower    x -17.45 to -11.0, top 29.3. Ground floor: brick panels between pairs of concrete piers, 2.6 m back. Entrance on the south.
Guessed: west face of the west tower (as the east tower), ground floor of the south front apart from the entrance, roof pipes. The dish is measured."""
from kit import *
from kit_ext import sciences as sc
from kit.openings import tone
from shapely.geometry import Polygon

INFO = dict(slug='space-sciences', rotation=1.96, name='Space Sciences Building', osm=[107869129], year=1967, old=False, corner='ne', eye='36,31,4,4,13,62', sun=[60, 38])
BRICK, UPPER, TILE, CONC = ('brick_brown', (1., .92, .88)), ('brick_red_new', (.86, .80, .76)), ('terracotta', (.62, .60, .66)), ('concrete_precast', (1., .90, .69))
BZ, SPD, PALE, TAN = ('metal_dark', (.95, .85, .78)), ('spandrel_glass', '#4b545c'), ('enamel_panel', '#a9bcc0'), ('paint_smooth', '#8d8565')
W18 = [1.85, 1.85, 1.2, 1.15, 2.15, 1.25, 1.1, 1.85, 1.2, 1.15, 1.8, 1.1, 1.2, 2.1, 1.1, 1.25, 1.8, 1.9]; X18 = np.concatenate([[0], np.cumsum(W18)]); FIN = [.86, .76, .66, .56, .5, .42, .34, .3, .3, .3, .34, .42, .52, .58, .5, .42, .34, .3, .3]
X0, X1, Y0, Y1 = -14.4, 13.4, -12.45, 12.35


def fins(L):
    """Fin lines of a wall: wide panes at both corners, narrow ones in between, in waves."""
    x = [0.]; i = 0
    while x[-1] < L / 2: x.append(x[-1] + FIN[i % len(FIN)]); i += 1
    h = arr(x[:-1]); h = h * (L / 2) / h[-1] if h[-1] else h; return list(h) + [L - v for v in h[::-1][1:]]


def build(b):
    lod = b.lod; b.style(wall=BRICK, trim=CONC, roof='roof_gravel', frame=BZ, metal='aluminium', door=BZ); box_(b, lod); towers(b, lod); under(b, lod); roof_(b, lod)


# ------------------------------------------------------------------ glass box
def box_(b, lod):
    g = b.g; m = b.mass(rect(X0, Y0, X1, Y1), top=24.1, bottom=3.05, wall=CONC, name='box'); L = X1 - X0; k = L / X18[-1]; Xs = list(X18 * k); a, c = Xs[6], Xs[12]; rows_ = [15.25, 16.0, 17.0, 18.15, 19.15, 19.9, 20.9, 22.05, 23.2]; new = lambda i, j: {0: PALE, 1: SPD, 3: SPD}.get(j % 4)
    for s in 'NS':
        w = m[s]; F = fins(L)
        for z0, z1 in ((3.97, 7.2), (8.02, 11.27)): w.put(finned(F, z1 - z0), L / 2, z0)
        for p, q in ((0, 6), (12, 18)):   # third floor: old outside, new in the middle
            u0, u1 = Xs[p], Xs[q]; f = [u for u in F if u0 - .05 <= u <= u1 + .05]; f = [u0] + [u for u in f if u0 + .15 < u < u1 - .15] + [u1]; w.put(finned([u - u0 for u in f], 3.12), (u0 + u1) / 2, 12.07)
        w.put(sc.Grid([u - a for u in Xs[6:13]], [11.29, 12.0, 13.05, 14.25, 15.25], solid=new, rows=[(2, 3)], per=2, mull=.07, hmull=.06, cap=.03, mat=BZ, recess=.12, lit=.55), (a + c) / 2, 11.29)
        w.put(sc.Grid(Xs, rows_, solid=new, rows=[(2, 3), (6, 7)], per=2, mull=.07, hmull=.06, cap=.03, mat=BZ, recess=.12, lit=.55), L / 2, rows_[0])
        for u in ((0, a), (c, L)): band_(b, w, u, 11.27, 12.06)
        band_(b, w, (0, L), 7.2, 8.02); g.box(-.03, L + .03, 3.05, 3.72, -.05, .12, CONC, F=w.F, bevel=.015); g.box(-.05, L + .05, 3.72, 3.95, -.05, .2, CONC, F=w.F, bevel=.02)
        band_(b, w, (0, L), 23.22, 24.1, top=True)
    for s, sg in (('E', 1), ('W', -1)):   # short returns beside the towers
        w = m[s]; H = [(0, 4.45), (w.L - 4.3, w.L)] if sg > 0 else [(0, 4.3), (w.L - 4.4, w.L)]; br = lambda i, j: {0: ('brick_brown', (.7, .7, .7)), 1: SPD, 3: SPD}.get(j % 4)
        for u0, u1 in H:
            ed = u0 == 0; lw = u1 - u0; f = [0, .75, 1.45, 2.05, 2.6, 3.1, 3.5, 3.85]; f = [v for v in f if v < lw - .3] + [lw]; f = f if ed else [lw - v for v in f[::-1]]; mid = (u0 + u1) / 2
            for z0, z1 in ((3.97, 7.2), (8.02, 11.27), (12.07, 15.19)): w.put(finned(f, z1 - z0), mid, z0)
            q = [0, 1.75, 3.5, lw] if ed else [0, lw - 3.5, lw - 1.75, lw]; w.put(sc.Grid(q, rows_, solid=br, rows=[(2, 3), (6, 7)], per=2, mull=.07, hmull=.06, cap=.03, mat=BZ, recess=.12, lit=.55), mid, rows_[0])
            for z0, z1 in ((7.2, 8.02), (11.27, 12.06)): band_(b, w, (u0, u1), z0, z1)
            band_(b, w, (u0, u1), 23.22, 24.1, top=True); g.box(u0 - .03, u1 + .03, 3.05, 3.72, -.05, .12, CONC, F=w.F, bevel=.015); g.box(u0 - .05, u1 + .05, 3.72, 3.95, -.05, .2, CONC, F=w.F, bevel=.02)
    g.face([(X0, Y0, 3.05), (X1, Y0, 3.05), (X1, Y1, 3.05), (X0, Y1, 3.05)], ('stucco', '#b7ab8d'), n=(0, 0, -1)); m.roof('flat', parapet=.24, mat=('roof_gravel', (1, .97, .88)), cope=CONC, cope_h=.05, t=.35, inner=CONC)


def band_(b, w, u, z0, z1, top=False):
    """Floor band with two fillets, as cast: a deep upper lip, a thin lower one."""
    g = b.g; a, c = u; e = .05; F = w.F
    if top: g.box(a - e, c + e, z0 + .12, z1, -.05, .17, CONC, F=F, bevel=.015); g.box(a - e, c + e, z0, z0 + .12, -.05, .06, CONC, F=F, skip='b', bevel=.01); return
    g.box(a, c, z0, z1, -.05, .06, CONC, F=F, skip='b', bevel=0); g.box(a - e, c + e, z1 - .2, z1, -.05, .2, CONC, F=F, bevel=.02); g.box(a - e, c + e, z0, z0 + .1, -.05, .13, CONC, F=F, bevel=.015)


def finned(X, H):
    """Old bronze front: deep thin fins at uneven steps, panes in two depths, a sill panel under the opening ones."""
    n = len(X) - 1; heavy = {i: (.055, .13, TAN if i % 2 == 0 and b_ % 3 else BZ) for b_, i in enumerate(range(len(X)))}; return sc.Grid(X, [0, .26, H], heavy=heavy, mull=.05, hmull=.05, mat=BZ, recess=.14, solid=lambda i, j: (SPD if (i * 7) % 3 else BZ) if j == 0 else None, rows=[(1, 2)], per=1, lit=.45)


# ------------------------------------------------------------------ brick towers
def towers(b, lod):
    g = b.g; lv = lambda w, h: louvre(w, h, frame=('metal_dark', (.8, .8, .8)), step=.11, recess=.14, sill=None); gn = lambda w, h, n: sc.Grid(list(np.linspace(0, w, n + 1)), [0, h], mull=.05, mat=sc.STEEL, recess=.2, lit=.4)
    for x0, x1, y0, y1, top, side in ((9.5, 17.8, -7.9, 8.0, 28.05, 'E'), (-17.45, -11.0, -7.9, 7.75, 29.3, 'W')):
        m = b.mass(rect(x0, y0, x1, y1), top=16.52, name='tower' + side); u_ = b.mass(rect(x0, y0, x1, y1), top=top, bottom=16.5, wall=UPPER, name='upper' + side); w, v = m[side], u_[side]; L = w.L; f = (lambda u: u) if side == 'E' else (lambda u: L - u)
        rb = [0, .5, 2.3, 4.2, 4.7, 6.35, 8.0, 8.5, 10.35, 12.25, 12.7]; v.put(sc.Grid(rb, [0, 2.7], mull=.07, mat=BZ, recess=.12, lit=.5, reveal=UPPER), f(7.55), 20.7); v.put(sc.Grid([0, .55], [0, 1.85], mull=.06, mat=BZ, recess=.14, reveal=UPPER), [f(5.48), f(9.32)], 17.0); w.put(lv(2.5, 1.0), f(12.5), [2.25, 6.45, 10.7, 14.5]); sl = [(w, f(12.5), z, 2.5) for z in (2.25, 6.45, 10.7, 14.5)] + [(v, f(7.55), 20.7, 12.7)]
        for s in 'NS':
            p, q = m[s], u_[s]; far = (s == 'N') == (side == 'E'); fx = (lambda d, W: d) if far else (lambda d, W: W.L - d); q.put(lv(3.4, 2.4), fx(2.5, q), 24.4); p.put(gn(3.4, 1.85, 3), fx(2.35, p), [4.2, 12.2]); sl += [(q, fx(2.5, q), 24.4, 3.4)] + [(p, fx(2.35, p), z, 3.4) for z in (4.2, 12.2)]
            if lod < 2:
                for z in (4.2, 12.2):   # fixed green-grey blades in front of the glass
                    for k in range(15 if lod == 0 else 0): g.box(fx(2.35, p) - 1.68, fx(2.35, p) + 1.68, z + .08 + k * .122, z + .11 + k * .122, -.12, -.03, ('enamel_panel', '#4d5f5b'), F=p.F, bevel=0)
        if lod < 2: [g.box(u - W / 2 - .08, u + W / 2 + .08, z - .16, z, -.08, .06, CONC, F=t.F, bevel=.012) for t, u, z, W in sl]
        if lod == 0:
            for t in m.walls: g.plate(rect(0, 15.6, t.L, 16.52), 0, .012, TILE, F=t.F, bevel=.003)
        else: m.band('flat', 15.6, h=.92, out=.012, mat=TILE, lod=2)
        u_.roof('flat', parapet=.62, mat=('roof_membrane', '#dcdad2'), cope=CONC, cope_h=.12, cope_out=.04, t=.35, inner=UPPER)
        for t in m.walls: t.mat, t.m.tint = BRICK[0], rgb(BRICK[1])
    e = b.masses; w = next(q for q in e if q.name == 'towerE')['E']; S = ('aluminium', '#cfcabb'); b.letters(w.F.at(2.75, 5.2, .02), 'SPACE SCIENCES BUILDING', h=.3, mat=S, raised=.03, font='sans', track=.09); b.letters(w.F.at(1.15, 4.75, .02), '122 SCIENCES DRIVE', h=.13, mat=S, raised=.015, font='sans', track=.09)


# ------------------------------------------------------------------ ground floor
def under(b, lod):
    g = b.g; yb, yf = 9.75, -9.85; m = b.mass(rect(-11.5, yf, 10.2, yb), top=3.1, name='ground'); [m[k].off() for k in 'EW']; n, s = m['N'], m['S']; piers = [10.8, 6.75, 2.15, -.55, -4.6, -8.7]
    for w, y, sg in ((n, yb, 1), (s, yf, -1)):
        for x in piers:
            for d in (-.52, .52):   # two blades with a dark slot between
                z0 = b.ground(x, y + sg * .6) - .4; g.box(x + d - .17, x + d + .17, *sorted((y - .1, y + sg * .62)), z0, 3.08, CONC, skip='du', bevel=.015)
            if sg > 0: g.box(x - .2, x + .36, y - .05, y + .5, z0, .55, CONC, skip='d', bevel=.02)
            g.box(x - .36, x + .36, *sorted((y - .02, y + sg * .06)), z0, 3.08, ('metal_dark', (.5, .5, .5)), skip='du')
        if lod == 0:
            for a, c in zip(piers[:-1], piers[1:]):   # thin concrete frame round each brick panel
                x0, x1 = c + .69, a - .69; u0, u1 = sorted((w.F.A[0][0] * (x - w.p0[0]) for x in (x0, x1))); lo = b.ground((x0 + x1) / 2, y + sg) - .2; g.plate(poly(rect(u0, lo, u1, 3.08)).difference(poly(rect(u0 + .09, lo - .1, u1 - .09, 2.97))), -.02, .07, CONC, F=w.F, bevel=.008)
    X = lambda x: x - s.p0[0]; z = b.ground(-2.6, yf - 1.0) + .06; s.put(sc.Grid([0, .95, 1.9, 2.75], [0, 2.15, 2.72 - z + .2], mull=.09, mat=BZ, recess=.15, lit=.8), X(-2.57), z); s.put(sc.Grid([0, 1.0], [0, 2.4], mull=.08, mat=BZ, recess=.15, lit=.7), X(.8), z)
    b.letters(s.F.at(X(-6.65), 2.35, .03), 'SPACE SCIENCES BUILDING', h=.2, mat=('aluminium', '#b9b4a6'), raised=.02, font='sans', track=.12); b.letters(s.F.at(X(-2.57), 2.5, -.12), 'SPIF', h=.13, mat=('aluminium', '#b9b4a6'), raised=.01, font='sans', track=.1)
    if lod == 0:
        [sc.hood_lamp(b, x, y, 2.98, .12) for x in (-10, -6.6, -2.6, .8, 4.4, 8.8) for y in (yf - 1.3, yb + 1.3)]; gz = b.ground(.6, yb + .6); g.box(-.3, 2.2, yb + .05, yb + .7, gz - .1, gz + .85, ('metal_panel_grey', '#8f9290'), skip='d', bevel=.02); [g.box(-.2, 1.5, yb + .69, yb + .72, gz + .08 + k * .1, gz + .12 + k * .1, 'metal_dark', bevel=0) for k in range(7)]
    g.box(13.0, 15.3, 8.0, 8.5, b.ground(14, 8.6) - .4, 1.75, CONC, skip='d')


# ------------------------------------------------------------------ roof
def roof_(b, lod):
    g = b.g; z = 23.87; c = arr([-4.2, -5.6, 26.0]); n = unit(arr([.15, -.55, .82])); W = ('paint_smooth', '#efefec'); up = arr([1., 0, 0]); F = Frame(c, np.cross((0, 0, 1), n), np.cross(n, np.cross((0, 0, 1), n)))
    r = np.linspace(0, 1.9, [9, 4, 3][lod]); g.lathe([(q, q * q * .13) for q in r] + [(q, q * q * .13 - .04) for q in r[::-1]], W, F, seg_=[36, 14, 8][lod], bevel=0, smooth=60); g.tube([(-4.2, -5.6, z), (-4.2, -5.6, 25.9)], .16, W, n=10 if lod == 0 else 5)
    if lod == 0:
        f = F.p((0, 0, 1.55)); [g.tube([F.p((1.8 * math.cos(a), 1.8 * math.sin(a), .42)), f], .022, W, n=5) for a in (0.4, 2.5, 4.6)]; g.lathe([(0, 0), (.1, 0), (.1, .22), (0, .22)], W, Frame(f, F.A[0], F.A[1]), seg_=10); g.box(-5.4, -3.0, -6.8, -4.4, z, z + .12, 'metal_dark', skip='d')
    if lod < 2:   # pipe run and small plant along the middle
        for i, (y, q) in enumerate(((2.2, .16), (2.65, .1), (3.0, .13))): g.tube([(-10.8, y, z + .35), (9.3, y, z + .35)], q, sc.STEEL if i != 1 else ('paint_smooth', '#d8d8d2'), n=8 if lod == 0 else 4)
        [g.box(x - .05, x + .05, 1.9, 3.2, z, z + .35, 'metal_dark', skip='d') for x in np.arange(-10, 9.4, 2.4)]; [b.plant(x, 4.1, 1.7, 1.2, 1.1, z=z, kind='box') for x in (-8.3, -2.6, 4.2)]; [sc.stack(b, x, y, z, .14, .6, band=False) for x, y in ((-7, 8.6), (3, 9), (7.6, -8.2), (-11.6, -9.6))]
