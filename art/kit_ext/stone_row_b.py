"""Parts for the north end of the Arts Quad (Sibley, Lincoln, Tjaden). Others are welcome to them.

  ArchSash     round-headed sash in a white casing with separate arch stones and a sill on corbels (Sibley, White, Morrill, McGraw)
  CellarSash   low segmental window cut into a smooth water table
  FanDoor      double door or shop glass under a double fanlight, separate arch stones
  Tympanum     square-headed sash under a blind round arch with a carved lunette (Tjaden)
  slope        steep slate slope along an eave path, mitred, with real holes for the dormers
  dormer, twin, oculus   the four Second Empire dormers of Sibley, drawn once and placed many times
  wood_cornice triglyph frieze with mutules; corner_quoins; steps3 (three-sided flight); along (repeat a part on a path)
  put          place an opening by building coordinates instead of wall metres"""
import math
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon, box as sbox
from kit import *
from kit import profiles as pf
from kit.core import seg, TAU
from kit.openings import glazed, tone, rock, voussoirs, around
from kit_ext.fine.core import panel as fine_panel

SIDE = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0))          # x = out of the wall, y = up, z = along the wall (to the left)


def put(m, op, pts, z, tol=1.2):
    """pts: (x, y) points on or near the wall that takes the opening."""
    for x, y in pts:
        w = m.at(x, y); u = float((arr([x, y]) - w.p0) @ w.d); d = abs(float((arr([x, y]) - w.p0) @ w.n))
        if d > tol: m.b.warn(f'{m.name}: no wall near {x:.1f},{y:.1f}')
        for v in np.atleast_1d(z): w.put(op, u, float(v))


def along(b, path, part, step, closed=False, z=0, ends=.0, out=0, only=None):
    """Repeat a part (wall frame: x right, y up, z out) along a path, evenly, never on a corner. only(x, y): keep or drop."""
    for a, c in seg(arr(path), closed):
        L = float(np.linalg.norm(c - a)); n = int(round((L - 2 * ends) / step))
        if n < 1: continue
        W = Frame.wall(a, c, z)
        for i in range(n):
            u = ends + (i + .5) * (L - 2 * ends) / n; p = a + (c - a) * u / L
            if only is None or only(*p): b.g.merge(part, W.at(u, 0, out))


# ------------------------------------------------------------------ windows
def stone_at(a, r0, r1, wi, wo, c=0, cut=.07):
    """Outline of one arch stone, a degrees from the crown (clockwise), between radii r0 and r1, centred on height c; its outer corners are cut off."""
    s, k = math.sin(math.radians(a)), math.cos(math.radians(a)); u, v = arr([s, k]), arr([k, -s]); q = min(cut, .3 * wo, .35 * (r1 - r0)); return ccw(arr([u * r0 - v * wi / 2, u * r0 + v * wi / 2, u * (r1 - q) + v * wo / 2, u * r1 + v * (wo / 2 - q), u * r1 - v * (wo / 2 - q), u * (r1 - q) - v * wo / 2]) + [0, c])


# (degrees from the crown, inner and outer radius, width inside and outside), read off photographs 3674 and 1275 at 150 px/m
LOWER = [(0, .585, 1.08, .34, .54)] + [(a, .60, .93, .23, .40) for a in (49, -49)]
UPPER = LOWER + [('s', .575, 1.0, -.155, .145)]                                                                          # plus springers
DOOR = [(0, 1.11, 1.54, .22, .32)] + [(a * k, 1.10, r, .21, w) for a, r, w in ((24.2, 1.49, .27), (46, 1.41, .25), (69.3, 1.32, .27)) for k in (-1, 1)]
BEAD = arr([(0, -.19), (0, -.062), (-.012, -.044), (-.038, -.035), (-.064, -.046), (-.074, -.066), (-.078, -.088), (-.125, -.092), (-.125, -.19)])


def casing(g, w, h, head, rise, n, mat, prof=BEAD):
    """White wooden casing with a round bead at its outer edge, up one jamb, over the head, down the other."""
    g.sweep(around(w, h, head, rise, n), prof, mat, turn=40, smooth=55, bevel=0, caps=False)


class ArchSash(Window):
    """seg: how round the arch is. ac: air conditioner in the lower sash."""
    def __init__(s, w, h, stones=LOWER, lights=(2, 2), out=.055, corbels=True, head='round', ac=False, seg=6, ext=.17, **k):
        k = dict(dict(recess=.2, sill=True, sill_h=.21, sill_out=.10), **k); super().__init__(w, h, head, lights=lights, **k); s.stones, s.out, s.corbels, s.ac, s.seg_, s.ext = stones, out, corbels, ac, seg, ext; s.margin = .015
    def n(s, lod): return (s.seg_, 3, 1)[lod]
    def ring(s, lod): return opening_ring(s.w, s.h, s.head, s.rise, s.n(lod)) if lod < 2 else opening_ring(s.w, s.h * .97, 'flat')
    def cuts(s, lod): return super().cuts(lod) if lod < 2 else []
    def fill(s, g, lod):
        R = s.ring(lod); f = s.frame or g.sty['frame']
        if lod: glazed(g, R, -.12 if lod == 1 else .02, 'sash', s.lights, .12, .03, f, lit=s.lit); return
        casing(g, s.w, s.h, s.head, s.rise, s.n(0), f); Q = offset(R, -.122); y0 = .075; Q[abs(Q[:, 1] - Q[:, 1].min()) < 1e-6, 1] = y0; g.box(-s.w / 2 + .01, s.w / 2 - .01, .0, y0, -.19, -.045, f, bevel=.012, skip='d')
        glazed(g, Q, -.11, 'sash', s.lights, mat=f, size=(s.w, s.h), org=(-s.w / 2, 0), lit=s.lit); s.ac and cooler(g, .0, y0)
    def trimwork(s, g, lod):
        t = s.trim or g.sty['trim']; r = s.w / 2; c = s.h - (r if s.head == 'round' else 0)
        for q in s.stones or ():
            if q[0] == 'j': y = s.h + .03; P = [arr([(-.185, y), (.185, y), (.235, y + .46), (.15, y + .54), (-.15, y + .54), (-.235, y + .46)])] + [ccw(arr([(k * (r - .24), y), (k * (r + .03), y), (k * (r + .28), y + .40), (k * (r - .06), y + .40)])) for k in (-1, 1)]   # three separate stones over a flat head
            elif q[0] == 's': P = [rect(q[1], c + q[3], q[2], c + q[4]), rect(-q[2], c + q[3], -q[1], c + q[4])]
            else: P = [stone_at(*q, c=c)]
            for p in P: g.plate(p, -.03, s.out, t, bevel=.014, tint=tone(g, .06), w=.42) if lod == 0 else g.plate(p, 0, s.out, t, sides=False)
        if s.sil:
            e = s.w / 2 + s.ext; h = s.sill_h
            if lod: g.box(-e, e, -h, 0, -.02, s.sill_out, t, skip='d'); return
            g.plate(arr([(-.2, -h), (s.sill_out, -h), (s.sill_out, -.03), (-.045, .012), (-.2, .012)]), -e, e, t, F=SIDE, back=True, bevel=.012, tint=tone(g, .06), w=.5)
            if s.corbels:
                for k in (-1, 1): x = k * (s.w / 2 - .03); g.box(x - .10, x + .10, -h - .13, -h + .004, -.02, s.sill_out - .02, t, bevel=.014, skip='db', tint=tone(g, .06))


def cooler(g, x, y, w=.62, h=.42, out=.34):
    """Window air conditioner on the sill: cabinet, front and side grilles, drip tray, filler panels."""
    m = ('paint_smooth', '#cfccc0'); g.box(x - w / 2, x + w / 2, y, y + h, -.13, out, m, bevel=.012); g.box(x - w / 2 - .16, x + w / 2 + .16, y + .004, y + h + .02, -.135, -.111, ('paint_smooth', '#e4e2da'), bevel=0, skip='d')
    for k in range(int((h - .1) / .029)): z = y + .06 + k * .029; g.box(x - w / 2 + .04, x + w / 2 - .04, z, z + .014, out - .004, out + .006, ('metal_dark', (2.2, 2.2, 2.1)), bevel=0, skip='d')
    for s in (-1, 1): [g.box(*sorted((x + s * (w / 2 - .003), x + s * (w / 2 + .005))), y + .08 + k * .05, y + .10 + k * .05, .06, out - .06, 'metal_dark', bevel=0, skip='l' if s > 0 else 'r') for k in range(6)]


class CellarSash(Window):
    """Segmental basement light under a smooth water table; one tall stone is cut to its arch. low, top: that stone's height above this window's sill."""
    def __init__(s, w, h, low, top, out=.05, rise=.17, solid=False, ac=False, **k): super().__init__(w, h, 'segmental', rise, **dict(dict(recess=.2, sill=None, lights=(2, 1)), **k)); s.low, s.top, s.out, s.solid, s.ac = low, top, out, solid, ac; s.margin = .12
    def n(s, lod): return (6, 3, 2)[lod]
    def cuts(s, lod): return [] if lod == 2 else super().cuts(lod)
    def drips(s): return []
    def fill(s, g, lod):
        if lod == 2: return
        R = s.ring(lod); f = s.frame or g.sty['frame']
        if lod: glazed(g, R, -.12, 'fixed', (2, 1), .07, .03, f); return
        casing(g, s.w, s.h, 'segmental', s.rise, s.n(0), f, arr([(0, -.19), (0, -.06), (-.012, -.05), (-.055, -.05), (-.067, -.065), (-.067, -.19)])); Q = offset(R, -.064); Q[abs(Q[:, 1] - Q[:, 1].min()) < 1e-6, 1] = .055; g.box(-s.w / 2 + .01, s.w / 2 - .01, -.0, .055, -.19, -.03, f, bevel=.01, skip='d')
        if s.solid:   # double door of white boards
            for k in (-1, 1): x0, x1 = sorted((k * .004, k * s.w / 2)); [g.plate(tidy(r[0]), -.16, -.11, f, bevel=.006) for r in polys(poly(Q).intersection(sbox(x0, 0, x1, 9)))]
            return
        glazed(g, Q, -.12, 'fixed', (2, 1), .05, .03, f, size=(s.w, s.h), org=(-s.w / 2, 0)); s.ac and cooler(g, -.12, .06, .70, .50, .30)
    def trimwork(s, g, lod):
        t = s.trim or g.sty['trim']
        if s.top > s.h: a = s.w / 2 + s.margin; P = sbox(-a, s.low, a, s.top).difference(poly(opening_ring(s.w, s.h + .002, 'segmental', s.rise, s.n(lod)))); g.plate(P, .0, s.out, t, bevel=.010 if lod == 0 else 0, w=.45, tint=tone(g, .06) if lod == 0 else None)
        if lod == 0: g.box(-s.w / 2 - .12, s.w / 2 + .12, -.13, 0, -.1, .06, g.wallmat, bevel=.012, skip='d')


class FanDoor(Window):
    """Sibley's doorway. leaf: 'panel' (two white leaves), 'glass' (one shop pane over a panel)."""
    def __init__(s, w=2.12, h=4.21, leaf='panel', bar_y=3.05, stones=DOOR, **k): super().__init__(w, h, 'round', **dict(dict(recess=.24, sill=None), **k)); s.leaf_, s.bar_y, s.stones = leaf, bar_y, stones; s.margin = .02
    def n(s, lod): return (8, 4, 2)[lod]
    def cuts(s, lod): return super().cuts(lod) if lod < 2 else []
    def drips(s): return []
    def fill(s, g, lod):
        R = s.ring(lod); f = s.frame or g.sty['frame']; w, y, r = s.w, s.bar_y, s.w / 2; z = -.13 if lod < 2 else .025; g.panes += 1; room = g.panes; low = poly(R).intersection(sbox(-9, 0, 9, y)); hi = poly(R).intersection(sbox(-9, y, 9, 9))
        if lod:
            g.glass(hi, z, (w, s.h), org=(-r, 0), lights=(3, 1), room=room, bar=.05, frame=.1, color=f[1] if isinstance(f, tuple) else '#e8e4da')
            if s.leaf_ == 'panel': g.plate(low, z - .05, z, f, sides=False)
            else: g.plate(low.intersection(sbox(-9, 0, 9, .55)), z - .05, z, f, sides=False); g.glass(low.intersection(sbox(-9, .55, 9, 9)), z, (w, s.h), org=(-r, 0), lights=(1, 1), room=room, bar=.05, frame=.09, color='#e8e4da')
            return
        Q = offset(R, -.12); casing(g, w, s.h, 'round', None, s.n(0), f, BEAD * [.96, 1.15]); c = s.h - r; I = poly(Q)
        # transom bar, fan: an inner half round, a ring of four, radial bars
        g.box(-r + .06, r - .06, y - .06, y + .08, -.2, -.06, f, bevel=.012, skip='d'); C = lambda q, n=8: Polygon(np.concatenate([arch(2 * q, c, 'round', None, n), [(-q, y), (q, y)]])); over = I.intersection(sbox(-9, y + .08, 9, 9)); r1, r2 = .50, .62
        ribs = shapely.unary_union([sbox(-.025, y, .025, c + r1)] + [Polygon(arr([(-.03, r2 - .02), (.03, r2 - .02), (.03, r), (-.03, r)]) @ arr([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]).T + [0, c]) for a in (-.95, 0, .95)]); solid = shapely.unary_union([C(r2).difference(C(r1)), ribs, over.difference(over.buffer(-.04))]).intersection(over)
        g.plate(solid, -.17, -.1, f, bevel=.006); g.glass(over, -.15, (w, s.h), org=(-r, 0), lights=(3, 1), room=room)
        if s.leaf_ == 'panel':
            for k in (-1, 1):
                x0, x1 = sorted((k * .006, k * (r - .1))); P = [rect(x0 + .12, .19, x1 - .12, .78), rect(x0 + .12, .94, x1 - .12, y - .13)]; g.plate(poly(rect(x0, .012, x1, y - .06)).difference(MultiPolygon([Polygon(p) for p in P])), -.2, -.14, f, bevel=.008)
                for p in P: fine_panel(g, p, -.14, f, 'bolection', deep=.02)
                g.lathe([(.036, .0), (.036, .002), (0, .002)], ('paint_smooth', '#d9d5c8'), Frame().at(k * .52, .86, -.139), seg_=16, bevel=0) if k > 0 else None; g.plate(rect(k * .52 - .055, .82, k * .52 + .055, .90), -.141, -.1385, ('paint_smooth', '#e6e2d6'), bevel=0); g.plate(rect(k * .52 - .035, .835, k * .52 + .035, .888), -.1385, -.1378, ('paint_smooth', '#7c3029'), bevel=0, sides=False)
                hx = k * .085; g.box(hx - .028, hx + .028, .86, 1.10, -.142, -.128, 'bronze_patina', bevel=.004, skip='d'); g.lathe([(.012, 0), (.012, .04), (.03, .045), (.034, .06), (.026, .075), (0, .08)], 'bronze_patina', Frame().at(hx, .92, -.13), seg_=12, bevel=0, smooth=60); g.lathe([(.017, 0), (.017, .012), (0, .013)], 'bronze_patina', Frame().at(hx, 1.05, -.13), seg_=10, bevel=0)
                for hy in (.28, 1.05, 1.95, y - .35): g.tube([(k * (r - .103), hy - .057, -.128), (k * (r - .103), hy + .057, -.128)], .011, 'bronze_patina', n=6)
                g.plate(rect(*sorted((k * .03, k * (r - .13)))[:1], .03, sorted((k * .03, k * (r - .13)))[1], .17), -.142, -.134, ('bronze_patina', (1.3, 1.2, 1.0)), bevel=.002)
        elif s.leaf_ == 'glazed':
            for k in (-1, 1):
                x0, x1 = sorted((k * .006, k * (r - .1))); q = rect(x0 + .12, .42, x1 - .12, y - .2); g.plate(poly(rect(x0, .012, x1, y - .06)).difference(poly(q)), -.2, -.14, f, bevel=.008); g.glass(offset(q, .02), -.17, (w, s.h), org=(-r, 0), lights=(2, 1), room=room); g.tube([(k * .07, 1.0, -.14), (k * .07, 1.0, -.08), (k * .07, 1.3, -.08), (k * .07, 1.3, -.14)], .012, 'bronze_patina', n=5)
        else:
            g.plate(rect(-r + .1, .0, r - .1, .5), -.2, -.12, f, bevel=.01); g.plate(poly(rect(-r + .1, .5, r - .1, y - .06)).difference(poly(rect(-r + .17, .57, r - .17, y - .12))), -.2, -.13, f, bevel=.01); g.glass(rect(-r + .15, .55, r - .15, y - .1), -.16, (w, s.h), org=(-r, 0), lights=(1, 1), room=room, blind=.35)
        g.box(-r + .004, r - .004, -.05, .012, -.24, .03, g.sty['trim'], skip='d'); g.box(-r + .1, r - .1, .012, .024, -.23, -.10, 'bronze_patina', skip='d', bevel=.004)
    def trimwork(s, g, lod):
        c = s.h - s.w / 2
        if lod == 2: return
        for q in s.stones: g.plate(stone_at(*q, c=c), -.03, .055, s.trim, bevel=.016, tint=tone(g, .06)) if lod == 0 else g.plate(stone_at(*q, c=c), 0, .05, s.trim, sides=False)


# ------------------------------------------------------------------ roofs with dormers
def eave_frames(path, run, z0, z1, closed=False):
    """For every straight piece of an eave path: end points at the eave and at the break, and the face frame (x along the eave, y up the slope, z off it)."""
    A = arr(path); B = offset(A, -run, closed); out = []
    for i in range(len(A) if closed else len(A) - 1):
        j = (i + 1) % len(A); p0, p1, q0, q1 = A[i], A[j], B[i], B[j]; d = unit(p1 - p0); n = arr([d[1], -d[0]]); c = math.hypot(run, z1 - z0); F = Frame((*p0, z0), (*d, 0), (*(-n * run / c), (z1 - z0) / c)); L = np.linalg.norm(p1 - p0); out.append((p0, p1, q0, q1, F, L, c))
    return out, B


def slope(b, path, z0, z1, run, mat=None, holes=(), closed=False, hips='lead', curb=('lead', .13, .10), roll=.05, w=.42, edge=False, scale=False):
    """Steep slates from the eave path (outside on the right) up to a break `run` further in. holes: (x, y, half width, up0, up1) near the eave; up measured in height."""
    g, lod = b.g, b.lod; E, B = eave_frames(path, run, z0, z1, closed); mat = mat or b.sty['roof']; H = z1 - z0
    for p0, p1, q0, q1, F, L, c in E:
        d = unit(p1 - p0); P = Polygon([(0, 0), (L, 0), (float((q1 - p0) @ d), c), (float((q0 - p0) @ d), c)]); n = arr([d[1], -d[0]]); cut = []
        for x, y, hw, u0, u1 in holes if lod < 2 else ():
            v = arr([x, y]) - p0; u = float(v @ d)
            if .1 < u < L - .1 and abs(float(v @ n)) < 1.6: cut.append(sbox(u - hw, u0 * c / H, u + hw, min(u1 * c / H, c)))
        if cut: P = P.difference(shapely.unary_union(cut))
        g.plate(P, -.04, 0, mat, F=F, bevel=0, sides=lod == 0, w=w)
        if lod == 0 and L > .3 and (scale(n) if callable(scale) else scale): scales(g, P, F, mat, w=w)
        if lod == 0 and edge:   # slates at the eave have a real edge
            k = int(L / .26); X = np.linspace(0, L, k + 1); r = g.rng; [g.box(a + .002, e - .002, -.03 - r.uniform(0, .012), .16, .002, .012 + r.uniform(0, .005), mat, F=F, bevel=0, skip='db', w=w) for a, e in zip(X[:-1], X[1:]) if not any(a < q.bounds[2] and e > q.bounds[0] and q.bounds[1] < .2 for q in cut)] if k < 60 else None
    if lod == 2: return B
    A = arr(path); m = len(A)
    for i in range(m if closed else m):
        if not closed and i in (0, m - 1): continue
        a, c_ = A[i] - A[i - 1], A[(i + 1) % m] - A[i]; t = a[0] * c_[1] - a[1] * c_[0]; P0, P1 = arr([*A[i], z0]), arr([*B[i], z1])
        if abs(t) > 1e-6 and hips: g.tube([P0 + (P1 - P0) * .0 + [0, 0, .02], P1 + [0, 0, .03]], roll if t > 0 else roll * .6, hips, n=6 if lod == 0 else 3, w=.4)
    if curb: m_, o, h = curb; g.sweep(B, [(-.05, -.05), (o * .5, -.05), (o, .0), (o, h * .6), (o * .5, h), (-.12, h * 1.1)] if lod == 0 else [(0, -.05), (o, 0), (o, h), (-.1, h)], m_, z=z1, closed=closed)
    return B


def scales(g, P, F, mat, wide=.235, high=.145, z=.004, w=.4, rows=None, tone_=(.78, 1.24)):
    """Scalloped slates laid one by one over the outline P of a slope (x along the eave, y up). Every slate has its own tone, tilt and lower edge."""
    r = g.rng; x0, y0, x1, y1 = P.bounds; name, base = mat if isinstance(mat, (tuple, list)) else (mat, (1, 1, 1)); base = rgb(base); n = int((y1 - y0) / high) + 1; K = int((x1 - x0) / wide) + 2; shapely.prepare(P); inner = P.buffer(-.004); shapely.prepare(inner)
    J, I = np.meshgrid(np.arange(n), np.arange(K), indexing='ij'); J, I = J.ravel(), I.ravel(); cx = x0 + (I + .5 * (J % 2)) * wide; cy = y0 + J * high; h = wide / 2 - .002
    shape = arr([(-h, high * 1.02), (-h, high * .42), (-h * .72, high * .16), (-h * .36, .003), (h * .36, .003), (h * .72, high * .16), (h, high * .42), (h, high * 1.02)]); V = np.stack([cx[:, None] + shape[None, :, 0], cy[:, None] + shape[None, :, 1]], 2); full = shapely.covers(inner, shapely.polygons(V)); part = shapely.intersects(inner, shapely.polygons(V)) & ~full
    lift = np.where(shape[:, 1] > high * .9, .002, .011)[None] + r.uniform(0, .004, (len(cx), 1)) * (shape[:, 1] < high * .9)[None]; tint = np.clip(base[None] * r.uniform(*tone_, (len(cx), 1)) * r.uniform(.96, 1.04, (len(cx), 3)), 0, 1); uv0 = r.uniform(0, 3.5, (len(cx), 2)); m = len(shape); idx = np.nonzero(full)[0]; k = len(idx)
    if k:
        A = np.concatenate([V[idx], (z + lift[idx])[..., None]], 2); top = arr([(0, 1, 6), (0, 6, 7), (1, 2, 5), (1, 5, 6), (2, 3, 4), (2, 4, 5)]).astype(int); sl = r.normal(0, .025, (k, 1)); N = unit(np.concatenate([sl, r.normal(-.06, .02, (k, 1)), np.ones((k, 1))], 1)); C = np.repeat(tint[idx], m, 0); T = (V[idx] - np.stack([cx, cy], 1)[idx][:, None] + uv0[idx][:, None]).reshape(-1, 2)
        g.add(A.reshape(-1, 3), np.repeat(N, m, 0), T, (top[None] + m * np.arange(k)[:, None, None]).reshape(-1, 3), name, C, w, F)
        e = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]; a, b = A[:, [q[0] for q in e]], A[:, [q[1] for q in e]]; d = unit((b - a)[..., :2]); nn = np.concatenate([d[..., 1:], -d[..., :1], np.zeros(d.shape[:2] + (1,))], 2); lo = arr([1, 1, 0]); Q = np.stack([a, b, b * lo, a * lo], 2).reshape(-1, 3); q = len(Q) // 4
        g.add(Q, np.repeat(nn.reshape(-1, 3), 4, 0), np.tile(arr([(0, 0), (.05, 0), (.05, .01), (0, .01)]), (q, 1)), (np.array([[0, 1, 2, 0, 2, 3]]) + 4 * np.arange(q)[:, None]).reshape(-1, 3), name, np.repeat(tint[idx] * .55, 20, 0), .5, F)
    for i in np.nonzero(part)[0]:
        for R in polys(inner.intersection(Polygon(V[i]))):
            if abs(area(R[0])) > .002: g.plate(R[0], 0, z + .010, name, F=F, bevel=0, sides=False, tint=tint[i], w=w)


def cheek(p, x, zf, y1, run, rise, y0=.2, mat=None, t=.035):
    """Side of a dormer between its front (zf in front of the wall) and a slope that starts `run0` out at y=0. Drawn as a thin board."""
    k = run[1] / rise; s = lambda y: run[0] - k * y; ym = (run[0] - zf) / k; P = arr([(zf - .01, y0), (s(y0) + .02, y0), (zf - .01, ym + .04), (zf - .01, y1), (s(y1) - .06, y1), (zf - .05, ym - .02)]); p.plate(P, -x - t / 2, -x + t / 2, mat, F=SIDE, back=True, bevel=0, w=.4)


def dormer(p, kind='T', white=None, slate=None, zf=.34, run=(.6, 1.12), rise=3.0, w=1.42, lod=None):
    """Sibley's dormer in wall metres: y = 0 at the cornice top, front zf in front of the wall face. kind T: triangular, S: segmental pediment."""
    lod = p.lod; a = w / 2; f = white; yb, yt = .22, 2.11; wh, ww, wy = 1.50, .87, .42; hw = a + .2; r = ww / 2; hh = .45
    top = arr([(-hw, 0), (hw, 0), (0, hh)]) if kind == 'T' else np.concatenate([[(-hw, 0), (hw, 0)], arch(2 * hw, 0, 'segmental', hh, (8, 4, 2)[lod])[1:-1]]); y2 = yt + .11
    if lod == 2: p.plate(ccw(arr([(-a, yb), (a, yb), (hw, yt), (0, yt + hh), (-hw, yt)])), -.5, zf, f, side=slate, hide=lambda m: m[1] < yb + .01); p.glass(rect(-.38, .45, .38, 1.88), zf + .03, (.76, 1.43), org=(-.38, .45), lights=(2, 2), bar=.04, frame=.05); return
    O = opening_ring(ww, wh, 'round', None, (5, 3)[lod]) + [0, wy]
    if lod == 1:
        p.plate(poly(rect(-a, yb, a, yt)), -.5, zf, f, side=slate); p.glass(O, zf + .03, (ww, wh), org=(-r, wy), lights=(2, 2), bar=.04, frame=.07); p.plate(top + [0, yt], -.75, zf + .2, f, side=slate); return
    p.plate(poly(rect(-a, yb, a, yt)).difference(poly(O)), zf - .16, zf, f, bevel=.008, hide=lambda m: m[1] < yb + .01)
    glazed(p, offset(O, .0), zf - .06, 'sash', (2, 1), mat=f, size=(ww, wh), org=(-r, wy))
    for s in (-1, 1):   # strips with imposts, cheeks
        x0, x1 = sorted((s * (a - .14), s * (a + .006))); p.box(x0, x1, yb + .1, yt - .004, zf - .02, zf + .035, f, bevel=.008, skip='dfb'); ys = wy + wh - r; x0, x1 = sorted((s * (a - .19), s * (a + .045))); p.box(x0, x1, ys - .05, ys + .05, zf - .04, zf + .075, f, bevel=.012, skip='d'); cheek(p, s * (a - .03), zf, yt, run, rise, .2, slate)
    A = arch(ww + .02, wy + wh - r, 'round', None, 6); p.plate(np.concatenate([A, offset(A, .085, closed=False)[::-1]]), zf - .01, zf + .03, f, bevel=.008)
    p.box(-a - .1, a + .1, yb - .06, yb + .07, zf - .1, max(zf + .13, run[0] - run[1] / rise * yb + .06), f, bevel=.014)                                        # sill
    # entablature and pediment. Body runs back into the slope
    back = -.75; p.plate(rect(-a - .02, yt - .1, a + .02, yt + .02), back, zf + .03, f, side=f); q = arr([(back, 0), (zf + .04, 0), (zf + .08, .035), (zf + .19, .05), (zf + .19, .1), (back, .11)]); p.plate(q + [0, yt], -hw, hw, f, F=SIDE, back=True, bevel=.006)
    p.plate(top + [0, y2], back - .15, zf + .03, f, side=slate, bevel=0); C = (top + [0, y2])[2:-1] if kind == 'S' else (top + [0, y2])[2:3]; rk = np.concatenate([[(hw + .015, y2)], C, [(-hw - .015, y2)]]) if kind == 'T' else np.concatenate([[(hw + .01, y2)], C, [(-hw - .01, y2)]])
    p.sweep(rk, [(.03, zf - .02), (.03, zf + .23), (.0, zf + .23), (-.022, zf + .195), (-.05, zf + .185), (-.06, zf + .10), (-.095, zf + .085), (-.095, zf - .02)], f, turn=30, bevel=.004); p.sweep(rk, [(.03, back - .15), (.055, back - .15), (.055, zf + .25), (.026, zf + .25), (.026, zf + .2)], ('metal_dark', (1.5, 1.5, 1.7)), turn=30, bevel=0)
    for s in (-1, 1): p.box(s * (a + .10) - .06, s * (a + .10) + .06, yt - .06, yt + .02, back, -.18, f, bevel=.008)                                  # ends of the cornice that run on to the slates


def twin(p, white, slate, zf=.34, run=(.6, 1.12), rise=3.0, half=1.56, over=2.0, base=3.0, apex=5.15, back=-6.0, tymp=None, gilt=True):
    """The wide gable with two windows. base, apex: heights above the cornice top."""
    lod = p.lod; f = white; yb = .24; T = arr([(-over, base), (over, base), (0, apex)]); ww, wh, wy = .94, 1.98, .55; r = ww / 2; X = (-.72, .72)
    if lod == 2: p.plate(rect(-half, yb, half, base), -.6, zf, f, side=slate); p.plate(T, back, zf + .1, f, side=slate); [p.glass(rect(x - .4, .7, x + .4, 2.6), zf + .03, (.8, 1.9), lights=(2, 2), bar=.04, frame=.05) for x in X]; return
    O = [opening_ring(ww, wh, 'round', None, (5, 3)[lod]) + [x, wy] for x in X]; body = poly(rect(-half, yb, half, base)).difference(MultiPolygon([Polygon(o) for o in O]))
    if lod == 1: p.plate(rect(-half, yb, half, base), -1.4, zf, f, side=slate); p.plate(T, back, zf + .22, f, side=slate); [p.glass(o, zf + .03, (ww, wh), org=(x - r, wy), lights=(2, 2), bar=.04, frame=.07) for o, x in zip(O, X)]; return
    p.plate(body, zf - .16, zf, f, bevel=.008)
    for o, x in zip(O, X): glazed(p, o, zf - .06, 'sash', (2, 2), mat=f, size=(ww, wh), org=(x - r, wy)); A = arch(ww + .02, wy + wh - r, 'round', None, 6) + [x, 0]; p.plate(np.concatenate([A, offset(A, .09, closed=False)[::-1]]), zf - .01, zf + .03, f, bevel=.008)
    for x, w_ in ((-half + .115, .25), (0, .26), (half - .115, .25)): p.box(x - w_ / 2, x + w_ / 2, yb + .1, base - .02, zf - .02, zf + .05, f, bevel=.01, skip='dfb'); p.box(x - w_ / 2 - .04, x + w_ / 2 + .04, base - .42, base - .32, zf - .02, zf + .085, f, bevel=.012, skip='d')
    p.box(-half - .1, half + .1, yb - .06, yb + .08, zf - .1, .60, f, bevel=.014)
    for s in (-1, 1): P = arr([(zf - .01, .2), (.54, .2), (zf - .01, .72), (zf - .01, base), (-1.2, base), (-.50, 2.96), (zf - .05, .68)]); x = s * (half - .014); p.plate(P, -x - .02, -x + .02, slate, F=SIDE, back=True, bevel=0, w=.4)
    q = arr([(back, 0), (zf + .05, 0), (zf + .1, .05), (zf + .26, .07), (zf + .26, .16), (back, .17)]); p.plate(q[[0, 1, 2, 3, 4, 5]] + [0, base - .02], -over, over, f, F=SIDE, back=True, bevel=.008); y2 = base + .15
    G = arr([(-over, y2), (over, y2), (0, apex)]); p.plate(G, back, zf + .02, tymp or f, side=slate, bevel=0); rk = arr([(over + .02, y2 - .01), (0, apex + .01), (-over - .02, y2 - .01)])
    p.sweep(rk, [(.035, zf - .02), (.035, zf + .31), (.0, zf + .31), (-.035, zf + .27), (-.07, zf + .255), (-.08, zf + .15), (-.13, zf + .13), (-.15, zf + .05), (-.15, zf - .02)], f, bevel=.005); p.sweep(rk, [(.035, back), (.075, back), (.075, zf + .34), (.03, zf + .34), (.03, zf + .28)], slate, bevel=0)
    cy = base + .15 + (apex - base) * .40
    if gilt:
        F = Frame().at(0, cy, zf); p.lathe([(.30, .0), (.30, .05), (.36, .07), (.40, .05), (.40, .0)][::-1], f, F, seg_=24, smooth=50); p.lathe([(0, .055), (.12, .05), (.22, .03), (.30, .02)][::-1], ('gold_leaf', (.85, .85, .8)), F, seg_=16, smooth=60)
        for s in (-1, 1): p.plate(arr([(s * .62, y2 + .1), (s * 1.35, y2 + .1), (s * .62, y2 + .62)]), zf, zf + .035, f, bevel=.02); p.ball((s * .82, y2 + .24, zf + .03), .08, f, squash=.6, n=8)
    elif tymp is not None:   # low carved scrolls round a boss
        H = apex - y2; F = Frame().at(0, y2 + H * .36, zf + .02); p.lathe([(.24, 0), (.24, .025), (.19, .045), (.15, .03), (.10, .055), (0, .07)], tymp, F, seg_=18, smooth=50, bevel=.003)
        for s in (-1, 1):
            t = np.linspace(0, 1, 15); S = np.stack([s * (.30 + 1.05 * t), y2 + H * (.40 - .30 * t) + .075 * np.sin(t * 9.4) * (1 - t * .7), np.full(15, zf + .035)], 1); p.tube(S, .026, tymp, n=5)
            for q in (.16, .42, .68): x = s * (.30 + 1.05 * q); y = y2 + H * (.40 - .30 * q); a_ = np.linspace(0, 4.6, 12); r_ = (.12 - .07 * q) * (1 - a_ / 6.2); p.tube(np.stack([x + s * r_ * np.cos(a_), y + r_ * np.sin(a_) + .02, np.full(12, zf + .04)], 1), .02, tymp, n=4)


def oculus(p, white, slate, zf=.34, run=(.6, 1.12), rise=3.0):
    """Round-headed dormer with an upright oval light and flared cheeks."""
    lod = p.lod; f = white; yb = .72; c = 1.88; R = .52
    if lod == 2: p.plate(ccw(arr([(-.6, yb), (.6, yb), (.5, 2.1), (0, 2.45), (-.5, 2.1)])), -.4, zf, f, side=f); p.glass(ngon(0, c, .3, 6), zf + .03, (.6, .8), org=(-.3, c - .4)); return
    A = arch(2 * R, c, 'round', None, (7, 4)[lod]); L = arr([(-.68, yb), (.68, yb), (.66, yb + .1), (.55, yb + .42), (.51, yb + .85), (.51, c)]); out = np.concatenate([L, A[1:-1], (L[2:] * [-1, 1])[::-1]]); th = np.linspace(0, TAU, (20, 10)[lod], endpoint=False); O = np.stack([.29 * np.cos(th), c + .02 + .40 * np.sin(th)], 1)
    if lod == 1: p.plate(out, -.45, zf, f); p.glass(O, zf + .03, (.6, .8), org=(-.3, c - .4)); return
    p.plate(poly(out).difference(poly(O)), -.55, zf, f, bevel=.01); p.glass(O, zf - .1, (.6, .8), org=(-.3, c - .4)); o2 = np.stack([.37 * np.cos(th), c + .02 + .48 * np.sin(th)], 1); p.plate(poly(o2).difference(poly(O)), zf - .02, zf + .045, f, bevel=.014); p.box(-.76, .76, yb - .05, yb + .06, zf - .3, zf + .1, f, bevel=.014)
    H = np.concatenate([[(R + .05, c - .16)], arch(2 * R + .1, c, 'round', None, 8), [(-R - .05, c - .16)]]); p.sweep(H, [(.0, -.6), (.09, -.6), (.09, zf + .08), (.07, zf + .105), (.02, zf + .10), (0, zf + .07), (0, zf - .1)], f, turn=40, bevel=.006)
    for s in (-1, 1): p.box(s * (R + .1) - .1, s * (R + .1) + .1, c - .3, c - .14, zf - .3, zf + .09, f, bevel=.03)


# ------------------------------------------------------------------ mouldings and stones
WOOD = arr([(0, 0), (.055, 0), (.055, .075), (.03, .095), (.03, .66), (.07, .68), (.09, .76), (.09, .81), (.47, .83), (.47, .80), (.49, .80), (.49, .95), (.505, .97), (.52, 1.0), (.555, 1.06), (.60, 1.12), (.615, 1.15), (.615, 1.2), (0, 1.225)])
def wood_cornice(b, path, z, mat=None, closed=False, step=1.0, h=1.2, ends=.28, only=None):
    """Painted wooden entablature: fascia, triglyph frieze, mutules, corona and crown. z = its lowest edge."""
    m = mat or b.sty['frame']; k = h / 1.2; P = WOOD * [1, k] if b.lod == 0 else arr([(0, 0), (.04, 0), (.04, .78 * k), (.49, .81 * k), (.61, 1.13 * k), (.61, 1.2 * k), (0, 1.22 * k)]) if b.lod == 1 else arr([(0, .3), (.61, 1.0 * k), (.61, 1.2 * k), (0, 1.22 * k)]); b.g.sweep(path, P, m, z=z, closed=closed, w=.4)
    if b.lod: return
    def bay(p):
        for x in (-.105, 0, .105): p.plate(rect(x - .036, .1, x + .036, .63 * k), .02, .062, m, bevel=0)
        p.plate(rect(-.17, .63 * k, .17, .665 * k), .02, .075, m, bevel=0); p.box(-.18, .18, .725 * k, .825 * k, .085, .45, m, bevel=.008, skip='db')
    along(b, path, b.cached(('triglyph', str(m), k), bay), step, closed, z, ends, only=only)


def corner_quoins(b, A, B, z0, z1, course=.335, long=.76, short=.50, out=.06, mat=None, only=None):
    """Alternating long and short stones round the corner where wall A ends and wall B begins (seen from outside, A on the left). only: 'A' or 'B' = the other side is hidden."""
    g, m = b.g, mat or b.sty['trim']; P = A.xy(A.L); n = max(1, int(round((z1 - z0) / course))); h = (z1 - z0) / n; la, lb = A.L - .02, B.L - .02
    if b.lod == 2: return
    if b.lod == 1: a, c = min(la, (long + short) / 2), min(lb, (long + short) / 2); g.prism(arr([P - A.d * a, P - A.d * a + A.n * out, P + (A.n + B.n) * out, P + B.d * c + B.n * out, P + B.d * c]), z0, z1, m, top=False); return
    for i in range(n):
        a, c = (long, short) if i % 2 == 0 else (short, long); a, c = min(a, la), min(c, lb); R = arr([P - A.d * a - A.n * .03, P - A.d * a + A.n * out, P + (A.n + B.n) * out, P + B.d * c + B.n * out, P + B.d * c - B.n * .03, P - (A.n + B.n) * .03]); g.prism(ccw(R), z0 + i * h + .008, z0 + (i + 1) * h - .008, m, bottom=True, corner=.02, bevel=.02, tint=tone(g, .06), w=.4)


def steps3(b, F, w, d, n, rise, run, mat='granite_grey', sides=(1, 1), walk=True, srun=None):
    """Flight that comes down on three sides. F: plan frame at the door sill (x right seen from outside, y inwards, z up), top step w wide and d deep. sides: 0 = straight on that side."""
    g = b.g
    for i in range(n if b.lod < 2 else 1):
        k = i if b.lod < 2 else n * .5; q = run if srun is None else srun; x0, x1 = -w / 2 - sides[0] * q * k, w / 2 + sides[1] * q * k; g.box(x0, x1, -d - run * k, .05 + .004 * i, -rise * (n if b.lod == 2 else i + 1) - .06 - (.4 if i == n - 1 else 0), -rise * i, mat, F=F, bevel=.014, skip='d', tint=tone(g, .05), w=.5)
    if walk:
        P = lambda x, y: tuple(F.p((x, y, 0))[:2]); z = float(F.o[2]); b.walk([P(-w / 2, -d), P(w / 2, -d), P(w / 2, 0), P(-w / 2, 0)], z); ey = F.A[1][:2]; k = rise / run; e = P(0, -d); b.walk([P(-w / 2, -d - run * n), P(w / 2, -d - run * n), P(w / 2, -d), P(-w / 2, -d)], [float(ey[0] * k), float(ey[1] * k), float(z - k * (ey @ arr(e)))])
    return b


def handrail(b, F, x, d, n, rise, run, h=.9, mat=None, r=.021, tail=.3):
    """Plain iron handrail down a flight drawn by steps3 or b.steps, at x."""
    if b.lod == 2: return
    m = mat or b.sty['iron']; T = [F.p((x, .0 - .08, 0)), F.p((x, -d - .02, 0)), F.p((x, -d - run * (n - .6), -rise * (n - .3)))]; up = arr([0, 0, h]); P = [t + up for t in T]; b.g.tube(P + [P[-1] + F.v((0, -tail, 0))], r, m, n=6 if b.lod == 0 else 4)
    for t in T: b.g.tube([t - [0, 0, .1], t + up], r * .9, m, n=6 if b.lod == 0 else 3)


# ------------------------------------------------------------------ Tjaden: blind lunettes, wooden dormers
class Lunette(Window):
    """Flat-headed sash under a round arch of rock-faced stones with a carved half round of buff stone. h: height of the sash; the arch rises above it."""
    def __init__(s, w, h, lights=(2, 2), d=.26, shelf=.0, n_=7, flat=False, rough=.02, arch_mat=None, lun=None, **k): super().__init__(w, h, 'flat', lights=lights, **dict(dict(recess=.24, sill=None), **k)); s.d, s.shelf, s.n_, s.flat, s.am, s.lun = d, shelf, n_, flat, arch_mat, lun; s.rough = rough; s.vary = True; s.margin = .02
    def trimwork(s, g, lod):
        w, h = s.w, s.h; t = s.trim or g.sty['trim']; L = s.lun or t; q = w / 2 + .03; A = arch(2 * q, h + .10, 'round', None, (9, 4, 2)[lod]); H = np.concatenate([[(-q, h - .005), (q, h - .005)], A])
        if lod: g.plate(H, 0, .02, L, sides=False); B = offset(A, s.d, closed=False); g.plate(np.concatenate([A, B[::-1]]), 0, .03, s.am or t, sides=False); return
        g.plate(H, -.06, .012, L, bevel=.012, tint=tone(g, .05)); g.plate(rect(-q - .02, h - .02, q + .02, h + .10), -.05, .035, L, bevel=.012, tint=tone(g, .05)); I = offset(arch(2 * q - .16, h + .13, 'round', (q - .08) * .93, 9), 0, closed=False); g.sweep(I, [(0, 0), (.022, .0), (.022, .025), (0, .025)], L, z=.006, bevel=0, turn=40)
        for k in range(5): a = math.pi * (k + .5) / 5; g.ball((math.cos(a) * q * .52, h + .17 + math.sin(a) * q * .5, .012), .035, L, squash=.7, n=6)
        voussoirs(g, 2 * q, h + .10 + q, 'round', None, s.d, s.n_, s.am or t, out=.03, rough=s.rough)


def stick_dormer(p, paint, slate, w=1.3, wh=1.55, ww=.86, over=.42, eave=1.62, apex=3.1, pitch_back=(.0, .0), zf=.0, gab=None, back=-1.8, foot=.0):
    """Steep wooden dormer with a projecting hood on struts (Tjaden). y = 0 at the sill board, front at zf. The gable stands `over` in front of the window."""
    lod = p.lod; a = w / 2; f = paint; half = a + .30; T = arr([(-half, eave), (half, eave), (0, apex)]); zg = zf + over
    if lod == 2: p.plate(rect(-a, foot, a, eave), back, zf, f, side=slate); p.plate(T, back, zg, f, side=slate); p.glass(rect(-.36, .12, .36, eave - .15), zf + .03, (.8, 1.5), lights=(2, 2), bar=.04, frame=.05); return
    O = rect(-ww / 2, .10, ww / 2, .10 + wh)
    if lod == 1: p.plate(rect(-a, foot, a, eave), back, zf, f, side=slate); p.plate(T, back, zg, f, side=slate); p.glass(O, zf + .03, (ww, wh), org=(-ww / 2, .1), lights=(2, 2), bar=.04, frame=.07); return
    p.plate(poly(rect(-a, foot, a, eave + .15)).difference(poly(O)), zf - .14, zf, f, bevel=.01); glazed(p, O, zf - .05, 'sash', (2, 1), mat=f, size=(ww, wh), org=(-ww / 2, .1))
    for s in (-1, 1): p.plate(arr([(zf - .1, foot - .3), (zf - .01, foot - .3), (zf - .01, eave + .1), (back, eave + .1)]), -s * (a - .02) - .02, -s * (a - .02) + .02, slate, F=SIDE, back=True, bevel=0)
    p.box(-a - .07, a + .07, foot - .10, foot + .06, zf - .1, zf + .10, f, bevel=.014)
    # hood: boarded gable, moulded rakes, struts and pendants
    p.plate(arr([(-half + .08, eave + .02), (half - .08, eave + .02), (0, apex - .08)]), zg - .07, zg - .03, gab or f, bevel=0); k = (apex - eave) / half; m = unit(arr([1, -k]))
    for x in (-.34, 0, .34): top = apex - .12 - k * abs(x); p.box(x - .022, x + .022, eave + .04, top, zg - .05, zg - .005, f, bevel=.006, skip='d')
    rk = arr([(half + .09, eave - k * .09), (0, apex), (-half - .09, eave - k * .09)]); p.sweep(rk, [(0, zg - .1), (0, zg + .03), (-.13, zg + .03), (-.13, zg - .02)], f, bevel=.006); p.sweep(rk, [(0, back), (.035, back), (.035, zg + .06), (0, zg + .06)], slate, bevel=0, w=.4); p.sweep(arr([(half + .05, eave - k * .05), (0, apex - .04), (-half - .05, eave - k * .05)]), [(0, back), (0, zg - .02), (-.03, zg - .02), (-.03, back)], f, bevel=0)
    p.box(-half + .02, half - .02, eave - .06, eave + .06, zg - .10, zg + .0, f, bevel=.01)
    for s in (-1, 1):
        for x in (s * (a - .05),):
            p.box(x - .05, x + .05, eave - .05, eave + .05, zf - .05, zg + .03, f, bevel=.008); q = arr([(zf, eave - .75), (zf + .09, eave - .75), (zg + .0, eave - .12), (zg + .0, eave - .02), (zg - .1, eave - .02)]); p.plate(q, -x - .04, -x + .04, f, F=SIDE, back=True, bevel=.008); p.box(x - .045, x + .045, eave - .22, eave - .04, zg - .09, zg + .0, f, bevel=.012)
