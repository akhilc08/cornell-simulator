"""Parts of the Old Stone Row (McGraw, Morrill, White), for anyone with quarry-faced walls, separate voussoirs and wooden mansard dormers.

  RowWindow    sash window in a moulded wooden frame, own stones round the head (`stones=dict(...)` goes to stone_head), optional air conditioner
  Twin         two round-headed lights under one arch, Y-shaped mullion
  RowDoor      double leaves with raised panels or glass, fanlight, stepped frame, alternating jamb blocks
  LongSill     one sill under one, two or three windows, standing on little blocks
  Louvres      deep belfry blades under a boarded head
  stone_head   voussoirs one by one: light stones with wall stone or dressed dark stones between them, impost blocks
  course       water table, belt, cornice course laid in lengths with open joints, round corners, broken at doors
  blocks       corbels and brackets evenly along the walls of a mass
  quoins       long and short blocks standing proud round a corner, smooth or rock-faced
  relief       real rock faces on a wall, one per stone of the texture, for the part people can touch
  slopes       steep slate slopes with rows of red diamonds
  dormers      hooded(), pedimented(), oculus()
  stoops       grand_stair(): curved cheeks, piers and balls. block_stair(): stepped cheeks and capped piers. straight_stair(): sloped cheeks
All positions are in the building's own metres."""
import importlib.util, math, os
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Point, Polygon, box as sbox
from kit import *
from kit import parts as kp, profiles as pf
from kit.core import seg
from kit.openings import UP, panes, rise_of, tone
from kit.core import Geo, TAU

_s = importlib.util.spec_from_file_location('row_layout', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materials', 'layout.py')); _lay = importlib.util.module_from_spec(_s); _s.loader.exec_module(_lay)
SASH = ('paint_smooth', '#63292e'); LEAF = ('paint_smooth', '#4b3a38'); SIDE = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0))   # x out of the wall, y up, z to the left
z3 = lambda X, h: np.concatenate([X, np.broadcast_to(arr(h), X.shape[:-1] + (1,))], -1)


# ------------------------------------------------------------------ strips and faces
def band(g, A, B, za, zb, mat, closed=True, tint=None, w=None, F=None):
    """Strip from outline A at depth za to outline B at depth zb (same number of points), facing out of the wall or into the opening."""
    S, T = seg(A, closed), seg(B, closed); L = np.linalg.norm(S[:, 1] - S[:, 0], axis=1); k = L > 1e-6; S, T, L = S[k], T[k], L[k]; d = unit(S[:, 1] - S[:, 0]); out = np.stack([d[:, 1], -d[:, 0]], 1); e = T.mean(1) - S.mean(1); h = zb - za
    N = np.cross(np.c_[d, 0 * L], np.c_[e, np.full(len(L), h)]); f = np.where(abs(N[:, 2]) > 1e-9, np.sign(N[:, 2]), -np.sign((N[:, :2] * out).sum(1))); N = unit(N * f[:, None])[:, None]; a = np.concatenate([[0], np.cumsum(L)]); U = np.stack([a[:-1], a[1:]], 1); q = np.hypot(np.linalg.norm(e, axis=1), h)[:, None]
    g.quads(z3(S, za), z3(T, zb), N, N, np.stack([U, 0 * U], 2), np.stack([U, 0 * U + q], 2), mat, tint, w, F)


def mould(g, R, steps, mat, closed=True, F=None, w=None):
    """Moulded frame: steps [(inset, depth), ...] from the outside in."""
    for (i0, a), (i1, b) in zip(steps[:-1], steps[1:]): band(g, offset(R, -i0, closed) if i0 else R, offset(R, -i1, closed) if i1 else R, a, b, mat, closed, F=F, w=w)


def pillow(g, R, z, bulge, mat, tint=None, step=.13, w=None, F=None, rim=.0, flat=.35):
    """Broken rock face over an outline: margin, irregular shoulder, centre."""
    R = ccw(arr(R)); r = g.rng; P = np.concatenate([a + (b - a) * (np.arange(max(1, round(np.linalg.norm(b - a) / step))) / max(1, round(np.linalg.norm(b - a) / step)))[:, None] for a, b in seg(R)]); n = len(P); c = P.mean(0); lo, hi = P.min(0), P.max(0); s = (hi - lo) / 2
    q = c + (P - c) * np.clip(1 - .03 / np.maximum(.04, abs(P - c).max(1, keepdims=True)) - r.uniform(0, .22, (n, 1)), .3, .95); h = bulge * r.uniform(.45, 1.05, n); C = np.array([[*(c + s * r.uniform(-flat, flat, 2)), z + bulge * r.uniform(.7, 1.15)]]); V = np.concatenate([np.c_[P, np.full(n, z + rim)], np.c_[q, z + h], C]); i = np.arange(n); j = (i + 1) % n
    I = np.concatenate([np.stack([i, j, n + j], 1), np.stack([i, n + j, n + i], 1), np.stack([n + i, n + j, np.full(n, 2 * n)], 1)]); 
    if g.mid: V = np.concatenate([np.c_[R, np.full(len(R), z + rim)], C]); m = len(R); I = np.stack([np.arange(m), (np.arange(m) + 1) % m, np.full(m, m)], 1)      # middle level: straight from the corners up to the highest point
    X = V[I].reshape(-1, 3); fn = unit(np.cross(X[1::3] - X[::3], X[2::3] - X[::3])); fn = np.where(fn[:, 2:] < 0, -fn, fn); g.add(X, np.repeat(fn, 3, 0), X[:, :2] + g.uvo(mat), np.arange(len(X)).reshape(-1, 3), mat, tone(g, .06) if tint is None else tint, w, F)


def point(g, R, z, h, mat, tint=None, F=None):
    """Diamond-pointed face on a rectangle."""
    R = ccw(arr(R)); c = np.array([*R.mean(0), z + h]); V = np.concatenate([[np.r_[a, z], np.r_[b, z], c] for a, b in seg(R)]); n = unit(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); g.add(V, np.repeat(np.where(n[:, 2:] < 0, -n, n), 3, 0), V[:, :2] + g.uvo(mat), np.arange(len(V)).reshape(-1, 3), mat, tint, None, F)


# ------------------------------------------------------------------ stones over an opening
def arc_of(w, h, head, rise=None): a = w / 2; r = rise_of(head, w, rise); R = (a * a + r * r) / (2 * r); return h - R, R, math.asin(min(1., a / R))
def wedge(cy, r0, r1, c, b0, b1, n=1):
    """Arch stone round (0, cy): centre angle c from the crown, half widths b0 at radius r0 and b1 at r1."""
    i, o = c + np.linspace(-1, 1, n + 1) * b0 / r0, c + np.linspace(1, -1, n + 1) * b1 / r1; return ccw(np.concatenate([np.stack([r0 * np.sin(i), cy + r0 * np.cos(i)], 1), np.stack([r1 * np.sin(o), cy + r1 * np.cos(o)], 1)]))


def stone(g, R, out, mat, rocky=0, bevel=.014, z0=-.03, tint=None, w=None):
    """One dressed block on the wall: drafted margin, plain or rock-faced field."""
    if g.lod: g.plate(R, z0, out, mat, bevel=0, sides=False); return
    o = out + g.rng.uniform(-.004, .005); t = tone(g, .07) if tint is None else tint; g.plate(R, z0, o, mat, bevel=bevel, tint=t, w=w)
    if rocky: pillow(g, offset(ccw(arr(R)), -.034), o + .0015, rocky, mat, tint=t * .96)


def stone_head(g, w, h, head, rise=None, mat=None, at=(.5,), d=.34, key=(.1, .17, 1.35), side=(.11, .15), out=.055, imp=(.27, .2, .08), ring=None, ring_mat=None, rocky=0, jamb=0, jw=.42, jh=.3, dark=.33, foot=0, haunch=False):
    """Light stones at the crown and at `at` (fractions of the half arch) on both sides, impost blocks imp=(width, height, lift above the springing).
    ring: dressed darker stones between them, d*ring deep. jamb: number of light blocks up each jamb, with pointed dark ones between if ring."""
    mat = mat or g.sty['trim']; cy, R, T = arc_of(w, h, head, rise); r0 = R - .004; fine = g.lod == 0; sp = cy + R * math.cos(T); A = [0.] + [s * a * T for a in at for s in (-1, 1)]
    if ring:
        rm = ring_mat or ('bluestone_smooth', (.82, .8, .72)); cut = sorted([-T] + A + [T]); r1 = R + d * ring
        if fine:
            for a, b in zip(cut[:-1], cut[1:]):   # one or two dressed stones between the light ones
                m = 2 if (b - a) * R > .62 else 1; e = np.linspace(a, b, m + 1)
                for p, q in zip(e[:-1], e[1:]): n = max(2, int((q - p) * R / .12)); t = np.linspace(p + .004, q - .004, n + 1); P = np.concatenate([np.stack([r0 * np.sin(t), cy + r0 * np.cos(t)], 1), np.stack([r1 * np.sin(t[::-1]), cy + r1 * np.cos(t[::-1])], 1)]); g.plate(ccw(P), -.03, .02 + g.rng.uniform(-.003, .004), rm, bevel=.01, tint=tone(g, .1))
        else: t = np.linspace(-T, T, 5); g.plate(ccw(np.concatenate([np.stack([r0 * np.sin(t), cy + r0 * np.cos(t)], 1), np.stack([r1 * np.sin(t[::-1]), cy + r1 * np.cos(t[::-1])], 1)])), 0, .012, rm, bevel=0, sides=False)
    for i, a in enumerate(A):
        if i == 0: stone(g, wedge(cy, r0, R + d * key[2], 0, key[0], key[1]), out + .02, mat, rocky)
        elif haunch: q = np.sign(a); stone(g, arr([(w / 2 - .05, sp + .035), (w / 2 + .22, sp - .03), (w / 2 + .3, sp + .1), (w / 2 + .12, sp + .42), (w / 2 - .09, sp + .2)]) * [q, 1], out, mat, rocky)
        else: stone(g, wedge(cy, r0, R + d, a, side[0], side[1], 2 if fine else 1), out, mat, rocky)
    x = w / 2 - .004
    for s in (-1, 1):
        if imp:
            i0, i1 = sorted((s * x, s * (x + imp[0]))); stone(g, rect(i0, sp + imp[2] - imp[1], i1, sp + imp[2]), out, mat, rocky)
            if ring and fine and imp[2] < -.1: i0, i1 = sorted((s * x, s * (x + imp[0] * .92))); g.plate(rect(i0, sp + imp[2] + .004, i1, sp - .035), -.03, .02, ring_mat or ('bluestone_smooth', (.82, .8, .72)), bevel=.01, tint=tone(g, .1))
        if jamb:
            top = sp + (imp[2] - imp[1] if imp else 0); p = (top - foot) / jamb
            for k in range(jamb):
                y = foot + k * p; a, b = sorted((s * x, s * (x + jw))); stone(g, rect(a, y + .004, b, y + jh), out, mat, rocky)
                if ring and fine: a, b = sorted((s * x, s * (x + dark))); q = rect(a, y + jh + .004, b, y + p - .002); rm = ring_mat or ('bluestone_smooth', (.82, .8, .72)); t = tone(g, .1); g.plate(q, -.03, .022, rm, bevel=.008, tint=t); point(g, offset(q, -.03), .0235, .045, rm, t)


# ------------------------------------------------------------------ windows
def sashes(g, R, z, cols, rows, mat, size, meet=.5, stile=.048, bar=.022, up=0., fine=True, blind=None, lit=None, room=None):
    """A double-hung pair in outline R: the upper sash in front. up: how far the lower one is raised."""
    x0, y0, x1, y1 = bbox(R); ym = y0 + (y1 - y0) * meet; I = poly(R)
    if room is None: g.panes += 1; room = g.panes
    for q, zz, b, t in ((I.intersection(sbox(x0 - 1, ym - .02, x1 + 1, 99)), z, .04, stile), (I.intersection(sbox(x0 - 1, -9, x1 + 1, ym + .02)), z - .042, .085, .04)):
        lo = b == .085; Q = tidy(polys(q)[0][0])
        if lo and up: Q = Q + [0, up]
        P = panes(Q, stile, cols, rows, bar, b, t); W_ = poly(Q).buffer(.006, join_style='mitre'); S = W_.difference(MultiPolygon([Polygon(p) for p in P])); E = LineRing(W_.exterior)      # 6 mm under the casing: its bevel is left out along the edge, and one saw daylight there
        g.plate(S, zz - .036, zz, mat, bevel=.004 if fine else 0, sides=True, hide=lambda m: E.distance(Point(m)) < .003 and not (lo and m[1] < y0 + up + .01 and up))
        g.glass(offset(ccw(Q), -stile * .6), zz - .02, size, org=(-size[0] / 2, 0), room=room, blind=blind, lit=lit)
from shapely.geometry import LinearRing as LineRing


def cooler(g, y, w, z, white=('paint_smooth', '#cfccc2')):
    """Window air conditioner resting on the sill, side panels in the sash."""
    a = .32; h = .39; out = z + .42; g.box(-a, a, y + .015, y + h, z - .1, out, white, bevel=.012); g.plate(rect(-a + .03, y + .045, a - .03, y + h - .03), out - .01, out + .004, ('metal_dark', (.5, .5, .5)), bevel=0)
    for k in range(11): v = y + .06 + k * .029; g.box(-a + .04, a - .04, v, v + .012, out, out + .012, white, bevel=0, skip='d')
    for s in (-1, 1): g.plate(rect(*sorted((s * a, s * (w / 2 - .11)))[:1], y, sorted((s * a, s * (w / 2 - .11)))[1], y + h + .01), z - .09, z - .075, white, bevel=0)
    for k in range(6): g.box(-a - .003, -a + .01, y + .09 + k * .045, y + .108 + k * .045, z + .12, out - .06, ('metal_dark', (.6, .6, .6)), bevel=0)


class RowWindow(Window):
    def __init__(s, w, h, head='round', rise=None, rows=2, cols=2, stones=None, fw=.1, recess=.17, meet=.5, sash=SASH, ac=0, up=0, detail=1, **k):
        super().__init__(w, h, head, rise, kind='sash', lights=(cols, rows), recess=recess, sill=None, fw=fw, **k); s.st, s.sash, s.meet, s.ac, s.up, s.detail, s.vary, s.margin = stones, sash, meet, ac, up, detail, True, .02
    def n(s, lod): return ((7 if s.detail else 5) if s.head == 'round' else 6, 2, 1)[lod]
    def cuts(s, lod): return [] if lod == 2 else [Cut(s.ring(lod), s.recess, 0, None, bottom=False)]
    def drips(s): return []
    def fill(s, g, lod):
        w, h, f, z = s.w, s.h, s.fw, -s.recess; cr = s.frame or g.sty['frame']; col = lambda m: rgb(m[1]) if isinstance(m, tuple) else MATBY[m]['albedo']
        if lod == 2: g.glass(rect(-w / 2, 0, w / 2, h * (.96 if s.head != 'flat' else 1)), .03, (w, h), lights=(1, 1), bar=0, frame=.1, color=col(cr)); return
        R = s.ring(lod); I = offset(R, -f)
        if lod: band(g, R, I, z, z, cr); g.glass(I, z - .03, (w, h), lights=(s.lights[0], 2 * s.lights[1]), bar=.03, frame=.04, color=col(s.sash)); return
        mould(g, R, [(0, z), (.026, z + .012), (.04, z + .012), (.05, z - .006), (f * .66, z - .006), (f * .74, z - .022), (f - .012, z - .022), (f, z - .034), (f, z - .13)] if s.detail else [(0, z + .01), (.04, z + .01), (.05, z - .008), (f, z - .02), (f, z - .13)], cr); g.box(-w / 2 + .004, w / 2 - .004, .004, .05, z - .12, z + .035, cr, bevel=.01)
        sashes(g, I, z - .05, *s.lights, s.sash, (w, h), s.meet, up=.4 if s.ac else s.up, fine=s.detail)
        if s.ac: cooler(g, f + .0, w, z - .02)
    def trimwork(s, g, lod):
        if s.st and s.head != 'circle': stone_head(g, s.w, s.h, s.head, s.rise, **s.st)


class Twin(RowWindow):
    """Two lights under one arch."""
    def lights_(s): W = s.w - 2 * s.fw; m = .1; lw = (W - m) / 2; sp = s.h - s.w / 2 if s.rise is None else s.h - s.rise; return lw, m, sp
    def fill(s, g, lod):
        if lod: super().fill(g, lod); return
        w, h, f, z = s.w, s.h, s.fw, -s.recess; cr = s.frame or g.sty['frame']; R = s.ring(0); I = offset(R, -f); lw, m, sp = s.lights_(); y0 = f; L = []
        for x in (-(lw + m) / 2, (lw + m) / 2): L.append(ccw(np.concatenate([[(x - lw / 2, y0), (x + lw / 2, y0)], arch(lw, sp, 'round', None, 6) + [x, 0]])))
        top = [q[0] for q in polys(poly(I).difference(shapely.unary_union([poly(q).buffer(m * .78) for q in L])).intersection(sbox(-9, sp - .02, 9, 99)).buffer(-.012).buffer(.01)) if abs(area(q[0])) > .02]
        mould(g, R, [(0, z), (.026, z + .012), (.04, z + .012), (.05, z - .006), (f, z - .006)], cr); S = poly(I).difference(shapely.unary_union([poly(q) for q in L + top])); g.plate(S, z - .13, z - .006, cr, bevel=.012, hide=lambda p: LineRing(I).distance(Point(p)) < .004); g.box(-w / 2 + .004, w / 2 - .004, .004, .05, z - .12, z + .035, cr, bevel=.01); g.panes += 1; room = g.panes
        for q in L: g.plate(poly(offset(q, .022)).difference(poly(offset(q, .004))), z - .01, z + .014, cr, bevel=.007); sashes(g, q, z - .05, 2, 2, s.sash, (w, h), .5, room=room)
        for q in top: g.plate(poly(q).difference(poly(q).buffer(-.028, join_style='mitre')), z - .09, z - .055, s.sash, bevel=0); g.glass(poly(q).buffer(-.006), z - .075, (w, h), org=(-w / 2, 0), room=room)


class Split(RowWindow):
    """Tall window cut by a later floor: boarded panel across the middle, sashes above and below."""
    def __init__(s, w, h, lo=1.62, hi=2.34, **k): super().__init__(w, h, **k); s.lo, s.hi = lo, hi
    def fill(s, g, lod):
        w, h, f, z = s.w, s.h, s.fw, -s.recess; cr = s.frame or g.sty['frame']
        if lod == 2: super().fill(g, lod); g.plate(rect(-w / 2, s.lo, w / 2, s.hi), .03, .04, cr, sides=False, bevel=0); return
        R = s.ring(lod); I = offset(R, -f); g.plate(rect(-w / 2 + .01, s.lo, w / 2 - .01, s.hi), z - .1, z - .02, cr, bevel=.008)
        if lod: band(g, R, I, z, z, cr); [g.glass(poly(I).intersection(q), z - .05, (w, h), lights=(2, 4), bar=.03, frame=.04, color=rgb(s.sash[1])) for q in (sbox(-9, -9, 9, s.lo), sbox(-9, s.hi, 9, 99))]; return
        mould(g, R, [(0, z), (.026, z + .012), (.04, z + .012), (.05, z - .006), (f * .66, z - .006), (f * .74, z - .022), (f - .012, z - .022), (f, z - .034), (f, z - .13)], cr); g.box(-w / 2 + .004, w / 2 - .004, .004, .05, z - .12, z + .035, cr, bevel=.01); x = w / 2 - f
        g.plate(rect(-x + .07, s.lo + .1, x - .07, s.hi - .1), z - .03, z - .012, cr, chamfer=(.02, .006)); g.box(-x, x, s.lo - .02, s.lo + .035, z - .1, z + .012, cr, bevel=.008); g.box(-x, x, s.hi - .035, s.hi + .02, z - .1, z + .012, cr, bevel=.008)
        for q, up in ((sbox(-9, -9, 9, s.lo - .02), s.ac == 1), (sbox(-9, s.hi + .02, 9, 99), s.ac == 2)):
            J = tidy(polys(poly(I).intersection(q))[0][0]); sashes(g, J, z - .05, 2, 1, s.sash, (w, h), up=.4 if up else 0)
            if up: p = Geo(0, int(g.rng.integers(1 << 30)), g.base, g.bevel); p.sty, p.default = g.sty, g.default; cooler(p, f if s.ac == 1 else s.hi + .02, w, z - .02); g.merge(p)


class LongSill(Opening):
    """Sill slab w long on little blocks at the given places. Put it at the bottom of the windows."""
    def __init__(s, w, at=(), h=.17, out=.1, mat=None, bw=.2, bh=.14, depth=.2, rocky=0): s.w, s.h, s.at, s.sh, s.out, s.mat, s.bw, s.bh, s.depth, s.rocky, s.vary, s.margin = w, .01, at, h, out, mat, bw, bh, depth, rocky, True, 0
    def drips(s): return [(x, .05, -s.sh, .85, 1.3) for x in (-s.w / 2 + .05, s.w / 2 - .05)] + [(0, s.w * .42, -s.sh, .52, .7)]
    def block(s, v, lo, hi): return None, None
    def draw(s, g, lod):
        m = s.mat or g.sty['trim']; a = s.w / 2
        if lod == 2: return
        if lod: g.box(-a, a, -s.sh, 0, -.02, s.out, m, skip='dlr'); return
        n = max(1, round(s.w / 1.5)); X = np.linspace(-a, a, n + 1) + np.r_[0, g.rng.uniform(-.12, .12, n - 1), 0]; P = arr([(-s.depth, -.05), (-.02, -s.sh), (s.out * .92, -s.sh), (s.out, -s.sh + .012), (s.out, -.03), (s.out - .014, -.012), (-s.depth, .012)])
        for p, q in zip(X[:-1], X[1:]):
            j = g.rng.uniform(-.004, .004, 2); t = tone(g, .07); g.sweep([(p + .003, 0), (q - .003, 0)], P + [j[0], j[1]], m, F=UP, tint=t, bevel=.004, wf=lambda X: np.where(X[..., 2] > -.03, .62, .5))
            if s.rocky: pillow(g, rect(p + .02, -s.sh + .025, q - .02, -.04), s.out + j[0] + .001, s.rocky, m, tint=t, w=.5)
        for x in s.at: stone(g, rect(x - s.bw / 2, -s.sh - s.bh, x + s.bw / 2, -s.sh - .003), s.out * .72, m, s.rocky)


class Louvres(Window):
    """Belfry opening: boarded round head over deep blades."""
    def __init__(s, w, h, stones=None, fw=.13, recess=.28, col=SASH, n_=9, **k): super().__init__(w, h, 'round', None, recess=recess, sill=None, fw=fw, **k); s.st, s.col, s.nb, s.margin = stones, col, n_, .02
    def n(s, lod): return (7, 2, 1)[lod]
    def cuts(s, lod): return [] if lod == 2 else [Cut(s.ring(lod), s.recess, 0, None, bottom=False)]
    def drips(s): return []
    def fill(s, g, lod):
        w, h, f = s.w, s.h, s.fw; cr = s.frame or g.sty['frame']; z = -s.recess; sp = h - w / 2 - .06
        if lod == 2: g.plate(rect(-w / 2, 0, w / 2, sp), 0, .03, s.col, sides=False, bevel=0); g.plate(rect(-w / 2, sp, w / 2, h * .97), 0, .03, cr, sides=False, bevel=0); return
        R = s.ring(lod); I = offset(R, -f); g.plate(poly(I), z - .7, z - .68, ('metal_dark', (.2, .2, .2)), sides=False, bevel=0)
        if lod: band(g, R, I, z, z, cr)
        else: mould(g, R, [(0, z), (.05, z), (.06, z - .02), (f, z - .02), (f, z - .2)], cr)
        g.plate(poly(I).intersection(sbox(-9, sp, 9, 99)), z - .09, z - .05, cr, bevel=.01 if lod == 0 else 0); n = s.nb if lod == 0 else s.nb // 2; x = w / 2 - f - .002
        for i in range(n): y = f * .6 + (i + .5) * (sp - f * .6) / n; g.box(-x, x, -.17 if lod == 0 else -.2, .17 if lod == 0 else .2, -.014, .014, s.col, F=Frame((0, y, z - .22)).turn(-52, 'x'), bevel=.004)
        if lod == 0: g.box(-x, x, .0, .06, z - .4, z - .04, s.col, bevel=.008)
    def trimwork(s, g, lod):
        if s.st: stone_head(g, s.w, s.h, 'round', None, **s.st)


class Eye(Window):
    """Round window with single light stones all round."""
    def __init__(s, dia, stones=8, ring=(.02, .42), half=(.1, .17), out=.055, mat=None, recess=.22, **k): super().__init__(dia, dia, 'circle', recess=recess, sill=None, fw=.07, **k); s.k, s.rg, s.hf, s.o, s.mt = stones, ring, half, out, mat
    def n(s, lod): return (6, 2, 1)[lod]
    def cuts(s, lod): return [] if lod == 2 else [Cut(s.ring(lod), s.recess, 0, None)]
    def drips(s): return []
    def fill(s, g, lod):
        cr = s.frame or g.sty['frame']; d = s.w; z = -s.recess if lod < 2 else .03; R = s.ring(max(1, lod)) if lod else s.ring(0); I = offset(R, -s.fw)
        if lod: g.glass(R, z, (d, d), lights=(2, 2), bar=.03, frame=.07, color=rgb(cr[1])); return
        mould(g, R, [(0, z), (.03, z + .01), (.045, z - .01), (s.fw, z - .02), (s.fw, z - .1)], cr); C = [Polygon(I).buffer(-.04).intersection(q) for q in (sbox(.012, d / 2 + .012, 9, 9), sbox(-9, d / 2 + .012, -.012, 9), sbox(-9, -9, -.012, d / 2 - .012), sbox(.012, -9, 9, d / 2 - .012))]; g.plate(Polygon(I).difference(shapely.unary_union(C)), z - .085, z - .05, SASH, bevel=0); g.glass(offset(I, -.02), z - .07, (d, d))
    def trimwork(s, g, lod):
        for i in range(s.k): stone(g, wedge(s.h / 2, s.w / 2 + s.rg[0], s.w / 2 + s.rg[1], TAU * i / s.k, *s.hf), s.o, s.mt or g.sty['trim'])


# ------------------------------------------------------------------ doors
def leafpanel(g, P, z, mat, glass=None):
    """Sunk panel with a raised moulding round it. glass=(cols, rows)."""
    if glass:
        H = panes(P, .03, *glass, .025); g.plate(poly(P).difference(MultiPolygon([Polygon(h) for h in H])), z - .035, z - .008, mat, bevel=.004); g.panes += 1; x0, y0, x1, y1 = bbox(P); g.glass(offset(ccw(P), -.01), z - .022, (x1 - x0, y1 - y0), org=(x0, y0), room=g.panes); return
    mould(g, ccw(arr(P)), [(-.03, z + .001), (-.018, z + .018), (-.004, z + .02), (.012, z + .008), (.03, z - .014), (.034, z - .02)], mat); g.plate(offset(ccw(arr(P)), -.034), z - .05, z - .02, mat, sides=False, bevel=0); g.plate(offset(ccw(arr(P)), -.075), z - .03, z - .012, mat, chamfer=(.03, .009), bevel=.004)


class RowDoor(Window):
    """Two leaves under a fanlight. panels: rows of (bottom, top) as fractions of the leaf, cols: panels across a leaf, glass: index of the rows that are glazed."""
    def __init__(s, w, h, head='round', rise=None, stones=None, fw=.2, recess=.34, panels=((.07, .27), (.36, .93)), cols=1, glass=(), gl=(2, 2), leaf=LEAF, fan=3, over=None, solid_fan=False, pulls=True, **k):
        super().__init__(w, h, head, rise, recess=recess, sill=None, fw=fw, **k); s.st, s.pn, s.cols, s.gls, s.gl, s.leaf, s.fan, s.sf, s.pulls, s.margin = stones, panels, cols, glass, gl, leaf, fan, solid_fan, pulls, .44; s.over = over if over is not None else h - rise_of(head, w, s.rise) - .02
    def n(s, lod): return (9 if s.head == 'round' else 7, 3, 1)[lod]
    def cuts(s, lod): return [] if lod == 2 else [Cut(s.ring(lod), s.recess, 0, None, bottom=False)]
    def drips(s): return []
    def fill(s, g, lod):
        w, h, f, z, t = s.w, s.h, s.fw, -s.recess, s.over; cr = s.frame or g.sty['frame']; R = s.ring(lod); I = offset(R, -f); I[abs(I[:, 1] - f) < 1e-6, 1] = 0
        if lod == 2: g.plate(rect(-w / 2, 0, w / 2, t), 0, .03, s.leaf, sides=False, bevel=0); g.glass(rect(-w / 2, t, w / 2, h * .96), .03, (w, h), frame=.1, color=rgb(cr[1])); return
        x = w / 2 - f; low, high = rect(-x, 0, x, t - .07), tidy(polys(poly(I).intersection(sbox(-9, t + .07, 9, 99)))[0][0])
        if lod: band(g, R, I, z, z, cr); g.plate(rect(-x, 0, x, t), z - .06, z - .03, s.leaf, sides=False, bevel=0); g.glass(high, z - .03, (w, h), lights=(s.fan, 1), bar=.04, frame=.05, color=rgb(SASH[1])); return
        k = f / .2; J = ccw(np.concatenate([[(-w / 2, -.02), (w / 2, -.02)], R[2:]])) if len(R) > 4 else R
        mould(g, J, [(0, z), (.02 * k, z + .016), (.045 * k, z + .016), (.06 * k, z - .012), (.085 * k, z - .012), (.1 * k, z - .03), (.125 * k, z - .03), (.14 * k, z - .052), (.175 * k, z - .052), (f, z - .066), (f, z - .2)], cr)
        g.box(-x - .03, x + .03, t - .075, t + .075, z - .19, z - .05, cr, bevel=.012); g.sweep([(-x - .02, 0), (x + .02, 0)], [(0, 0), (.02, .0), (.035, .025), (.05, .03), (.05, .055), (0, .06)], cr, F=Frame((0, t - .005, z - .05), (1, 0, 0), (0, 0, -1), (0, 1, 0)))
        # fanlight
        E = offset(high, -.045); X = np.linspace(-x, x, s.fan + 1)[1:-1]; H = [q[0] for q in polys(poly(E).difference(shapely.unary_union([sbox(a - .013, -9, a + .013, 99) for a in X])))]; g.plate(poly(high).difference(MultiPolygon([Polygon(q) for q in H])), z - .16, z - .12, s.leaf if s.sf else SASH, bevel=.005)
        if s.sf: g.plate(E, z - .16, z - .145, s.leaf, sides=False, bevel=0)
        else: g.glass(offset(high, -.02), z - .14, (w, h), org=(-w / 2, 0), lit=.8)
        # leaves
        zl = z - .13; H = t - .075; g.plate(rect(-x, 0, x, H), zl - .07, zl - .055, ('metal_dark', (.3, .3, .3)), sides=False, bevel=0)
        for i, (a, b) in enumerate(((-x + .004, -.003), (.003, x - .004))):
            W = b - a; st = .1; P = []
            for r, q in enumerate(s.pn): n = q[2] if len(q) > 2 else s.cols; cw = (W - st * (n + 1)) / n; P += [(rect(a + st + c * (cw + st), H * q[0], a + st + c * (cw + st) + cw, H * q[1]), r in s.gls or (len(q) > 3 and q[3])) for c in range(n)]
            g.plate(poly(rect(a, .012, b, H - .004)).difference(MultiPolygon([Polygon(p) for p, _ in P])), zl - .05, zl, s.leaf, bevel=.005)
            for p, gl in P: leafpanel(g, p, zl, s.leaf, s.gl if gl else None)
            sg = 1 if i == 0 else -1; hx = -.055 * sg
            if s.pulls: g.tube([(hx, .98, zl), (hx, .98, zl + .05), (hx, 1.22, zl + .05), (hx, 1.22, zl)], .011, 'iron_black', n=6); g.box(hx - .02, hx + .02, .94, 1.27, zl, zl + .006, 'iron_black', bevel=.002)
            for y in (.25, H * .5, H - .3): g.tube([(sg * (-x + .002), y - .06, zl + .006), (sg * (-x + .002), y + .06, zl + .006)], .011, 'iron_black', n=6)
            g.box(a + .03, b - .03, .02, .16, zl, zl + .004, ('metal_dark', (1.6, 1.5, 1.4)), bevel=.001) if s.pulls and not s.gls else None
        g.box(-.02, .02, .012, H, zl - .01, zl + .022, s.leaf, bevel=.008); g.box(-w / 2, w / 2, -.05, .014, z - .3, .06, 'bluestone_smooth', bevel=.01)
    def trimwork(s, g, lod):
        if s.st: stone_head(g, s.w, s.h, s.head, s.rise, **s.st)


# ------------------------------------------------------------------ courses, blocks, quoins
def pieces(P, closed, rng, lo=.8, hi=1.6, keep=.3):
    """Cut a run of wall into stone lengths. No joint falls on a corner."""
    P = arr(P); Q = np.concatenate([P, P[:1]]) if closed else P; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); at = lambda s: np.array([np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1])]); s0 = L[1] * .5 if closed else 0; end = L[-1] + s0 if closed else L[-1]; C = np.concatenate([L[:-1], L[:-1] + L[-1]]) if closed else L[1:-1]; s = s0; out = []
    while s < end - 1e-6:
        e = s + rng.uniform(lo, hi)
        if end - e < lo * .7: e = end
        for c in C:
            if abs(e - c) < keep and e < end: e = min(c + keep, end) if c + keep < end - .3 else end
        m = [c for c in C if s + 1e-6 < c < e - 1e-6]; w = lambda q: at(q % L[-1] if closed else q); out.append(arr([w(s)] + [w(c) for c in m] + [w(e)])); s = e
    return out


def course(b, m, prof, v, mat=None, sides=None, skip=(), over=False, lo=.8, hi=1.6, joint=.006, rocky=0, face=None, w=.5, top=.62, jit=.003, lod=2, tint=None, simple=None, keep=.3):
    """A moulding round a mass, laid in lengths. face=(v0, v1, out): where rock faces go."""
    P = arr(prof); idx = {q.i for q in m.walls if q.on} if sides is None else {(m[s] if not hasattr(s, 'F') else s).i for s in sides}; idx -= {(m[s] if not hasattr(s, 'F') else s).i for s in skip}
    def draw():
        g = b.g
        if b.lod > lod: return
        mm = P[:, 1].mean(); wf = lambda X: np.where(X[..., 2] > v + mm, top, w)
        for path, closed in m.runs(idx, v + P[:, 1].min(), v + P[:, 1].max(), over):
            if b.lod: o = P[:, 0].max(); q = simple if simple is not None else [(0, P[:, 1].min()), (o, P[:, 1].min()), (o, P[:, 1].max()), (0, P[:, 1].max())]; g.sweep(path, q, mat, z=v, closed=closed, turn=16, tint=tint, wf=wf); continue
            for S in pieces(path, closed, g.rng, lo, hi, keep):
                d0, d1 = unit(S[1] - S[0]), unit(S[-1] - S[-2]); S = S.copy(); S[0] += d0 * joint / 2; S[-1] -= d1 * joint / 2; t = tone(g, .06) * (1 if tint is None else tint); j = g.rng.uniform(-jit, jit, 2); g.sweep(S, P + j, mat, z=v, turn=16, tint=t, wf=wf, bevel=.005)
                if rocky:
                    for a, c in seg(S, False):
                        L = np.linalg.norm(c - a)
                        if L > .2: f = face; e = f[2] + j[0]; W = Frame.wall(a, c, v); pillow(g, rect((.03 if a is not S[0] else .02), f[0], L - .02, f[1]), e + .001, rocky, mat, t, w=w, F=W)
    b.extras.append(draw)


def blocks(b, m, v, step, make, sides=None, skip=(), ends=.12, key=None):
    """Repeat a part along every wall. make(g) draws it in a wall frame at its bottom centre."""
    W = [q for q in m.walls if q.on] if sides is None else [m[s] if not hasattr(s, 'F') else s for s in sides]; S = [m[s] if not hasattr(s, 'F') else s for s in skip]
    def draw():
        if b.lod == 2: return
        for w in W:
            if w in S or w.L < .35: continue
            n = max(1, round((w.L - 2 * ends) / step))
            for u in np.linspace(ends, w.L - ends, n + 1): q = b.cached(('row', key or make), make, 3 if b.lod == 0 else 1); b.g.merge(q, w.F.at(float(u) + (float(b.g.rng.uniform(-.008, .008)) if b.lod == 0 else 0), v, 0))
    b.extras.append(draw)


def stone_cornice(b, m, top, crown=None, sides=None, e=0., corbel=.7, lime=None):
    """McGraw's cornice: string, scrolled limestone corbels, two limestone courses, wooden (or metal) crown. 1.4 m high, 0.57 out."""
    t = lime or b.sty['trim']; z = top - 1.38 + e; k = dict(sides=sides, over=True); course(b, m, [(-.02, -.09), (.05, -.09), (.07, -.075), (.07, -.02), (.05, 0), (-.02, .0)], z, t, lo=1., hi=1.7, lod=1, **k)
    blocks(b, m, z - .004, corbel, scroll(mat=t), sides=sides, ends=.16, key=('scroll', str(t))); course(b, m, [(-.02, .41), (.325, .41), (.335, .42), (.335, .6), (.325, .612), (-.02, .612)], z, t, lo=1.1, hi=1.9, simple=[(0, .41), (.335, .41), (.335, .612), (0, .612)], lod=1, **k); course(b, m, [(-.02, .614), (.36, .614), (.36, .66), (.4, .68), (.4, .92), (.385, .94), (-.02, .945)], z, t, lo=1.1, hi=1.9, simple=[(0, .614), (.4, .64), (.4, .94), (0, .945)], w=.55, top=.7, **k)
    c = crown or b.sty['frame']; P = np.concatenate([[(-.02, .945), (.41, .945), (.41, .99), (.425, 1.0), (.425, 1.09), (.44, 1.1)], pf.cyma((.445, 1.105), (.55, 1.29), 8), [(.57, 1.3), (.57, 1.375), (.56, 1.384), (-.02, 1.42)]]); course(b, m, P, z, c, lo=2.6, hi=4.2, joint=.003, jit=.001, keep=.6, w=.35, top=.45, simple=[(0, .945), (.42, .945), (.57, 1.3), (.57, 1.38), (0, 1.42)], **k); m.lip = .5
    for w in m.walls: w.drips.append((w.L / 2, w.L / 2, z - .1, .46, .9))


def scroll(w=.17, h=.41, d=.33, mat=None):
    """Limestone corbel, S-shaped underneath, with a groove down the front."""
    def make(g):
        if g.lod: g.box(-w / 2, w / 2, h * .35, h, 0, d * .85, mat, skip='db'); return
        P = np.concatenate([[(0, 0), (d * .2, 0), (d * .27, h * .05)], pf.curve((d * .29, h * .09), (d * .47, h * .42), .5, 4)[1:], pf.curve((d * .47, h * .42), (d * .94, h * .66), -.62, 5)[1:], [(d, h * .7), (d, h), (0, h)]]); t = tone(g, .08); g.plate(P, -w / 2, w / 2, mat, F=SIDE, back=True, smooth=50, bevel=.012, tint=t, w=.55); Q = np.concatenate([[(.0, h * .1)], offset(P[2:-3], .009, closed=False), [(0, h * .7)]]); g.plate(ccw(Q), -w * .2, w * .2, mat, F=SIDE, back=True, smooth=50, bevel=.006, tint=t, w=.6)
    return make


def modillion(w=.17, h=.36, d=.56, mat=None):
    """Wooden bracket of the Morrill and White cornice: deep S with a little cap."""
    def make(g):
        if g.lod: g.box(-w / 2, w / 2, h * .4, h, 0, d * .85, mat, skip='db'); return
        P = np.concatenate([[(0, 0), (.05, 0), (.075, h * .06)], pf.curve((.08, h * .1), (d * .4, h * .5), -.5, 5)[1:], pf.curve((d * .4, h * .5), (d * .9, h * .72), .45, 4)[1:], [(d * .93, h * .8), (d * .93, h - .03), (0, h - .03)]]); g.plate(P, -w / 2, w / 2, mat, F=SIDE, back=True, smooth=50, bevel=.008); g.box(-w / 2 - .022, w / 2 + .022, h - .055, h + .014, -.01, d * .97, mat, skip='db', bevel=.008); g.box(-w / 2 - .012, w / 2 + .012, h - .08, h - .05, -.01, d * .945, mat, skip='db', bevel=.005)
    return make


def quoins(b, A, B, v0, v1, long=.73, short=.5, h=.44, out=.09, mat=None, rocky=0, cham=.03, start=0, gap=.006, amax=9., bmax=9.):
    """Long and short stones round the corner where wall A ends and wall B begins."""
    m = mat or b.sty['trim']; g = b.g; n = max(1, round((v1 - v0) / h)); h = (v1 - v0) / n; P0 = arr(B.p0); la, lb = min(A.L, amax), min(B.L, bmax)
    if b.lod == 2: a, c = min(la, (long + short) / 2), min(lb, (long + short) / 2); g.sweep([P0 - A.d * a, P0, P0 + B.d * c], [(out, 0), (out, v1 - v0)], m, z=v0, caps=False, tint=arr([.93] * 3)); return
    for i in range(n):
        a, c = (long, short) if (i + start) % 2 else (short, long); a, c = min(a, la), min(c, lb); z = v0 + i * h
        if b.lod: g.sweep([P0 - A.d * a, P0, P0 + B.d * c], [(out, .01), (out, h - .01)], m, z=z, caps=False); continue
        j, t = g.rng.uniform(-.004, .006), tone(g, .07); o = out + j; H = h - gap; P = [(-.02, 0), (o - cham, 0), (o, cham), (o, H - cham), (o - cham, H), (-.02, H)]; pa, pc = P0 - A.d * a, P0 + B.d * c; g.sweep([pa, P0, pc], P, m, z=z, turn=16, tint=t, bevel=.004, wf=lambda X: np.where(X[..., 2] > z + H * .8, .6, .42))
        if rocky:
            for p, q in ((pa, P0), (P0, pc)):
                L = np.linalg.norm(q - p); W = Frame.wall(p, q, z); s0, s1 = (.05, o - .05) if q is P0 else (-o + .05, -.05); pillow(g, rect(s0, .062, L + s1, H - .055), o + .001, rocky, m, t, F=W, w=.45)


def relief(b, w, v0, v1, amp=.045, u0=0, u1=None, keep=None, edge=.02):
    """Rock faces on a wall between two heights: one for each stone the texture shows there."""
    def draw():
        g = b.g
        if b.lod or not w.on: return
        L = w.L if u1 is None else u1; m = w.mat if isinstance(w.mat, str) else w.mat[0]; o = arr([w.u0, -w.m.v0]); lo = max(v0, w.z0); S = _lay.stones(m, u0 + w.u0, L + w.u0, lo - w.m.v0, v1 - w.m.v0); r = g.rng
        X = shapely.unary_union([poly(c.ring + [u, v]).buffer(edge + .02) for op, u, v in w.ops for c in op.cuts(0)] + [poly(q) for q in (keep or [])]) if w.ops or keep else Polygon(); R = arr([s[:4] for s in S]) - [*o, *o]; R[:, [0, 2]] = np.clip(R[:, [0, 2]], u0 + edge, L - edge); R[:, [1, 3]] = np.clip(R[:, [1, 3]], lo, v1); k = (R[:, 2] - R[:, 0] > .07) & (R[:, 3] - R[:, 1] > .05); R = R[k]
        gz = np.interp((R[:, 0] + R[:, 2]) / 2, w.gu, w.gv); R = R[R[:, 3] > gz - .1]
        if not X.is_empty: R = R[~shapely.intersects(X, shapely.box(*R.T))]
        if not len(R): return
        J = .009; W, H = R[:, 2] - R[:, 0] - 2 * J, R[:, 3] - R[:, 1] - 2 * J; N = len(R); a = arr([(0, 0), (.45, 0), (1, 0), (1, .55), (1, 1), (.55, 1), (0, 1), (0, .45)]); K = len(a); O = np.stack([R[:, :1] + J + a[None, :, 0] * W[:, None], R[:, 1:2] + J + a[None, :, 1] * H[:, None], np.full((N, K), .003)], 2); O[:, :, :2] += r.uniform(-.004, .004, (N, K, 2)); c = O[:, :, :2].mean(1, keepdims=True)
        sx = np.clip(1 - (.02 + r.uniform(0, .05, (N, K))) / (W[:, None] / 2), .2, .95); sy = np.clip(1 - (.012 + r.uniform(0, .03, (N, K))) / (H[:, None] / 2), .2, .92); A = amp * r.uniform(.45, 1.2, (N, 1)); I_ = np.stack([c[:, :, 0] + (O[:, :, 0] - c[:, :, 0]) * sx, c[:, :, 1] + (O[:, :, 1] - c[:, :, 1]) * sy, A * r.uniform(.3, 1., (N, K))], 2); M = np.stack([c[:, 0, 0] + W * r.uniform(-.2, .2, N), c[:, 0, 1] + H * r.uniform(-.12, .12, N), A[:, 0] * r.uniform(.75, 1.15, N)], 1)[:, None]
        P = np.concatenate([O, I_, M], 1); i = np.arange(K); j = (i + 1) % K; T = np.concatenate([np.stack([i, j, K + j], 1), np.stack([i, K + j, K + i], 1), np.stack([K + i, K + j, np.full(K, 2 * K)], 1)])
        if g.mid: from kit_ext.quarry import lean, MID_TONE as TONE_; P, T = lean(O[:, [0, 2, 4, 6]], M[:, 0])      # middle level: one face a stone
        V = P[:, T].reshape(-1, 3); n = unit(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); n = np.where(n[:, 2:] < 0, -n, n); f = np.repeat(n, 3, 0); f = unit(f + [0, 0, .25]); g.add(V, f, V[:, :2] + o, np.arange(len(V)).reshape(-1, 3), w.mat, (1 if w.m.tint is None else arr(w.m.tint)) * np.tile(TONE_[:, None], (N, 1)) if g.mid else w.m.tint, w.weather(V[:, 0], V[:, 1]), w.F)
    b.extras.append(draw)


# ------------------------------------------------------------------ slate
def slopes(b, E, I, z0, z1, rows=None, mat='slate_grey', red=('slate_red', (1.35, 1.15, 1.1)), pale=('slate_mixed', (2.0, 2.0, 1.9)), grey=('slate_grey', (1.05, 1.05, 1.05)), p=.29, slate=None, shape='scale', skip=(), hip=None, hip_r=.055, tint=None, cuts=None):
    """Steep slate from outline E at z0 up to outline I at z1. rows: [(kind, height share)] from the eave up: g plain grey, s grey with cut slates one by one, r red diamonds on pale slate, p grey diamonds on pale slate. cuts: {slope: [outlines in slope metres]} where dormers stand."""
    g = b.g; n = len(E); E, I = arr(E), arr(I)
    for i in range(n):
        if i in skip: continue
        p0, p1, q0, q1 = E[i], E[(i + 1) % n], I[i], I[(i + 1) % n]; d = unit(p1 - p0); L = np.linalg.norm(p1 - p0); inn = arr([-d[1], d[0]]); run = (q0 - p0) @ inn; S = math.hypot(run, z1 - z0); F = Frame((*p0, z0), (*d, 0), (*(inn * run / S), (z1 - z0) / S)); T = poly([(0, 0), (L, 0), ((q1 - p0) @ d, S), ((q0 - p0) @ d, S)]); du = float(g.rng.uniform(0, 3))
        if cuts and cuts.get(i) and b.lod < 2: T = T.difference(shapely.unary_union([poly(q) for q in cuts[i]]))
        def put(R, m, t=None, z=0):
            for q in polys(R): V, X = tri(*q); g.add(np.c_[V, np.full(len(V), z)], (0, 0, 1), V + [du, 0], X, m, t if t is not None else tint, .42, F)
        if b.lod == 2 or not rows: put(T, mat); continue
        k = sum(r[1] for r in rows); v = 0
        for kind, h in rows:
            v0, v1 = v, v + h / k * S; v = v1; B = T.intersection(sbox(-1, v0, L + 1, v1))
            if kind in 'gs':
                put(B, mat)
                if kind == 's': scales(b, F, T, v0, v1, p=.24, r=.17, tints=slate, shape=shape)
                continue
            if b.lod: put(B, pale, arr([.95, .62, .56]) if kind == 'r' else arr([.72, .74, .78])); continue
            put(B, pale); vm = (v0 + v1) / 2; a0, a1 = B.bounds[0], B.bounds[2]
            for j in range(int(a0 / p) - 1, int(a1 / p) + 2):
                D = arr([(j * p + p / 2, v0 + .012), (j * p + p - .008, vm), (j * p + p / 2, v1 - .012), (j * p + .008, vm)]); Q = poly(D)
                if not T.contains(Q): Q = Q.intersection(T.buffer(-.01))
                if Q.is_empty or Q.area < .002: continue
                g.plate(Q, -.002, .007, red if kind == 'r' else grey, F=F, bevel=0, tint=tone(g, .16), hide=(lambda m: m[1] > vm))
        if b.lod == 0:   # slates of the eave, one by one, a little uneven
            m_ = int(L / .24); X = np.linspace(0, L, m_ + 1); lo = -.02 - g.rng.uniform(0, .015, m_)
            for x0, x1, y in zip(X[:-1], X[1:], lo): g.plate(rect(x0 + .002, y, x1 - .002, .16), .001, .011, mat, F=F, bevel=0, tint=tone(g, .12), hide=lambda m: m[1] > .1)
    if b.lod < 2:
        for i in range(n):
            if hip and not (i in skip and (i - 1) % n in skip): g.tube([(*E[i], z0 + .01), (*I[i], z1 + .01)], hip_r, hip, n=8 if b.lod == 0 else 4)


def tri(R, *holes):
    from kit.core import tri2d
    return tri2d([ccw(tidy(arr(R), colinear=0))] + [ccw(tidy(arr(h), colinear=0))[::-1] for h in holes])


def foot(E, i, xy, shape):
    """Outline of a dormer standing at xy (plan) moved into the metres of slope i of the eave outline E."""
    p0, p1 = arr(E[i]), arr(E[(i + 1) % len(E)]); d = unit(p1 - p0); return arr(shape) + [(arr(xy) - p0) @ d, 0]
BIG = [(-.6, -.3), (.6, -.3), (.6, 1.3), (.38, 1.7), (-.38, 1.7), (-.6, 1.3)]; SMALL = [(-.44, -.3), (.44, -.3), (.44, .55), (.3, .98), (-.3, .98), (-.44, .55)]


# ------------------------------------------------------------------ dormers
def hood_path(a, y, ear, rise, n=10): """Right ear, arch, left ear."""; H = arch(2 * a, y, 'segmental' if rise < a * .98 else 'round', rise, n); return np.concatenate([[(a + ear, y)], H, [(-a - ear, y)]])
HOOD = [(-.02, -.02), (-.02, .1), (.0, .12), (.02, .12), (.035, .15), (.06, .165), (.075, .2), (.1, .215), (.115, .235), (.15, .235), (.17, .2), (.17, -.02)]


def body(g, face, y0, depth, cheek, top, F, roof_from, ov=.0):
    """Dormer box behind a front outline: cheeks up to roof_from, then the roof skin over the top."""
    R = ccw(arr(face)); S = seg(R); keep = [i for i, (a, c) in enumerate(S) if not (abs(a[1] - y0) < .01 and abs(c[1] - y0) < .01)]
    for i in keep:
        a, c = S[i]; roofy = min(a[1], c[1]) > roof_from - .01; d = unit(c - a); n = (d[1], -d[0], 0); L = np.linalg.norm(c - a); g.add([(*a, 0), (*c, 0), (*c, -depth), (*a, -depth)], n, [(0, 0), (L, 0), (L, depth), (0, depth)] if not roofy else [(0, 0), (L, 0), (L, depth), (0, depth)], [(0, 1, 2), (0, 2, 3)], top if roofy else cheek, None, .45, F)


def dormer_window(b, g, win, F, lod): p = b.part(); win.fill(p, lod); g.merge(p, F)


def hooded(b, F, win, w=1.26, eave=1.22, rise=.5, ear=.22, depth=1.0, cream=None, cheek='slate_grey', top='zinc', key=True, scroll_=True, sill=.02, scale=1.0, skirt=True):
    """Arched wooden dormer: posts, moulded hood with ears and keystone. F: wall frame at the middle of its foot, front plane z = 0."""
    g = b.g; lod = b.lod; c = cream or b.sty['frame']; a = w / 2; H = arch(w, eave, 'segmental' if rise < a * .98 else 'round', rise, 10 if lod == 0 else 3 if lod == 1 else 2); face = np.concatenate([[(-a, -.25), (a, -.25)], H]); hole = win.ring(0 if lod == 0 else 1) + [0, sill]
    if lod == 2: g.plate(face, -.05, 0, c, F=F, sides=False, bevel=0); g.glass(rect(-win.w / 2, sill, win.w / 2, sill + win.h * .95), .02, (win.w, win.h), F=F); body(g, face, -.25, depth, cheek, top, F, eave); return
    g.plate(poly(face).difference(poly(hole)), -.1, 0, c, F=F, bevel=.008, hide=lambda m: not (abs(m[0]) < win.w / 2 + .01 and m[1] < sill + win.h + .01)); W = F.at(0, sill, win.recess - .035); dormer_window(b, g, win, W, lod); body(g, face, -.25, depth, cheek, top, F.at(0, 0, -.002), eave)
    P = hood_path(a + .012, eave, ear, rise, 10 if lod == 0 else 3); pr = arr(HOOD) * [1, 1] * scale if lod == 0 else arr([(0, -.02), (0, .16), (.14, .2), (.17, -.02)]) * scale; g.sweep(P, pr[::-1], c, F=F, turn=25, bevel=.004)
    k = .17 * scale
    if lod: return
    # skin of the hood back to the roof, in metal
    Q = offset(P, k + .004, closed=False); S = seg(Q, False); d = unit(S[:, 1] - S[:, 0]); n = np.stack([d[:, 1], -d[:, 0], 0 * d[:, 0]], 1)[:, None]; U = np.concatenate([[0], np.cumsum(np.linalg.norm(S[:, 1] - S[:, 0], axis=1))]); u = np.stack([U[:-1], U[1:]], 1); g.quads(z3(S, .2 * scale), z3(S, -depth), n, n, np.stack([u, 0 * u], 2), np.stack([u, 0 * u + depth], 2), top, None, .5, F)
    for s in (-1, 1):   # posts and their caps, scrolls at the foot
        x = s * (a - (a - win.w / 2) / 2); hw = (a - win.w / 2) / 2; g.plate(rect(x - hw * .62, .06, x + hw * .62, eave - .14), 0, .016, c, F=F, bevel=.006); g.box(x - hw * 1.0, x + hw * 1.0, eave - .11, eave - .03, 0, .045, c, F=F, bevel=.01, skip='d'); g.box(x - hw, x + hw, -.02, .05, 0, .035, c, F=F, bevel=.01, skip='d')
        if scroll_: X = s * (a + .001); C = np.concatenate([[(0, 0)], pf.curve((.2, 0), (.03, .42), .5, 6), [(0, .42)]]); C = C * [s, 1] + [X, 0]; g.plate(ccw(C), -.09, -.01, c, F=F, back=True, smooth=50, bevel=.008); g.ball((X + s * .13, .07, -.05), .06, c, F, n=8)
    mould(g, ccw(hole), [(-.05, .001), (-.045, .02), (-.02, .024), (-.005, .012), (0, .004), (0, -.03)], c, F=F)
    if key: y = eave + rise; g.plate([(-.075, y - .2), (.075, y - .2), (.105, y + .22), (-.105, y + .22)], -.02, .27 * scale, c, F=F, bevel=.015, back=False); g.box(-.125, .125, y + .2, y + .255, -.02, .3 * scale, c, F=F, bevel=.01)


def pedimented(b, F, win, w=1.5, eave=1.35, pitch=32, depth=1.2, cream=None, cheek='slate_grey', top='zinc', ov=.2, face_mat=None, stones=None, sill=.05, rake=.2, back=None):
    """Gabled wooden dormer with a raking cornice broken at the foot. face_mat and stones: a stone front."""
    g = b.g; lod = b.lod; c = cream or b.sty['frame']; a = w / 2; r = a * math.tan(rad(pitch)); face = arr([(-a, -.3), (a, -.3), (a, eave), (0, eave + r), (-a, eave)]); hole = win.ring(0 if lod == 0 else 1) + [0, sill]; fm = face_mat or c
    if lod == 2: g.plate(face, -.05, 0, fm, F=F, sides=False, bevel=0); g.glass(rect(-win.w / 2, sill, win.w / 2, sill + win.h * .95), .02, (win.w, win.h), F=F)
    else:
        g.plate(poly(face).difference(poly(hole)), -.12, 0, fm, F=F, bevel=.008, hide=lambda m: not (abs(m[0]) < win.w / 2 + .01 and m[1] < sill + win.h + .01)); W = F.at(0, sill, win.recess - .05 if not face_mat else 0); dormer_window(b, g, win, W, lod)
        if stones and lod == 0: p = b.part(); stone_head(p, win.w, win.h, win.head, win.rise, **stones); g.merge(p, F.at(0, sill))
    body(g, face, -.3, depth, cheek, top, F.at(0, 0, -.002), 99)
    # roof planes with an overhang, then the raking moulding
    e = ov; k = math.tan(rad(pitch)); D = back or depth
    for s in (-1, 1):
        A, B_ = arr([s * (a + e), eave - e * k]), arr([0, eave + r]); d = unit(B_ - A) * s; nn = unit(arr([s * k, 1.])); L = np.linalg.norm(B_ - A); th = .06
        g.add([(*(A + nn * th), ov * .9), (*(B_ + nn * th * 1), ov * .9), (*(B_ + nn * th), -D), (*(A + nn * th), -D)], (*nn, 0), [(0, 0), (0, L), (D, L), (D, 0)], [(0, 1, 2), (0, 2, 3)], top, None, .45, F)
        g.add([(*A, ov * .9), (*B_, ov * .9), (*B_, -D), (*A, -D)], (*-nn, 0), [(0, 0), (0, L), (D, L), (D, 0)], [(0, 1, 2), (0, 2, 3)], c, None, .3, F) if lod < 2 else None
    P = [(a + e, eave - e * k), (0, eave + r), (-a - e, eave - e * k)]; pr = [(-rake * .55, -.02), (-rake * .55, .06), (-rake * .3, .09), (-.05, ov * .62), (-.02, ov * .7), (-.02, ov * .9), (.05, ov * .98), (.075, ov * 1.06), (.075, ov * .8), (.06, -.02)] if lod == 0 else [(-rake * .5, -.02), (-rake * .4, ov * .8), (.07, ov), (.07, -.02)]
    g.sweep(P, arr(pr)[::-1], c, F=F, turn=5, bevel=.004)
    if lod: return
    for s in (-1, 1):   # level return at the foot of the rake, on a small bracket
        x0, x1 = sorted((s * (a - .16), s * (a + e + .03))); g.box(x0, x1, eave - e * k - .12, eave - e * k - .0, -.02, ov * .95, c, F=F, bevel=.015); X = s * (a - .08); g.plate(np.concatenate([[(0, 0), (.03, 0)], pf.curve((.04, .02), (ov * .7, .24), -.4, 5), [(ov * .7, .28), (0, .28)]]), -.055, .055, c, F=F * Frame((X, eave - e * k - .4, 0), (0, 0, 1), (0, 1, 0)), back=True, smooth=50, bevel=.008)
    if not face_mat: mould(g, ccw(hole), [(-.06, .001), (-.055, .022), (-.02, .028), (-.005, .012), (0, .004), (0, -.05)], c, F=F); g.box(-a - .02, a + .02, -.04, .05, 0, .06, c, F=F, bevel=.012, skip='d')
    g.plate([(-.07, eave + r - .22), (.07, eave + r - .22), (.095, eave + r + .12), (-.095, eave + r + .12)], -.02, ov * 1.05, c, F=F, bevel=.014)


def oculus(b, F, r=.3, w=1.2, cy=.5, depth=.8, cream=None, top='zinc', hood=.56, ear=.16, keys=4, foot=True, arched=False, h=.62):
    """Small round (or small arched) dormer in a cream surround with a half-round hood."""
    g = b.g; lod = b.lod; c = cream or b.sty['frame']; R = hood - .1
    if arched: hole = opening_ring(2 * r, h, 'round', None, (6, 2, 1)[lod]) + [0, cy - r * .9 - .02 - (h - r) + .27]
    else: hole = circle(0, cy, r, (24, 10, 6)[lod])
    base = [(-w * .42, -.25), (w * .42, -.25), (w * .42, cy * .5), (R, cy)] if not foot else [(-w * .4, -.25), (w * .4, -.25), (w * .4, .06), (w * .36, .12), (R * .93, cy * .62), (R, cy)]; face = np.concatenate([base, arch(2 * R, cy, 'round', None, (8, 3, 2)[lod])[1:], [(-x, y) for x, y in base[::-1][1:]]]); face = tidy(face, colinear=0)
    if lod == 2: g.plate(face, -.05, 0, c, F=F, sides=False, bevel=0); body(g, face, -.25, depth, c, top, F, cy); g.glass(hole, .02, (2 * r, 2 * r), F=F); return
    g.plate(poly(face).difference(poly(hole)), -.1, 0, c, F=F, bevel=.008, hide=lambda m: Point(m).distance(LineRing(hole)) > .02); body(g, face, -.25, depth, c, top, F.at(0, 0, -.002), cy)
    z = -.07; g.plate(poly(hole).difference(poly(offset(ccw(hole), -.035))), z - .03, z, SASH, F=F, bevel=0); x0, y0, x1, y1 = bbox(hole); g.glass(offset(ccw(hole), -.02), z - .015, (x1 - x0, y1 - y0), F=F, org=(x0, y0))
    if arched and lod == 0: g.box(-.012, .012, y0 + .02, y1 - .02, z - .028, z - .002, SASH, F=F, bevel=0); g.box(x0 + .02, x1 - .02, (y0 + y1) / 2 - .015, (y0 + y1) / 2 + .015, z - .028, z - .001, SASH, F=F, bevel=0)
    P = hood_path(R + .01, cy, ear, R + .01, 9 if lod == 0 else 3); s_ = .82; g.sweep(P, (arr(HOOD) * s_ if lod == 0 else arr([(0, -.02), (0, .13), (.12, .17), (.14, -.02)]))[::-1], c, F=F, turn=25, bevel=.004)
    if lod: return
    mould(g, ccw(hole), [(-.085, .001), (-.08, .025), (-.055, .032), (-.03, .03), (-.015, .012), (0, .006), (0, -.07)], c, F=F)
    Q = offset(P, .17 * s_ + .004, closed=False); S = seg(Q, False); d = unit(S[:, 1] - S[:, 0]); n = np.stack([d[:, 1], -d[:, 0], 0 * d[:, 0]], 1)[:, None]; U = np.concatenate([[0], np.cumsum(np.linalg.norm(S[:, 1] - S[:, 0], axis=1))]); u = np.stack([U[:-1], U[1:]], 1); g.quads(z3(S, .17), z3(S, -depth), n, n, np.stack([u, 0 * u], 2), np.stack([u, 0 * u + depth], 2), top, None, .5, F)
    y = cy + R; g.plate([(-.06, y - .13), (.06, y - .13), (.085, y + .19), (-.085, y + .19)], -.02, .22, c, F=F, bevel=.012)
    for s in (-1, 1):
        if foot: C = np.concatenate([[(0, 0)], pf.curve((.17, 0), (-.02, cy * .8), .55, 6), [(-.04, cy * .8)]]) * [s, 1] + [s * w * .4, 0]; g.plate(ccw(C), -.08, .012, c, F=F, back=True, smooth=50, bevel=.008); g.ball((s * (w * .4 + .1), .05, 0), .05, c, F, n=8)
    if keys == 4 and not arched:
        for q in (0, 90, 180, 270)[:4]: t = rad(q); C = arr([(-.05, r + .02), (.05, r + .02), (.065, r + .12), (-.065, r + .12)]); k, m = math.cos(t), math.sin(t); g.plate(C @ arr([[k, m], [-m, k]]) + [0, cy], -.02, .05, c, F=F, bevel=.008)


# ------------------------------------------------------------------ stairs
def bar3(g, P, prof, mat, smooth=40, tint=None, w=.45, F=None):
    """Carry a profile (a = to the right of travel, b = up) along a 3-D path, kept upright: copings, handrails."""
    P = arr(P); D = np.diff(P[:, :2], axis=0); D = unit(D); T = unit(np.concatenate([D[:1], D]) + np.concatenate([D, D[-1:]])); c = np.clip((np.concatenate([D[:1], D]) * T).sum(1), .4, 1); N = np.stack([T[:, 1], -T[:, 0]], 1) / c[:, None]; prof = ccw(arr(prof)); K = len(prof); R = np.stack([np.stack([P[:, 0] + N[:, 0] * a, P[:, 1] + N[:, 1] * a, P[:, 2] + b_], 1) for a, b_ in prof], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    pl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(prof, -1, 0) - prof, axis=1))]); o = g.uvo(mat); e = np.roll(prof, -1, 0) - prof; en = unit(np.stack([e[:, 1], -e[:, 0]], 1)); cs = math.cos(rad(smooth)); vn0, vn1 = [], []
    for k in range(K): p_, q_ = en[k - 1], en[(k + 1) % K]; vn0.append(unit(en[k] + p_) if en[k] @ p_ > cs else en[k]); vn1.append(unit(en[k] + q_) if en[k] @ q_ > cs else en[k])
    for i in range(len(P) - 1):
        for k in range(K):
            a, b_, c_, d_ = R[i, k], R[i, (k + 1) % K], R[i + 1, (k + 1) % K], R[i + 1, k]; n = lambda v, j: unit(arr([*(N[j] * v[0]), v[1]])); g.add([a, b_, c_, d_], [n(vn0[k], i), n(vn1[k], i), n(vn1[k], i + 1), n(vn0[k], i + 1)], arr([(L[i], pl[k]), (L[i], pl[k + 1]), (L[i + 1], pl[k + 1]), (L[i + 1], pl[k])]) + o, [(0, 1, 2), (0, 2, 3)], mat, tint, w, F)
    for i, s in ((0, -1), (-1, 1)):
        V, I = tri(prof); X = np.stack([P[i, 0] + N[i, 0] * V[:, 0], P[i, 1] + N[i, 1] * V[:, 0], P[i, 2] + V[:, 1]], 1); g.add(X, (*(T[i] * s), 0), V + o, I, mat, tint, w, F)


def pier(b, x, y, z, h=.95, w=.62, mat=None, ball=.21, turn=0, cap='ball', arched=True):
    """Stair post: base block, shaft with a sunk arch on each side, moulded cap, ball or low pyramid."""
    m = mat or b.sty['trim']
    def make(g):
        a = w / 2
        if g.lod: g.box(-a, a, -a, a, -.4, h, m, skip='d'); g.lathe([(w * .55, h), (.05, h + .16)], m, seg_=4, a0=45, a1=405) if cap != 'ball' else g.ball((0, 0, h + ball * 1.35), ball, m, n=6); return
        t = tone(g, .05); g.box(-a - .07, a + .07, -a - .07, a + .07, -.5, .16, m, bevel=.014, tint=t); g.box(-a, a, -a, a, .15, h - .17, m, bevel=.02, tint=t, skip='du'); g.sweep(rect(-a, -a, a, a), [(0, 0), (.02, .0), (.05, .035), (.075, .045), (.085, .06), (.085, .11), (.06, .135), (0, .15)], m, z=h - .19, closed=True, tint=t, w=.55); g.prism(offset(rect(-a, -a, a, a), .055), h - .06, h - .03, m, tint=t, w=.6)
        if arched:
            for k in range(4): F = Frame().turn(90 * k) * Frame((0, -a, .24), (1, 0, 0), (0, 0, 1)); q = opening_ring(w * .42, h - .62, 'round', None, 5); mould(g, q, [(-.02, .001), (-.012, .01), (0, .012), (.012, .002), (.02, .001)], m, F=F)
        if cap == 'ball': g.lathe([(.17, h - .03), (.17, h + .02), (.12, h + .045), (.1, h + .08), (.13, h + .1)], m, seg_=20, tint=t); g.ball((0, 0, h + .09 + ball * .93), ball, m, n=22, tint=t)
        else: q = a + .055; g.lathe([(q * 1.414, h - .03), (q * 1.36, h + .02), (q * .95, h + .1), (q * .32, h + .17), (0, h + .185)], m, seg_=4, a0=45, a1=405, smooth=12, tint=t)
    b.g.merge(b.cached(('pier', h, w, ball, cap, str(m)), make), Frame((x, y, z)).turn(turn)); b.solid(rect(x - w / 2, y - w / 2, x + w / 2, y + w / 2), z, z + h)


def treads(b, F, width, n, rise, run, mat, nose='#c9c6bc', flare=0, walk=True, deep=.4):
    """Flight of single steps going down from F's origin (x right, y into the wall, z up), each a hair out of true, with a pale edge strip."""
    g = b.g
    if b.lod: g.plate([(0, 0)] + [q for i in range(n) for q in ((-run * i, -rise * (i + 1)), (-run * (i + 1), -rise * (i + 1)))] + [(-run * n, -rise * n - deep), (0, -rise * n - deep)], -width / 2, width / 2, mat, F=F * Frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), back=True, bevel=0) if b.lod == 1 else g.box(-width / 2, width / 2, -run * n * .5, 0, -rise * n - deep, 0, mat, F=F, skip='db')
    else:
        for i in range(n):
            w = width / 2 + flare * (i / max(1, n - 1)) ** 2; j = g.rng.uniform(-.004, .004); t = tone(g, .06); parts = [-w, w] if w < 1.05 else [-w, float(g.rng.uniform(-.35, .35)) * w, w]
            for a, c in zip(parts[:-1], parts[1:]): g.box(a + .002, c - .002, -run * (i + 1) - .025, -run * i + .04, -rise * (i + 2) - .02, -rise * (i + 1) + j, mat, F=F, skip='db', bevel=.012, tint=t, w=.5)
            if nose: g.box(-w + .01, w - .01, -run * (i + 1) - .028, -run * (i + 1) - .005, -rise * (i + 1) + j - .012, -rise * (i + 1) + j + .003, ('paint_smooth', nose), F=F, bevel=.002)
    if walk:
        P = lambda x, y: tuple(F.p((x, y, 0))[:2]); k = rise / run; ey = F.A[1][:2]; o = F.o; b.walk([P(-width / 2, -run * n), P(width / 2, -run * n), P(width / 2, 0), P(-width / 2, 0)], [float(ey[0] * k), float(ey[1] * k), float(o[2] - k * (ey @ o[:2]))])


COPE = [(-.19, 0), (.19, 0), (.2, .02), (.2, .07), (.17, .105), (.1, .135), (0, .145), (-.1, .135), (-.17, .105), (-.2, .07), (-.2, .02)]
def grand_stair(b, w, u, v, width=1.95, n=9, run=.32, stone_=None, tread='bluestone_smooth', wallm=None, nose='#c9c6bc', landing=.45, curl=.95, rail=True, g_=None):
    """Main door stair of Morrill and White: dark treads between limestone copings that sweep down and curl outwards to posts with balls."""
    g = b.g; lod = b.lod; st = stone_ or b.sty['trim']; wm = wallm or w.mat; D = landing + run * n; gz = b.ground(*w.xy(u, D + .2)) if g_ is None else g_; rise = (v - gz) / n; F = kp.plan(w, u, v, 0); FL = kp.plan(w, u, v, landing)
    g.box(-width / 2 - .02, width / 2 + .02, -landing, .02, -.24, 0, 'bluestone_smooth', F=F, bevel=.012, skip='b'); treads(b, FL, width, n - 1, rise, run, tread, nose, flare=.12); W = width / 2 + .19; b.walk([tuple(F.p((x, y, 0))[:2]) for x, y in ((-width / 2, -landing), (width / 2, -landing), (width / 2, 0), (-width / 2, 0))], v)
    for s in (-1, 1):
        zt = .3; ze = gz - v + .72; Y = -landing - .1; ye = -D + .42; Q = [(s * W, .02, zt), (s * W, -.12, zt + .02), (s * W, Y + .12, zt), (s * W, Y - .1, zt - .1)]; k = 7 if lod == 0 else 2; Q += [(s * W, lerp(Y - .1, ye, t), lerp(zt - .1, ze + .12, t)) for t in np.linspace(0, 1, k + 1)[1:]]
        r = .5; c = arr([s * (W + r), ye - .02]); th = np.linspace(0, math.pi / 2, 6 if lod == 0 else 3); Q += [(c[0] - s * r * math.cos(t), c[1] - r * math.sin(t), lerp(ze + .12, ze, min(1, t))) for t in th[1:]]; xe = s * (W + curl); Q += [(xe - s * .3, ye - .02 - r, ze)]
        P = F.p(arr(Q)); prof = arr(COPE) if lod == 0 else arr([(-.2, 0), (.2, 0), (.2, .1), (0, .145), (-.2, .1)])
        if lod < 2:
            bar3(g, P if s > 0 else P, prof, st, tint=tone(g, .04), w=.55)
            for side in (-.15, .15):   # wall under the coping
                X = P.copy(); d = unit(np.gradient(X[:, :2], axis=0)); N = np.stack([d[:, 1], -d[:, 0]], 1); A = X[:, :2] + N * side; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))])
                for i in range(len(A) - 1): nn = N[i] * np.sign(side); g.add([(*A[i], gz - .4), (*A[i + 1], gz - .4), (*A[i + 1], X[i + 1, 2] + .01), (*A[i], X[i, 2] + .01)], [(*(N[i] * np.sign(side)), 0), (*(N[i + 1] * np.sign(side)), 0)] * 1 + [(*(N[i + 1] * np.sign(side)), 0), (*(N[i] * np.sign(side)), 0)], [(L[i], 0), (L[i + 1], 0), (L[i + 1], X[i + 1, 2] - gz + .4), (L[i], X[i, 2] - gz + .4)], [(0, 1, 2), (0, 2, 3)], wm, None, .5)
        p = F.p((xe, ye - .02 - r, 0)); pier(b, p[0], p[1], gz, h=.86, w=.56, mat=st, turn=math.degrees(math.atan2(w.d[1], w.d[0]))); b.solid([tuple(F.p((x, y, 0))[:2]) for x, y in ((s * (W - .17), 0), (s * (W + .17), 0), (s * (W + .17), ye - .3), (s * (W - .17), ye - .3))][:: s], gz - .3, v + .3)
        if rail and lod < 2:
            x = s * (width / 2 - .06); q = [F.p((x, -landing * .3, 0)), F.p((x, -landing, 0)), F.p((x, -D + .25, -(v - gz) + rise))]; b.railing(q, h=.88, step=0, post=1.35, r=.021, rails=())
            g.tube([F.p((x, -D + .25, -(v - gz) + rise + .88)), F.p((x, -D - .05, -(v - gz) + rise + .86)), F.p((x, -D - .05, -(v - gz) + rise + .72))], .021, 'iron_black')
    return D


def block_stair(b, w, u, v, width=1.8, n=9, run=.3, stone_=None, tread='bluestone_smooth', wallm=None, nose='#bdb9ae', landing=1.25, pale=None, rail=True, g_=None):
    """Side door stair: landing between square blocks, then low walls stepping down to posts with pyramid caps."""
    g = b.g; lod = b.lod; st = stone_ or b.sty['trim']; wm = wallm or w.mat; D = landing + run * (n - 1); gz = b.ground(*w.xy(u, D + .2)) if g_ is None else g_; rise = (v - gz) / n; F = kp.plan(w, u, v, 0); FL = kp.plan(w, u, v, landing); a = width / 2
    g.box(-a - .02, a + .02, -landing, .02, -.2, 0, 'bluestone_smooth', F=F, bevel=.012, skip='b'); treads(b, FL, width, n - 1, rise, run, tread, nose); b.walk([tuple(F.p((x, y, 0))[:2]) for x, y in ((-a, -landing), (a, -landing), (a, 0), (-a, 0))], v)
    for s in (-1, 1):
        x0, x1 = s * a, s * (a + .42); lo, hi = sorted((x0, x1)); zl = gz + (v - gz) * .48; ym = -landing - .55; ye = -D - .1
        def wall_(yb, yf, zt):
            R = [tuple(F.p((x, y, 0))[:2]) for x, y in ((lo, yf), (hi, yf), (hi, yb), (lo, yb))]; M = b.mass(R, zt, gz - .4, wall=wm, name='cheek', rough=True if lod == 0 else False); M.is_part = True; M.walls[2].off()
            return M
        wall_(.0, ym, v - .02); wall_(ym + .01, ye, zl)
        for (yb, yf, zt) in ((.0, ym, v - .02), (ym, ye, zl)): g.box(lo - .05, hi + .05, yf - .05, yb, zt - v, zt - v + .13, pale or st, F=F, bevel=.018, tint=tone(g, .05), w=.6) if lod < 2 else None
        p = F.p(((lo + hi) / 2, ye - .24, 0)); pier(b, p[0], p[1], gz, h=zl - gz + .2, w=.5, mat=pale or st, cap='pyramid', turn=math.degrees(math.atan2(w.d[1], w.d[0])))
        if rail and lod < 2: x = s * (a - .08); q = [F.p((x, -.25, .0)), F.p((x, -landing, 0)), F.p((x, -D + .05, -(v - gz) + rise))]; b.railing(q, h=.9, step=0, post=1.3, r=.02, rails=())
    return D


def straight_stair(b, w, u, v, width=2.2, n=10, run=.31, stone_=None, tread='granite_grey', wallm=None, nose=None, landing=.35, posts='ball', cheek=.36, rail=False, open_under=False, g_=None, over=.16):
    """McGraw: plain flight between sloped limestone cheeks, with or without posts and balls."""
    g = b.g; lod = b.lod; st = stone_ or b.sty['trim']; wm = wallm or w.mat; D = landing + run * (n - 1); gz = b.ground(*w.xy(u, D + .2)) if g_ is None else g_; rise = (v - gz) / n; F = kp.plan(w, u, v, 0); FL = kp.plan(w, u, v, landing); a = width / 2; k = rise / run
    g.box(-a - .02, a + .02, -landing, .02, -.22, 0, 'bluestone_smooth', F=F, bevel=.012, skip='b'); treads(b, FL, width, n - 1, rise, run, tread, nose); b.walk([tuple(F.p((x, y, 0))[:2]) for x, y in ((-a, -landing), (a, -landing), (a, 0), (-a, 0))], v)
    for s in (-1, 1):
        x = s * (a + cheek / 2); ye = -D - (.25 if posts else .45); zt = over; ze = -(v - gz) + (.5 if posts else .2); Q = [(x, .0, zt), (x, -landing - .05, zt), (x, ye, ze)] if posts else [(x, .0, zt), (x, -landing - .05, zt), (x, ye + .25, ze), (x, ye, ze)]; P = F.p(arr(Q)); c = cheek / 2; pr = arr([(-c - .03, -.02), (c + .03, -.02), (c + .035, .0), (c + .035, .1), (c + .01, .13), (-c - .01, .13), (-c - .035, .1), (-c - .035, .0)]) if lod == 0 else arr([(-c - .03, -.02), (c + .03, -.02), (c + .03, .13), (-c - .03, .13)])
        if lod < 2:
            bar3(g, P, pr, st, smooth=30, tint=tone(g, .04), w=.55); S = arr([(0, zt), (landing + .05, zt), (-ye, ze), (-ye, -(v - gz) - .4), (0, -(v - gz) - .4)] if posts else [(0, zt), (landing + .05, zt), (-ye - .25, ze), (-ye, ze), (-ye, -(v - gz) - .4), (0, -(v - gz) - .4)])
            if open_under and s == open_under: S = poly(S).difference(poly(rect(.0, -v - 1, 1.15, -.5)))
            g.plate(S, -cheek / 2, cheek / 2, wm, F=F * Frame((x, 0, 0), (0, -1, 0), (0, 0, 1)), back=True, bevel=.01, wrap=True)
        b.solid([tuple(F.p((q, y, 0))[:2]) for q, y in ((x - cheek / 2, 0), (x + cheek / 2, 0), (x + cheek / 2, ye), (x - cheek / 2, ye))], gz - .3, v + .15)
        if posts: p = F.p((x, ye - .3, 0)); pier(b, p[0], p[1], gz, h=1.0, w=.6, mat=st, ball=.22, turn=math.degrees(math.atan2(w.d[1], w.d[0])), arched=False)
        if rail and lod < 2: xr = s * (a + cheek / 2); q = [F.p((xr, -.05, over + .12)), F.p((xr, -landing - .05, over + .12)), F.p((xr, ye + .3, ze + .14))]; b.railing(q, h=.82, step=0, post=1.2, r=.02, rails=(.42,))
    return D


# ------------------------------------------------------------------ chimneys, lamps, small things
def stack(b, x, y, w, d, z0, top, mat=None, trim=None, layers=None, panels='NSEW', plinth=.35, taper=0, flue=True, blind_h=.55):
    """Rock-faced chimney on a stone plinth with sunk arches and a cap laid in overhanging courses. layers: [(height, overhang, 'trim' or 'wall')] from the bottom of the cap."""
    m, t = mat or b.sty['wall'], trim or b.sty['trim']; R = rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2); L = layers or [(.15, .09, 'trim'), (.13, .02, 'wall'), (.15, .13, 'trim'), (.12, .05, 'wall'), (.17, .18, 'trim')]; H = sum(q[0] for q in L); M = b.mass(R, top - H, z0 - .6, wall=m, name='chimney', rough=False); M.is_part = True; g = b.g; ph = top - H - z0 - plinth
    if b.lod < 2:
        for q in M.walls:
            side = 'E' if q.n[0] > .5 else 'W' if q.n[0] < -.5 else 'N' if q.n[1] > .5 else 'S'
            if side in panels and ph > .9:
                n = 2 if q.L > 2.2 else 1; aw = min(.62, q.L / n * .5); h = min(ph * .8, 1.5); q.put(blind(aw, h, 'round', recess=.12, trim=m if isinstance(m, str) else m), q.bays(n), z0 + plinth + ph * .1)
        b.g.sweep(R, [(-.02, -.3), (.1, -.3), (.1, plinth * .55), (.02, plinth), (-.02, plinth)], t, z=z0, closed=True, w=.55)
    z = top - H
    for h, o, k in L:
        q = offset(R, o); mt = t if k == 'trim' else m
        if b.lod == 0 and k == 'trim': g.prism(q, z + .003, z + h - .003, mt, bottom=True, bevel=.02, tint=tone(g, .05), w=.6)
        else: g.prism(q, z, z + h, mt, bottom=b.lod == 0, bevel=.012 if b.lod == 0 else 0, w=.6, top=k == 'trim' or b.lod > 0)
        z += h
    if flue and b.lod == 0:
        n = max(1, round(w / .8))
        for u in (np.arange(n) + .5) * w / n - w / 2: g.lathe([(.17, -.02), (.17, .07), (.13, .09), (.13, -.02)], ('lead', (.7, .7, .7)), Frame((x + u, y, top)), seg_=14)
    return M


def lantern(b, F, s=1.0, arm=.55, chains=True):
    """Iron lantern on a scrolled arm. F: wall frame at the foot of the arm."""
    if b.lod: return
    g = b.g; i = 'iron_black'; g.box(-.05, .05, -.18, .18, 0, .02, i, F=F, bevel=.005); g.tube([(0, .02, .01), (0, .1, arm * .5), (0, .12, arm)], .016, i, F=F); t = np.linspace(0, 1.6 * math.pi, 14); g.tube([(0, -.12 + .1 * (1 - k / 13) * math.sin(a) + .05, .06 + .22 * k / 13 + .09 * (1 - k / 13) * math.cos(a)) for k, a in enumerate(t)], .009, i, F=F, n=6)
    if chains: [g.tube([(q * .5, .85, .0), (0, .14, arm)], .006, i, F=F, n=5) for q in (-1, 1)]
    P = Frame(F.p((0, .06, arm)), F.A[0], -F.A[2], (0, 0, 1)); k = s; g.tube([(0, 0, .06), (0, 0, -.06 * k)], .01, i, F=P); g.lathe([(.0, -.06 * k), (.03, -.08 * k), (.05, -.13 * k), (.19 * k, -.22 * k), (.2 * k, -.25 * k), (.15 * k, -.26 * k)][::-1], i, P, seg_=6, smooth=10)
    A = np.radians(np.arange(6) * 60); top, bot = [np.stack([r * np.cos(A), r * np.sin(A), 0 * A + h], 1) * [k, k, k] for r, h in ((.155, -.26), (.1, -.58))]
    for j in range(6): g.tube([top[j], bot[j]], .009, i, F=P, n=5); q = (j + 1) % 6; G = arr([bot[j], bot[q], top[q], top[j]]) * [.96, .96, 1]; n = unit(np.cross(G[1] - G[0], G[3] - G[0])); g.panes += 1; g.gl.append((P.p(G), P.v(np.tile(n * np.sign(n[:2] @ G.mean(0)[:2]), (4, 1))), arr([(0, 0), (.12, 0), (.16, .32), (0, .32)]), np.tile([.16, .32], (4, 1)), np.tile([0, 1., 0, .7], (4, 1)), np.tile([1, 1, 0, 0.], (4, 1)), np.tile([.05, .05, .05], (4, 1)), np.full(4, g.panes), np.array([(0, 1, 2), (0, 2, 3)])))
    g.lathe([(.0, -.66 * k), (.02, -.64 * k), (.035, -.61 * k), (.11 * k, -.585 * k), (.0, -.58 * k)], i, P, seg_=8); b.lamp(*P.p((0, 0, -.42 * k)), power=1)


def walllamp(b, F):
    """Small bulkhead lamp."""
    if b.lod == 0: g = b.g; g.lathe([(.09, 0), (.09, .06), (.075, .1), (.0, .11)], ('paint_smooth', '#8d8a84'), F, seg_=14); g.lathe([(.07, .0), (.07, .1), (.05, .13), (.0, .135)], ('paint_smooth', '#f1ead6'), F.at(0, -.1, .02), seg_=12)
    b.lamp(*F.p((0, -.08, .18)), power=.6)


def pipe(b, w, u, v1, v0=None, r=.055, mat=('paint_smooth', '#3a2c28'), out=.12, kink=None, head=True):
    """Cast downpipe: head, sockets every 1.8 m with ears, shoe at the foot. kink=(height, u at the foot): it runs aside on its way down."""
    g = b.g; v0 = b.ground(*w.xy(u if not kink else kink[1], .3)) + .05 if v0 is None else v0; p = lambda q, v, o=out: (*w.xy(q, o), v)
    if b.lod == 2: return
    P = [p(u, v1 + .3, out + .3), p(u, v1, out)] + ([p(u, kink[0]), p(kink[1], kink[0] - .55), p(kink[1], v0 + .2)] if kink else [p(u, v0 + .2)]) + [p(kink[1] if kink else u, v0, out + .16)]; g.tube(P if b.lod == 0 else P[1:-1], r, mat, n=10 if b.lod == 0 else 4)
    if b.lod: return
    if head: g.plate([(-.15, .3), (-.13, .12), (-.07, 0), (.07, 0), (.13, .12), (.15, .3)], .02, .26, mat, F=w.F.at(u, v1 - .15, 0), back=True, bevel=.01); g.box(-.17, .17, .28, .33, .0, .28, mat, F=w.F.at(u, v1 - .15, 0), bevel=.008)
    for v in np.arange((kink[0] if kink else v0) + .5, v1 - .3, 1.83): G = w.F.at(u, v, 0); g.lathe([(r + .014, -.05), (r + .02, -.03), (r + .02, .03), (r + .014, .05)], mat, Frame((*w.xy(u, out), v)), seg_=12); g.box(-r * 2.4, r * 2.4, -.022, .022, -.01, out, mat, F=G, bevel=.004); [g.ball((q * r * 1.9, 0, out + .004), .011, 'iron_black', G, n=6) for q in (-1, 1)]


# ------------------------------------------------------------------ slates with cut ends
def scales(b, F, T, v0=0., v1=99., p=.3, r=.19, tints=None, mat='bluestone_smooth', lift=.014, shape='hex', cut=None):
    """Hexagonal (or fish-scale) slates, one by one, on a roof slope T given in the frame F (x along the eave, y up the slope)."""
    g = b.g
    if b.lod: return
    T = poly(T).intersection(sbox(-99, v0, 99, v1)); T = T.difference(shapely.unary_union([poly(q) for q in cut])) if cut else T; rng = g.rng; a0, y0, a1, y1 = T.bounds; C = arr(tints or [(.5, .53, .6), (.46, .48, .55), (.55, .57, .62), (.5, .49, .5)]); q = arr([(-.5, 1.42), (-.5, 0), (-.25, -.5), (.25, -.5), (.5, 0), (.5, 1.42)]) if shape == 'hex' else np.concatenate([[(-.5, 1.42), (-.5, .05)], np.stack([-.5 * np.cos(np.linspace(.35, math.pi - .35, 5)), .1 - .62 * np.sin(np.linspace(.35, math.pi - .35, 5))], 1), [(.5, .05), (.5, 1.42)]]); q = q * [p - .008, r]; K = len(q); rows = np.arange(int((y1 - y0) / r) + 1); P = []
    for i in rows: n = int((a1 - a0) / p) + 2; x = a0 + (np.arange(n) - .5 + (i % 2) * .5) * p; P.append(np.stack([x, np.full(n, y0 + r * .5 + i * r)], 1))
    P = np.concatenate(P); P = P[shapely.contains_xy(T.buffer(p * .5), P)]; P = P + np.stack([rng.uniform(-.003, .003, len(P)), rng.uniform(-.006, .006, len(P))], 1); S = shapely.polygons(P[:, None] + q[None]); shapely.prepare(T); full = shapely.contains(T.buffer(.012), S); Z = lambda y, c: lift - (lift - .002) * (y - (c - r * .5)) / (1.92 * r); O = P[full]; N = len(O)
    if N:
        if g.mid: q = arr([(-.5, 1.42), (-.5, -.42), (.5, -.42), (.5, 1.42)]) * [p - .008, r]; K = 4      # middle level: straight below, without the dark lower edges
        X = O[:, None] + q[None]; z = Z(X[..., 1], O[:, 1:2]) + rng.uniform(-.0015, .0015, (N, 1)); V = np.concatenate([X, z[..., None]], 2); n = unit(arr([0, (lift - .002) / (1.92 * r), 1])); t = C[rng.integers(len(C), size=N)] * rng.uniform(.78, 1.2, (N, 1)); I = (np.stack([np.zeros(K - 2, int), np.arange(1, K - 1), np.arange(2, K)], 1)[None] + K * np.arange(N)[:, None, None]).reshape(-1, 3); uv = V[..., :2] + rng.uniform(0, 2, (N, 1, 2)); g.add(V.reshape(-1, 3), n, uv.reshape(-1, 2), I, mat, np.repeat(t * (.95 if g.mid else 1), K, 0), .4, F)
    if N and not g.mid:
        e = np.arange(1, K - 2); A, B = V[:, e], V[:, e + 1]; d = B - A; m = unit(np.stack([d[..., 1], -d[..., 0], 0 * d[..., 0]], 2)); lo = np.array([0, 0, -.0105]); Q = np.stack([A, B, B + lo, A + lo], 2).reshape(-1, 3); M = N * len(e); g.add(Q, np.repeat(m.reshape(-1, 3), 4, 0), Q[:, :2], (np.array([[0, 1, 2, 0, 2, 3]]) + 4 * np.arange(M)[:, None]).reshape(-1, 3), mat, np.repeat(np.repeat(t * .8, len(e), 0), 4, 0), .4, F)
    for s, c in zip(S[~full], P[~full]):
        k = T.intersection(s)
        for R in polys(k):
            if abs(area(R[0])) < .002: continue
            V, I = tri(R[0]); g.add(np.c_[V, Z(V[:, 1], c[1])], (0, 0, 1), V + rng.uniform(0, 2, 2), I, mat, C[rng.integers(len(C))] * rng.uniform(.78, 1.2), .4, F)


def slope_faces(E, I, z0, z1):
    """Frames and outlines of the slopes between two rings: [(frame, polygon, slope length)]."""
    out = []; E, I = arr(E), arr(I); n = len(E)
    for i in range(n): p0, p1, q0, q1 = E[i], E[(i + 1) % n], I[i], I[(i + 1) % n]; d = unit(p1 - p0); L = np.linalg.norm(p1 - p0); inn = arr([-d[1], d[0]]); run = (q0 - p0) @ inn; S = math.hypot(run, z1 - z0); out.append((Frame((*p0, z0), (*d, 0), (*(inn * run / S), (z1 - z0) / S)), arr([(0, 0), (L, 0), ((q1 - p0) @ d, S), ((q0 - p0) @ d, S)]), S))
    return out


# ------------------------------------------------------------------ Morrill and White
WOOD = np.concatenate([[(0, 0), (.055, 0), (.055, .04), (.066, .05)], pf.curve((.068, .052), (.09, .1), .4, 4), [(.09, .13), (.05, .145), (.05, .575), (.6, .585), (.6, .56), (.665, .56), (.665, .655), (.68, .665)], pf.cyma((.69, .675), (.855, .79), 8), [(.87, .795), (.87, .85), (.86, .858), (0, .895)]])
class Twins:
    """One long hall in three parts, 7 + 7 + 7 openings a floor. Everything in metres from the middle of the building.
    c centre (local), xp and xc half depths of the end parts and the middle, yp half length, yc half length of the middle, z = levels."""

    def __init__(s, b, c, z, xp=7.55, xc=6.98, yp=25.19, yc=9.0, cream=None, wall=None, wall_mid=None, dress=('bluestone_smooth', (.66, .66, .54)), trim=None, ac=0., slate=None, small='round', seed=3):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.r = np.random.default_rng(seed); s.c = arr(c); b.style(wall='llenroc_rockface', trim=trim, roof='slate_grey', frame=cream, metal='zinc', door=LEAF); s.S = dict(ring=.9, ring_mat=dress, rocky=.022, out=.05)
        R = lambda x, y0, y1: rect(-x, y0, x, y1) + s.c; top = z['top'] - .06; s.sp = b.mass(R(xp, -yp, -yc), top, tint=wall, name='south part', rough=False); s.np = b.mass(R(xp, yc, yp), top, tint=wall, name='north part', rough=False, v0=s.sp.v0); s.mid = b.mass(R(xc, -yc, yc), top, tint=wall_mid if wall_mid is not None else wall, name='middle', rough=False, v0=s.sp.v0); s.mid.hide('N', 'S')
        k = dict(at=(.55,), d=.4, key=(.105, .185, 1.42), side=(.13, .19), imp=(.21, .17, -.05), **s.S); q = dict(k, haunch=True, imp=(.21, .17, -.33), key=(.105, .185, 1.36)); s.st = k; W = lambda h, head, rise=None, st=k, **e: RowWindow(1.02, h, head, rise, stones=st, **e)
        up = dict(k, rocky=0); s.w1, s.w2, s.w3 = [(W(h, *a, st=q0, detail=e), W(h, *a, st=q0, ac=1, detail=e)) for h, a, q0, e in ((z['g1'] - z['g0'], ('segmental', .14), q, 1), (z['f1'] - z['f0'], ('round',), k, 0), (z['s1'] - z['s0'], ('round',), up, 0))]; t = dict(at=(.52,), d=.42, key=(.13, .21, 1.42), side=(.15, .21), imp=(.24, .19, .0), **s.S)
        s.t2, s.t3 = [Twin(1.68, h, 'round', None, stones=t) for h in (z['f1'] - z['f0'] + .06, z['s1'] - z['s0'] + .06)]; s.base = RowWindow(1.0, z['b1'] - z['b0'], 'flat', rows=1, recess=.2); s.vent = BaseLouvre(1.0, z['b1'] - z['b0'], recess=.2)
        s.dc = RowDoor(1.8, z['g1'] - z['d'] + .02, 'round', None, fw=.2, recess=.3, stones=dict(at=(.37, .71), d=.5, key=(.15, .22, 1.3), side=(.15, .2), imp=(.42, .3, -.02), jamb=3, jw=.44, jh=.31, dark=.34, **s.S), solid_fan=False)
        s.ds = RowDoor(1.56, z['g1'] - z['d'] + .04, 'segmental', .22, fw=.13, recess=.42, over=z['g1'] - z['d'] - .72, stones=dict(q, d=.42, key=(.13, .21, 1.4), imp=(.24, .19, -.3)))

    def pick(s, w): return w[1] if s.r.random() < s.ac else w[0]

    def fronts(s, sills=('E', 'W'), louvred=()):
        """Both long sides. louvred: (part, side) with blades in the basement instead of glass."""
        z = s.z; T = 4.38; P = 1.51; m = (.2, .42, .42, .2)
        for part, nm in ((s.sp, 's'), (s.np, 'n')):
            for side in 'EW':
                w = part[side]; c = w.L / 2
                for t in (c - T, c + T):
                    for d in (-P, 0, P): w.put(s.pick(s.w1), t + d, z['g0']); w.put(s.pick(s.w2), t + d, z['f0']); w.put(s.pick(s.w3), t + d, z['s0']); w.put(s.vent if (nm, side) in louvred else s.base, t + d, z['b0'])
                    for v in ('g0', 'f0', 's0'): w.put(LongSill(2 * P + 1.02 + .3, (-2.08, -.755, .755, 2.08), bw=.24, rocky=.018), t, z[v])
                w.put(s.ds, c, z['d']); w.put(s.t2, c, z['f0']); w.put(s.t3, c, z['s0']); [w.put(LongSill(2.0, (-.86, .86), rocky=.018), c, z[v]) for v in ('f0', 's0')]
        for side in 'EW':
            w = s.mid[side]; c = w.L / 2; U = [c + q * d for d in (3.17, 5.52, 7.87) for q in (-1, 1)]
            for u in U: w.put(s.pick(s.w1), u, z['g0']); w.put(s.pick(s.w2), u, z['f0']); w.put(s.pick(s.w3), u, z['s0']); w.put(s.base, u, z['b0']); w.put(LongSill(1.3, (-.5, .5), rocky=.018), u, z['g0'])
            w.put(s.dc, c, z['d']); w.put(s.t2, c, z['f0']); w.put(s.t3, c, z['s0'])

    def end(s, part, side, x=2.15, floors=('g', 'f', 's'), base=True, vent=False):
        w = part[side]; z = s.z
        for u in (w.L / 2 - x, w.L / 2 + x):
            for f, q in (('g', s.w1), ('f', s.w2), ('s', s.w3)):
                if f in floors: w.put(s.pick(q), u, z[f + '0']); w.put(LongSill(1.3, (-.5, .5), rocky=.018), u, z[f + '0'])
            if base: w.put(s.vent if vent else s.base, u, z['b0'])

    def stonework(s):
        s.lines(); b, z, T = s.b, s.z, s.b.sty['trim']; wt = [(-.02, 0), (.085, 0), (.09, .008), (.09, .25), (.075, .275), (.0, .3)]; sc = [(-.02, 0), (.075, 0), (.08, .008), (.08, .135), (.07, .15), (.0, .17)]; q0 = z['wt']
        for m, e, sd in ((s.sp, 0, None), (s.np, 0, None), (s.mid, -.004, 'EW')):
            course(b, m, wt, q0 - .3 + e, T, sides=sd, rocky=.022, face=(.035, .215, .09), lo=.9, hi=1.6); course(b, m, WOOD, z['top'] - .895 + e, b.sty['frame'], sides=sd, over=True, lo=2.6, hi=4.4, joint=.003, jit=.001, keep=.6, w=.35, top=.45, simple=[(0, 0), (.09, 0), (.05, .56), (.6, .56), (.87, .8), (.87, .85), (0, .895)]); m.lip = .5
            blocks(b, m, z['top'] - .895 + .2 + e, .455, modillion(mat=b.sty['frame'], h=.375, d=.57), sides=[w for w in m.walls if w.on] if sd is None else sd, ends=.2, key='modillion')
        for v in ('f0', 's0'): course(b, s.mid, sc, z[v] - .17, T, sides='EW', over=True, rocky=.018, face=(.03, .125, .08), lo=.8, hi=1.5)
        for m, inner in ((s.sp, 'N'), (s.np, 'S')):
            W = m.walls
            for i in range(4):
                A, B = W[i - 1], W[i]; k = dict(long=.8, short=.52, h=.41, out=.1, rocky=.026)
                if A is m[inner]: quoins(b, A, B, q0 + .0, z['top'] - .9, amax=s.xp - s.xc - .02, **k)
                elif B is m[inner]: quoins(b, A, B, q0 + .0, z['top'] - .9, bmax=s.xp - s.xc - .02, **k)
                else: quoins(b, A, B, q0 + .0, z['top'] - .9, **k)
        for m in (s.sp, s.np, s.mid):
            for w in m.walls:
                if w.on and w.L > 1: relief(b, w, -2, q0 - .31); relief(b, w, q0, q0 + 1.25, amp=.038, edge=.09)

    def roof(s):
        b, z, c = s.b, s.z, s.c; t0, t1 = z['top'] + .02, z['curb']; ins, up = .06, .98; g = b.g
        for m, x, y0, y1, skip in ((s.sp, s.xp, -s.yp, -s.yc, ()), (s.np, s.xp, s.yc, s.yp, ()), (s.mid, s.xc, -s.yc - 1.0, s.yc + 1.0, (0, 2))):
            R = rect(-x, y0, x, y1) + c; E, I = offset(R, -ins), offset(R, -up)
            if m is s.mid: E, I = rect(-x + ins, y0, x - ins, y1) + c, rect(-x + up, y0, x - up, y1) + c
            cut = {i: [foot(E, i, q, h) for q, h in s.dorm if abs((q - E[i]) @ unit(arr([E[(i + 1) % 4][1] - E[i][1], E[i][0] - E[(i + 1) % 4][0]]))) < .4 and .3 < (q - E[i]) @ unit(E[(i + 1) % 4] - E[i]) < np.linalg.norm(E[(i + 1) % 4] - E[i]) - .3] for i in range(4)}
            slopes(b, E, I, t0, t1, None, 'slate_grey', skip=skip, hip=('zinc', (1.1, 1.1, 1.1)) if m is not s.mid else None, cuts=cut)
            for i, (F, T, S) in enumerate(slope_faces(E, I, t0, t1)):
                if i not in skip: scales(b, F, T, tints=s.slate, cut=cut[i])
            if b.lod < 2:
                pr = [(-.12, -.02), (.05, -.02), (.075, .01), (.08, .05), (.055, .085), (.0, .1), (-.12, .1)] if b.lod == 0 else [(-.1, 0), (.07, 0), (.07, .1), (-.1, .1)]
                for K, cl in [(I, True)] if m is not s.mid else [(I[1:3], False), (I[[3, 0]], False)]: g.sweep(K, pr, ('zinc', (.8, .8, .8)), z=t1 - (0 if cl else .006), closed=cl, caps=False)
            r = make_roof(b, m, 'hip' if m is not s.mid else 'gable', 18.9, ring=offset(I, .02) if m is not s.mid else rect(-x + up - .02, -s.yc - 7.4, x - up + .02, s.yc + 7.4) + c, z=t1 + .07, overhang=0, verge=0, mat=('standing_seam', '#3f3c39'), eave=None, join=False, rows=False, cap=('standing_seam', '#4a4744'), **({} if m is not s.mid else dict(ridge='y', gables=[0, 2])))
        s.top_ = r

    DP, DM = ((-6.0, 0), (-3.75, 1), (0, 1), (3.75, 1), (6.0, 0)), ((-7.8, 0), (-5.52, 1), (-3.17, 0), (0, 1), (3.17, 0), (5.52, 1), (7.8, 0))
    @property
    def dorm(s):
        """(place on the wall, outline) of every dormer."""
        return [(w.xy(w.L / 2 + u), BIG if k else SMALL) for w, D in [(m[q], s.DP) for m in (s.sp, s.np) for q in 'EW'] + [(s.mid[q], s.DM) for q in 'EW'] + [(s.sp['S'], ((-2.15, 1), (2.15, 1))), (s.np['N'], ((-2.15, 1), (2.15, 1)))] for u, k in D]
    def dormers(s, ends=True):
        b, z = s.b, s.z; wd = RowWindow(.84, 1.4, 'round', rows=1, fw=.05, recess=.1); wd.st = None; f = z['top'] + .03; d = .95
        for part in (s.sp, s.np):
            for side in 'EW':
                w = part[side]; c = w.L / 2; [hooded(b, w.F.at(c + u, f, -.1), wd, depth=d) for u in (-3.75, 0, 3.75)]; [s.little(w.F.at(c + u, f, -.08)) for u in (-6.0, 6.0)]
        for side in 'EW': w = s.mid[side]; c = w.L / 2; [hooded(b, w.F.at(c + u, f, -.1), wd, depth=d) for u in (-5.52, 0, 5.52)]; [s.little(w.F.at(c + u, f, -.08)) for u in (-7.8, -3.17, 3.17, 7.8)]
        if ends: [hooded(b, m[side].F.at(m[side].L / 2 + u, f, -.1), wd, depth=d) for m, side in ((s.sp, 'S'), (s.np, 'N')) for u in (-2.15, 2.15)]
    def little(s, F): oculus(s.b, F, arched=s.small == 'arched', r=.29 if s.small == 'round' else .27, h=.62, cy=.52 if s.small == 'round' else .56, w=1.2, depth=.8, foot=s.small == 'round', keys=0)

    def rz(s, x, y):
        """Height of the metal roof at a point measured from the middle."""
        a = s.xp if abs(y) > s.yc else s.xc; h = a - .98 + .02 - abs(x)
        if abs(y) > s.yc: h = min(h, s.yp - .98 + .02 - abs(y))
        return s.z['curb'] + .07 + h * math.tan(rad(18.9))

    def chimneys(s, ys=(-9.2, 9.2), w=2.55, d=1.7, top=21.45):
        for y in ys: stack(s.b, s.c[0], s.c[1] + y, w, d, s.rz(1.2, y) - .1, top, trim=s.b.sty['trim'], layers=[(.16, .07, 'trim'), (.14, .03, 'wall'), (.16, .11, 'trim'), (.13, .06, 'wall'), (.15, .16, 'trim'), (.1, .08, 'trim')], plinth=.4)

    def lines(s):
        for m in (s.sp, s.np, s.mid):
            for w in m.walls: w.drips.append((w.L / 2, w.L / 2, s.z['top'] - .9, .44, .8))
    def pipes(s):
        for m, side in ((s.mid, 'E'), (s.mid, 'W')): w = m[side]; [pipe(s.b, w, u, s.z['top'] - .95, r=.06, out=.14) for u in (.16, w.L - .16)]


class BaseLouvre(Louvres):
    """Flat-headed louvre in a basement opening."""
    def __init__(s, w, h, **k): super().__init__(w, h, **k); s.head = 'flat'; s.nb = 8
    def fill(s, g, lod):
        w, h, f = s.w, s.h, .08; cr = s.frame or g.sty['frame']; z = -s.recess
        if lod == 2: g.plate(rect(-w / 2, 0, w / 2, h), 0, .03, s.col, sides=False, bevel=0); return
        R = s.ring(lod); I = offset(R, -f); g.plate(I, z - .3, z - .28, ('metal_dark', (.2, .2, .2)), sides=False, bevel=0); mould(g, R, [(0, z), (f, z), (f, z - .2)], cr); x = w / 2 - f - .002; n = s.nb if lod == 0 else 4
        for i in range(n): y = f + (i + .5) * (h - 2 * f) / n; g.box(-x, x, -.1, .1, -.01, .01, s.col, F=Frame((0, y, z - .12)).turn(-48, 'x'), bevel=.003)
