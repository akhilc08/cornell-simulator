"""Shared parts of the ag-quad group. Curved ring surfaces for halls with a round end, X-lattice, globe lamps, sloped copings.
    from kit import *
    from kit_ext import ag_quad as aq"""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box as sbox
from kit import *
from kit.core import WORLD, seg

COS, SIN = lambda d: math.cos(math.radians(d)), lambda d: math.sin(math.radians(d))


# ------------------------------------------------------------------ horseshoe: straight sides to the north, half circle to the south
def shoe(R, yn, yc, th, straight=(), tangent=True):
    """Outline, ccw from the north-west corner. th: corner angles in degrees from due east, turning south (0..90 is the east half; mirrored to the west)."""
    e = sorted(t for t in th if 0 < t <= 90); full = e + [180 - t for t in reversed(e) if t < 90]; s = sorted(straight)
    W = [(-R, yn)] + [(-R, y) for y in reversed(s)] + ([(-R, yc)] if tangent else []); E = ([(R, yc)] if tangent else []) + [(R, y) for y in s] + [(R, yn)]
    return arr(W + [(R * COS(t), yc - R * SIN(t)) for t in reversed(full)] + E)


def ring_point(R, yc, s, side=1):
    """Point and outward angle at distance s along a horseshoe of radius R, measured from yc: negative = on the straight side to the north."""
    if s <= 0: return (side * R, yc - s), (0 if side > 0 else 180)
    t = math.degrees(s / R); return (side * R * COS(t), yc - R * SIN(t)), (-t if side > 0 else 180 + t)


def strip(g, prof, side, mat, yn, yc, cut=None, end=90, n=None, tint=None, w=None, v0=0):
    """Surface that follows one half of the horseshoe. prof: (radius, z), listed so that its right-hand side is the visible one (bottom-in, out, up, in).
    cut: ends in the plane |x| = cut, whatever the radius; else at `end` degrees."""
    n1, n2 = n or [(3, 22), (1, 8), (1, 4)][g.lod]; P = arr(prof); v = v0 + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    def line(r):
        e = math.degrees(math.acos(min(1, cut / r))) if cut is not None else end; y = np.linspace(yn, yc, n1 + 1); t = np.radians(np.linspace(0, e, n2 + 1)[1:])
        X = np.concatenate([np.stack([np.full(n1 + 1, r), y], 1), np.stack([r * np.cos(t), yc - r * np.sin(t)], 1)]); N = np.concatenate([np.tile([1., 0], (n1 + 1, 1)), np.stack([np.cos(t), -np.sin(t)], 1)])
        return X * [side, 1], N * [side, 1], np.concatenate([yn - y, yn - yc + t * r])
    for i in range(len(P) - 1):
        (r0, z0), (r1, z1) = P[i], P[i + 1]; d = unit(P[i + 1] - P[i]); nr, nz = d[1], -d[0]; A, NA, ua = line(r0); B, NB, ub = line(r1); rm = max(r0, r1); _, _, um = line(rm)
        s3 = lambda X, z: np.concatenate([np.stack([X[:-1], X[1:]], 1), np.full((len(X) - 1, 2, 1), z)], 2)
        n3 = lambda N: np.concatenate([np.stack([N[:-1], N[1:]], 1) * nr, np.full((len(N) - 1, 2, 1), nz)], 2)
        t2 = lambda h: np.stack([np.stack([um[:-1], um[1:]], 1), np.full((len(um) - 1, 2), h)], 2)
        g.quads(s3(A, z0), s3(B, z1), n3(NA), n3(NB), t2(v[i]), t2(v[i + 1]), mat, tint, w)


def around_ring(R, yc, s0, s1, pitch):
    """Centres of equal pieces between s0 and s1 (see ring_point), and their exact width."""
    k = max(1, int(round((s1 - s0) / pitch))); w = (s1 - s0) / k; return s0 + (np.arange(k) + .5) * w, w


def out_frame(p, a, z):
    """Wall frame on a curve: x right seen from outside, y up, z out."""
    return Frame((p[0], p[1], z), (-SIN(a), COS(a), 0), (0, 0, 1))


# ------------------------------------------------------------------ lattice
def xcell(p, w, h, bar, d, mat, diag=None, rim=None, bevel=0):
    """One panel with a St Andrew's cross, centred on x, standing on y = 0, from z = 0 to d. Neighbours share their rims."""
    q = rim if rim is not None else bar / 2; D = shapely.unary_union([LineString([(-w / 2, 0), (w / 2, h)]), LineString([(-w / 2, h), (w / 2, 0)])]).buffer((diag or bar) / 2, cap_style=2)
    F = sbox(-w / 2, 0, w / 2, h).difference(sbox(-w / 2 + q, q, w / 2 - q, h - q)); G = shapely.unary_union([D, F]).intersection(sbox(-w / 2, 0, w / 2, h)); p.plate(G, 0, d, mat, bevel=bevel)


def lattice(b, F, W, H, nx, ny, bar=.045, d=.05, mat=None, back=None, rim=.09, glass=True, z=0):
    """Pierced panel of crosses in a frame, W x H, lower left at F's origin."""
    g = b.g; m = mat or b.sty['frame']
    if g.lod: g.plate(rect(0, 0, W, H), z - .02, z + d * .5, m, F=F, tint=arr([.62] * 3), sides=False, bevel=0); return
    if glass: g.glass(rect(rim, rim, W - rim, H - rim), z - .02, (W, H), F=F, org=(0, 0))
    g.plate(sbox(0, 0, W, H).difference(sbox(rim, rim, W - rim, H - rim)), z - .05, z + d + .02, m, F=F, bevel=.006); w, h = (W - 2 * rim) / nx, (H - 2 * rim) / ny
    c = b.cached(('xcell', round(w, 3), round(h, 3), bar, d, str(m)), lambda p: xcell(p, w, h, bar, d, m, bevel=.003))
    for i in range(nx):
        for j in range(ny): g.merge(c, F.at(rim + (i + .5) * w, rim + j * h, z))


# ------------------------------------------------------------------ lamps, banners
def globe(b, x, y, z, r=.2, rod=None, base=None, power=1):
    """White glass ball. rod: height it hangs from. base: foot height of a post."""
    g = b.g
    if g.lod: return
    g.ball((x, y, z), r, ('paint_smooth', '#f3f0e6'), n=14); b.lamp(x, y, z, power)
    if rod is not None: g.tube([(x, y, z + r - .02), (x, y, rod)], .012, 'iron_black', n=6); g.lathe([(.1, -.03), (.1, .03), (.03, .06)], 'iron_black', Frame((x, y, z + r)), seg_=10)
    if base is not None:
        h = z - r - base; g.lathe([(.13, 0), (.13, .12), (.07, .2), (.055, .5), (.045, h - .2), (.05, h - .12), (.11, h - .06), (.12, h + .03), (.05, h + .05)], 'iron_black', Frame((x, y, base)), seg_=12)


def banner(b, F, w, h, lines, ground='#f1efe8', edge='#6e1c2a', ink='#6e1c2a'):
    """Cloth banner on a wall frame, lower left at the origin."""
    g = b.g; g.box(0, w, 0, h, .03, .06, ('canvas', edge), F=F, bevel=.004)
    if g.lod: g.plate(rect(.07, .07, w - .07, h - .07), .06, .065, ('canvas', ground), F=F, sides=False); return
    g.plate(rect(.07, .07, w - .07, h - .07), .055, .064, ('canvas', ground), F=F, bevel=0)
    for t, y, s in lines: letters(b, F.at(w / 2, y, .064), t, s, mat=('canvas', ink), raised=.002)


# ------------------------------------------------------------------ walls
def fits(w, op, n, left=0, right=0): return w.bays(n, left, right)


def sloped_cheek(b, x0, x1, y0, y1, z0, z1, foot, end=.5, mat=None, cap=.12):
    """Stair cheek from (y0, z0) at the top down to (y1, z1), solid to `foot`, with a level block at the lower end and a coping that follows the slope."""
    g = b.g; m = mat or b.sty['trim']; s = 1 if y1 > y0 else -1; F = Frame((x0, 0, 0), (0, 1, 0), (0, 0, 1)); T = arr([(y0, z0), (y1, z1), (y1 + s * end, z1)])
    body = np.concatenate([T - [0, cap], [(y1 + s * end, foot), (y0, foot)]]); g.plate(ccw(body), 0, x1 - x0, m, F=F, back=True, bevel=.012)
    top = np.concatenate([T + [[0, 0], [0, 0], [s * .05, 0]], (T + [[0, 0], [0, 0], [s * .05, 0]])[::-1] - [0, cap]]); g.plate(ccw(top), -.05, x1 - x0 + .05, m, F=F, back=True, bevel=.014)


def letters(b, F, text, h=.3, **k):
    """parts.letters with a stand-in serif while the kit's own font is not on this machine."""
    import os
    f = k.pop('font', 'serif'); p = os.path.join(parts.HERE, 'fonts', parts.FONT.get(f, f)) if hasattr(parts, 'HERE') else ''
    if not os.path.exists(p):
        import matplotlib
        f = os.path.join(matplotlib.get_data_path(), 'fonts', 'ttf', 'STIXGeneral.ttf')
    parts.letters(b, F, text, h, font=f, **k)


def ionic(b, F, h, d, mat=None, n=18, top=.84):
    """Smooth Ionic column at about a quarter of the kit's triangles, for long rows. F: plan frame at its foot, front towards -y."""
    m = mat or b.sty['trim']
    if b.lod == 2: r = d * .46; b.g.prism(rect(-r, -r, r, r), 0, h, m, F=F, top=False); return
    def make(p):
        r, t = d / 2, d / 2 * top; q = .17 * d; H = .46 * d
        if b.lod: p.lathe([(r * 1.3, 0), (r * 1.25, q * 2), (r, q * 2.2), (t, h - H), (t, h - H * .5)], m, seg_=8); p.box(-r * 1.25, r * 1.25, -r * 1.05, r * 1.05, h - H * .75, h, m, skip='u'); return
        p.box(-r * 1.42, r * 1.42, -r * 1.42, r * 1.42, 0, q, m, bevel=.01, skip='d'); T = lambda rr, z0, z1: [(rr + (z1 - z0) * .5 * math.sin(a), (z0 + z1) / 2 - (z1 - z0) * .5 * math.cos(a)) for a in np.linspace(0, math.pi, 5)]
        p.lathe(T(r * 1.2, q, q * 1.75) + [(r * 1.16, q * 1.8), (r * 1.08, q * 2.0), (r * 1.12, q * 2.2)] + T(r * 1.1, q * 2.25, q * 2.7) + [(r * 1.03, q * 2.8), (r, q * 3.1)] + [(lerp(r, t, k) + .02 * d * math.sin(math.pi * min(1, k * 1.2)) * (1 - k), lerp(q * 3.1, h - H, k)) for k in (.2, .4, .6, .8, 1)] + [(t * 1.08, h - H + .01), (t * 1.08, h - H + .035), (t, h - H + .04), (t, h - H * .62), (t * 1.22, h - H * .42)], m, seg_=n, bevel=0, smooth=50)
        R = d * .2; cz = h - H * .22 - R; cx = t * 1.12
        for sy in (-1, 1):
            G = Frame((0, sy * t * .98, 0), (-sy, 0, 0), (0, 0, 1))   # face of the capital: x along, y up, z out
            p.plate(rect(-cx, cz + R * .38, cx, h - H * .2), -t * .5, .0, m, F=G, bevel=0)
            for sx in (-1, 1):
                p.lathe([(R * .99, -t * .98), (R * .62, -t * .55), (R * .62, -t * .45), (R * .99, -.012), (R * .9, 0), (0, 0)][0:], m, G.at(sx * cx, cz, 0), seg_=14, bevel=0, smooth=50); a = np.linspace(0, 2.3 * 2 * math.pi, 26); k = 1 - a / a[-1] * .86
                p.tube(np.stack([sx * cx + sx * R * .93 * k * np.sin(a), cz + R * .93 * k * np.cos(a), np.full(26, .004)], 1), R * .1, m, F=G, n=4, caps=False); p.ball((sx * cx, cz, .004), R * .14, m, F=G, n=6)
        p.plate(rect(-t * 1.32, -t * 1.32, t * 1.32, t * 1.32), h - H * .2, h, m, chamfer=None, bevel=.012, back=True)
    b.g.merge(b.cached(('aqion', round(h, 2), d, str(m), n), make), F)


# ================================================================== second round: finer parts (detail standard of 22 Dec)
from kit.core import soften
from kit import profiles as pf


class Shoe:
    """A horseshoe round (0, yc). A place on it is q, the arc length at radius r0 measured from the end of the straight part: q < 0 lies on the straight side to the north. sd: 1 east, -1 west."""
    def __init__(s, yc, r0): s.yc, s.r0 = yc, r0
    def q(s, deg): return math.radians(deg) * s.r0
    def at(s, R, q, sd=1):
        if q <= 0: return arr([sd * R, s.yc - q]), (0. if sd > 0 else 180.)
        t = q / s.r0; return arr([sd * R * math.cos(t), s.yc - R * math.sin(t)]), (-math.degrees(t) if sd > 0 else 180 + math.degrees(t))
    def wall(s, R, q, z=0, sd=1): p, a = s.at(R, q, sd); return Frame((*p, z), (-SIN(a), COS(a), 0), (0, 0, 1))     # x right seen from outside, y up, z out
    def plan(s, R, q, z=0, sd=1): p, a = s.at(R, q, sd); return Frame((*p, z)).turn(a + 90)                          # x right seen from outside, y into the building, z up
    def run(s, R, q0, q1, sd=1, step=.8):
        """Line from q0 (north) to q1 (south), ordered so that its right-hand side is outside."""
        Q = [q0, min(q1, 0)] if q0 < 0 else []
        if q1 > 0: a = max(q0, 0); n = max(1, int(round((q1 - a) / step))); Q += list(np.linspace(a, q1, n + 1))[1 if q0 < 0 else 0:]
        P = arr([s.at(R, q, sd)[0] for q in Q]); return P if sd < 0 else P[::-1]
    def ring(s, Ra, Rb, q0, q1, sd=1, step=.8):
        """Closed plan outline between two radii."""
        a, c = s.run(Ra, q0, q1, sd, step), s.run(Rb, q0, q1, sd, step); return ccw(np.concatenate([a, c[::-1]]))


def ionic_fine(b, F, h, d, top=.86, mat=None, n=32, plinth=.13, plinth_mat=None, eggs=20, tint=None):
    """Smooth Ionic column with Attic base, coiled volutes, bolsters, egg-and-dart echinus. F: plan frame at its foot, front towards -y. h with plinth and abacus."""
    m = mat or b.sty['trim']
    if b.lod: ionic(b, F, h, d, m, top=top); return
    def make(p):
        r, t = d / 2, d / 2 * top; k = d / .71; P = plinth; w = .485 * k; tor = lambda R, z0, z1, q=6: [(R + (z1 - z0) * .5 * math.sin(a), (z0 + z1) / 2 - (z1 - z0) * .5 * math.cos(a)) for a in np.linspace(.12, math.pi - .12, q)]
        pm = plinth_mat or m; p.box(-w, w, -w, w, 0, P, pm, bevel=.009, skip='d'); z = P + .001
        p.lathe([(w * .80, z)] + tor(r * 1.155, z, z + .105 * k) + [(r * 1.16, z + .108 * k), (r * 1.16, z + .122 * k), *pf.curve((r * 1.13, z + .124 * k), (r * 1.09, z + .178 * k), -.55, 5), (r * 1.115, z + .18 * k), (r * 1.115, z + .192 * k)] + tor(r * 1.06, z + .194 * k, z + .262 * k) + [(r * 1.05, z + .264 * k), (r * 1.05, z + .282 * k), *pf.curve((r * 1.045, z + .284 * k), (r, z + .33 * k), -.35, 3)], m, seg_=n, bevel=0, smooth=42)
        z0 = P + .33 * k; zc = h - .36 * k; T = np.linspace(0, 1, 9); R = [lerp(r, t, u ** 1.35) + .020 * r * math.sin(math.pi * min(1, u * 1.25)) for u in T]; p.lathe([(a, lerp(z0, zc, u)) for a, u in zip(R, T)] + [*pf.curve((t, zc + .001), (t * 1.05, zc + .022 * k), -.3, 2)[1:], (t * 1.05, zc + .03 * k)] + tor(t * 1.05, zc + .031 * k, zc + .058 * k, 5) + [(t * 1.04, zc + .06 * k)], m, seg_=n, bevel=0, smooth=42)
        RV = .150 * k; cx, cz = .330 * k, h - .062 * k - RV; yf = t * 1.12; e0, e1 = zc + .06 * k, h - .10 * k; p.lathe([(t * 1.02, e0), *pf.curve((t * 1.05, e0 + .004), (t * 1.34, e1 - .02 * k), .36, 5), (t * 1.34, e1)], m, seg_=n, bevel=0, smooth=42)
        for i in range(eggs):   # eggs, each in its shell
            a = math.tau * (i + .5) / eggs; re = t * 1.235; w2 = math.pi * re / eggs * .60; p.lathe([(w2 * math.sin(q) * (1 if q > 1.6 else .92), -1.45 * w2 * math.cos(q)) for q in np.linspace(.2, math.pi - .2, 5)], m, Frame((re * math.cos(a), re * math.sin(a), (e0 + e1) / 2 + .004), (-math.sin(a), math.cos(a), 0), (0, 0, 1), unit(arr([.35 * math.cos(a), .35 * math.sin(a), 1]))), seg_=6, bevel=0, smooth=80)
        for sy in (-1, 1):   # the two scrolled faces
            G = Frame((0, sy * yf, 0), (-sy, 0, 0), (0, 0, 1)); zt = cz + RV; lo = pf.curve((-cx, cz + RV * .46), (cx, cz + RV * .46), .13, 8)
            p.plate(ccw(np.concatenate([[(-cx, zt - .012), (cx, zt - .012)], lo[::-1]])), -yf * .5, -.004, m, F=G, bevel=0); a = np.linspace(-.02, 2.45 * math.tau, 44)
            for sx in (-1, 1):
                c0 = G.at(sx * cx, cz, 0); p.lathe([(RV * .955, -.03), (RV * .955, -.006), (0, -.006)], m, c0, seg_=22, bevel=0); rr = RV * .945 * np.exp(-a * .148); p.tube(np.stack([sx * rr * np.sin(a), rr * np.cos(a), .001 + .010 * np.linspace(0, 1, 44) ** 2], 1), .0125 * k, m, F=c0, n=5, caps=True); p.lathe([(RV * .17, -.004), (RV * .17, .010), (RV * .10, .018), (0, .020)], m, c0, seg_=10, bevel=0, smooth=60)
            p.tube([(-cx, zt - .012, .001), (cx, zt - .012, .001)], .0125 * k, m, F=G, n=5, caps=False); p.tube(np.c_[lo, np.full(len(lo), .001)], .010 * k, m, F=G, n=5, caps=False)
        for sx in (-1, 1):   # bolsters
            q = Frame((sx * cx, 0, cz), (1, 0, 0), (0, 0, 1), (0, -1, 0)); s = yf - .02; p.lathe([(RV * .93, -s), (RV * .90, -s * .86), (RV * .72, -s * .42), (RV * .69, -s * .2), (RV * .77, -s * .17), (RV * .77, s * .17), (RV * .69, s * .2), (RV * .72, s * .42), (RV * .90, s * .86), (RV * .93, s)], m, q, seg_=18, bevel=0, smooth=48)
        A = .375 * k; p.sweep(rect(-A, -A, A, A), [(-.05, 0), (0, 0), (.006, .004), *pf.curve((.008, .010), (.034 * k, .036 * k), .3, 3), (.036 * k, .040 * k), (.036 * k, .058 * k), (-.05, .058 * k)], m, z=h - .058 * k, closed=True, bevel=0, smooth=40); p.plate(rect(-A - .02, -A - .02, A + .02, A + .02), h - .012, h - .0005, m, sides=False, bevel=0)
    q = b.cached(('ion2', round(h, 2), d, top, str(m), n, eggs, plinth, str(plinth_mat)), make); b.g.merge(q, F, tint=tint)


def egg_run(p, L, pitch=.072, mat=None, y=0., out=0., s=1.):
    """Egg-and-dart along x, centred, standing on height y, z out."""
    n = max(1, int(round(L / pitch))); w = L / n
    for i in range(n):
        x = -L / 2 + (i + .5) * w; p.lathe([(.36 * w * math.sin(q), -.50 * w * 1.15 * math.cos(q)) for q in np.linspace(.25, math.pi - .1, 5)], mat, Frame((x, y + .035 * s, out), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=6, bevel=0, smooth=80)
        p.box(x + w / 2 - .005, x + w / 2 + .005, y, y + .066 * s, out - .012, out + .012, mat, bevel=0, skip='bdu')


def grille(p, W, H, nx, ny, post=.09, bar=.03, d=.045, mat=None, rivets=True, border=None):
    """Lattice of St Andrew's crosses between flat posts, lower left at the origin, z out. The crosses lie a little behind the posts."""
    bx = border if border is not None else post; px, py = (W - 2 * bx + post) / nx, (H - 2 * bx + post) / ny; hx, hy = px - post, py - post; O = lambda i, j: (bx + i * px, bx + j * py); holes = [sbox(*O(i, j), O(i, j)[0] + hx, O(i, j)[1] + hy) for i in range(nx) for j in range(ny)]
    p.plate(sbox(0, 0, W, H).difference(shapely.unary_union(holes)), 0, d, mat, bevel=.004); L = math.hypot(hx, hy)
    for i in range(nx):
        for j in range(ny):
            x, y = O(i, j); F = Frame((x + hx / 2, y + hy / 2, 0)); a = math.degrees(math.atan2(hy, hx))
            for k, sg in ((0, 1), (1, -1)): p.box(-L / 2 + bar * .3, L / 2 - bar * .3, -bar / 2, bar / 2, .006 + .001 * k, d - .012 - .001 * k, mat, F=F.turn(sg * a), bevel=0, skip='lr')
            p.lathe([(bar * .8, d - .012), (bar * .75, d - .004), (0, d - .001)], mat, F, seg_=8, bevel=0, smooth=60)
    if rivets:
        for i in range(nx + 1):
            for j in range(ny + 1): p.lathe([(.013, d), (.011, d + .005), (0, d + .007)], mat, Frame((clamp(bx - post / 2 + i * px, .012, W - .012), clamp(bx - post / 2 + j * py, .012, H - .012), 0)), seg_=7, bevel=0, smooth=60)


def console(p, L, H, W, mat):
    """Double-scrolled eave bracket: fixed at y = 0 (wall), reaching L along -y, top at z = 0, hanging H. Plan frame: x across, y into the building."""
    S = Frame((0, 0, 0), (0, -1, 0), (0, 0, 1)); top = -.045; r1, r2 = H * .30, H * .17
    under = np.concatenate([[(0, -H)], pf.curve((.05, -H), (L * .34, -H * .52), .28, 6), pf.curve((L * .36, -H * .50), (L * .70, -H * .42), -.22, 5), [(L - .07, -H * .52)], [(L - .02, -H * .30), (L, top)]]); prof = ccw(np.concatenate([under, [(0, top)]]))
    p.plate(prof, -W / 2, W / 2, mat, F=S, back=True, bevel=.008, smooth=45); p.box(-W / 2 - .025, W / 2 + .025, -L - .03, 0, top, 0, mat, bevel=.006, skip='b')
    for x, z, r in ((.10, -H * .80, r1), (L - .13, -H * .40, r2)):
        for sg in (-1, 1): a = np.linspace(0, 2.1 * math.tau, 26); rr = r * np.exp(-a * .16); p.tube(np.stack([0 * a + sg * (W / 2 + .004), -x - rr * np.sin(a) * (1 if x < L / 2 else -1), z + rr * np.cos(a)], 1), r * .12, mat, n=5)
        p.lathe([(r * .98, -W / 2 - .001), (r * .98, W / 2 + .001)], mat, Frame((0, -x, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), seg_=16, bevel=0)


def lamp_post(b, x, y, z, power=1.):
    """The hall's iron lamp: chamfered pedestal, four thin rods round a stem, a basket of bent rods, white globe in a half cage. Globe centre 3.44 m above its foot."""
    g = b.g; I = 'iron_black'; F = Frame((x, y, z))
    b.lamp(x, y, z + 3.44, power)
    if b.lod == 2: return
    if b.lod: g.box(-.42, .42, -.42, .42, 0, .46, I, F=F, skip='d'); g.box(-.05, .05, -.05, .05, .4, 3.2, I, F=F, skip='du'); g.lathe([(.05, 3.2), (.26, 3.44), (.05, 3.69), (0, 3.7)], ('paint_smooth', '#f4f1e8'), F, seg_=6); return
    def make(p):
        a = .43; c = .15; O = arr([(-a, -a + c), (-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c)]); p.prism(O, 0, .30, I); p.sweep(O, [(-.012, .30), (0, .302), (-.02, .33), (-.17, .43), (-.20, .435), (-.21, .47), (-.26, .475)], I, closed=True, bevel=0); p.prism(offset(O, -.24), .46, .478, I)
        p.lathe([(.10, .47), (.10, .53), (.065, .56), (.055, .60), (.052, 1.78), (.07, 1.80), (.07, 1.84), (.050, 1.86), (.046, 2.98), (.065, 3.0), (.075, 3.05), (.05, 3.10), (.05, 3.14), (.075, 3.165), (.09, 3.18)], I, seg_=14, bevel=0, smooth=35)
        for k in range(4):
            t = math.radians(45 + 90 * k); u = arr([math.cos(t), math.sin(t), 0]); p.tube([u * .078 + [0, 0, h] for h in (1.80, 2.4, 3.02)], .016, I, n=6)
            q = np.linspace(0, 1, 15); p.tube([u * (.055 + .20 * math.sin(math.pi * v) ** .85) + [0, 0, .62 + 1.18 * v] for v in q], .0125, I, n=6)
            q = np.linspace(-math.pi / 2 + .28, .02, 9); p.tube([u * (.268 * math.cos(v)) + [0, 0, 3.44 + .268 * math.sin(v)] for v in q], .011, I, n=5)
        p.lathe([(.252, 1.18), (.262, 1.18), (.262, 1.20), (.252, 1.20), (.252, 1.18)], I, seg_=28, bevel=0); p.lathe([(.262, 3.43), (.276, 3.43), (.276, 3.455), (.262, 3.455), (.262, 3.43)], I, seg_=30, bevel=0); p.lathe([(.262 * math.cos(v), 3.44 + .262 * math.sin(v)) for v in np.linspace(-1.3, math.pi / 2, 13)], ('paint_smooth', '#f4f1e8'), seg_=26, bevel=0, smooth=40); p.lathe([(.02, 3.70), (.015, 3.72), (0, 3.73)], I, seg_=8, bevel=0)
        p.box(-.09, .09, -a - .002, -a + .01, .07, .24, I, bevel=.003, skip='b')
    b.g.merge(b.cached('lamp_post', make), F)


def hanging_globe(b, F, drop=2.3, r=.2, power=.6):
    """Globe on a rod: F = plan frame at the ceiling."""
    g = b.g; c = F.p((0, 0, -drop)); b.lamp(*c, power)
    if b.lod: return
    def make(p):
        p.lathe([(.075, -.002), (.075, -.02), (.02, -.05), (.0, -.05)][::-1], 'iron_black', seg_=14, bevel=0); p.tube([(0, 0, -.03), (0, 0, -drop + r + .03)], .008, 'iron_black', n=6); C = Frame((0, 0, -drop)); p.lathe([(r * math.cos(v), r * math.sin(v)) for v in np.linspace(-math.pi / 2, math.pi / 2, 12)], ('paint_smooth', '#f4f1e8'), C, seg_=20, bevel=0, smooth=40); p.lathe([(r + .001, -.008), (r + .010, -.008), (r + .010, .008), (r + .001, .008), (r + .001, -.008)], 'iron_black', C, seg_=22, bevel=0); p.lathe([(.05, r - .012), (.045, r + .012), (.012, r + .05)], 'iron_black', C, seg_=12, bevel=0)
        for k in range(4): t = math.radians(45 + 90 * k); q = np.linspace(-math.pi / 2, 0, 8); p.tube([((r + .006) * math.cos(v) * math.cos(t), (r + .006) * math.cos(v) * math.sin(t), (r + .006) * math.sin(v)) for v in q], .006, 'iron_black', F=C, n=4, caps=False)
    g.merge(b.cached(('hglobe', drop, r), make), F)


def shell(g, prof, side, mat, yn, yc, cut=None, end=90, w=None, tint=None):
    """Conical roof skin on one half of the horseshoe, drawn in rings: each ring measures its texture at its own radius, so slates keep their width all the way up. prof: (radius, z) from the eave up."""
    P = arr(prof); v = 0.
    for i in range(len(P) - 1):
        (r0, z0), (r1, z1) = P[i], P[i + 1]; n1, n2 = [(4, 26), (1, 9), (1, 4)][g.lod]; d = unit(P[i + 1] - P[i]); L = float(np.linalg.norm(P[i + 1] - P[i])); rm = (r0 + r1) / 2; o = float(g.rng.uniform(0, 3))
        def line(r):
            e = math.degrees(math.acos(min(1, cut / r))) if cut is not None else end; y = np.linspace(yn, yc, n1 + 1); t = np.radians(np.linspace(0, e, n2 + 1)[1:])
            return np.concatenate([np.stack([np.full(n1 + 1, r), y], 1), np.stack([r * np.cos(t), yc - r * np.sin(t)], 1)]) * [side, 1], np.concatenate([np.tile([1., 0], (n1 + 1, 1)), np.stack([np.cos(t), -np.sin(t)], 1)]) * [side, 1], np.concatenate([yn - y, yn - yc + t * rm]) + o
        A, N, ua = line(r0); B, N2, ub = line(r1); s3 = lambda X, z: np.concatenate([np.stack([X[:-1], X[1:]], 1), np.full((len(X) - 1, 2, 1), z)], 2); n3 = lambda N: np.concatenate([np.stack([N[:-1], N[1:]], 1) * d[1], np.full((len(N) - 1, 2, 1), -d[0])], 2); t2 = lambda u, h: np.stack([np.stack([u[:-1], u[1:]], 1), np.full((len(u) - 1, 2), h)], 2)
        g.quads(s3(A, z0), s3(B, z1), n3(N), n3(N2), t2(ua, v), t2(ub, v + L), mat, tint, w); v += L
