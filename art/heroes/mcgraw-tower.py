"""McGraw Tower, 1891, William Henry Miller. Every size here was read off rectified photographs (Arts Quad set, cameras tied to the lidar)
and off the sky line in 18 of them: outline good to 2 or 3 cm, openings to about 3 cm.

Axes: x = the tower's own east, y north, z above 243.90. The centre line of every face is u = 0. HALF(z) is half the width.
Walls are drawn upright on the belfry's square and then tapered in one go (`taper`), so that courses, openings and corners follow the batter."""
import math
import numpy as np
import shapely, shapely.ops
from shapely.geometry import Polygon, box as sbox
from kit import *
from kit.core import *
from kit.openings import tone, rock
from kit import profiles as pf
from kit_ext import quarry
from kit_ext.quarry import backing, like, pearl, proud, strip, Noise

INFO = dict(slug='mcgraw-tower', name='McGraw Tower', osm=['w310881323'], year=1891, old=True, landmark=True, origin=(.31, -.48, 243.9), rotation=2.2,
            eye='13,-15,0,0,9,66', corner='sw', sun=[236, 30])

STONE = 'sandstone_buff_rockface'; SHAFT = arr(MATBY[STONE]['albedo'])
# Tones measured in eight photographs, each against the shaft in the same picture: base .80 .86 .93, band 1.05 1.10 1.15, smooth arches about 1.2
BLOCK = like('sandstone_buff_rock', SHAFT * (.98, .97, .96)); BASE = like('sandstone_buff_rock', SHAFT * (.86, .92, 1.0)); BAND = like('limestone_smooth', SHAFT * (1.04, 1.09, 1.15)); SMOOTH = like('limestone_smooth', SHAFT * (1.20, 1.19, 1.16))
DARK = (BLOCK[0], (.45, .43, .42)); RED = 'sandstone_red'; LEAD, IRON, STEEL = 'copper_leaded', 'iron_black', ('metal_dark', (1., 1., 1.))
H = 3.41                                       # half width of the belfry
def HALF(z): return np.maximum(3.69 - .0093 * np.asarray(z, float), H)
SIDES = 'SENW'
def face(s, z=0, out=0):
    """Wall frame through the axis: x to the right seen from outside, y up, z outwards."""
    a = SIDES.index(s) * 90; return Frame((0, 0, z), (math.cos(rad(a)), math.sin(rad(a)), 0), (0, 0, 1)).at(0, 0, out)
def square(h): return arr([(-h, -h), (h, -h), (h, h), (-h, h)])


# ------------------------------------------------------------------ the rock-faced base, stone by stone
def stone(g, F, d, *a, **k): quarry.block(g, F, d, *a, **dict(dict(mat=BASE), **k))


# courses from the ground up: bottom, top, half width at the margins, amplitude
COURSES = [(.265, .86, 3.955, .055), (1.255, 1.775, 3.815, .058), (1.775, 2.255, 3.785, .056), (2.255, 2.755, 3.745, .056), (2.755, 3.045, 3.715, .045), (3.045, 3.475, 3.705, .055), (3.475, 3.768, 3.693, .042)]
# vertical joints read off the photographs, S and E; (course, joints from left to right). The other two faces get made-up ones.
JOINTS = dict(S={0: [-2.6, -1.1, .55, 2.0], 1: [-2.45, -.47, 2.05], 2: [-1.49, -.72, .80, 1.85, 3.36], 3: [-1.75, -.72, .73, 1.35], 4: [-3.34, -2.17, -.73, .78, 2.12, 3.35], 5: [-1.70, .37, 1.24, 3.05], 6: [-3.24, -1.98, -.54, .77, 1.81, 3.05]},
              E={0: [-2.3, -.65, .95, 2.4], 1: [-3.38, -.44, 1.1, 2.55], 2: [-1.96, -.72, .73, 2.1, 3.42], 3: [-3.38, -1.82, -.72, .72, 1.61, 3.40], 4: [-2.46, -.73, .78, 2.5], 5: [-1.92, -.58, .62, 1.85, 3.4], 6: [-1.92, -.48, .26, 1.34, 2.64]})
CELLS = [(-.515, .29), (0, .29), (.515, .29)]; ROWS = [(1.935, 2.205), (2.425, 2.755)]


def base(b):
    """Batter: red plinth, five and more courses of huge blocks, one weathered course, the smooth water table with its little cove."""
    g = b.g
    if b.lod:
        P = [(4.0, -.7), (4.0, .26), (3.98, .27), (3.98, .98), (3.85, 1.25), (3.82, 1.9), (3.78, 2.5), (3.735, 3.2), (3.71, 3.76), (3.735, 3.77), (3.735, 3.95), (3.65, 4.17)] if b.lod == 1 else [(4.0, -.7), (3.98, 1.0), (3.84, 1.25), (3.72, 3.77), (3.735, 3.95), (3.64, 4.17)]
        g.sweep(square(0.), [(a, z) for a, z in P], STONE, closed=True, bevel=0) if False else [g.quads(*strip(P, k), STONE) for k in range(4)]
        if b.lod == 1:
            for s in 'SEW':
                for u, w in CELLS: [g.plate(rect(u - w / 2, z0, u + w / 2, z1), 3.7, 3.835, 'metal_dark', face(s), sides=False) for z0, z1 in ROWS]
        return
    r = g.rng; knots = {(c, i): r.uniform(-.004, .034, 9) for c in range(4) for i in range(9)}
    edge = lambda c, i, y0, y1: (lambda y: np.interp(y, np.linspace(y0, y1, 9), knots[c, i]))
    P = arr([(3.95, -.7), (4.005, -.7), (4.0, .235), (3.965, .262), (3.90, .266)])
    smooth_course(b, P, [-2.7, -1.35, .15, 1.5, 2.75], .75, (RED, (.60, .70, .80)), .006, .09)
    dark = (BLOCK[0], (.30, .28, .26)); win = shapely.unary_union([sbox(u - w / 2 - .001, z0 - .02, u + w / 2 + .001, 2.755 if z0 > 2.3 else z1 + .02) for u, w in CELLS for z0, z1 in ROWS])
    def behind():
        for k, s in enumerate(SIDES):
            for (d0, z0), (d1, z1) in zip(*[iter([(3.92, -.7), (3.92, 1.0), (3.76, 1.27), (3.72, 2.30), (3.66, 2.30), (3.63, 4.16)])] * 2) if False else (((3.92, -.7), (3.90, 1.04)), ((3.90, 1.04), (3.765, 1.29)), ((3.765, 1.29), (3.62, 4.16))):
                q = Polygon([(-d0, 0), (d0, 0), (d1, 1), (-d1, 1)]); F = face(s); L = lambda V: np.stack([V[:, 0], V[:, 1], np.interp(V[:, 1], [z0, z1], [d0, d1])], 1); R = Polygon([(-d0, z0), (d0, z0), (d1, z1), (-d1, z1)]); R = R.difference(win) if s != 'N' else R
                for r_ in polys(R): V, I = tri2d(r_); g.add(L(V), (0, 0, 1), V, I, dark, None, .6, F)
    backing(b, behind)
    for k, s in enumerate(SIDES):
        F = face(s); lc, rc = k, (k + 1) % 4; Js = JOINTS.get(s) or {i: sorted(np.cumsum(np.r_[-3.7 + r.uniform(.6, 1.5), r.uniform(.9, 1.7, 4)]).tolist()) for i in range(7)}
        holes = s != 'N'
        if s in 'NW': Js = {i: sorted([x for x in v if abs(x) > 1.05] + [-.72, .73]) if i in (2, 3) and holes else v for i, v in Js.items()}
        for i, (y0, y1, d, amp) in enumerate(COURSES):
            X = [-d] + [x for x in Js[i] if -d + .25 < x < d - .25] + [d]
            for j, (a, c) in enumerate(zip(X[:-1], X[1:])):
                e = (j == 0, j == len(X) - 2); kw = dict(ends=e, edge=(edge(lc, i, y0, y1), edge(rc, i, y0, y1)), w=.55 if i == 0 else .42, cell=.092 if s in 'SE' else .13, tint=tone(g, .09)); mid = (a + c) / 2
                if s == 'E' and i == 5 and j == 0: continue                                       # the inscription, below
                se = edge(1, 8, COURSES[5][0], y1)
                if s == 'S' and i == 5 and e[1]: continue
                if s == 'S' and i == 6 and e[1]: stone(g, F, d, a, c, COURSES[5][0], y1, .05, ends=e, edge=(None, se), tint=tone(g, .06)); continue
                if s == 'E' and i == 6 and j == 0: stone(g, F, d, a, c, COURSES[5][0], y1, smooth=True, ends=e, edge=(se, None), tint=(1, 1, 1)); continue
                if holes and i in (2, 3) and abs(mid) < .1 and c - a < 1.7:                         # the block with the three little windows: small stones between them
                    z0, z1 = ROWS[i - 2]; E = [a] + [v for u, w in CELLS for v in (u - w / 2, u + w / 2)] + [c]
                    for p, q in zip(E[::2], E[1::2]): stone(g, F, d, p, q, z0 - .02, y1 if i == 3 else z1 + .02, amp=.035, cell=.07)
                    stone(g, F, d, a, c, y0, z0 - .02, amp=.03, cell=.07)
                    if i == 2: stone(g, F, d, a, c, z1 + .02, y1, amp=.03, cell=.07)
                    for u, w in CELLS: pit(g, F, d, rect(u - w / 2, z0 - .02, u + w / 2, y1 if i == 3 else z1 + .02), .5)
                    continue
                stone(g, F, d, a, c, y0, y1, amp, **kw)
        # the weathered course: a face that leans back, then the slope
        y0, y1, d = .86, 1.03, 3.945; X = [-d, -2.75, -1.25, .1, 1.55, 2.8, d] if s != 'E' else [-d, -2.2, -.95, .85, 2.3, d]
        for j, (a, c) in enumerate(zip(X[:-1], X[1:])):
            e = (j == 0, j == len(X) - 2); stone(g, F, d, a, c, y0, y1 + .018, .042, ends=e, edge=(edge(lc, 7, y0, y1 + .03), edge(rc, 7, y0, y1 + .03)), w=.5, tint=tone(g, .07)); a2, c2 = (a if j else -d + .005), (c if not e[1] else d - .005); t = tone(g, .06); n = 9 if c - a > 1 else 5; nz = Noise(r); U = np.r_[a2, np.linspace(a2 + .006, c2 - .006, n + 1), c2]; jn = np.r_[0. if e[0] else 1., np.zeros(n + 1), 0. if e[1] else 1.] * .025; R = []
            for q, (yy, dd) in enumerate(((1.028, d + .014), (1.05, d + .008), (1.10, d - .032), (1.18, d - .088), (1.264, 3.80))): R.append([(math.copysign(dd, u), yy, dd) if abs(u) > d - .008 else (u * (1 if abs(u) < dd - .03 else dd / d), yy + .010 * nz(u, yy, 5.) * (q > 1) - j_ * .6, dd + .012 * nz(u, yy, 4.) * (1 < q < 4) - j_) for u, j_ in zip(U, jn)])
            g.skin(R, BASE, F, closed=False, tint=t, w=.6)
        for y0, d0, d1 in [(c0[1], c0[2], c1[2]) for c0, c1 in zip(COURSES[1:-1], COURSES[2:])]: g.add([(-d0, y0 - .001, d0 - .012), (d0, y0 - .001, d0 - .012), (d0, y0 + .001, d1 - .05), (-d0, y0 + .001, d1 - .05)], (0, 1, 0), [(-d0, 0), (d0, 0), (d0, .06), (-d0, .06)], [(0, 1, 2), (0, 2, 3)], BLOCK, (.7, .7, .7), .6, F)
    # water table: smooth stones, a flat fascia, a cove back to the shaft
    smooth_course(b, arr([(3.60, 3.768), (3.722, 3.768), (3.735, 3.78), (3.735, 3.938), (3.728, 3.944), (3.60, 3.944)]), [-3.05, -2.05, -.95, .05, 1.2, 2.45], .5, BAND, .0035, .06)
    smooth_course(b, np.concatenate([[(3.60, 3.947), (3.722, 3.947), (3.730, 3.955), (3.730, 3.972)], pf.curve((3.724, 3.98), (3.655, 4.155), -.20, 7), [(3.60, 4.176)]]), [-2.6, -1.3, .45, 1.75, 2.9], .42, BAND, .0035, .05)
    letters(b)


def pit(g, F, d, R, depth, mat=BLOCK, back='metal_dark'):
    """Reveals and dark back of an unglazed hole."""
    c = R.mean(0)
    for p, q in seg(ccw(R)): m = (p + q) / 2; n = np.append(-unit([(q - p)[1], -(q - p)[0]]), 0); L = np.linalg.norm(q - p); g.add([(*p, d - .02), (*q, d - .02), (*q, d - depth), (*p, d - depth)], n, [(0, 0), (L, 0), (L, depth), (0, depth)], [(0, 1, 2), (0, 2, 3)], mat, (.55, .53, .5), .5, F)
    g.plate(R, d - depth - .02, d - depth, (back, (.35, .35, .35)), F, sides=False, bevel=0)


def smooth_course(b, P, joints, w=.35, mat=SMOOTH, gap=.004, amp=.05):
    """A moulded course run round the tower as separate stones, corner stones in one piece. P: (half width, z) from the bottom out and up."""
    g = b.g; h = P[:, 0].max(); Q = P - [h, 0]; J = sorted(joints)
    for k in range(4):
        F0 = face(SIDES[k]); F1 = face(SIDES[(k + 1) % 4]); p = lambda F, u: tuple(F.p((u, 0, h))[:2])
        for a, c in zip(J[:-1], J[1:]): g.sweep([p(F0, a + gap), p(F0, c - gap)], Q, mat, tint=tone(g, amp), w=w)
        g.sweep([p(F0, J[-1] + gap), p(F0, h), p(F1, J[0] - gap)], Q, mat, tint=tone(g, amp), w=w)


def spikes(p):
    """Bird spikes on a deep sill."""
    p.box(-.10, .10, .012, .018, -.16, -.12, ('paint_smooth', '#c9c6ba'), bevel=0)
    for i in range(7):
        x = -.09 + i * .03
        for dx, dz in ((-.035, .02), (.03, .03), (.0, -.03)): p.tube([(x, .015, -.14), (x + dx, .13, -.14 + dz)], .0016, ('aluminium', '#8f9290'), n=3, caps=False)


def stretch(G, w):
    """A line of glyphs drawn out to width w."""
    P, w0 = G; return [aff.scale(q, w / w0, 1, origin=(0, 0)) for q in P]


def letters(b):
    """East face: LIBRARY and the date cut into the corner block, the later metal letters between rails."""
    from kit.parts import glyphs
    g = b.g; F = face('E'); d = COURSES[6][2]; G = [aff.translate(q, -2.78, 3.505) for q in stretch(glyphs('LIBRARY.', .175, 'sans', .30), 1.42)] + [aff.translate(q, -2.74, 3.315) for q in glyphs('OCT. 30.', .058, 'sans', .25)[0]] + [aff.translate(q, -2.74, 3.205) for q in glyphs('1889', .072, 'sans', .2)[0]]; cutr = shapely.unary_union(G); R = sbox(-3.60, 3.085, -1.955, 3.725)
    g.plate(R.difference(cutr), d - .012, d + .004, BASE, F, bevel=.0012, w=.42, tint=(1., 1., 1.)); g.plate(R.buffer(-.02), d - .02, d - .009, BASE, F, sides=False, bevel=0, tint=(.55, .53, .5), w=.8)
    W = 3.70
    for t, z, h in (('McGRAW', 4.83, .235), ('TOWER', 4.325, .235)):
        x0, x1 = -3.17, -1.33; m = ('paint_smooth', '#c9c6ba')
        for y in (z - .106, z + .116): g.box(x0, x1, y, y + .022, W + .055, W + .062, m, F=F, bevel=.001); g.box(x0, x1, y + (.018 if y < z else 0), y + (.022 if y < z else .004), W + .01, W + .06, m, F=F, bevel=.001)
        for x in (x0, x1 - .022): g.box(x, x + .022, z - .085, z + .116, W + .055, W + .062, m, F=F, bevel=.001); g.box(x, x + .022, z - .106, z - .085, W - .06, W + .055, m, F=F, bevel=.001); g.box(x, x + .022, z + .116, z + .138, W - .06, W + .055, m, F=F, bevel=.001)
        x = -3.03
        if t[:2] == 'Mc':
            parts = [('M', h, 0), ('c', h * .55, h * .36), ('G', h, 0), ('R', h, 0), ('A', h, 0), ('W', h, 0)]
        else: parts = [(c, h, 0) for c in t]
        L = [(glyphs(c, s, 'serif', 0), s, up) for c, s, up in parts]; tot = sum(q[1] for q, _, _ in L); gap = (1.60 - tot) / (len(L) - 1)
        for (G, wd), s, up in L:
            for q in G: g.plate(aff.translate(q, x + wd / 2, z + up), W + .062, W + .082, ('metal_dark', (.7, .68, .66)), F, bevel=.002)
            x += wd + gap


# ------------------------------------------------------------------ shaft
def shaft(b):
    m = b.mass(square(H), top=32.42, bottom=4.12, wall=STONE, name='shaft', rough=True, v0=4.12, tint=(.93, .93, .95))
    if b.lod == 2: return m
    k = lambda z: float(HALF(z)) / H; w = .15; L = H
    def lintel(g, w_, h):
        if g.lod: return
        a, c = g.rng.uniform(.18, .34, 2); rock(g, rect(-w_ / 2 - a, h, w_ / 2 + c, h + g.rng.uniform(.17, .25)), -.05, .004, BLOCK, .02); a, c = g.rng.uniform(.1, .2, 2); rock(g, rect(-w_ / 2 - a, -g.rng.uniform(.14, .2), w_ / 2 + c, 0), -.05, .012, BLOCK, .016)
    class Slit(Window):
        def trimwork(s, g, lod): lintel(g, s.w, s.h)
        def drips(s): return []
    def slit(z0, z1): q = Slit(w / k(z0), z1 - z0, kind='plate', recess=.34, fw=0, sill=None, reveal=DARK, frost=0, lit=.3); q.vary = True; return q
    singles = [slit(a, c) for a, c in ((9.36, 10.72), (12.12, 13.47), (14.93, 16.17), (20.16, 21.38), (22.69, 23.88), (25.21, 26.38))]; three = slit(17.56, 18.82)
    class Tall(Window):
        """Two lights with a stone between them, a lugged sill under and a long lintel over the group."""
        def trimwork(s, g, lod):
            if lod: return
            a = s.w / 2 + .1; g.box(-a, a, 1.05, 1.225, -.42, .022, SMOOTH, bevel=.012, tint=tone(g)); g.sweep([(-s.w / 2 - .115, 0), (s.w / 2 + .115, 0)], [(-.42, -.1), (-.02, -.185), (.045, -.185), (.045, -.02), (-.42, .015)], SMOOTH, F=Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), tint=tone(g), w=.55); spikes(g)
        def drips(s): return [(0, .2, -.17, .75, 1.4)]
    tall = Tall(.235 / k(6), 1.8, kind='plate', recess=.36, fw=0, sill=None, reveal=DARK, lit=.3); tall.vary = True
    for s in SIDES:
        W = m[s]; W.hole(circle(0, 0, 1.63, [72, 24][b.lod]), .03, SMOOTH, L, 29.98)
        for q, z in zip(singles, (9.36, 12.12, 14.93, 20.16, 22.69, 25.21)): W.put(q, L, z)
        W.put(three, [L - .69 / k(18), L, L + .69 / k(18)], 17.56)
        if s != 'N': W.put(tall, [L - .865 / k(6), L, L + .865 / k(6)], 5.72)
        if b.lod == 0:   # long smooth lintels over the group of three
            E = [-1.72, -.42, .52, 1.75] if s != 'E' else [-1.7, -.5, .52, 1.9]
            for a, c in zip(E[:-1], E[1:]): b.g.plate(rect(L + a / k(7.7) + .004, 7.525, L + c / k(7.7) - .004, 7.98), -.05, .006, BLOCK, W.F, bevel=.012, tint=tone(b.g, .06))
            keep = shapely.unary_union([sbox(L + E[0] / k(7.7) - .005, 7.51, L + E[-1] / k(7.7) + .005, 7.99), Polygon(circle(L, 29.98, 1.98, 48))] + [sbox(L + u / k(6) - .24, 5.5, L + u / k(6) + .24, 7.52) for u in (-.865, 0, .865)]); proud(b, W, keep=keep)
    return m


# ------------------------------------------------------------------ clock stage
def bars(g, F, S, z0, z1, mat=IRON):
    """Straight iron bars: (x0, y0, x1, y1, width)."""
    for x0, y0, x1, y1, w in S: a, c = arr([x0, y0]), arr([x1, y1]); L = np.linalg.norm(c - a); d = unit(c - a); g.box(0, L, -w / 2, w / 2, z0, z1, mat, F=F * Frame((*a, 0), (*d, 0), (-d[1], d[0], 0)), bevel=0, skip='d')


def curl(p, r0, r1, turns, a0, sg=1, n=16):
    """Spiral into point p from radius r0 to r1."""
    t = np.linspace(0, 1, n); a = rad(a0) + sg * t * turns * TAU; r = r0 + (r1 - r0) * t ** .8; return np.stack([p[0] + r * np.cos(a), p[1] + r * np.sin(a)], 1)


def dial(b, s):
    """White glass behind black iron: rings, bar numerals, a square of bars, scrolls. The four dials are not alike."""
    g = b.g; F = face(s, 29.98, H); zf = -.13; R = 1.44; G = F.at(0, 0, zf)
    g.lathe([(R + .02, 0), (0, 0)], ('paint_smooth', '#eceae4'), G, seg_=[72, 24, 10][b.lod] if b.lod < 2 else 10, bevel=0, w=0.); f = F.at(0, 0, zf + .035)
    b.clocks.append(dict(p=G.at(0, 0, .055).o.tolist(), n=F.A[2].tolist(), up=F.A[1].tolist(), r=R, hands=True, glow=True))
    if b.lod == 2: return
    N = [80, 24][b.lod]; ring = lambda a, c, z0, z1: g.lathe([(c, z0), (c, z1), (a, z1), (a, z0)], IRON, f, seg_=N, bevel=0)
    if b.lod:   # a flat drawing of the same iron
        for a, c in ((R, 1.5), (.975, 1.025)): g.lathe([(c, .0), (a, .0)], IRON, f, seg_=N, bevel=0)
        S = [(q * .475, -.87, q * .475, .87, .04) for q in (-1, 1)] + [(-.87, q * .475, .87, q * .475, .04) for q in (-1, 1)]
        for h in range(12): c, k = math.sin(TAU * h / 12), math.cos(TAU * h / 12); S.append((c * 1.02, k * 1.02, c * 1.44, k * 1.44, .15 if h in (3, 8, 7, 0) else .1 if h not in (1,) else .04))
        for x0, y0, x1, y1, w in S: d = unit([y0 - y1, x1 - x0]) * w / 2; g.plate(arr([(x0 - d[0], y0 - d[1]), (x1 - d[0], y1 - d[1]), (x1 + d[0], y1 + d[1]), (x0 + d[0], y0 + d[1])]), 0, .002, IRON, f, sides=False, bevel=0)
        return
    ring(R, 1.5, -.03, .03); ring(.98, 1.022, -.012, .014)
    T = dict(I=[(0, 0)], V=[(-.052, .016), (.052, .016)], X=[(-.055, .055), (.055, -.055)])       # foot and head offsets of each stroke
    wid = dict(I=.075, V=.135, X=.14); a, c = 1.022, R
    for h in range(1, 13):
        t = ('I II III IV V VI VII VIII IX X XI XII').split()[h - 1]; tot = sum(wid[q] for q in t); x = -tot / 2; Q = f.turn(-30 * h); S = []
        for q in t:
            m = x + wid[q] / 2; x += wid[q]
            if q == 'I': S.append((m, a, m, c, .034))
            if q == 'V': S += [(m - .008, a, m - .056, c, .036), (m + .008, a, m + .056, c, .02)]
            if q == 'X': S += [(m + .052, a, m - .056, c, .036), (m - .052, a, m + .056, c, .02)]
        bars(g, Q, S, -.012, .014)
    e = .475; y = math.sqrt(.98 ** 2 - e * e); S = [(q * e, -y, q * e, y, .034) for q in (-1, 1)] + [(-y, q * e, y, q * e, .034) for q in (-1, 1)]; tb = lambda P, r=.0085: g.tube(np.c_[P, np.zeros(len(P))], r, IRON, f, n=4, square=True, caps=False)
    if s == 'S':
        S += [(sx * .06, sy * .06, sx * e, sy * e, .026) for sx in (-1, 1) for sy in (-1, 1)]
        for i in range(4):
            c_, k_ = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2); M = arr([[c_, k_], [-k_, c_]]); tb(np.concatenate([circle(.235, 0, .225, 22), [(.46, 0)]]) @ M)
            for sg in (-1, 1):
                P = np.concatenate([circle(.735, 0, .27, 9, 180, 335), curl((.86, -.088), .082, .02, 1.6, -80, 1, 15)]) * [1, sg]; tb(P @ M); tb(np.concatenate([circle(.74, 0, .235, 7, 180, 300)]) * [1, sg] @ M, .006)
    else:
        for i in range(4):
            c_, k_ = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2); M = arr([[c_, k_], [-k_, c_]])
            for sg in (-1, 1): P = np.concatenate([[(.90, -.36), (.955, -.17)], [(.90, -.045)], curl((.675, -.225), .19, .035, 1.7, 62, 1, 20)]) * [1, sg]; tb(P @ M)
        if s == 'W': S += [(q * .16, -e, q * .16, e, .008) for q in (-1, 1)] + [(-e, q * .16, e, q * .16, .008) for q in (-1, 1)]
        if s == 'N': S += [(-.76, 0, .76, 0, .022), (0, -.76, 0, .76, .022)]; [tb(circle(sx * e, sy * e, .43, 8, *((180, 270) if sx > 0 and sy > 0 else (270, 360) if sx < 0 and sy > 0 else (0, 90) if sx < 0 else (90, 180)))) for sx in (-1, 1) for sy in (-1, 1)]
        if s == 'E':
            for i in range(4): Q = f.turn(45 + 90 * i); g.plate(arr([(-.02, .08), (.02, .08), (.085, .3), (.05, .42), (0, .56), (-.05, .42), (-.085, .3)]), -.01, .012, IRON, Q, bevel=0)
            S += [(-e, 0, e, 0, .018), (0, -e, 0, e, .018)]
    bars(g, f, S, -.012, .016)


def dial_stone(b, s):
    """Splayed smooth ring, a string of beads, then a wreath of narrow rock-faced stones."""
    g = b.g; F = face(s, 29.98, H); n = [72, 24, 8][b.lod]; g.lathe([(1.655, .012), (1.61, .006), (1.5, -.115), (1.5, -.14)], SMOOTH, F, seg_=n, bevel=0, w=.45)
    if b.lod: g.lathe([(1.96, 0), (1.95, .02), (1.64, .02)], SMOOTH, F, seg_=n, bevel=0); return
    g.lathe([(1.655, 0), (1.655, .02), (1.705, .02), (1.705, 0)][::-1], SMOOTH, F, seg_=n, bevel=0); k = 88; bead = b.cached(('pearl', .027), pearl(.027, SMOOTH))
    for i in range(k): a = TAU * i / k; g.merge(bead, F.at(1.68 * math.cos(a), 1.68 * math.sin(a), .02))
    m = 58; r = g.rng; A = np.arange(m) * TAU / m + r.uniform(-.012, .012, m); A = np.append(A, A[0] + TAU)
    W = b.part()
    for i in range(m): a, c = A[i] + .0035, A[i + 1] - .0035; r1 = 1.955 + r.uniform(-.02, .03); rock(W, arr([(q * math.cos(t), q * math.sin(t)) for q, t in ((1.712, a), (r1, a), (r1, c), (1.712, c))]), -.06, .012, BLOCK, .03)
    g.merge(W, F)


# ------------------------------------------------------------------ belfry
SILL, ABA, SPR, RAD, PITCH, JAMB = 33.14, 37.12, 37.365, .378, 1.25, 1.915     # sill top, abacus top, springing, arch radius, spacing, jamb of the whole group
THICK = .98
def triple(n):
    """Outline of the whole opening: free columns stand in it, the arches spring from their abaci."""
    P = [(-JAMB, SILL), (JAMB, SILL), (JAMB, ABA)]
    for c in (PITCH, 0, -PITCH): P += [(c + RAD, ABA)] + [tuple(q) for q in circle(c, SPR, RAD, n, 0, 180)] + [(c - RAD, ABA)]
    return arr(P + [(-JAMB, ABA)])


def pillar(g, h, d, rich=True, half=0):
    """Column of the belfry: attic base, plain shaft, carved capital under a deep abacus. Foot at 0. half: -1 the left side is in the wall, 2 the right side."""
    r = d / 2; r1 = r * .93; m = SMOOTH; hb, hc, ha = .30, .49, .17; n = 16 if rich else 10
    if g.lod: g.box(-.24, .24, -.24, .24, 0, hb * .7, m, skip='d', bevel=0); g.lathe([(r, hb * .7), (r1, h - hc - ha)], m, seg_=6, bevel=0); g.lathe([(r1, h - hc - ha), (.27, h - ha)], m, seg_=4, bevel=0, a0=45, a1=405); g.box(-.3, .3, -.3, .3, h - ha, h, m, bevel=0); return
    g.box(-.265, .265, -.265, .265, 0, .085, m, bevel=.008)
    g.lathe(np.concatenate([[(.25, .085)], pf.curve((.25, .085), (.24, .165), .9, 4 if rich else 3), pf.curve((.205, .175), (.19, .225), -.5, 2), pf.curve((.19, .23), (.187, .28), .8, 3), [(r + .006, .29), (r, hb + .03)]]), m, seg_=n, bevel=0, smooth=60)
    z1 = h - hc - ha; g.lathe([(r, hb + .03), (r * .985, hb + (z1 - hb) * .5), (r1, z1 - .045)], m, seg_=n, bevel=0, smooth=60); g.lathe([(r1, z1 - .045), (r1 + .026, z1 - .035), (r1 + .026, z1 - .008), (r1, z1)], m, seg_=n, bevel=0, smooth=50)
    k = 16; th = (np.arange(k) + .5) * TAU / k; R = []
    for t in np.linspace(0, 1, 5): p = 2 + 5 * t ** 2; q = r1 * .98 + (.232 - r1) * t ** 1.7; s_ = (abs(np.cos(th)) ** p + abs(np.sin(th)) ** p) ** (-1 / p); R.append(np.stack([q * s_ * np.cos(th), q * s_ * np.sin(th), np.full(k, z1 + hc * t)], 1))
    g.skin(R, m, w=.6, tint=(.86, .85, .83))
    def leaf(F, w, h_, c):   # a curling leaf: three ribs wide, tip rolled over
        T = arr([0, .3, .6, .85, 1., .93]); y = arr([0, .32, .66, .92, .93, .80]) * h_; z = arr([.012, .02, .035, .35 * 1, .95, 1.05]) * 1.; z = arr([.012, .02, .03, .03 + .35 * c, .03 + c, .03 + c * 1.12]); wd = arr([.55, .95, 1., .8, .42, .2]) * w / 2
        P = np.stack([np.stack([np.full(6, x) * wd if x else 0 * wd, y, z - abs(x) * .018], 1) for x in ((-1, -.45, 0, .45, 1) if rich else (-1, 0, 1))], 1); P[:, P.shape[1] // 2, 2] += .012; g.skin(P, m, F, closed=False, w=.4); rich and g.skin((P - [0, 0, .008])[:, ::-1], m, F, closed=False, w=.7)
    for tier in range(2 if rich else 1):
        for i in range(8): a = 45 * i + (22.5 if tier == 0 and rich else 0); Q = Frame().turn(a); rr = r1 * .98 + .012; leaf(Q * Frame((rr, 0, z1 + (.0 if tier == 0 else .05)), (0, 1, 0), (0, 0, 1)), .15 if tier == 0 else .165, hc * (.55 if tier == 0 else .82), (.055 if tier == 0 else .085 if i % 2 == 0 else .15))
    if rich: [g.ball(((.235 + .03) * sx, (.235 + .03) * sy, h - ha - .065), .05, m, n=5) for sx in (-1, 1) for sy in (-1, 1) if not half or sx == (1 if half < 0 else -1)]
    g.sweep(square(0), [(.2, h - ha), (.255, h - ha), (.262, h - ha + .055), (.285, h - ha + .075), (.3, h - ha + .085), (.3, h)], m, closed=True, bevel=.006) if False else [g.quads(*strip([(.215, h - ha), (.255, h - ha), (.26, h - ha + .06), (.292, h - ha + .085), (.297, h - .004)], q), m) for q in range(4)]; g.box(-.297, .297, -.297, .297, h - .012, h, m, bevel=0, skip='d')


def belfry(b):
    g = b.g; lod = b.lod; m = b.mass(square(H), top=38.90, bottom=32.42, wall=STONE, name='belfry', rough=False, corner=.012, v0=32.42, tint=(1., .96, .89))
    if lod == 2:
        for s in SIDES:
            for c in (-PITCH, 0, PITCH): g.plate(opening_ring(.86, 4.3, 'round', None, 3) + [c, SILL + .15], H - .1, H + .01, ('metal_dark', (.3, .3, .3)), face(s), sides=False, bevel=0)
        return
    ring = triple([12, 4][lod])
    for s in SIDES: m[s].hole(ring, THICK if lod == 0 else .6, SMOOTH, H, 0)
    # inner room: walls with the same openings, floor, dark ceiling
    hi = H - THICK if lod == 0 else H - .6; R = rect(-hi, 32.9, hi, 39.05)
    for s in SIDES: g.plate(Polygon(R).difference(Polygon(ring)), -.01, 0, ('sandstone_buff_ashlar', (.8, .8, .8)), Frame((0, 0, 0), -face(s).A[0], (0, 0, 1)).at(0, 0, -hi), sides=False, bevel=0, w=.5)
    g.prism(square(H - .3), 32.9, 33.06, 'concrete_smooth', bevel=0, corner=0, sides=False); g.plate(square(hi), 0, .02, ('wood_weathered', (.35, .33, .3)), Frame((0, 0, 39.0), (1, 0, 0), (0, -1, 0)), sides=False, bevel=0)
    b.walk(square(hi), 33.06)
    # columns, two deep
    d0, d1 = .235, .735; full = b.cached(('pil', 1), lambda p: pillar(p, ABA - SILL, .325)); left, right = [b.cached(('pil', q), lambda p, q=q: pillar(p, ABA - SILL, .325, True, q)) for q in (-1, 2)]; plain = b.cached(('pil', 0), lambda p: pillar(p, ABA - SILL, .325, False))
    for s in SIDES:
        F = face(s); T = lambda u, o: Frame(F.p((u, SILL, H - o)), F.A[0], -F.A[2])
        for u in (-PITCH / 2, PITCH / 2): g.merge(full, T(u, d0), tone(g, .06)); g.merge(plain, T(u, d1), tone(g, .06))
        for u in (-1.75, 1.75): g.merge((left if u < 0 else right) if lod == 0 else plain, T(u, d0), tone(g, .06)); lod == 0 and g.merge(plain, T(u, d1), tone(g, .06))
        for sg in (-1, 1): g.box(*sorted((sg * 1.80, sg * (JAMB + .02))), SILL, ABA, H - THICK, H - .045, SMOOTH, F=F, bevel=.006, skip='dub', tint=tone(g, .05))
        for u in (-PITCH / 2, PITCH / 2): g.box(u - .247, u + .247, ABA - .002, ABA + .004, H - THICK + .01, H - .01, SMOOTH, F=F, bevel=0)
    # smooth arches, cut against each other over the columns
    if lod == 0:
        ro = 1.015; tilt = dict()
        for s in SIDES:
            F = face(s, 0, H)
            for c in (-PITCH, 0, PITCH):
                lo, hi_ = (-9 if c < 0 else c - PITCH / 2), (9 if c > 0 else c + PITCH / 2); A = np.linspace(0, 180, 14 if c else 12); cell = sbox(lo, ABA, hi_, 40)
                for a0, a1 in zip(A[:-1], A[1:]):
                    q = Polygon(np.concatenate([circle(c, SPR, RAD, 3, a0 + .35, a1 - .35), circle(c, SPR, ro, 3, a0 + .2, a1 - .2)[::-1]])).buffer(0).intersection(cell)
                    for p in polys(q): abs(area(p[0])) > .004 and g.plate(p[0], -.05, .014, SMOOTH, F, bevel=.006, tint=tone(g, .1))
                for sg in (-1, 1):
                    q = sbox(*sorted((c + sg * RAD, c + sg * ro))[:1], ABA + .003, sorted((c + sg * RAD, c + sg * ro))[1], SPR - .003).intersection(cell)
                    for p in polys(q): g.plate(p[0], -.05, .014, SMOOTH, F, bevel=.006, tint=tone(g, .1))
    # smooth stones at capital height, and the plain course the balcony grows out of
    e = 2.26
    if lod == 0:
        for k, s in enumerate(SIDES):
            F0, F1 = face(s), face(SIDES[(k + 1) % 4]); p = lambda F, u, o=0: tuple(F.p((u, 0, H + o))[:2]); P = [(-.05, 0), (.012, 0), (.012, .638), (-.05, .638)]
            for a, c in ((JAMB, e), (e + .006, 3.2)): g.sweep([p(F0, a), p(F0, c)], P, SMOOTH, z=36.49, tint=tone(g, .09))
            g.sweep([p(F0, 3.206), p(F0, H), p(F1, -3.206)], P, SMOOTH, z=36.49, tint=tone(g, .09))
            for a, c in ((-3.2, -e - .006), (-e, -JAMB)): g.sweep([p(F0, a), p(F0, c)], P, SMOOTH, z=36.49, tint=tone(g, .09))
            for z, hh, J in ((32.705, .30, (1.84, 2.75)), (32.43, .27, (1.84, 2.4))):
                Q = [(-.05, .003), (.012, .003), (.012, hh - .003), (-.05, hh - .003)]; g.sweep([p(F0, J[0]), p(F0, J[1])], Q, SMOOTH, z=z, tint=tone(g, .09), w=.5); g.sweep([p(F0, J[1] + .006), p(F0, H), p(F1, -J[1] - .006)], Q, SMOOTH, z=z, tint=tone(g, .09), w=.5); g.sweep([p(F0, -J[1]), p(F0, -J[0])], Q, SMOOTH, z=z, tint=tone(g, .09), w=.5)
            # thin roll framing each pier: up the jamb, round the bottom, up the corner
            F = face(s, 0, H + .008)
            for sg in (-1, 1): r = .17; P = [(sg * 1.985, 36.48), (sg * 1.985, 33.06 + r)] + [tuple(q) for q in (circle(1.985 + r, 33.06 + r, r, 5, 180, 270) * [sg, 1])[1:]] + [tuple(q) for q in (circle(3.36 - r, 33.06 + r, r, 5, 270, 360) * [sg, 1])]; g.tube([(x, y, 0) for x, y in P], .019, SMOOTH, F, n=6)
            g.tube([(H - .012, -(H - .012), 33.2), (H - .012, -(H - .012), 38.9)] if k == 0 else [tuple(Frame().turn(90 * k).p((H - .012, -(H - .012), z))) for z in (33.2, 38.9)], .034, SMOOTH, n=8, caps=False)
        for s in SIDES: jamb_stones(b, face(s, 0, H))
    if lod == 0:
        keep = shapely.unary_union([sbox(0, 36.47, 2 * H, 37.14), sbox(0, 32, 2 * H, 33.02), sbox(H - JAMB - .06, 33, H + JAMB + .06, 37)] + [Polygon(circle(H + c, SPR, 1.03, 40)).union(sbox(H + c - 1.03, ABA, H + c + 1.03, SPR)) for c in (-PITCH, 0, PITCH)]); [proud(b, m[s], keep=keep, out=.015, spread=.012) for s in SIDES]
    balcony(b); cornice(b); railings(b); works(b)
    for s in SIDES:
        w = [q for q in b.masses if q.name == 'shaft'][0][s]; w.drips += [(H + (i - 3.5) * .451 + b.g.rng.uniform(-.1, .1), .07, 32.4, b.g.rng.uniform(.55, .95), b.g.rng.uniform(.7, 2.2)) for i in range(8)]


def jamb_stones(b, F):
    """The rough edge blocks behind the jamb columns."""
    g = b.g; z = 33.2
    while z < 36.3:
        h = g.rng.uniform(.17, .32); h = min(h, 36.48 - z)
        for sg in (-1, 1): w = g.rng.uniform(.04, .05); a, c = sorted((sg * JAMB, sg * (JAMB + w))); g.box(a, c, z + .004, z + h - .004, -.2, .02 + g.rng.uniform(0, .02), BLOCK, F=F, bevel=.012, skip='d', tint=tone(g, .1))
        z += h


def balcony(b):
    """Sill slab with a beaded edge on eight carved corbels."""
    g = b.g; w = 1.83; o = .37
    P = np.concatenate([[(-.1, 32.86), (o - .10, 32.86), (o - .10, 32.885)], pf.curve((o - .09, 32.89), (o - .02, 32.985), .3, 4), [(o - .015, 33.0), (o - .015, 33.045), (o, 33.05), (o, 33.12), (o - .02, 33.14)]]) if b.lod == 0 else arr([(-.1, 32.86), (o - .06, 32.86), (o, 33.0), (o, 33.14)])
    for s in SIDES:
        F = face(s, 0, H); L = Frame(face(s, 0).p((0, 0, H)), F.A[0], F.A[1] * 0 + (-F.A[2]))                        # plan frame: x right, y inwards
        q = lambda a: P if b.lod == 0 else P; g.sweep([(-w + o, .05), (-w + o, 0), (w - o, 0), (w - o, .05)], P, SMOOTH, F=L, bevel=.005 if b.lod == 0 else 0, w=.55, caps=False)
        g.add([(-w + .02, .02 - .02 + .0, 33.14), (w - .02, 0, 33.14), (w - .02, -o + .02, 33.14), (-w + .02, -o + .02, 33.14)], (0, 0, 1), [(0, 0), (3.6, 0), (3.6, .35), (0, .35)], [(0, 1, 2), (0, 2, 3)], SMOOTH, None, .7, L)
        g.box(-JAMB, JAMB, 33.0, SILL, -THICK - .05, .02, SMOOTH, F=F, bevel=0, skip='dlr' if False else 'd')
        if b.lod: continue
        bead = b.cached(('pearl', .029), pearl(.029, SMOOTH)); n = 60
        for u in spread(n, 2 * w - .06) - w + .03: g.merge(bead, F.at(u, 33.085, o - .002))
        for sg in (-1, 1):
            for v in np.arange(.05, o, .06): g.merge(bead, F.turn(90 * sg, 'y').at(-sg * v, 33.085, w - .002))
        c = b.cached(('corbel',), corbel)
        for i in range(8): g.merge(c, F.at((i - 3.5) * .451, 32.40, 0), tone(g, .07))


def corbel(p):
    """Block head, hollow front with a leaf rolling out under it."""
    side = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)); h, d = .46, .275; w = .125
    p.plate(np.concatenate([[(-.02, 0), (.045, .0)], pf.curve((.05, .02), (d * .86, h - .15), -.62, 7), [(d * .9, h - .14), (d, h - .125), (d, h), (-.02, h)]]), -w, w, SMOOTH, side, back=True, bevel=.007, smooth=45)
    for x in (-.07, 0, .07):   # leaf ribs
        q = pf.curve((.05, .03), (d * .86, h - .17), -.60, 6); p.tube([(x * (1 - .3 * (1 - i / 6)), y, z + .012) for i, (z, y) in enumerate(q)], .024, SMOOTH, n=5)
    p.ball((0, h - .175, d * .88), .045, SMOOTH, n=8, squash=.8); [p.ball((sx * .085, h - .165, d * .86), .034, SMOOTH, n=6) for sx in (-1, 1)]


def cornice(b):
    """Beads, two fasciae, twenty dentils, beads again, a hollow carved with leaves. Then the dark drip edge of the roof."""
    g = b.g; sq = square(H)
    if b.lod: g.sweep(sq, [(0, 38.9), (.04, 38.92), (.06, 39.31), (.05, 39.31), (.05, 39.55), (.1, 39.6), (.115, 39.74), (.17, 40.02), (.215, 40.04), (.215, 40.2), (.1, 40.22)] if b.lod == 1 else [(0, 38.9), (.06, 39.1), (.2, 40.2)], SMOOTH, closed=True); return
    g.sweep(sq, [(0, 38.88), (.02, 38.885), (.02, 39.0), (.034, 39.005), (.034, 39.165), (.05, 39.175), (.05, 39.315), (-.03, 39.32), (-.03, 39.585), (.075, 39.59), (.08, 39.6), (.08, 39.695), (.108, 39.7), (.108, 39.738), (.09, 39.742), *pf.curve((.092, 39.75), (.165, 39.985), -.42, 5), (.172, 40.0), (.172, 40.025), (-.05, 40.03)], SMOOTH, closed=True, bevel=.004)
    den = b.cached(('dentil',), lambda p: p.box(-.118, .118, 0, .262, -.035, .076, SMOOTH, skip='d', bevel=.006)); bd = b.cached(('pearl', .026), pearl(.026, SMOOTH)); lf = b.cached(('frieze',), frieze_leaf); l1 = b.cached(('frieze', 1), lambda p: frieze_leaf(p, False)); l2 = b.cached(('frieze', 2), lambda p: (frieze_leaf(p, False), frieze_leaf(p, False, True))); W = H + .05
    for s in SIDES:
        F = face(s, 0, H); n = 20
        for u in (np.arange(n) - (n - 1) / 2) * .3515: g.merge(den, F.at(u, 39.322, 0), tone(g, .08))
        for v, o in ((38.945, .02), (39.648, .08)): k = 116; [g.merge(bd, F.at(u, v, o)) for u in spread(k, 2 * H + .06) - H - .03]
        for i, u in enumerate((np.arange(n) - (n - 1) / 2) * .3545): g.merge(lf if i < n - 1 else l1, F.at(u, 39.745, .092))
        g.merge(l2, Frame(F.p((H + .085, 39.745, .085)), unit(F.A[0] - F.A[2]), F.A[1]))
    g.sweep(sq, [(.12, 40.03), (.205, 40.03), (.215, 40.045), (.215, 40.17), (.23, 40.19), (.2, 40.215)], ('metal_dark', (.5, .5, .52)), closed=True, bevel=.003)


def frieze_leaf(p, stalk=True, back=False):
    """One leaf and one stalk of the carved hollow, leaning forward with it."""
    Y = arr([0, .09, .18, .245]); Z = arr([.012, .034, .062, .085]);
    for x, w in ((0, .105), (.177, .06))[:2 if stalk else 1]:
        wd = arr([.35, .95, .95, .35]) * w; P = np.stack([np.stack([x + k * wd, Y - .012 * abs(k), Z - .022 * abs(k)], 1) for k in (-1, -.4, .4, 1)], 1); P[1:3, 1:3, 2] += .008; P = P[:, ::-1] - [0, 0, .006] if back else P; p.skin(P, SMOOTH, closed=False, w=.9, tint=(.74, .72, .69))
    [pearl(.024, SMOOTH)(q) or p.merge(q, Frame((sx * .09, .065, .022))) for sx in (-1, 1) for q in [Geo(p.lod)]]


def railings(b):
    """Iron guards between the columns: scrolls above, short pickets below, a small ring at the foot. A floodlight sits behind each."""
    g = b.g
    for s in SIDES:
        F = face(s, 0, H - .235)
        for c, w in ((-1.205, .80), (0, .925), (1.205, .80)):
            a = w / 2
            if b.lod: g.plate(rect(c - a, 33.25, c + a, 34.05), 0, .02, ('iron_black', (1.6, 1.6, 1.6)), F, sides=False, back=False, bevel=0) if False else [g.box(c - a, c + a, z, z + .04, -.02, .02, IRON, F=F, bevel=0, skip='d') for z in (33.5, 34.02)]; continue
            q = b.cached(('rail', w), lambda p: rail(p, a)); g.merge(q, F.at(c, 0, 0))
            g.box(c - .115, c + .115, 33.15, 33.33, -.34, -.16, ('metal_dark', (.9, .8, .75)), F=F, bevel=.008)


def rail(p, a):
    t = lambda P, r=.009, n=4: p.tube([(x, y, 0) for x, y in P], r, IRON, n=n, square=n == 4, caps=False); B = lambda x0, x1, y0, y1, d=.014: p.box(x0, x1, y0, y1, -d, d, IRON, bevel=0)
    B(-a, a, 34.03, 34.062, .02); B(-a, a, 33.515, 33.54); B(-a, a, 33.745, 33.765, .01); B(-a, a, 33.19, 33.21); [B(x - .012, x + .012, 33.16, 34.03) for x in (-a + .02, 0, a - .02)]
    for sg in (-1, 1):
        m = sg * a / 2; k = a * .215
        for d in (-1, 1): t(np.concatenate([[(m + d * a * .46, 33.775)], curl((m + d * k * .95, 33.90), k * 1.02, k * .18, 1.35, 270 - 60 * d, -d * -1, 17)]))
        for x in np.linspace(-.36, .36, 4) * a: t([(m + x, 33.54), (m + x, 33.745)], .007)
        t(circle(m, 33.36, .115, 12), .008); t(np.concatenate([circle(m, 33.36, .115, 12)[:1]]).tolist() + [(m - .115, 33.36)], .006); [t([(m + sx * .115, 33.36), (m + sx * a * .46, 33.36)], .006) for sx in (-1, 1)]


def works(b):
    """Steel cage of the chimes with its 21 bells, seen through the arches."""
    g = b.g; e = 1.62; S = lambda P, w=.05: g.tube(P, w, STEEL, square=True, caps=False, w=.3)
    for x in (-e, e):
        for y in (-e, e): S([(x, y, 33.06), (x, y, 38.95)], .055)
    for z in (34.78, 36.38, 38.0):
        for i in range(4): F = face(SIDES[i]); g.box(-e, e, z - .07, z + .07, e - .045, e + .045, STEEL, F=F, bevel=0, w=.3)
    if b.lod: g.lathe([(.7, 34.9), (.6, 35.5), (.4, 36.2), (.2, 36.5)], 'bronze_patina', seg_=8, bevel=0); return
    for i in range(4):
        F = face(SIDES[i]).at(0, 0, e); S([F.p((0, 33.06, 0)), F.p((0, 38.95, 0))], .04)
        for a, c in ((-e, 0), (0, e)): S([F.p((a, 34.85, .02)), F.p((c, 36.31, .02))], .026); S([F.p((a, 36.31, -.02)), F.p((c, 34.85, -.02))], .026)
    def bell(p):   # one metre across
        p.lathe([(.44, .0), (.5, .0), (.475, .07), (.40, .2), (.33, .45), (.29, .68), (.17, .79), (.0, .81)], 'bronze_patina', seg_=14, bevel=0, smooth=50); p.box(-.09, .09, -.03, .03, .78, .92, 'bronze_patina', bevel=0); p.lathe([(.44, .0), (.36, .2), (.28, .55), (0, .7)][::-1], ('bronze_patina', (.45, .45, .45)), seg_=10, bevel=0); p.ball((0, 0, .05), .06, 'iron_black', n=5)
    q = b.cached(('bell',), bell); put = lambda x, y, z, d, t=0: g.merge(scaled(b, q, d), Frame((x, y, z - .88 * d)).turn(t))
    for x, y, d in ((-.82, -.82, 1.42), (.82, -.8, 1.24), (.82, .82, 1.12), (-.82, .82, 1.02)): put(x, y, 36.3, d)
    for i, d in enumerate((.92, .86, .8, .74, .7, .66, .62, .58, .55)): put((i % 3 - 1) * 1.05, (i // 3 - 1) * 1.05, 37.92, d)
    for i, d in enumerate((.52, .5, .48, .46, .44, .42, .4, .38)): put(((i % 4) - 1.5) * .75, -.5 if i < 4 else .5, 38.85, d)
    for y in (-1.05, 0, 1.05): g.box(-e, e, y - .06, y + .06, 37.93, 38.07, STEEL, bevel=0, w=.3); g.box(-e, e, y - .06, y + .06, 36.31, 36.45, STEEL, bevel=0, w=.3)


def scaled(b, g, k):
    """A part at another size."""
    p = b.part(); p.op = [(P * k, N, T * k, C, M, I) for P, N, T, C, M, I in g.op]; p.src = dict(getattr(g, 'src', {})); return p


# ------------------------------------------------------------------ the spire
PROFILE = arr([(40.2, 3.625), (40.4, 3.555), (40.6, 3.475), (40.8, 3.365), (41, 3.275), (41.6, 3.045), (42, 2.885), (43, 2.575), (44, 2.275), (45, 1.995), (46, 1.715), (47, 1.45), (48, 1.175), (49, .915), (50, .635), (50.75, .435)])
TIP = arr([(50.68, .485), (51, .398), (51.3, .318), (51.6, .252), (51.9, .19), (52.2, .138), (52.5, .098), (52.8, .068), (52.92, .055)])
LEVELS = [.15, 1.33, 2.5, 3.6, 4.58, 5.35, 6.07, 6.79, 7.35, 7.95, 8.52, 9.06, 9.58, 10.05, 10.5]


def spire(b):
    """Lead-coated copper in a herringbone: six strips to a face, battens on every line, two flat seams in each of the big lozenges low down, a plain hollow cap."""
    g = b.g; lod = b.lod; Z, D = PROFILE.T; S = np.r_[0, np.cumsum(np.hypot(np.diff(Z), np.diff(D)))]; top = S[-1]; r = g.rng
    def at(f, t, out=0.):
        """f: -1..1 across the face, t metres up the slope -> x, y, z in the face frame."""
        t = np.asarray(t, float); d = np.interp(t, S, D); z = np.interp(t, S, Z); e = .02; dz, dd = np.interp(np.minimum(t + e, top), S, Z) - np.interp(np.maximum(t - e, 0), S, Z), np.interp(np.minimum(t + e, top), S, D) - np.interp(np.maximum(t - e, 0), S, D); l = np.hypot(dz, dd); return np.stack([np.asarray(f) * d, z - out * dd / l, d + out * dz / l], -1), np.stack([0 * t, -dd / l, dz / l], -1)
    if lod == 2:
        for k in range(4): g.quads(*strip([(PROFILE[i, 1], PROFILE[i, 0]) for i in (0, 4, 8, 15)] + [(.06, 52.9)], k), LEAD, (.44, .54, .62))
        return
    if lod == 1: [g.quads(*strip([(PROFILE[i, 1], PROFILE[i, 0]) for i in (0, 2, 4, 6, 8, 11, 15)], k), LEAD, (.34, .43, .50)) for k in range(4)]
    def batten(F, f0, t0, f1, t1, w, h, side=True):
        """Strip of sheet over a wooden roll, straight in the developed face."""
        L = math.hypot((f1 - f0) * np.interp((t0 + t1) / 2, S, D), t1 - t0); n = 1 if lod else max(1, int(math.ceil(L / (.45 if min(t0, t1) < 1.6 else 1.6)))); q = np.linspace(0, 1, n + 1); f, t = f0 + (f1 - f0) * q, t0 + (t1 - t0) * q; P, N = at(f, t); T = unit(np.gradient(P, axis=0)); X = unit(np.cross(T, N)); a, c = P - X * w / 2, P + X * w / 2; k = .78; A, C = P - X * w / 2 * k + N * h, P + X * w / 2 * k + N * h; u = np.linspace(0, L, n + 1)
        for p, q_, m in (((a, A, unit(-X + N * .35)), (A, C, N), (C, c, unit(X + N * .35))) if side else ((A, C, N),)): PA, PB = np.stack([p[:-1], p[1:]], 1), np.stack([q_[:-1], q_[1:]], 1); M = np.stack([m[:-1], m[1:]], 1); U = np.stack([u[:-1], u[1:]], 1); g.quads(PA, PB, M, M, np.stack([0 * U, U], 2), np.stack([0 * U + w, U], 2), LEAD, (.84, .94, 1.), .3, F)
        if min(t0, t1) < .05 and side: i = 0 if t0 < t1 else -1; g.add([a[i], c[i], C[i], A[i]], unit(-T[i]) * (1 if i == 0 else -1), np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], LEAD, (.5, .55, .6), .5, F)
    T = LEVELS; W3 = 1 / 3
    for k, s in enumerate(SIDES):
        F = face(s)
        for j in range(-3, 4):
            if abs(j) == 3: continue
            batten(F, j * W3, .02, j * W3, top, .052 if lod == 0 else .06, .05)
        for v, p in ((0, -1), (0, 1), (-2, -1), (-2, -3), (2, 1), (2, 3)):    # valley line, peak line
            for i in range(-1, len(T) - 1):
                f0, t0 = v * W3, (T[i] if i >= 0 else T[0] - 1.1); f1, t1 = p * W3, T[i + 1]
                if t0 < .02: q = (.02 - t0) / (t1 - t0); f0, t0 = f0 + (f1 - f0) * q, .02
                if lod == 0 or i < 11: batten(F, f0, t0, f1, t1, .05 if i < 9 else .036, .045)
            if lod == 0: batten(F, v * W3, T[-1], p * W3 * .985, top - .05, .03, .04)
        if lod: continue
        # sheets between the battens, each with its own bloom
        for v, p in ((0, -1), (0, 1), (-2, -1), (-2, -3), (2, 1), (2, 3)):
            a, c = v * W3, p * W3
            for i in range(-1, len(T)):
                lo0 = T[i] if i >= 0 else T[0] - 1.1; lo1 = T[i + 1] if i + 1 < len(T) else top + .3; hi0 = lo1; hi1 = T[i + 2] if i + 2 < len(T) else top + .8
                Q = shapely.Polygon([(0, lo0), (1, lo1), (1, hi1), (0, hi0)]); ws = abs(c - a) * float(np.interp((lo0 + hi1) / 2, S, D)); cuts = []
                if i < 6 and hi0 - lo0 > .55:   # flat seams square to the battens, in true metres
                    dl = arr([ws, lo1 - lo0]); dl = dl / np.linalg.norm(dl); pr = arr([dl[1], -dl[0]])
                    for o, far, sg in ((arr([0, hi0 - .12]), lo0, 1), (arr([ws, lo1 + .03]), hi0, -1)):
                        e = o + sg * pr * ws * 1.2; ln = shapely.LineString([(o[0] / ws, o[1]), (e[0] / ws, e[1])]); cuts.append(ln)
                parts = [Q]
                for ln in cuts:
                    x = arr(ln.coords); ex = x[0] + (x[1] - x[0]) * 1.5, x[0] - (x[1] - x[0]) * .1; big = shapely.LineString([ex[1], ex[0]]); parts = [z for y in parts for z in (shapely.ops.split(y, big).geoms if big.crosses(y) else [y])]
                    seg_ = shapely.intersection(big, Q)
                    if not seg_.is_empty and seg_.geom_type == 'LineString': y = arr(seg_.coords); y[:, 1] = np.clip(y[:, 1], .02, top); batten(F, a + (c - a) * y[0, 0], y[0, 1], a + (c - a) * y[1, 0], y[1, 1], .03, .010)
                for q in parts:
                    t_ = .43 * (1 + r.uniform(-.2, .24)); tint = (t_ * r.uniform(.76, .86), t_, t_ * r.uniform(1.18, 1.32)); w = r.choice([.2, .3, .45, .8], p=[.35, .35, .2, .1]); bands = [0] + [v_ for v_ in S[1:7] if q.bounds[1] < v_ < q.bounds[3]] + [top]
                    for z0, z1 in zip(bands[:-1], bands[1:]):
                        for R in polys(q.intersection(sbox(-1, z0, 2, z1))):
                            V, I = tri2d(R); P, N = at(a + (c - a) * V[:, 0], V[:, 1]); g.add(P, N, np.stack([V[:, 0] * ws, V[:, 1]], 1) + r.uniform(0, 3, 2), I, LEAD, tint, w, F)
    # hips
    for k in range(4):
        F = face(SIDES[k]); q = PROFILE[:, ::-1] if lod == 0 else PROFILE[[0, 4, 8, 15]][:, ::-1]; P = arr([F.p((d - .005, z + .01, d - .005)) for d, z in q]); g.tube(P, .034, LEAD, n=6 if lod == 0 else 3, tint=(.84, .94, 1.), caps=True)
    # cap and rod
    for k in range(4): g.quads(*strip([(d, z) for z, d in (TIP if lod == 0 else TIP[[0, 2, 4, 8]])], k), LEAD, (.40, .49, .56), .5)
    if lod == 0: [g.quads(*strip([(.40, 50.68), (.485, 50.68)], k), LEAD) for k in range(4)]; [g.tube([F.p((d, z, d)) for z, d in TIP], .012, LEAD, n=4, caps=False) for F in map(face, SIDES)]
    g.box(-.055, .055, -.055, .055, 52.9, 52.925, LEAD, bevel=0, skip='d')
    if lod == 0:
        g.tube([(-.075, .02, 52.6), (-.075, .02, 53.32)], .007, 'metal_dark', n=5)
        # the hatch in the west slope, and two little vents by the eaves of the south one
        F = face('W'); q = arr([(.045, 1.02), (.30, 1.02), (.30, 1.72), (.215, 1.93), (.045, 1.62)]); P, N = at(q[:, 0], q[:, 1], .05); P0, _ = at(q[:, 0], q[:, 1]); g.add(P, N, q * [3, 1], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], LEAD, (.35, .43, .5), .35, F)
        for i in range(5): j = (i + 1) % 5; g.face(F.p(arr([P0[i], P0[j], P[j], P[i]])), LEAD, tint=(.4, .4, .4))
        for u in (-2.86, 2.78): P, N = at(u / 3.5, .2, 0); f = Frame(face('S').p(P), face('S').A[0], (0, 0, 1)); g.box(-.07, .07, -.06, .13, -.06, .05, 'copper_brown', F=f, bevel=.006)


# ------------------------------------------------------------------ on the ground
def lights(b):
    """Four floodlights in the bed south of the tower."""
    g = b.g
    if b.lod: return
    def lamp(p):
        m = ('metal_dark', (.62, .62, .66)); p.prism(ngon(0, 0, .21, 12), -.10, .012, ('concrete_precast', (.62, .6, .56))); [p.tube([(sx * .20, -.02, .03), (sx * .20, -.02, .20), (sx * .21, 0, .40)], .014, m, n=5) for sx in (-1, 1)]; [p.box(-.21, .21, y - .015, y + .015, .035, .05, m, bevel=0) for y in (-.05, .05)]
        p.box(-.18, .18, -.085, .085, .10, .245, m, bevel=.01); [p.box(-.17 + i * .034, -.158 + i * .034, -.10, .10, .105, .24, m, bevel=0) for i in range(11)]
        F = Frame((0, 0, .46)).turn(-24, 'x'); Q = [(.235, -.17), (.255, -.155), (.30, .11), (.305, .15), (.32, .155), (.32, .185), (.29, .185)]
        for k in range(4): a_ = (0, 90, 180, 270)[k]; wy = .74; G = F.turn(a_); A, B = [], []; sx, sy = (1, wy) if k % 2 == 0 else (wy, 1); f = lambda h, z: [G.p((-h * sx, -h * sy, z)), G.p((h * sx, -h * sy, z))]; PA, PB = arr([f(h, z) for h, z in Q[:-1]]), arr([f(h, z) for h, z in Q[1:]]); n_ = unit(np.cross(PA[:, 1] - PA[:, 0], PB[:, 0] - PA[:, 0])); p.quads(PA, PB, n_[:, None], n_[:, None], PA[..., [0, 2]], PB[..., [0, 2]], m)
        p.box(-.235, .235, -.17, .17, -.175, -.165, m, F=F, bevel=0); p.box(-.285, .285, -.21, .21, .16, .168, ('spandrel_glass', '#d8a45a'), F=F, bevel=0, skip='d')
        for sy in (-1, 1): [p.box(-.25 + i * .031, -.242 + i * .031, sy * .185 - .02, sy * .185 + .012, -.14, .12, m, F=F, bevel=0) for i in range(17)]
        p.box(.305, .318, -.17, .17, .12, .29, m, F=F, bevel=.003)
    q = b.cached(('flood',), lamp)
    for x, y in ((-2.61, -7.45), (-.87, -7.15), (.87, -6.88), (2.62, -6.6)): z = b.ground(x, y); g.merge(q, Frame((x, y, z + .03)).turn(-6 + 4 * x))


def taper(b, first):
    """Scale everything drawn after `first` out to the batter of the shaft."""
    for i, (P, N, T, C, M, I) in enumerate(b.g.op):
        if i < first: continue
        k = (HALF(np.clip(P[:, 2], 4.12, 60)) / H)[:, None]; Q = P.copy(); Q[:, :2] *= k; b.g.op[i] = (Q, N, T, C, M, I)
    for i, c in enumerate(b.g.gl): P = c[0].copy(); P[:, :2] *= (HALF(np.clip(P[:, 2], 4.12, 60)) / H)[:, None]; b.g.gl[i] = (P, *c[1:])


def build(b):
    b.style(wall=STONE, trim=SMOOTH, roof=LEAD, metal=LEAD, iron=IRON); b.g.bevel = .008
    base(b); lights(b); first = len(b.g.op)
    shaft(b); belfry(b); [dial_stone(b, s) for s in SIDES]; [dial(b, s) for s in SIDES]; spire(b)
    b.solid(square(3.98), -1, 4.2)
    done = b.finish
    def finish(): r = done(); taper(b, first); return r
    b.finish = finish
