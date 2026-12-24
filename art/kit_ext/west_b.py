"""West Campus Gothics (Day and Klauder, 1913 to 1931): the parts that Baker Tower, North and South Baker and Boldt share.
    from kit import *
    from kit_ext import west_b as W
Measured from the photographs: lights 0.45 m wide with three leaded quarries, 0.60 m apart, 0.75 m over a broad mullion; limestone jambs toothed into the wall.

  W.style(b)                                  materials of the group, change them here once
  W.win(groups=(2, 2), rows=6)                window: lights per group, quarries high; .low = height of the glass above the foot of the opening
  W.fit(wall, win, u, z)                      place it with its glass bottom at height z
  W.course(b, mass, 'string', v)              moulding laid in single stones
  W.stack(b, x, y, L, D, z0, z1, n)           ribbed brick chimney on a stone foot
  W.eaves(roof)                               copper gutters with brackets, bed mould, leader heads
  W.shed(b, roof, side, u, ...)               copper shed dormer with slate cheeks
  W.tabernacle(b, F, w, h)                    gabled limestone niche on a buttress
  W.oak(...)                                  double door of varnished oak in a pointed limestone frame"""
import math, types
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box as sbox
from kit import *
from kit.core import WORLD, MATBY, seg, seg_normals
from kit import profiles as pf
from kit.building import Cut
from kit.openings import Window, Door, tone, UP, light
from kit.parts import cope2, glyphs

# a tint can only darken (the exporter cuts at 1), so every material here is the brightest it gets
WALL = ('llenroc_ashlar', (.88, .83, .64))       # wall against limestone in photograph 01 of Baker Tower: 0.39, red over blue 1.7
LIME = ('limestone_smooth', (.86, .81, .68))
OLD = ('limestone_smooth', (.70, .665, .57))     # the same stone where rain and soot reach it: porches, niches, strings, copings
SLATE = 'slate_mixed'
BRICK = ('brick_red_old', (1.0, .90, .84))
STEEL = ('metal_dark', (1., .84, .88))
LEAD_CAME = '#8d8f90'
COPPER, BRONZE = 'copper_patina', ('copper_brown', (.75, .8, .85))
OAK = 'wood_door'
Q = .15          # one quarry: the measure of every window
FR = .028        # steel frame round a light


def style(b, **k):
    b.style(**dict(dict(wall=WALL, trim=LIME, roof=SLATE, frame=STEEL, metal='lead', iron='iron_black', door=OAK, gutter=COPPER), **k)); return b


# ------------------------------------------------------------------ small stone work
def piece(g, x0, y0, x1, y1, z0, z1, mat=None, k=.07, bevel=.004, w=None, j=.0022, warm=0.):
    """One dressed stone in a wall frame, its joint already taken off."""
    if x1 - x0 < .02 or y1 - y0 < .02: return
    r = g.rng; g.plate(rect(x0 + j, y0 + j, x1 - j, y1 - j), z0, z1 + r.uniform(-.0016, .0016), mat or g.sty['trim'], bevel=bevel, tint=tone(g, k) * [1 + warm, 1, 1 - warm], w=w)


def cuts(r, a, b, step, jit=.16):
    """Joints between a and b about `step` apart, never quite even."""
    n = max(1, int(round((b - a) / step))); c = np.linspace(a, b, n + 1); c[1:-1] += r.uniform(-jit, jit, n - 1) * (b - a) / n; return c


def dressing(g, w, h, jamb=.095, tooth=.13, head=.12, sill=.13, mat=None, out=.005, z0=-.05, teeth=True, y0=0.):
    """Flush limestone frame of an opening w x h: head and sill in lengths, jambs of long and short stones."""
    r = g.rng; a = w / 2 + jamb
    c = cuts(r, -a, a, 1.05); [piece(g, p, h, q, h + head, z0, out, mat, w=.42) for p, q in zip(c[:-1], c[1:])]
    c = cuts(r, -a, a, 1.05); [piece(g, p, y0 - sill, q, y0, z0, out, mat, w=.6) for p, q in zip(c[:-1], c[1:])]
    for sg in (-1, 1):
        y = y0; long = r.random() < .5
        while y < h - 1e-6:
            t = r.uniform(.24, .40) if long else r.uniform(.17, .32); t = h - y if h - y - t < .16 else t; q = jamb + (tooth * r.uniform(.75, 1.15) if long and teeth else 0); x0, x1 = sorted((sg * w / 2, sg * (w / 2 + q))); piece(g, x0, y, x1, y + t, z0, out, mat, w=.4); y += t; long = not long


# ------------------------------------------------------------------ windows
class Lights(Window):
    """Stone-mullioned window with steel casements and leaded glass."""
    vary = True
    def __init__(s, groups=(2,), rows=6, r=.186, tiers=(), sp=.055, dp=.07, heads='flat', label=False, teeth=True, jamb=.095, tooth=.13, head_h=.12, sill_h=.13, ajar=.13, king=2, ac=False, trim=None, wood=False, dress=True, mull_out=.0, lit=None, frost=0, swing=(18, 68)):
        n = sum(groups); cells = 0; X = []
        for i, k in enumerate(groups):
            cells += king if i else 0
            for j in range(k): cells += 1 if j else 0; X.append(cells * Q); cells += 3
        s.gw, s.gh = cells * Q, rows * r; w, h = s.gw + 2 * (FR + sp), s.gh + 2 * (FR + sp); super().__init__(w, h, 'flat', kind='leaded', recess=dp, splay=sp, sill=None, trim=trim, lit=lit, frost=frost)
        s.X = [x - s.gw / 2 for x in X]; s.cells, s.rows, s.r, s.tiers, s.sp, s.dp, s.heads, s.label, s.teeth, s.jamb, s.tooth, s.head_h, s.sill_h, s.ajar, s.ac, s.groups, s.dress, s.swing = cells, rows, r, tuple(tiers), sp, dp, heads, label, teeth, jamb, tooth, head_h, sill_h, ajar, ac, groups, dress, swing
        s.low = FR + sp; s.margin = jamb + (tooth if teeth else 0); s.vary = True
    def cuts(s, lod):
        t = s.trim or 'trim'
        if lod == 2: return [Cut(rect(-s.w / 2 - .12, -s.sill_h, s.w / 2 + .12, s.h + s.head_h), .01)]
        return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), s.dp, s.sp, t)]
    def block(s, v, lo, hi): return (None, None) if hi <= v - s.sill_h + .01 or lo >= v + s.h + s.head_h - .01 else (-s.w / 2 - s.jamb, s.w / 2 + s.jamb)
    def drips(s): e = s.w / 2 + .06; return [(-e, .05, -s.sill_h, .78, 1.2), (e, .05, -s.sill_h, .78, 1.05), (0, s.w * .42, -s.sill_h, .56, .8)]
    def spans(s):
        """Heights of the tiers: [(row0, row1)]; every transom takes one row."""
        e = [-1] + list(s.tiers) + [s.rows]; return [(a + 1, b) for a, b in zip(e[:-1], e[1:])]
    def draw(s, g, lod):
        T = s.trim or g.sty['trim']; col = MATBY[T if isinstance(T, str) else T[0]]['albedo']; col = tuple(arr(col) * (rgb(T[1]) if isinstance(T, (tuple, list)) else 1)); org = (-s.gw / 2, s.low); size = (s.gw, s.gh); g.panes += 1; room = g.panes; n = len(s.X)
        if lod == 2: g.glass(rect(-s.w / 2 - .12, -s.sill_h, s.w / 2 + .12, s.h + s.head_h), 0, (s.w + .24, s.h + s.sill_h + s.head_h), org=(-s.w / 2 - .12, -s.sill_h), lights=(n, 1 + len(s.tiers)), bar=.15, frame=.2, color=col, room=room); return
        if lod == 1:
            g.glass(rect(-s.gw / 2 - FR, s.sp, s.gw / 2 + FR, s.h - s.sp), -s.dp, (s.gw + 2 * FR, s.gh + 2 * FR), org=(-s.gw / 2 - FR, s.sp), lights=(n, 1 + len(s.tiers)), bar=.15, frame=.04, color=col, room=room)
            if s.dress:
                a, c = s.w / 2, s.w / 2 + s.jamb + s.tooth * .5; g.plate(Polygon(rect(-c, -s.sill_h, c, s.h + s.head_h), [rect(-a, 0, a, s.h)]), -.02, .006, T, sides=False, bevel=0)
            return
        # stone: jamb, mullions, transoms with a chamfer
        zf = -s.dp; L = []; r = g.rng
        for x in s.X:
            for a, b in s.spans():
                y0, y1 = s.low + a * s.r, s.low + b * s.r; q = rect(x - FR, y0 - FR, x + 3 * Q + FR, y1 + FR); hd = s.heads if b == s.rows else 'flat'
                if hd != 'flat': cx = x + 1.5 * Q; wd = 3 * Q + 2 * FR; up = {'pointed': .36, 'tudor': .13, 'round': wd / 2}[hd]; q = light(cx, wd, y0 - FR, y1 + FR - up, hd, hd == 'pointed') if hd != 'tudor' else Polygon(np.concatenate([[(cx - wd / 2, y0 - FR), (cx + wd / 2, y0 - FR)], arch(wd, y1 + FR - up, 'tudor', up, 8) + [cx, 0]])); q = arr(q.exterior.coords)[:-1]
                L.append((ccw(arr(q)), x, y0, y1))
        S = Polygon(rect(-s.gw / 2 - FR - .012, s.sp - .012, s.gw / 2 + FR + .012, s.h - s.sp + .012)).difference(shapely.unary_union([Polygon(q).buffer(0) for q, *_ in L])); g.plate(S, zf - .13, zf + .0, T, chamfer=(.03, .036), w=.4, tint=tone(g, .05))
        # steel: fixed frame, leaf, leaded glass; now and then a leaf stands open
        G0 = zf - .078
        for i, (q, x, y0, y1) in enumerate(L):
            hinge = -1 if i % 2 == 0 else 1; flat = len(q) == 4; op = flat and y1 - y0 > .6 and r.random() < s.ajar and not (s.ac and i == len(L) - 1); inn = offset(q, -FR * .62); lf = offset(q, -FR * 1.25)
            g.plate(Polygon(q, [inn[::-1]]), G0 - .03, G0 + .012, STEEL, bevel=.003, w=.3)
            if not op:
                g.plate(Polygon(inn, [lf[::-1]]), G0 - .02, G0 + .02, STEEL, bevel=.003, w=.3); g.glass(offset(q, -FR * .9), G0 - .004, size, org=org, lights=(s.cells, s.rows), room=room, bar=.0095, color=LEAD_CAME, lit=s.lit, frost=s.frost); continue
            g.glass(inn, G0 - .024, size, org=org, lights=(1, 1), room=room, lit=s.lit); an = math.radians(r.uniform(*s.swing)); wd, ht = 3 * Q + .02, y1 - y0 + .02
            F = Frame((x - .01 if hinge < 0 else x + 3 * Q + .01, y0 - .01, G0 + .012), (math.cos(an), 0, math.sin(an)) if hinge < 0 else (math.cos(an), 0, -math.sin(an)), (0, 1, 0)); a, b = (0, wd) if hinge < 0 else (-wd, 0)
            R = rect(a, 0, b, ht); g.plate(Polygon(R, [offset(R, -.026)[::-1]]), -.012, .012, STEEL, F=F, back=True, bevel=.003, w=.3); P = offset(R, -.02)
            g.glass(P, .002, (wd, ht), F=F, org=(a, 0), lights=(3, s.rows), room=room, bar=.0095, color=LEAD_CAME); g.glass(P * [-1, 1], .002, (wd, ht), F=F * Frame((0, 0, 0), (-1, 0, 0), (0, 1, 0)), org=(-b, 0), lights=(3, s.rows), room=room, bar=.0095, color=LEAD_CAME)
            g.tube([F.p((b - .01 if hinge < 0 else a + .01, .3, -.012)), (x + 1.5 * Q, y0 + .01, G0 + .01)], .006, STEEL, n=5)     # stay
        if s.ac: q, x, y0, y1 = L[-1]; conditioner(g, x + 1.5 * Q, y0 - .01, G0)
        if s.dress: dressing(g, s.w, s.h, s.jamb, s.tooth, s.head_h, s.sill_h, T, teeth=s.teeth)
        if s.label: labels(g, s.w + 2 * s.jamb - .03, s.h + s.head_h - .02, T)


def labels(g, w, y, mat, drop=.26, d=.085, out=.085):
    """Square label mould over a head, with short returns."""
    a = w / 2; P = arr([(a + .02, y - drop), (a + .02, y + .02), (-a - .02, y + .02), (-a - .02, y - drop)]); g.sweep(P, arr([(d, 0), (d, .012), (d * .8, out * .7), (d * .45, out), (d * .12, out * .82), (.0, out * .3), (0, 0)]), mat, turn=5, tint=tone(g, .05), w=.6)
    for sg in (-1, 1): g.box(sg * (a + .02 + d / 2) - .065, sg * (a + .02 + d / 2) + .065, y - drop - .09, y - drop + .01, -.01, out + .025, mat, bevel=.016, w=.55)


def conditioner(g, x, y, z):
    """Window air conditioner hung in a light."""
    m = ('enamel_panel', (.82, .81, .76)); F = Frame((x, y, z)); g.box(-.225, .225, 0, .36, -.05, .3, m, F=F, bevel=.012); g.box(-.19, .19, .03, .33, .3, .304, ('metal_dark', (1.2, 1.2, 1.2)), F=F, bevel=0)
    for i in range(12): g.box(-.19, .19, .042 + i * .0245, .05 + i * .0245, .3, .312, m, F=F, bevel=0)
    g.box(-.23, .23, .36, .6, -.02, 0, ('paint_smooth', '#cfcabd'), F=F, bevel=0)


def win(groups=(2,), rows=6, **k): return Lights((groups,) if isinstance(groups, int) else tuple(groups), rows, **k)
def fit(w, op, u, z):
    """Glass bottom at height z. u, z: numbers or lists (every combination)."""
    return w.put(op, u, list(np.atleast_1d(arr(z)) - op.low) if hasattr(op, 'low') else z)


class Slit(Window):
    """Attic loop: a dark slot over one block of limestone."""
    def __init__(s, w=.09, h=.55, foot=.2): super().__init__(w, h, 'flat', kind='plate', recess=.3, fw=0, sill=None); s.foot = foot
    def trimwork(s, g, lod):
        if lod == 0: piece(g, -.17, -s.foot, .17, 0, -.05, .008, w=.55); g.plate(rect(-s.w / 2 - .01, 0, s.w / 2 + .01, .012), -.3, .004, g.sty['trim'], bevel=0)


# ------------------------------------------------------------------ mouldings laid in stones
STRING = [(0, -.02), (.028, 0), (.05, .012), (.056, .03), (.056, .145), (0, .235)]
WATER = [(0, 0), (.02, 0), (.035, .02), (.085, .055), (.095, .085), (.095, .125), (.0, .27)]
BASE = [(0, -.5), (.13, -.5), (.13, .0), (.0, .13)]
PROF = dict(string=STRING, water=WATER, base=BASE, bed=[(0, 0), (.03, 0), (.045, .03), (.085, .085), (.085, .12), (0, .12)])


def lay(g, path, prof, z=0, closed=False, mat=None, L=(.75, 1.5), j=.005, w=None, wf=None, F=None, tint=None, k=.07):
    """Sweep a profile along a line as separate stones. Corners are single stones that turn."""
    P = arr(prof); path = arr(path); r = g.rng
    if g.lod: g.sweep(path, P, mat, z=z, closed=closed, F=F, tint=tint, w=w if w is not None else .45); return
    X = np.concatenate([path, path[:1]]) if closed else path; D = np.linalg.norm(np.diff(X, axis=0), axis=1); A = np.concatenate([[0], np.cumsum(D)]); T = A[-1]
    if T < .05: return
    at = lambda s_: X[min(len(D) - 1, np.searchsorted(A, s_, 'right') - 1)] + (X[min(len(D) - 1, np.searchsorted(A, s_, 'right') - 1) + 1] - X[min(len(D) - 1, np.searchsorted(A, s_, 'right') - 1)]) * ((s_ - A[min(len(D) - 1, np.searchsorted(A, s_, 'right') - 1)]) / D[min(len(D) - 1, np.searchsorted(A, s_, 'right') - 1)])
    cor = A if closed else A[1:-1]; c = [0. if not closed else -min(.35, D[-1] * .4)]; end = T if not closed else T + c[0]
    while c[-1] < end - 1e-6:
        q = c[-1] + r.uniform(*L)
        for a in cor:
            if abs(q - a) < .2: q = a + .26 if a + .26 < end else a - .26
        if end - q < L[0] * .5: q = end
        c.append(max(q, c[-1] + .12) if q < end else end)
    for a, b in zip(c[:-1], c[1:]):
        e0, e1 = a + (j / 2 if a > c[0] or closed else 0), b - (j / 2 if b < end or closed else 0); mid = [s_ for s_ in np.concatenate([A - T, A, A + T] if closed else [A]) if e0 + 1e-4 < s_ < e1 - 1e-4]; pts = arr([at(s_ % T if closed else s_) for s_ in [e0] + sorted(set(np.round(mid, 6))) + [e1]]); pts = pts[np.concatenate([[True], np.linalg.norm(np.diff(pts, axis=0), axis=1) > 1e-5])]
        if len(pts) < 2: continue
        d = r.uniform(-.0022, .0022); g.sweep(pts, P + [d, r.uniform(-.001, .001)], mat, z=z, F=F, bevel=.004, turn=5, tint=tone(g, k) if tint is None else tone(g, k) * tint, w=w, wf=wf)


def course(b, m, prof, v, mat=None, sides=None, skip=(), over=False, L=(.75, 1.5), k=.07, need=1):
    """A string course round a mass, broken at openings, in single stones. need: last level of detail that shows it."""
    P = arr(PROF[prof] if isinstance(prof, str) and prof in PROF else pf.get(prof)); W_ = [m[q] if not hasattr(q, 'F') else q for q in sides] if sides else m.walls; S = [m[q] if not hasattr(q, 'F') else q for q in skip]; ids = {w.i for w in W_ if w.on and w not in S}; mat = mat or OLD
    if b.lod > need: return m
    def run():
        for path, closed in m.runs(ids, v + P[:, 1].min(), v + P[:, 1].max(), over): lay(b.g, path, P if b.lod == 0 else simple(P), v, closed, mat, L, k=k, wf=None, w=.5)
    b.extras.append(run); return m


def simple(P): P = arr(P); a = P[:, 0].max(); return arr([(0, P[0, 1]), (a, P[P[:, 0] > a * .6, 1].min()), (a, P[P[:, 0] > a * .6, 1].max()), (0, P[-1, 1])])


# ------------------------------------------------------------------ chimneys
def stack(b, x, y, L, D, z0, z1, n=3, turn=0, foot=None, mat=None, tint=None):
    """Clustered flues: brick shaft with deep grooves between n flues, corbelled head, limestone cap. foot: (z, L, D) stone base up to z0, from z."""
    g = b.g; m = mat or BRICK; T = b.sty['trim']; F = Frame((x, y, 0)).turn(turn); lod = b.lod; r = g.rng
    if foot:
        zf, fl, fd = foot; c, s = math.cos(rad(turn)), math.sin(rad(turn)); R = arr([(x + p * c - q * s, y + p * s + q * c) for p, q in rect(-fl / 2, -fd / 2, fl / 2, fd / 2)]); M = b.mass(R, z0 - .16, bottom=zf, name='stack foot', rough=None); M.is_part = True
        if lod == 2: M.cap(mat=T)
        else: g.prism(rect(-fl / 2 - .05, -fd / 2 - .05, fl / 2 + .05, fd / 2 + .05), z0 - .16, z0 - .07, T, F=F, bottom=True, w=.6, bevel=.012); shed4(g, F, fl + .1, fd + .1, L + .04, D + .04, z0 - .07, z0 + .02, T)
    body = Polygon(rect(-L / 2, -D / 2, L / 2, D / 2)); top = z1 - .62
    if lod == 2: g.prism(body, z0 - .1, z1, m, F=F, bevel=0, corner=0, tint=tint); return
    if lod == 1:
        g.prism(body, z0 - .1, top, m, F=F, bevel=0, corner=0, top=False, tint=tint); g.prism(rect(-L / 2 - .08, -D / 2 - .08, L / 2 + .08, D / 2 + .08), top, z1 - .13, m, F=F, bevel=0, corner=0, bottom=True, tint=tint); g.prism(rect(-L / 2 - .13, -D / 2 - .13, L / 2 + .13, D / 2 + .13), z1 - .13, z1, T, F=F, bevel=0, corner=0, bottom=True); return
    X = np.linspace(-L / 2, L / 2, n + 1)[1:-1]; q = .085; V = [Polygon([(u - q, s_ * D / 2 + s_ * .01), (u, s_ * (D / 2 - q * 1.05)), (u + q, s_ * D / 2 + s_ * .01)]) for u in X for s_ in (-1, 1)]; S = body.difference(shapely.unary_union(V)) if V else body
    g.prism(body, z0 - .02, z0 + .34, m, F=F, bevel=.006, corner=.01, w=.5); g.prism(S, z0 + .34, top + .01, m, F=F, bevel=.006, corner=.01, top=False, w=.42); E = lambda e: rect(-L / 2 - e, -D / 2 - e, L / 2 + e, D / 2 + e)
    for e, a, c in ((.032, top, top + .068), (.066, top + .068, top + .136), (.05, top + .136, z1 - .27), (.085, z1 - .27, z1 - .2), (.118, z1 - .2, z1 - .13)): g.prism(E(e), a, c, m, F=F, bottom=True, bevel=.005, corner=.008, w=.5)
    g.prism(E(.15), z1 - .13, z1 - .035, T, F=F, bottom=True, bevel=.01, w=.65, tint=(.92, .92, .9)); shed4(g, F, L + .3, D + .3, L - .02, D - .02, z1 - .035, z1 + .02, T)
    for u in spread(n, L) - L / 2: g.box(u - .13, u + .13, -min(.16, D * .28), min(.16, D * .28), z1 - .02, z1 + .075, 'metal_dark', F=F, skip='d', bevel=.006); g.box(u - .1, u + .1, -min(.13, D * .24), min(.13, D * .24), z1 + .075, z1 + .08, ('metal_dark', (.2, .2, .2)), F=F, skip='d', bevel=0)


def shed4(g, F, L0, D0, L1, D1, z0, z1, mat):
    """Weathered top: a low frustum."""
    a, c = rect(-L0 / 2, -D0 / 2, L0 / 2, D0 / 2), rect(-L1 / 2, -D1 / 2, L1 / 2, D1 / 2)
    for i in range(4): j = (i + 1) % 4; g.face([(*a[i], z0), (*a[j], z0), (*c[j], z1), (*c[i], z1)], mat, F=F, w=.6)
    g.face([(*p, z1) for p in c], mat, F=F, w=.6)


# ------------------------------------------------------------------ eaves, gutters, pipes
def runs_of(s):
    """Free eaves of a roof, chained: [(points, face)]"""
    out_ = []
    for f in s.faces:
        if f.poly.is_empty: continue
        F = f.frame(); d = unit(f.p1 - f.p0); out = arr([d[1], -d[0]])
        for R in polys(f.poly):
            for a, c in seg(R[0]):
                if abs((a - f.p0) @ out) > .02 or abs((c - f.p0) @ out) > .02 or np.linalg.norm(c - a) < .12: continue
                m = (a + c) / 2
                if s.free(f, F, ((arr([*m, f.z(*m)]) - F.o) @ F.A.T)[:2]): out_.append(([a, c], f))
    return out_


GUT = [(-.012, .0), (.03, -.075), (.075, -.09), (.118, -.06), (.128, .0), (.136, .0), (.128, -.066), (.078, -.1), (.024, -.086), (-.022, .0)]
def eaves(r, gutter=True, bed=True, ov=None, heads=()):
    """Give a roof its copper gutters: call right after making it. The roof itself is made with eave=None."""
    r.eave = None
    def draw(s, metal):
        g, b, lod = s.b.g, s.b, s.b.lod; o = s.overhang if ov is None else ov
        if lod == 2: return
        for (a, c), f in runs_of(s):
            d = unit(c - a); n = arr([d[1], -d[0]]); L = float(np.linalg.norm(c - a)); z = f.z0; rise = o * f.tan
            if bed: lay(g, [a - n * (o - .0), c - n * (o - .0)], [(0, 0), (.03, 0), (.05, .03), (.085, .07), (.085, .115), (0, .115)] if lod == 0 else [(0, 0), (.085, .06), (.085, .115), (0, .115)], z + rise - .30, mat=b.sty['trim'], w=.45)
            if lod == 0: g.sweep([a - n * o, c - n * o], [(.0, rise - .19), (o - .02, -s.t - .012), (o - .005, -s.t - .012)], 'wood_weathered', z=z, bevel=0, w=.5)
            if not gutter: continue
            if lod: g.sweep([a, c], [(-.01, -.09), (.12, -.09), (.12, .0), (-.01, .0)], b.sty['gutter'], z=z - .02, w=.5); continue
            k = max(1, int(round(L / 2.9)))
            for i in range(k): p, q = a + d * L * i / k, a + d * L * (i + 1) / k; t = .93 + .1 * g.rng.random(); g.sweep([p + d * .002, q + d * (.02 if i < k - 1 else 0)], arr(GUT) + [0, g.rng.uniform(-.002, .002)], b.sty['gutter'], z=z - .022 - .012 * i / k, bevel=0, smooth=50, w=.5, tint=(t, t, t))
            for u in spread(max(2, int(L / .85)), L):
                W_ = Frame.wall(a, c, z - .022).at(u, 0, 0); g.plate(arr([(-.05, .012), (-.05, .004), (.03, -.086), (.077, -.104), (.124, -.07), (.142, .012), (.134, .012), (.118, -.064), (.076, -.094), (.034, -.078)]), -.011, .011, b.sty['gutter'], F=Frame(W_.o, W_.A[2], W_.A[1]), back=True, bevel=0, w=.55); g.box(-.011, .011, .006, .013, -.03, .138, b.sty['gutter'], F=W_, bevel=0, w=.55)
    r.eaves = types.MethodType(draw, r); return r


def pipe(w, u, v1, v0=None, out=.075, head=True, a=.045, d=.034, mat=None):
    """Square downpipe with a leader head, straps and a shoe."""
    b = w.b; g = b.g; m = mat or BRONZE; lod = b.lod
    if lod == 2: return w
    v0 = b.ground(*w.xy(u, .3)) - .1 if v0 is None else v0
    if lod == 1: g.box(-a, a, v0, v1, .02, .09, m, F=w.F.at(u, 0, 0), skip='du', bevel=0); return w
    F = w.F.at(u, 0, 0); g.box(-a, a, v0 + .22, v1 - .05, out - d, out + d, m, F=F, skip='du', bevel=.006, w=.5); g.tube([F.p((0, v0 + .24, out)), F.p((0, v0 + .12, out)), F.p((0, v0 + .05, out + .14))], .042, m, square=True, n=4)
    if head:
        H = [(-.055, 0), (.055, 0), (.075, .05), (.12, .13), (.12, .24), (.135, .25), (.135, .275), (-.135, .275), (-.135, .25), (-.12, .24), (-.12, .13), (-.075, .05)]; g.plate(arr(H), .015, .165, 'copper_patina', F=F.at(0, v1 - .06, 0), back=True, bevel=.006, w=.6)
        for sg in (-1, 1): g.ball((sg * .07, v1 + .115, .168), .014, 'copper_patina', F=F, n=6)
    for v in np.arange(v0 + .9, v1 - .4, 1.9): g.box(-a - .035, a + .035, v - .022, v + .022, .0, out + d + .007, m, F=F, skip='d', bevel=.003, w=.5)
    return w


# ------------------------------------------------------------------ dormers
def shed(b, r, side, u, z=None, n=2, rows=5, wall=.12, pitch=7, end=.16):
    """Copper dormer with a low shed roof: leaded casements in a copper frame, slate on the cheeks. u along the eave from its left end, z = foot of the window."""
    f = r.face(side); d = unit(f.p1 - f.p0); inn = arr([-d[1], d[0]]); gw = n * (3 * Q + .11) - .11; w = gw + 2 * end; h = rows * .186 + .2; g = b.g; lod = b.lod; o = (z - .1 - f.z0) / f.tan; p = f.p0 + d * u + inn * o; zb = f.z(*p); zt = zb + h + .1; t = math.tan(rad(pitch)); run = (zt + .06 - zb) / (f.tan - t); Fw = Frame((*(p - d * 0), zb), (*d, 0), (0, 0, 1)); C = b.sty['gutter']; back = lambda x, y, q: Fw.p((x, y, -q))
    ck = b.sty['roof']
    for sg in (-1, 1):   # cheeks: slate courses
        x = sg * w / 2
        if lod: g.face([back(x, -.05, 0), back(x, zt - zb, 0), back(x, zt - zb + run * t, run)], ck, n=Fw.v((sg, 0, 0)), w=.45); continue
        for i in range(int((zt - zb) / .17) + 1):
            y0, y1 = i * .17 - .04, min((i + 1) * .17 - .04, zt - zb + .02); q1 = lambda y: min(run, max(.02, (y) / (f.tan - 0))); e = .012; P = [back(x + sg * (.004 + e), y0, .02), back(x + sg * .004, y1, .02), back(x + sg * .004, y1, max(.03, y1 / f.tan)), back(x + sg * (.004 + e), y0, max(.025, y0 / f.tan))]
            if y1 - y0 > .03: g.face(P, ck, n=Fw.v((sg, 0, 0)), w=.45)
        g.box(x - .035, x + .035, -.06, zt - zb, -.05, .03, C, F=Fw, bevel=.006, w=.5)
    # front: copper apron, frame, lights
    X = [-gw / 2 + i * (3 * Q + .11) for i in range(n)]; y0 = .14; hh = rows * .186; H = [rect(x - FR, y0 - FR, x + 3 * Q + FR, y0 + hh + FR) for x in X]
    if lod: g.glass(rect(-w / 2, 0, w / 2, zt - zb), .0, (w, zt - zb), F=Fw, lights=(n, 1), bar=.12, frame=.12, color=MATBY[C if isinstance(C, str) else C[0]]['albedo'])
    else:
        g.plate(Polygon(rect(-w / 2, -.06, w / 2, zt - zb)).difference(shapely.unary_union([Polygon(q) for q in H])), -.09, .0, C, F=Fw, chamfer=(.02, .02), w=.5); g.panes += 1; room = g.panes
        for i, (q, x) in enumerate(zip(H, X)):
            inn_ = offset(q, -FR); g.plate(Polygon(q, [inn_[::-1]]), -.08, -.03, STEEL, F=Fw, bevel=.003); g.glass(offset(q, -FR * .8), -.05, (gw, hh), F=Fw, org=(-gw / 2, y0), lights=(max(1, round(gw / Q)), rows), room=room, bar=.0095, color=LEAD_CAME)
        g.box(-w / 2 - .02, w / 2 + .02, y0 - FR - .05, y0 - FR, -.02, .05, C, F=Fw, bevel=.008, w=.6); g.sweep([(-w / 2 - .02, .02), (-w / 2 - .02, -.0), (w / 2 + .02, 0), (w / 2 + .02, .02)], [(0, 0), (.02, 0), (.03, .03), (.075, .055), (.075, .085), (0, .085)], C, F=Frame(Fw.p((0, zt - zb - .1, 0)), Fw.A[0], -Fw.A[2], (0, 0, 1)), w=.5)
    # roof: copper sheet with standing seams, returning into the slates
    a = w / 2 + .1; q0, q1 = -.13, run + .05; zz = lambda q: zt - zb + .03 + q * t; P = [back(-a, zz(q0), q0), back(a, zz(q0), q0), back(a, zz(q1), q1), back(-a, zz(q1), q1)]; nn = unit(Fw.v((0, 1, t)) * [1, 1, 1]); nn = unit(np.cross(arr(P[1]) - P[0], arr(P[3]) - P[0])); g.face(P, C, n=nn, w=.5)
    if lod: return
    g.face([back(-a, zz(q0) - .035, q0), back(a, zz(q0) - .035, q0), back(a, zz(q0), q0), back(-a, zz(q0), q0)], C, n=Fw.v((0, 0, 1)), w=.55); g.face([back(-a, zz(q0) - .035, q0), back(a, zz(q0) - .035, q0), back(a, zz(.1) - .035, .1), back(-a, zz(.1) - .035, .1)], C, n=Fw.v((0, -1, 0)), w=.4)
    for sg in (-1, 1): g.face([back(sg * a, zz(q0) - .035, q0), back(sg * a, zz(q1) - .035, q1), back(sg * a, zz(q1), q1), back(sg * a, zz(q0), q0)], C, n=Fw.v((sg, 0, 0)), w=.5)
    for x in np.linspace(-a + .01, a - .01, max(3, int(round(2 * a / .5)) + 1)): g.tube([back(x, zz(q0) + .008, q0 + .005), back(x, zz(q1) + .008, q1)], .009, C, n=5)


def vent(b, r, side, u, v, h=.35, mat='copper_brown'):
    """Soil pipe through the slates."""
    if b.lod: return
    F = r.face(side).frame().at(u, v); p = F.o; b.g.lathe([(.075, -.15), (.075, h), (.062, h), (.062, h - .1)], mat, Frame(p), seg_=10); b.g.lathe([(.16, -.1), (.1, .09), (.08, .1)], 'lead', Frame(p), seg_=10)


# ------------------------------------------------------------------ gothic pieces
def tabernacle(b, F, w=.72, h=1.75, d=.12, mat=None):
    """Gabled niche on the face of a buttress. F: wall frame at the middle of its foot."""
    g = b.g; m = mat or OLD; a = w / 2; hb = h - a * 1.15
    if b.lod: g.plate(arr([(-a, 0), (a, 0), (a, hb), (0, h), (-a, hb)]), -.05, .05, m, F=F, bevel=0); return
    def make(p):
        nw = w * .27; A = np.concatenate([[(-nw, .2), (nw, .2)], arch(2 * nw, hb * .72, 'pointed', nw * 1.35, 8)]); O = Polygon([(-a, 0), (a, 0), (a, hb), (0, h - .06), (-a, hb)]); H = Polygon(A)
        p.plate(O.difference(H), -d, .035, m, chamfer=(.03, .035), w=.5); p.plate(Polygon(A).buffer(.01), -d - .02, -d, m, sides=False, bevel=0, w=.75, tint=(.8, .8, .8)); p.sweep([(-nw - .05, 0), (nw + .05, 0)], [(-d, .0), (.03, -.0), (.03, .05), (-d, .13)], m, F=UP.at(0, 0, .15), w=.65)      # sill of the niche
        for sg in (-1, 1): p.box(sg * a - .055 * (sg > 0), sg * a + .055 * (sg < 0), .0, hb - .02, .03, .075, m, bevel=.014, w=.5); p.box(sg * a - .07 * (sg > 0), sg * a + .07 * (sg < 0), hb - .06, hb + .03, .025, .092, m, bevel=.012)
        G = arr([(a + .035, hb - .0), (0, h), (-a - .035, hb - .0)]); p.sweep(G, [(.0, -.02), (.0, .07), (.03, .105), (.06, .105), (.085, .07), (.085, -.05)][::-1], m, w=.6, turn=5)
        for t in (.3, .68):   # crockets
            for sg in (-1, 1): q = arr([sg * a * (1 - t), hb + (h - hb) * t + .09]); p.ball((*q, .055), .042, m, n=6, squash=.8)
        p.ball((0, h + .1, .05), .06, m, n=8); p.box(-.03, .03, h - .02, h + .08, .02, .08, m, bevel=.01); T = arr([(-.11, hb + .06), (.11, hb + .06), (0, hb + .06 + .2)]); p.plate(T, .03, .05, m, bevel=.012)
        s_ = shapely.unary_union([Polygon(circle(sg * nw * .46, hb * .72 + nw * .52, nw * .42, 12)) for sg in (-1, 1)]); p.plate(Polygon(arch(2 * nw, hb * .72, 'pointed', nw * 1.35, 8)).difference(s_).difference(Polygon(rect(-nw, 0, nw, hb * .72 + nw * .2))), -.05, -.005, m, bevel=.006)      # cusps
    g.merge(b.cached(('tab', w, h, d), make, 2), F)


def gablet(b, F, w, d0, d1, h=.34, mat=None):
    """Saddle-back offset of a buttress: a little gable facing out. F: wall frame at the middle of its foot, d1 its depth, d0 where the next stage stands."""
    m = mat or OLD; g = b.g; a = w / 2 + .025; e = .035
    if b.lod: g.plate(arr([(-a, 0), (a, 0), (a, h * .4), (0, h * .4 + a * .95), (-a, h * .4)]), d0 - .05, d1 + e, m, F=F, bevel=0, w=.55); return
    g.plate(arr([(-a, 0), (a, 0), (a, h * .42), (0, h * .42 + a * .95), (-a, h * .42)]), d0 - .05, d1 + e, m, F=F, bevel=.012, w=.6, tint=tone(g, .06)); g.plate(arr([(-a * .5, h * .42 - .02), (a * .5, h * .42 - .02), (0, h * .42 + a * .42)]), d1 + e - .004, d1 + e + .008, m, F=F, bevel=.004, w=.6)


def merlons(b, a, c, z, n, gap=.24, h=.85, t=.36, mat=None, cap=None, ends=(0, 0), hi=(0, 0), drop=0., g=None):
    """Battlements along one straight side seen from outside, a to c: n merlons with narrow slots, sloped caps of the wall stone. hi: extra height of the first and last."""
    g = g or b.g; m = mat or b.sty['wall']; cp = cap or ('bluestone_smooth', (1.15, 1.1, .98)); a, c = arr(a), arr(c); L = np.linalg.norm(c - a); W_ = Frame.wall(a, c, z); mw = (L - gap * (n - 1)) / n
    if b.lod == 2: return
    d = unit(c - a); nn = arr([d[1], -d[0]]); F = Frame((*a, z), (*d, 0), (*(-nn), 0))
    for i in range(n):
        u0 = i * (mw + gap); u1 = u0 + mw; hh = h + (hi[0] if i == 0 else hi[1] if i == n - 1 else 0) + (g.rng.uniform(-.02, .02) if b.lod == 0 else 0); g.box(u0, u1, 0, t, -.02, hh, m, F=F, skip='du', bevel=.014, w=.5, uv=(g.rng.uniform(0, 3), 0))
        k = cuts(g.rng, u0 - .03, u1 + .03, .62) if b.lod == 0 else [u0, u1]
        for p, q in zip(k[:-1], k[1:]): G = Frame(W_.p((0, hh, 0)), W_.A[2], W_.A[1]); x = sorted((p + .003, q - .003)); sg = 1 if G.A[2] @ W_.A[0] > 0 else -1; e = sorted((x[0] * sg, x[1] * sg)); g.plate(arr([(-t - .03, 0), (.045, 0), (.045, .035), (-t * .35, .12), (-t - .03, .06)]), e[0], e[1], cp, F=G, back=True, bevel=.008 if b.lod == 0 else 0, w=.65, tint=tone(g, .09) if b.lod == 0 else None)
        if i < n - 1 and b.lod == 0: G = Frame(W_.p((0, .0, 0)), W_.A[2], W_.A[1]); sg = 1 if G.A[2] @ W_.A[0] > 0 else -1; e = sorted((u1 * sg, (u1 + gap) * sg)); g.plate(arr([(-t - .02, -.06), (.03, -.06), (.03, -.02), (-t - .02, .05)]), e[0], e[1], cp, F=G, back=True, bevel=0, w=.75)


class Oak(Door):
    """Varnished oak door of two narrow leaves with small lights, under a pointed limestone frame with toothed jambs."""
    def __init__(s, w=1.15, h=2.25, head='tudor', rise=None, sw=.27, notices=True, mould=.075, hood=True, **k): super().__init__(w, h, head, rise=rise, leaves=2, style='panel', recess=.3, splay=0, surround=(), **k); s.sw, s.notices, s.mould, s.hd, s.over = sw, notices, mould, hood, None; s.margin = sw + .1; s.low = 0
    def cuts(s, lod): return [Cut(s.ring(lod), .3, 0, s.trim or 'trim', bottom=True)]
    def leaf(s, g, q, z, m, i):
        """Vertical oak panels, one small leaded light, iron pull, kick plate."""
        x0, y0, x1, y1 = bbox(q); w, h = x1 - x0, y1 - y0; st = .085; I = poly(offset(q, -st)); lx = (x0 + st, x1 - st); ly = (y0 + 1.42, min(y0 + 1.86, y1 - .22)); Lt = I.intersection(sbox(lx[0], ly[0], lx[1], ly[1])); H = [Lt]; n = 2
        for k in range(n): a = lx[0] + (lx[1] - lx[0]) * k / n + (.02 if k else 0); c = lx[0] + (lx[1] - lx[0]) * (k + 1) / n - (0 if k == n - 1 else .02); H.append(I.intersection(sbox(a, y0 + .3, c, ly[0] - .1)))
        up = I.intersection(sbox(lx[0], ly[1] + .09, lx[1], 99)); H += [up] if not up.is_empty and up.area > .01 else []; g.plate(poly(q).difference(shapely.unary_union(H)), z - .05, z, m, bevel=.006, uv=(g.rng.uniform(0, 1), g.rng.uniform(0, 1)))
        for p in H[1:]:
            for R in polys(p): g.plate(offset(R[0], .004), z - .05, z - .022, m, sides=False, bevel=0, tint=tone(g, .12)); g.plate(offset(R[0], -.022), z - .03, z - .012, m, chamfer=(.018, .009), tint=tone(g, .12))
        for R in polys(Lt): g.glass(offset(R[0], .008), z - .03, (lx[1] - lx[0], ly[1] - ly[0]), org=(lx[0], ly[0]), lights=(2, 3), bar=.01, color=LEAD_CAME)
        g.box(x0 + .02, x1 - .02, y0 + .02, y0 + .24, z, z + .004, ('metal_dark', (1.6, 1.4, 1.0)), bevel=.002); hx = x1 - .045 if i == 0 else x0 + .045; g.tube([(hx, .92, z), (hx, .92, z + .05), (hx, 1.2, z + .05), (hx, 1.2, z)], .011, 'iron_black', n=6); g.box(hx - .022, hx + .022, .86, 1.26, z, z + .005, 'iron_black', bevel=.002)
        sx = x0 if i == 0 else x1
        for y in (.32, 1.18, 1.98):
            if y < h - .1: e = .85 * w * (1 if i == 0 else -1); g.plate(ccw([(sx, y - .025), (sx + e * .82, y - .016), (sx + e, y), (sx + e * .82, y + .016), (sx, y + .025)]), z, z + .007, 'iron_black', bevel=.002)
        if s.notices and g.rng.random() < .8: c = (lx[0] + lx[1]) / 2 + g.rng.uniform(-.02, .02); y = ly[0] - .05 - g.rng.uniform(.18, .3); g.box(c - .1, c + .1, y - .13, y + .13, z, z + .002, ('paint_smooth', '#e9e7df'), bevel=0)
    def draw(s, g, lod):
        T = s.trim or g.sty['trim']; s.fill(g, lod)
        if lod == 2: return
        P = lambda e, n=10: np.concatenate([[(s.w / 2 + e, 0)], head_path_(s.w, s.h, s.head, s.rise, e, n), [(-s.w / 2 - e, 0)]])
        if lod: A, C = P(0, 3), P(s.sw, 3); g.plate(np.concatenate([A, C[::-1]]), -.05, .02, T, bevel=0); return
        # moulded inner order in the reveal, then flat stones round it, voussoirs in the head, a hood
        g.sweep(P(.0), arr([(.0, -.29), (-.05, -.29), (-.05, -.2), (-.03, -.15), (-.03, -.12), (.0, -.09)]), T, turn=40, smooth=45, bevel=.004, w=.45)
        A, C = P(.004), P(s.sw); r = g.rng; sp = s.h - rise_(s.head, s.w, s.rise)
        for sg in (-1, 1):
            y = 0; long = r.random() < .5
            while y < sp - 1e-6: t = r.uniform(.26, .42); t = sp - y if sp - y - t < .18 else t; q = s.sw + (.12 if long else 0); x0, x1 = sorted((sg * (s.w / 2 + .004), sg * (s.w / 2 + q))); piece(g, x0, y, x1, y + t, -.06, .012, T); y += t; long = not long
        if s.head == 'flat':     # lintel in two stones
            c = r.uniform(-.15, .15); piece(g, -s.w / 2 - s.sw, s.h + .004, c, s.h + s.sw, -.06, .012, T); piece(g, c, s.h + .004, s.w / 2 + s.sw, s.h + s.sw, -.06, .012, T)
        else:
            n = 4; hp = head_path_(s.w, s.h, s.head, s.rise, .004, 16); hq = head_path_(s.w, s.h, s.head, s.rise, s.sw, 16)
            ix = np.unique(np.round(np.linspace(0, len(hp) - 1, 2 * n + 1)).astype(int))
            for a, c in zip(ix[:-1], ix[1:]): R = np.concatenate([hp[a:c + 1], hq[a:c + 1][::-1]]); g.plate(Polygon(ccw(R)).buffer(-.002, join_style='mitre'), -.06, .012 + r.uniform(-.002, .002), T, bevel=.005, tint=tone(g, .07), w=.42)
        if s.hd: h2 = head_path_(s.w, s.h, s.head, s.rise, s.sw - .01, 12); g.sweep(np.concatenate([[h2[0] - [0, .12]], h2, [h2[-1] - [0, .12]]]), arr([(.085, 0), (.085, .012), (.065, .06), (.035, .085), (.01, .07), (0, .02), (0, 0)]), T, turn=40, w=.6, tint=tone(g, .05))


def rise_(head, w, rise): return rise if rise is not None else {'pointed': w * .866, 'tudor': w * .28, 'round': w / 2, 'flat': 0}[head]
def head_path_(w, h, head, rise, e, n):
    if head == 'flat': return arr([(w / 2 + e, h + e), (-w / 2 - e, h + e)])
    H = arch(w, h - rise_(head, w, rise), head, rise_(head, w, rise), n); return offset(H, e, closed=False) if e else H
def oak(**k): return Oak(**k)


def lantern(b, F, reach=.42, s=1.0):
    """Wrought bracket lantern on a wall: six-sided, with amber glass. F: wall frame at the back plate."""
    x, y, z = F.p((0, .12 * s, reach)); b.lamp(float(x), float(y), float(z), .8)
    if b.lod:
        if b.lod == 1: b.g.box(-.1 * s, .1 * s, -.05 * s, .3 * s, reach - .1 * s, reach + .1 * s, 'iron_black', F=F, bevel=0)
        return
    def make(p):
        G = Frame((0, 0, reach), (1, 0, 0), (0, 0, -1), (0, 1, 0)); p.box(-.055, .055, -.13, .13, 0, .018, 'iron_black', bevel=.006); p.tube([(0, .06, .01), (0, .1, .12), (0, .33 * s, .2), (0, .4 * s, reach - .06), (0, .37 * s, reach)], .013, 'iron_black', n=6); p.tube([(0, -.09, .01), (0, -.06, .1), (0, .1, .16), (0, .3 * s, .2)], .009, 'iron_black', n=5)
        p.lathe([(.03 * s, -.1 * s), (.062 * s, -.07 * s), (.07 * s, -.05 * s)], 'iron_black', G, seg_=6, bevel=0); p.lathe([(.066 * s, -.05 * s), (.1 * s, .2 * s)], ('spandrel_glass', (6., 4.2, 2.0)), G, seg_=6, bevel=0, smooth=5, w=0); p.lathe([(.115 * s, .2 * s), (.12 * s, .215 * s), (.075 * s, .285 * s), (.03 * s, .31 * s), (.022 * s, .37 * s), (0, .39 * s)], 'iron_black', G, seg_=6, bevel=0, smooth=20)
        for i in range(6): a = TAU_ * i / 6; p.tube([G.p((.07 * s * math.cos(a), .07 * s * math.sin(a), -.05 * s)), G.p((.105 * s * math.cos(a), .105 * s * math.sin(a), .2 * s))], .0055, 'iron_black', n=4, square=True)
    b.g.merge(b.cached(('lantern', reach, s), make), F)
TAU_ = 2 * math.pi


# ------------------------------------------------------------------ roofs with gables that keep their stone
def gabled(b, m, gables, pitch=50., ridge=None, ov=.22, verge=.09, gutter=True, bed=True, coped=False, **k):
    """Slate roof of the group. gables: sides that stay upright."""
    kw = dict(dict(overhang=ov, verge=verge, eave=None, cap='metal', thick=.055), **k)
    if coped: kw.update(parapet=.07, cope_h=.1, kneeler=False, wall_t=.34, apex=False)
    r = m.roof('gable', pitch, gables=gables, ridge=ridge, **kw); return eaves(r, gutter, bed)


def grid(b, step=1.6):
    """Cut every wall into pieces of about `step` metres at LOD0: hidden parts are then removed piece by piece and leave no holes. Call last."""
    if b.lod: return
    k = b.g.base
    for m in b.masses:
        for w in m.walls:
            if not w.on: continue
            top = max([w.z1] + [q[1] for q in (w.top or [])]) if w.top else w.z1
            for u in np.arange(step, w.L - step * .4, step): w.drips.append((u + 500., 500., -500., k, 1.))
            for v in np.arange(w.z0 + step, max(top, w.z1 + 6) - .2, step): w.drips.append((9e3, 1., v, k, -1e4))


def through(b, reach=.45):
    """Gables and bays stand a hand in front of the wall they belong to: carry their openings on through that wall. Call when every window is placed."""
    A = [w for m in b.masses for w in m.walls if w.on and (w.ops or w.holes)]; B = [w for m in b.masses for w in m.walls if w.on]
    for a in A:
        for c in B:
            if a.m is c.m or a.n @ c.n < .9995: continue
            d = (a.p0 - c.p0) @ c.n
            if not .0005 < d < reach: continue
            for op, u, v in list(a.ops):
                x = float((a.xy(u) - c.p0) @ c.d); h = op.w / 2 + .03
                if x + h < .02 or x - h > c.L - .02: continue
                lo = 0 if isinstance(op, Door) else -.03; R = rect(max(-h, .02 - x), lo, min(h, c.L - .02 - x), op.h + .03)
                if op.w > .25: c.holes.append((Cut(R, .75), x, v))


def finish(b):
    """Last call of every building of the group."""
    through(b); grid(b)


def at(w, x=None, y=None):
    """Distance along a wall of the point with this x (or y) of the building."""
    return float((arr([w.p0[0] if x is None else x, w.p0[1] if y is None else y]) - w.p0) @ w.d)


def plinth(b, m, z, sides=None, out=.11, foot=None, need=1, moulding=True):
    """Projecting foot of the wall in wall stone, under a weathered limestone moulding whose top is at z, with a limestone course on the ground."""
    W_ = [m[q] if not hasattr(q, 'F') else q for q in sides] if sides else [w for w in m.walls if w.on]; ids = {w.i for w in W_}
    if b.lod > need: return m
    def run():
        for path, closed in m.runs(ids, z - .5, z - .1, False):
            g = b.g; lo = min(b.ground(*p) for p in path) - .5; mt = m.mat if m.tint is None else (m.mat, m.tint)
            g.sweep(path, [(0, lo), (out, lo), (out, z - .2), (0, z - .2)], mt, closed=closed, u0=3.1, bevel=.012 if b.lod == 0 else 0, w=.5)
            if moulding: lay(g, path, [(0, -.27), (out + .012, -.27), (out + .03, -.235), (out + .055, -.225), (out + .06, -.15), (out + .035, -.11), (out - .03, -.045), (0, .02)] if b.lod == 0 else [(0, -.25), (out + .05, -.25), (out + .05, -.14), (0, .02)], z, closed, OLD, w=.62)
            if b.lod == 0 and foot is not None: lay(g, path, [(0, -.5), (out + .035, -.5), (out + .035, .0), (out - .01, .045), (0, .05)], foot, closed, OLD, w=.7)
    b.extras.append(run); return m


STEP = [(0, -.025), (.028, 0), (.05, .012), (.056, .03), (.056, .14), (-.13, .27)]     # string course over which the wall steps back
