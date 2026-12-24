"""Victorian polychrome brickwork: parts of the brick group (Sage Hall, Barnes Hall, A. D. White House ...).
    from kit import *
    from kit_ext import brick as bk

Openings (put on walls like the kit's windows): Arcs (1 to n pointed or round arches on colonnettes, voussoirs in two colours),
Roundel (two lights and a roundel under one big arch), Sashes (rectangular sashes, one lintel, a relieving arch).
On walls: line, dashes, crosses, bars, checks (coloured courses that stop at openings), corbels (brick corbel table), string (stone sill course).
On roofs: hipcap, slope, dormer (timber, one or two lights), cresting. Loose: colonnette, finials."""
import math
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon, box as sbox
from kit import *
from kit import openings as op, profiles as pf
from kit.core import Geo, WORLD, seg

CREAM = ('limestone_smooth', (1.28, 1.27, 1.12))          # white-painted looking arch stones and stripes
BLACK = ('brick_brown', (.36, .46, .62))                  # tarred brick courses
BROWN = ('sandstone_red', (1.45, 2.0, 2.15))              # lintels, sills, shafts: pinkish brown stone
CAPST = ('sandstone_buff_smooth', (.82, .92, .98))        # carved capitals, greyer
TIMBER = ('paint_smooth', '#5e4a42')                      # dormers and bays, painted the brown of the stone
SASH = ('paint_smooth', '#66716c')                        # sashes, grey green
IRON = 'iron_black'
UP = op.UP                                                # plan frame inside an opening: x right, y into the wall, z up


def arc(a, rise, n=8, x=0, y=0, kind='pointed'):
    """Arch line from the right springing over to the left one, half width a."""
    return arch(2 * a, 0, kind, rise, n) + [x, y]


def tn(g, k=.07): return op.tone(g, k)


def geo_like(g): q = Geo(g.lod, int(g.rng.integers(1 << 30)), g.base, g.bevel); q.default = g.default; q.sty = g.sty; q.wallmat = getattr(g, 'wallmat', None); return q


# ------------------------------------------------------------------ rings round arches
def vring(g, lo, d, n, mats, z0=-.05, z1=.012, clip=None, joint=.006, proud=.004, first=0):
    """Voussoirs along the line lo (right to left over the crown), d deep, n of them, materials in turn. Every stone sits a little differently."""
    per = max(1, int(round(14 / n))) if g.lod == 0 else 1; L = op.resample(lo, n * per); H = offset(L, d, closed=False)
    for i in range(n):
        m = mats[(i + first) % len(mats)]; a, b = L[i * per:(i + 1) * per + 1].copy(), H[i * per:(i + 1) * per + 1].copy()
        if g.lod:
            if m is None or (isinstance(m, (tuple, list)) and m[0].startswith('brick')) or (isinstance(m, str) and m.startswith('brick')): continue
            P = poly(np.concatenate([a, b[::-1]])); P = P if clip is None else P.intersection(clip)
            if not P.is_empty: g.plate(P, 0, z1 + .012, m, sides=False, bevel=0)
            continue
        t0, t1 = unit(a[1] - a[0]) * joint / 2, unit(a[-1] - a[-2]) * joint / 2; a[0] += t0; b[0] += t0; a[-1] -= t1; b[-1] -= t1; P = poly(np.concatenate([a, b[::-1]])); P = P if clip is None else P.intersection(clip)
        if P.is_empty or P.area < 1e-4: continue
        c = arr(P.centroid.coords[0]); t = unit(L[(i + 1) * per] - L[i * per]); r = arr([t[1], -t[0]]); F = Frame((*c, 0), (*r, 0), (*t, 0)); A = np.stack([r, t], 1)
        for R in polys(P): g.plate((R[0] - c) @ A, z0, z1 + g.rng.uniform(-proud, proud), m, F=F, bevel=.006, tint=tn(g))


def ring(g, lo, d, mat, z0=-.03, z1=.008, clip=None):
    """A plain strip that follows the arch: a black brick course, a cream hood."""
    if g.lod: return
    P = poly(np.concatenate([lo, offset(lo, d, closed=False)[::-1]])); P = P if clip is None else P.intersection(clip); [g.plate(R[0], z0, z1, mat, bevel=.003) for R in polys(P)]


def rings(g, a, rise, spec, x=0, y=0, clip=None, z0=-.05, k=8, inset=.012, kind='pointed'):
    """All rings of one arch, from the inside out. spec: ('v', depth, count, mats?) two-coloured voussoirs, ('c', depth, count) cream stones, ('k', depth) black brick, ('b', depth) the wall's own brick on edge."""
    lo = arc(a - inset, rise - inset * 1.2, k if g.lod == 0 else 3, x, y, kind); wm = g.wallmat
    for i, s in enumerate(spec):
        d = s[1] + (inset if i == 0 else 0)
        if s[0] == 'v': vring(g, lo, d, s[2], s[3] if len(s) > 3 else (CREAM, wm), z0, clip=clip)
        elif s[0] == 'c': vring(g, lo, d, s[2] if len(s) > 2 else 9, (s[3] if len(s) > 3 else CREAM,), z0, clip=clip, z1=.016, joint=.004)
        elif s[0] == 'b': vring(g, lo, d, s[2] if len(s) > 2 else 24, (wm,), z0, clip=clip, z1=.006, joint=.007, proud=.0015)
        else: ring(g, lo, d, BLACK, clip=clip)
        lo = offset(lo, d, closed=False)


# ------------------------------------------------------------------ colonnette
def leaf(g, F, w, h, curl, mat, n=3, m=4):
    X = np.linspace(-1, 1, n); P = [[(x * w / 2 * (.75 + .5 * math.sin(t * 2.6)) * (1 if t < .95 else .55), h * (t if t < .9 else .9 + (t - .9) * .1), .01 + curl * t ** 2.4 + (1 - x * x) * w * .12) for x in X] for t in np.linspace(0, 1, m)]; P = arr(P); g.skin(np.concatenate([P, P[:, ::-1] - [0, 0, .015]], 1), mat, F)


def colonnette(g, h, r=.085, F=None, cap=.3, base=.2, shaft=BROWN, stone=CAPST, block=.12, bw=.3, bd=.3, leaves=8):
    """Shaft with a moulded base, a leafy capital and an impost block on top. F: plan frame at its foot (z up)."""
    f = F or WORLD; R = r * 1.9
    if g.lod == 2: return
    if g.lod: g.box(-r, r, -r, r, 0, h, shaft, F=f, skip='bud', bevel=0); return
    b = base; g.box(-R, R, -R, R, 0, b * .35, stone, F=f, skip='d', bevel=.008); g.lathe([(r * 1.7, b * .35), (r * 1.85, b * .48), (r * 1.7, b * .62), (r * 1.3, b * .68), (r * 1.25, b * .8), (r * 1.42, b * .88), (r * 1.3, b * .97), (r * 1.02, b)], stone, f, seg_=12, bevel=0, smooth=50)
    c = h - block - cap; g.lathe([(r * 1.02, b), (r, (b + c) / 2), (r * .97, c)], shaft, f, seg_=14, bevel=0, tint=tn(g, .05)); g.lathe([(r * .98, c - .035), (r * 1.18, c - .03), (r * 1.18, c - .005), (r * 1.0, c), (r * 1.05, c + cap * .4), (r * 1.6, c + cap * .86)], stone, f, seg_=12, bevel=0, smooth=50)
    for i in range(leaves): leaf(g, f.turn(360 * i / leaves) * Frame((r * 1.02, 0, c + .01), (0, 1, 0), (0, 0, 1)), r * 1.05, cap * (.8 if i % 2 else .62), r * (.95 if i % 2 else .7), stone)
    q = R * 1.02; g.box(-q, q, -q, q, c + cap * .84, c + cap, stone, F=f, bevel=.012); g.box(-bw / 2, bw / 2, -bd / 2, bd / 2, h - block, h, stone, F=f, bevel=.01, tint=tn(g, .05))


# ------------------------------------------------------------------ openings
def sash(g, R, z, lights=(1, 1), frame=TIMBER, sashes=SASH, fw=.05, lit=None):
    """Box frame and a pair of sliding sashes inside the outline R, front of the frame at z."""
    if g.lod: op.glazed(g, R, z, 'sash', lights, mat=sashes, lit=lit); return
    g.plate(poly(R).difference(poly(offset(ccw(arr(R)), -fw))), z - .1, z, frame, bevel=.006); Q = offset(ccw(arr(R)), -fw); op.glazed(g, Q, z - .03, 'sash', lights, mat=sashes, lit=lit)


class Arcs(op.Opening):
    """n arches in a row standing on colonnettes; the wall behind them holds sashes. Origin: sill, middle of the group.
    pitch: arch to arch, a: half width of each arch, spring and rise above the sill, rings: see rings(), depth: front to the wall behind, pane: width and height of each sash,
    head: 'rect' (brick above a square sash) or 'arch' (glass up into the point)."""
    vary = True
    def __init__(s, n=3, pitch=1.21, a=.41, spring=1.62, rise=.66, rings=(('v', .27, 9), ('k', .05)), depth=.34, pane=(.57, 1.5), lights=(1, 1), r=.085, head='rect', kind='pointed', cap=.32, sill=BROWN, sill_h=0, frame=TIMBER, sashes=SASH, back=None, foot=.0, shaft=BROWN, stone=CAPST, bd=.3, lit=None):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.w = (n - 1) * pitch + 2 * a; s.h = spring + rise; s.over = sum(q[1] for q in rings); s.margin = 0; s.xs = (np.arange(n) - (n - 1) / 2) * pitch
    def ring(s, k):
        P = [(-s.w / 2, 0), (s.w / 2, 0)]
        for c in s.xs[::-1]: P += [tuple(q) for q in arc(s.a, s.rise, k, c, s.spring, s.kind)]
        return tidy(arr(P), colinear=0)
    def cuts(s, lod): return [] if lod == 2 or (lod and s.w < .9) else [Cut(s.ring((8, 2)[lod]), s.depth, 0, None, bottom=False)]
    def reach(s, lo, hi): return None if hi <= .02 or lo >= s.h + s.over else s.w / 2 + (s.over if hi > s.spring + .03 else 0)
    def block(s, v, lo, hi): r = s.reach(lo - v, hi - v); return (None, None) if r is None else (-r, r)
    def panes(s, c, k=6): p, q = s.pane; return rect(c - p / 2, s.foot, c + p / 2, s.foot + q) if s.head == 'rect' else np.concatenate([[(c - p / 2, s.foot), (c + p / 2, s.foot)], arc(p / 2, s.rise * p / 2 / s.a, k, c, s.spring, s.kind)])
    def clip(s, i):
        lo, hi = (s.xs[i] - s.pitch / 2 if i else -99), (s.xs[i] + s.pitch / 2 if i < s.n - 1 else 99); return sbox(lo + .002, -9, hi - .002, 99) if s.pitch / 2 < s.a + s.over else None
    def draw(s, g, lod):
        z = -s.depth; wm = s.back or g.wallmat
        if lod == 2:
            for c in s.xs: g.glass(rect(c - s.a * .8, .02, c + s.a * .8, s.spring + s.rise * .55), .02, (s.a * 1.6, s.h), org=(c - s.a * .8, .02), lights=(1, 2), bar=.05, frame=.05, color=(.12, .12, .11))
            return
        flat = lod and not s.cuts(1)
        if flat: z = .012
        else: g.plate(poly(s.ring((8, 2)[lod])).buffer(.012, join_style='mitre').difference(MultiPolygon([Polygon(s.panes(c, (6, 2)[lod])) for c in s.xs])) if lod == 0 else poly(s.ring(2)), z - .16, z, wm, bevel=0, sides=lod == 0, w=.3)
        for i, c in enumerate(s.xs):
            sash(g, s.panes(c, (6, 2)[lod]), z - .05 if lod == 0 else z + .015, s.lights, s.frame, s.sashes, lit=s.lit); rings(g, s.a, s.rise, s.rings, c, s.spring, s.clip(i), k=8, kind=s.kind)
        if lod == 0 and s.sill: g.box(-s.w / 2 + .002, s.w / 2 - .002, -.05, s.sill_h + .008, z - .02, -.002, s.sill, skip='lrd', bevel=.004)
        if s.r:
            for c in (s.xs[:-1] + s.xs[1:]) / 2: colonnette(g, s.spring - s.sill_h, s.r, UP.at(c, s.bd / 2 - .02, s.sill_h), cap=s.cap, bw=s.pitch - 2 * s.a - .004 if s.pitch - 2 * s.a > .16 else .3, bd=s.bd, shaft=s.shaft, stone=s.stone)


class Roundel(op.Opening):
    """Two lancets and a roundel in one great pointed arch. A, spring, rise: the great arch. a, gap: half width of a light and the solid between them; light_spring, light_rise; eye: (height of the centre, outer radius, inner radius)."""
    vary = True
    def __init__(s, A=.965, spring=1.6, rise=1.4, rings=(('v', .29, 11), ('k', .045), ('c', .11, 13), ('k', .05)), depth=.2, a=.36, gap=.36, light_spring=1.52, light_rise=.68, hood=.13, eye=(2.58, .35, .2), r=.085, deep=.3, cap=.32, lights=(1, 1), frame=TIMBER, sashes=SASH, field=None, sill=BROWN, stone=CAPST, shaft=BROWN, face=None):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.w = 2 * A; s.h = spring + rise; s.over = sum(q[1] for q in rings); s.margin = 0; s.xs = arr([-1, 1.]) * (a + gap / 2)
    def ring(s, k): return tidy(np.concatenate([[(-s.A, 0), (s.A, 0)], arc(s.A, s.rise, k, 0, s.spring)]), colinear=0)
    def cuts(s, lod): return [] if lod == 2 else [Cut(s.ring((10, 3)[lod]), s.depth, 0, None, bottom=False)]
    def reach(s, lo, hi): return None if hi <= .02 or lo >= s.h + s.over else s.A + (s.over if hi > s.spring + .03 else 0)
    def block(s, v, lo, hi): r = s.reach(lo - v, hi - v); return (None, None) if r is None else (-r, r)
    def lights_(s, c, k): return np.concatenate([[(c - s.a, 0), (c + s.a, 0)], arc(s.a, s.light_rise, k, c, s.light_spring)])
    def draw(s, g, lod):
        z = -s.depth; f = s.field or g.wallmat
        if lod == 2:
            for c in s.xs: g.glass(rect(c - s.a, .02, c + s.a, s.light_spring + s.light_rise * .5), .02, (s.a * 2, s.light_spring + .3), org=(c - s.a, .02), lights=(1, 2), bar=.05, frame=.05, color=(.12, .12, .11))
            g.plate(np.concatenate([arc(s.A + s.over * .9, s.rise + s.over, 2, 0, s.spring), arc(s.A, s.rise, 2, 0, s.spring)[::-1]]), 0, .02, CREAM, sides=False, bevel=0); return
        L = [s.lights_(c, (6, 2)[lod]) for c in s.xs]; ey, R, r = s.eye
        if lod: g.plate(s.ring(3), z - .02, z, f, sides=False, bevel=0); [g.glass(q, z + .012, (2 * s.a, s.light_spring + s.light_rise), org=(c - s.a, 0), lights=(1, 2), bar=.04, frame=.05, color=rgb(s.sashes[1])) for c, q in zip(s.xs, L)]; g.plate(poly(circle(0, ey, R, 10)).difference(poly(circle(0, ey, r, 8))), z, z + .03, CREAM, sides=False, bevel=0)
        else:
            S = poly(s.ring(10)).buffer(.012, join_style='mitre').difference(MultiPolygon([Polygon(q) for q in L] + [Polygon(circle(0, ey, r + .02, 16))])); g.plate(S, z - s.deep, z, f, bevel=0, w=.3)
            for c in s.xs:
                Q = s.lights_(c, 6); sash(g, offset(ccw(Q), .0), z - s.deep + .06, s.lights, s.frame, s.sashes)
                vring(g, arc(s.a - .01, s.light_rise - .012, 6, c, s.light_spring), s.hood, 7, (CREAM,), -s.depth - .1, z + .03, clip=sbox(-99, 0, -.003, 99) if c < 0 else sbox(.003, 0, 99, 99), joint=.004)
            T = foil(0, ey, r * .82, 4); g.plate(poly(circle(0, ey, R, 28)).difference(poly(circle(0, ey, r, 20))), z - .06, z + .035, CREAM, bevel=.012); g.plate(poly(circle(0, ey, r + .01, 20)).difference(T), z - .09, z - .02, CREAM, bevel=.008); g.plate(circle(0, ey, r + .01, 16), z - .13, z - .1, ('metal_dark', (.5, .5, .5)), sides=False, bevel=0)
            if s.sill: g.box(-s.A + .002, s.A - .002, -.05, .008, z - .1, -.002, s.sill, skip='lrd', bevel=.004)
        rings(g, s.A, s.rise, s.rings, 0, s.spring, k=10)
        if s.r: colonnette(g, s.light_spring, s.r, UP.at(0, s.depth + .02, 0), cap=s.cap, bw=max(.2, s.gap - .02), bd=.24, shaft=s.shaft, stone=s.stone)


class Sashes(op.Opening):
    """n rectangular sashes side by side: one stone lintel across them, a sill, a relieving arch with cream stones in it. col: a colonnette stands between them and the opening is one; else brick piers of width gap.
    relief: (rise, depth, number of cream stones) or None."""
    vary = True
    def __init__(s, n=2, w1=.72, h=2.0, gap=.45, lintel=.26, lap=.09, relief=(.36, .21, 6), depth=.3, lights=(2, 2), sill=True, sill_h=.13, sill_out=.07, col=None, frame=TIMBER, sashes=SASH, stone=BROWN, brick=None, kind='sash', lit=None, cream=CREAM, flat=False):
        s.__dict__.update({k: v for k, v in locals().items() if k not in ('s', 'sill')}); s.sil = sill; s.w = n * w1 + (n - 1) * gap; s.h = h; s.margin = 0; s.xs = (np.arange(n) - (n - 1) / 2) * (w1 + gap); s.top = h + (lintel or 0) + (relief[0] + relief[1] + .06 if relief else 0)
    def cuts(s, lod):
        if lod == 2 or (lod and not s.col and s.w1 < .8): return []
        return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), s.depth, 0, None, bottom=not s.sil)] if s.col else [Cut(rect(c - s.w1 / 2, 0, c + s.w1 / 2, s.h), s.depth, 0, None, bottom=not s.sil) for c in s.xs]
    def reach(s, lo, hi):
        if hi <= .02 - (s.sill_h if s.sil else 0) or lo >= s.top: return None
        r = s.w / 2 if hi > 0 else 0
        if s.sil and lo < 0: r = max(r, s.w / 2 + s.lap)
        if s.lintel and hi > s.h + .02: r = s.w / 2 + s.lap
        if s.relief and hi > s.h + s.lintel + .06: r = s.w / 2 + s.lap + .12
        return r
    def block(s, v, lo, hi): r = s.reach(lo - v, hi - v); return (None, None) if r is None else (-r, r)
    def drips(s): e = s.w / 2 + .05; return [(-e, .05, -s.sill_h, .75, 1.1), (e, .05, -s.sill_h, .75, 1.0)] if s.sil else []
    def draw(s, g, lod):
        W, h = s.w, s.h; z = -s.depth; cut = bool(s.cuts(lod)); wm = s.brick or g.wallmat
        if lod == 2:
            for c in s.xs: g.glass(rect(c - s.w1 / 2, .02, c + s.w1 / 2, h), .02, (s.w1, h), org=(c - s.w1 / 2, .02), lights=s.lights if s.kind != 'sash' else (s.lights[0], 2 * s.lights[1]), bar=.05, frame=.06, color=(.14, .14, .13))
            if s.lintel and s.w > 1.5: g.plate(rect(-W / 2 - s.lap, h, W / 2 + s.lap, h + s.lintel), 0, .02, s.stone, sides=False, bevel=0)
            return
        if s.col and lod == 0: g.plate(poly(rect(-W / 2 - .01, -.01, W / 2 + .01, h + .01)).difference(MultiPolygon([Polygon(rect(c - s.w1 / 2, 0, c + s.w1 / 2, h)) for c in s.xs])), z - .16, z, wm, bevel=0, w=.3)
        for c in s.xs:
            R = rect(c - s.w1 / 2, 0, c + s.w1 / 2, h)
            if s.kind == 'sash': sash(g, R, (z - (.05 if s.col else .0)) if lod == 0 else (z + .01 if cut else .015), s.lights, s.frame, s.sashes, lit=s.lit)
            else: op.glazed(g, R, z if lod == 0 else (z + .01 if cut else .015), s.kind, s.lights, .06, .03, s.sashes, lit=s.lit)
        if s.sil: op.sill(g, W, s.depth, s.stone, s.sill_h, s.sill_out, s.lap) if lod == 0 else g.plate(rect(-W / 2 - s.lap, -s.sill_h, W / 2 + s.lap, 0), 0, .04, s.stone, bevel=0)
        if s.lintel:
            e = W / 2 + s.lap; cut_ = np.linspace(-e, e, (s.n if s.n > 1 and s.col else 1 if e < 1 else 2) + 1)
            for a, b in zip(cut_[:-1], cut_[1:]): g.plate(rect(a + .002, h - .012, b - .002, h + s.lintel), -min(.22, s.depth), .014 + (g.rng.uniform(-.003, .003) if lod == 0 else .006), s.stone, bevel=.01, tint=tn(g, .06), sides=lod == 0)
        if s.relief:
            rs, d, nc = s.relief; e = W / 2 + s.lap - .02; A = arch(2 * e, h + (s.lintel or 0) + .05, 'segmental', rs, 8); m = 2 * nc - 1; L = op.resample(A, m * 2 if lod == 0 else m); per = 2 if lod == 0 else 1
            for i in range(0, m):   # cream stones, then narrower pieces of brick between them
                q = L[i * per:(i + 1) * per + 1]; vring(g, q, d, 1, (s.cream if i % 2 == 0 else wm,), joint=.006)
            ring(g, offset(A, d, closed=False), .055, BLACK)
        if s.col: colonnette(g, h - .0, s.col, UP.at(0, .13, 0), bw=s.gap + .02 if s.gap > .2 else .34, bd=.26, cap=.34, block=.26, stone=CAPST)


# ------------------------------------------------------------------ coloured courses on walls
def spans(w, v0, v1, pad=0.0, a=None, b=None):
    """Stretches of a wall between two heights that no opening (or its arch) takes."""
    I = [(0. if a is None else a, w.L if b is None else b)]
    for o, u, v in w.ops:
        p, q = o.block(v, v0, v1)
        if p is None: continue
        p, q = u + p - pad, u + q + pad; I = [x for i in I for x in ((i[0], min(i[1], p)), (max(i[0], q), i[1])) if x[1] - x[0] > .03]
    return I


def convex(w):
    q = w.m.walls[w.i - 1]; return q.on and q.d[0] * w.d[1] - q.d[1] * w.d[0] > .2


def line(w, v, h, mat=CREAM, out=.012, stone=0, a=None, b=None, lod=1):
    """One level strip of another colour, v = its lower edge. stone > 0: laid in pieces of about that length with joints."""
    g = w.b.g
    if g.lod > lod: return w
    for p, q in spans(w, v, v + h, 0, a, b):
        p -= out if p == 0 and convex(w) else 0
        if g.lod: g.plate(rect(p, v, q, v + h), 0, .02, mat, F=w.F, sides=False, bevel=0); continue
        n = max(1, int(round((q - p) / stone))) if stone else 1; X = np.linspace(p, q, n + 1)
        if n > 1: X[1:-1] += g.rng.uniform(-.12, .12, n - 1) * stone
        for x0, x1 in zip(X[:-1], X[1:]): g.plate(rect(x0 + (.0025 if n > 1 else 0), v, x1 - (.0025 if n > 1 else 0), v + h), -.02, out + (g.rng.uniform(-.0025, .0025) if stone else 0), mat, F=w.F, bevel=.004, tint=tn(g, .06) if stone else None, uv=(w.u0, 0) if mat[0].startswith('brick') else None)
    return w


def repeat(w, v, h, pitch, fn, pad=.05, a=None, b=None, out=.012):
    """Place fn(g, F, i) centred at even steps in every free stretch; F stands at the lower edge of the band."""
    for p, q in spans(w, v, v + h, 0, a, b):
        n = int((q - p - 2 * pad) / pitch + .3)
        if n < 1: continue
        x0 = (p + q) / 2 - (n - 1) * pitch / 2; [fn(w.b.g, w.F.at(x0 + i * pitch, v, 0), i) for i in range(n)]


def dashes(w, v, h, pitch=.42, size=(.15, .055), cream=CREAM, **k):
    """Cream course with small bricks set along its middle, a black course above and two below."""
    line(w, v, h, cream, stone=.9 if w.b.lod == 0 else 0, **k)
    if w.b.lod == 0: m = w.m.mat; repeat(w, v, h, pitch, lambda g, F, i: g.plate(rect(-size[0] / 2, h / 2 - size[1] / 2, size[0] / 2, h / 2 + size[1] / 2), .005, .0175, m, F=F, bevel=0, tint=tn(g, .15)), **{q: k[q] for q in ('a', 'b') if q in k}); line(w, v + h, .055, BLACK, .01, **k); line(w, v - .06, .055, BLACK, .01, **k); line(w, v - .19, .045, BLACK, .008, **k)
    return w


def crosses(w, v, h=.27, pitch=.56, cream=CREAM, **k):
    """Row of cream crosses and bow ties in the red brick."""
    t = h / 3
    A = shapely.unary_union([sbox(-.19, t, .19, 2 * t), sbox(-.075, 0, .075, h)]); B = shapely.unary_union([sbox(-.2, t, .2, 2 * t), sbox(-.2, 0, -.06, h), sbox(.06, 0, .2, h)])
    if w.b.lod == 2: return w
    if w.b.lod: line(w, v + .05, h - .1, (cream[0], arr(cream[1]) * [.72, .55, .5]), **k); return w
    repeat(w, v, h, pitch, lambda g, F, i: g.plate(A if i % 2 else B, -.02, .012, cream, F=F, bevel=.003, tint=tn(g)), **k); return w


def bars(w, v, h=.21, long=.5, pitch=.74, cream=CREAM, **k):
    """Pairs of short cream bars with a red course between them (tower, second floor)."""
    if w.b.lod == 2: return w
    if w.b.lod: line(w, v + .02, h - .04, (cream[0], arr(cream[1]) * [.72, .55, .5]), **k); return w
    repeat(w, v, h, pitch, lambda g, F, i: [g.plate(rect(-long / 2, y, long / 2, y + h * .36), -.02, .012, cream, F=F, bevel=.003, tint=tn(g)) for y in (0, h * .64)], **k); return w


def checks(w, v, h=.085, long=.13, pitch=.21, cream=CREAM, black=True, **k):
    """Fine row of cream headers with dark ones between them."""
    if w.b.lod == 2: return w
    if w.b.lod: line(w, v, h, (cream[0], arr(cream[1]) * [.6, .55, .5]), **k); return w
    if black: line(w, v, h, BLACK, .008, **k)
    repeat(w, v, h, pitch, lambda g, F, i: g.plate(rect(-long / 2, .004, long / 2, h - .004), -.01, .014, cream, F=F, bevel=.002, tint=tn(g)), pad=.0, **k); return w


STRING = [(0, -.27), (.028, -.27), (.045, -.25), (.045, -.215), (.028, -.2), (0, -.2)]
def string(m, v, sides=None, skip=(), mat=BROWN, roll=True):
    """Stone sill course with a weathered top, its lower edge undercut, and a brick roll a hand below it. v = its top at the wall."""
    P = [(0, -.135), (.05, -.135), (.075, -.12), (.082, -.05), (.07, -.03), (0, 0)]; m.band(P, v, mat=mat, sides=sides, skip=skip, over=False)
    if roll: m.band(STRING, v, mat=BLACK, sides=sides, skip=skip, over=False, lod=0)
    return m


def corbel_unit(p, h, pitch, mat, cream, steps=4, out=.17):
    """One brick corbel under the eave: courses that step out one by one; a cream header sits in the gap beside it."""
    c = h * .62 / steps; w0, w1 = pitch * .3, pitch * .62
    for i in range(steps): t = i / (steps - 1); w = lerp(w0, w1, t); d = lerp(.05, out, t); p.box(-w / 2, w / 2, h * .1 + i * c, h * .1 + (i + 1) * c + .001, -.03, d, mat, bevel=.004, skip='d', tint=op.tone(p, .09))
    if cream: p.plate(rect(pitch / 2 - pitch * .16, h * .42, pitch / 2 + pitch * .16, h * .6), -.02, .014, cream, bevel=.002)


def corbels(w, top, h=.5, pitch=.34, cream=None, out=.17, a=None, b=None, under=True, mat=None):
    """Corbel table under an eave at height top."""
    b_ = w.b; g = b_.g; m = mat or w.m.mat
    if g.lod == 2: return w
    p, q = (0. if a is None else a), (w.L if b is None else b); e = out if p == 0 and convex(w) else 0
    if g.lod: g.plate(rect(p - e, top - h * .5, q, top), -.05, out * .8, m, F=w.F, bevel=0, tint=arr([.8] * 3)); return w
    g.box(p - e, q, top - h * .3, top, -.05, out, m, F=w.F, bevel=.006, skip='bd', uv=(w.u0, 0))
    if under: line(w, top - h - .03, .055, BLACK, .01, a=a, b=b)
    n = max(1, int(round((q - p) / pitch))); k = (q - p) / n; u = b_.cached(('corb', h, round(k, 3), str(m), str(cream), out), lambda s: corbel_unit(s, h, k, m, cream, out=out), 3); [g.merge(b_.cached(('corb', h, round(k, 3), str(m), str(cream), out), None, 3), w.F.at(p + (i + .5) * k, top - h, 0)) for i in range(n)]; return w


# ------------------------------------------------------------------ roofs
def hipcap(g, R0, R1, mat='zinc', r=.05):
    """Metal rolls up the hips between two rings of a cut-off pyramid."""
    if g.lod < 2: [g.tube([a, b], r, mat, n=6 if g.lod == 0 else 3) for a, b in zip(arr(R0), arr(R1))]


def frustum(b, R, prof, mat, cap='zinc', curb=True, deck=None, w=.42, smooth=24, hips=True):
    """Slate slopes round the outline R following prof [(inset, z) ...], metal hip rolls, a curb and a deck on top."""
    g = b.g; P = arr(prof) if b.lod == 0 else arr([prof[0], prof[-1]]); g.sweep(R, np.c_[-P[:, 0], P[:, 1]], mat, closed=True, bevel=0, smooth=smooth, turn=15, w=w, caps=False); I = [offset(arr(R), -q[0]) for q in P]
    if hips and b.lod < 2:
        for i in range(len(R)):
            a, c, e = arr(R)[i - 1], arr(R)[i], arr(R)[(i + 1) % len(R)]
            if (c - a)[0] * (e - c)[1] - (c - a)[1] * (e - c)[0] > 1e-6: g.tube([(*I[k][i], P[k, 1] + .015) for k in range(len(P))], .055, cap, n=6 if b.lod == 0 else 3)
    z = P[-1, 1]; T = I[-1]
    if curb and b.lod < 2: g.sweep(T, [(.0, -.1), (.1, -.08), (.13, .02), (.13, .1), (.02, .16), (-.12, .16), (-.12, 0)] if b.lod == 0 else [(.1, -.08), (.12, .14), (-.12, .15)], cap, z=z, closed=True, turn=15)
    if deck: g.prism(T, z - .03, z + .02, deck, sides=False, corner=0, bevel=0)
    return T


def gutter(b, R, z, out=.24, closed=True, mat=('metal_dark', (1.1, 1.1, 1.15)), h=.13):
    """Black boxed gutter that carries the lowest slates."""
    if b.lod < 2: b.g.sweep(R, [(-.03, -h), (out - .05, -h), (out, -h * .6), (out + .015, 0), (out - .03, .0), (-.03, .02)] if b.lod == 0 else [(-.02, -h), (out, -h), (out, 0)], mat, z=z, closed=closed, turn=15)


def cresting(b, path, z, closed=True, step=.62, h=.62, mat=IRON):
    """Iron cresting: rails, crossed bars, a leafy spike at every post and a small one between."""
    g = b.g
    if b.lod == 2: return
    def unit_(p):
        s = step; k = dict(mat=mat, square=True, caps=False)
        if p.lod: p.box(-.012, .012, -.012, .012, 0, h * 1.35, mat, skip='ud', bevel=0); p.box(s / 2 - .01, s / 2 + .01, -.01, .01, 0, h, mat, skip='ud', bevel=0); p.box(-s / 2, s / 2, -.008, .008, h * .08, h * .5, mat, skip='lrud', bevel=0, tint=arr([1.2] * 3)) if False else None; return
        p.tube([(0, 0, 0), (0, 0, h * 1.42)], .011, **k); p.tube([(s / 2, 0, h * .06), (s / 2, 0, h * .92)], .008, **k); y = h * .1, h * .62
        for x0, x1 in ((0, s / 2), (s / 2, s)): p.tube([(x0, 0, y[0]), (x1, 0, y[1])], .006, **k); p.tube([(x0, 0, y[1]), (x1, 0, y[0])], .006, **k)
        for x, t, q in ((0, h * 1.36, .055), (s / 2, h * .9, .034)): p.plate([(-q, 0), (-q * .35, -q * .5), (0, -q * 1.2), (q * .35, -q * .5), (q, 0), (q * .35, q * .5), (0, q * 1.5), (-q * .35, q * .5)], -.006, .006, mat, F=Frame((x, 0, t), (1, 0, 0), (0, 0, 1)), back=True, bevel=0); p.box(x - .016, x + .016, -.016, .016, t - q * 2.2, t - q * 1.6, mat, bevel=0)
    P = arr(path); S = seg(P, closed)
    for a, c in S:
        L = np.linalg.norm(c - a); n = max(1, int(round(L / step))); F = Frame((*a, z), (*(unit(c - a)), 0), (0, 0, 1)); F = Frame((*a, z), (*(unit(c - a)), 0), (-(c - a)[1], (c - a)[0], 0)); u = b.cached(('crest', step, h, str(mat)), unit_); k = L / n
        for i in range(n): g.merge(u, F.at(i * k, 0, 0))
        for zz in (h * .1, h * .62): g.box(0, L, -.008, .008, zz - .008, zz + .008, mat, F=F, skip='lr' if b.lod == 0 else 'lrbd', bevel=0)
    if not closed: a, c = S[-1]; g.tube([(*c, z), (*c, z + h * 1.4)], .011, mat, square=True)


def dormer(g, F, w=1.62, sill=.0, wall=1.32, apex=3.1, deep=2.4, over=.55, half=1.02, n=2, light=(.44, 1.28), slate='slate_grey', timber=TIMBER, sashes=SASH, pierced=True, cols=True, cheek=None, ghost=False, lights=(1, 1)):
    """Steep timber dormer. F: wall frame at the middle of its sill, on the face of its front (x right, y up, z out). wall: height of the side walls, apex: ridge height, deep: how far it runs back into the roof, over: how far the roof stands out in front, half: half width at the foot of the roof slopes."""
    e = wall - .1; k = (apex - e) / half; ch = cheek or timber; W = w / 2; R = lambda x: apex - k * abs(x); front = arr([(-W, 0), (W, 0), (W, R(W) - .06), (0, apex - .08), (-W, R(W) - .06)])
    lw, lh = light; X = (np.arange(n) - (n - 1) / 2) * (lw + (.24 if n > 1 else 0)); y0 = .13; q = lw * .27
    L = [arr([(x - lw / 2, y0), (x + lw / 2, y0), (x + lw / 2, y0 + lh - q * 1.3), (x + lw / 2 - q, y0 + lh), (x - lw / 2 + q, y0 + lh), (x - lw / 2, y0 + lh - q * 1.3)]) for x in X]
    if g.lod:
        g.plate(front, -.02, 0, timber, F=F, sides=False, bevel=0)
        for x in X: g.glass(rect(x - lw / 2, y0, x + lw / 2, y0 + lh * .95), .015, (lw, lh), F=F, org=(x - lw / 2, y0), lights=(lights[0], 2 * lights[1]), bar=.04, frame=.04, color=rgb(sashes[1]))
        for s in (-1, 1): p0, p1, p2, p3 = F.p((0, apex, over)), F.p((0, apex, -deep)), F.p((s * half, e, -deep)), F.p((s * half, e, over)); g.face([p0, p1, p2, p3], slate, n=F.v((s * k, 1, 0)))
        if g.lod == 1:
            for s in (-1, 1): g.face([F.p((s * W, 0, 0)), F.p((s * W, R(W), 0)), F.p((s * W, R(W), -deep)), F.p((s * W, 0, -deep))], ch, n=F.v((s, 0, 0)))
            g.plate([(-half, e), (0, apex), (half, e), (half - .12, e - .02), (0, apex - .26), (-half + .12, e - .02)], over - .05, over - .02, timber, F=F, sides=False, bevel=0)
        return
    g.plate(poly(front).difference(MultiPolygon([Polygon(q_) for q_ in L])), -.09, 0, timber, F=F, bevel=.008)
    for q_ in L: G = geo_like(g); sash(G, q_, -.05, lights, timber, sashes, fw=.03); g.merge(G, F)
    for s in (-1, 1): g.box(s * W - .03, s * W + .03, 0, R(W) - .05, -deep, -.02, ch, F=F, skip='ubd' if False else 'bd', bevel=0)
    # sill on two brackets
    g.sweep([(-W - .07, 0), (W + .07, 0)], [(-.1, -.16), (.02, -.16), (.08, -.11), (.17, -.09), (.17, -.02), (-.1, .03)], timber, F=F * UP, caps=True)
    if cols:
        xs = [(a + b_) / 2 for a, b_ in zip(X[:-1], X[1:])] + [X[0] - lw / 2 - .13, X[-1] + lw / 2 + .13]
        for x in xs:
            f = F * UP.at(x, -.075, .02); h = lh - q * 1.3 + y0 - .02; g.lathe([(.075, 0), (.08, .05), (.055, .08), (.05, .12), (.047, h - .2), (.06, h - .19), (.06, h - .16), (.05, h - .15), (.09, h - .03)], timber, f, seg_=9, bevel=0, smooth=50); g.box(-.1, .1, -.095, .075, h - .03, h + .04, timber, F=f, bevel=.008)
    # carved panel in the gable
    if pierced:
        c = y0 + lh + (apex - y0 - lh) * .36; s = (apex - c) * .3; T = arr([(-s * .55, c - s * .3), (s * .55, c - s * .3), (0, c + s * .75)]); g.plate(poly(offset(T, .05)).difference(poly(T)), -.01, .03, timber, F=F, bevel=.01); g.plate(foil(0, c + s * .05, s * .3, 3), -.004, .004, 'metal_dark', F=F, sides=False, bevel=0)
    # roof: two slates slopes with a board under them, bargeboards, ridge roll
    c_ = math.hypot(1, k); t = .07
    for s in (-1, 1):
        nn = F.v((s * k / c_, 1 / c_, 0)); top, eav = arr([0, apex, 0]), arr([s * (half + .06), e - .06 * k, 0]); T3 = arr([s * k / c_, 1 / c_, 0]) * t; P = lambda q_, z_, u=0: F.p(q_ + [0, 0, z_] + T3 * u)
        g.face([P(top, over, 1), P(top, -deep, 1), P(eav, -deep, 1), P(eav, over, 1)], slate, n=nn); g.face([P(top, over), P(top, -deep), P(eav, -deep), P(eav, over)], timber, n=-nn); g.face([P(eav, over), P(eav, -deep), P(eav, -deep, 1), P(eav, over, 1)], 'slate_grey', n=F.v((s / c_, -k / c_, 0))); g.face([P(top, over), P(top, over, 1), P(eav, over, 1), P(eav, over)], 'slate_grey', n=F.v((0, 0, 1)))
        a, b_ = arr([0, apex - .005]), arr([s * (half + .05), e - .055 * k]); d = unit(b_ - a); m = arr([d[1], -d[0]]) * (-1 if (arr([d[1], -d[0]]) @ [0, 1]) > 0 else 1) * .17; g.plate(ccw(arr([a, b_, b_ + m * .9, a + arr([0, -.17 * c_])])), over - .09, over - .035, timber, F=F, back=True, bevel=.01)
        f2 = arr([s * (W + .02), R(W) - .12]); g.plate(ccw(arr([(s * (W - .06), R(W) - .42), (s * (W + .06), R(W) - .42), (s * (W + .06), R(W + .06) - .08), (s * (W - .06), R(W - .06) - .1)])), 0, over - .06, timber, F=F, bevel=.01)
    g.tube([F.p((0, apex + t * c_ + .0, over + .01)), F.p((0, apex + t * c_, -deep))], .04, 'zinc', n=6)


def stone_steps(b, F, width, n, rise, run, mat=BROWN, cheek=.45, drop=.7, joints=1.3):
    """Flight going down along -y of the plan frame F, each step laid in stones."""
    g = b.g
    if b.lod: b.steps(F, width, n, rise, run, mat, walk=b.lod == 0); return
    for i in range(n):
        m = max(1, int(round(width / joints))); X = np.linspace(-width / 2, width / 2, m + 1); X[1:-1] += g.rng.uniform(-.15, .15, m - 1)
        for x0, x1 in zip(X[:-1], X[1:]): dz = g.rng.uniform(-.004, .003); g.box(x0 + .003, x1 - .003, -run * (i + 1) - .02, -run * i + .05, -rise * (i + 1) - .12, -rise * i + dz, mat, F=F, bevel=.014, skip='db', tint=tn(g, .08))
    P = lambda x, y: tuple(F.p((x, y, 0))[:2]); ey = F.A[1][:2]; k = rise / run; o = F.o; b.walk([P(-width / 2, -run * n), P(width / 2, -run * n), P(width / 2, 0), P(-width / 2, 0)], [float(ey[0] * k), float(ey[1] * k), float(o[2] - k * (ey @ o[:2]))])


# ================================================================== parts made for Lincoln Hall (any gabled building can use them)
# ------------------------------------------------------------------ a whole roofscape from solids
def plane(p, n, z, tan):
    """One slope: its eave runs through the plan point p at height z and looks along n (outwards); it rises by tan inwards. -> record for solids()"""
    n = unit(arr(n)); p = arr(p); return dict(p=p, n=n, z=float(z), tan=float(tan), q=arr([-tan * n[0], -tan * n[1], z + tan * (n @ p)]))


def flat_(z): return dict(p=arr([0, 0.]), n=arr([0, -1.]), z=float(z), tan=0., q=arr([0., 0., float(z)]))


def half(d, big=400.):
    """Where a x + b y + c is not negative."""
    a, b, c = d; h = math.hypot(a, b)
    if h < 1e-9: return sbox(-big, -big, big, big) if c >= -1e-7 else Polygon()
    n = arr([a, b]) / h; p = -c / h * n; t = arr([-n[1], n[0]]) * big; return Polygon([p + t, p - t, p - t + n * big, p + t + n * big])


def envelope(S):
    """S: [(slopes, outline)] or [(slopes, outline, 'kid')]. A solid is as high as the lowest of its slopes; where solids overlap the highest one shows. -> [(slope, polygon)], each plane once. Every crossing roof, hip and valley cuts itself.
    Kids are dormers: they end where the big roof is higher, but the big roof goes on under them, as it does in front of their walls and under their eaves."""
    R = []; kid = [len(x) > 2 for x in S]; S = [x[:2] for x in S]
    for k, (P, O) in enumerate(S):
        for i, p in enumerate(P):
            q = poly(O)
            for j, o in enumerate(P):
                if j != i: q = q.intersection(half(o['q'] - p['q']))
            if q.area > 1e-4: R.append((k, p, q))
    out = []
    for k, p, q in R:
        for l, o, r in R:
            if l == k or q.is_empty or (kid[l] and not kid[k]) or not q.intersects(r): continue
            d = o['q'] - p['q']; c = arr(q.representative_point().coords[0])
            if abs(d[:2]).max() < 1e-6 and abs(d @ [*c, 1]) < 1e-3: q = q.difference(r) if l < k else q; continue
            q = q.difference(r.intersection(half(d)))
        if q.area > .004: out.append((p, q))
    K = {}
    for p, q in out: K.setdefault(tuple(np.round([*p['q'][:2] * 200, p['q'][2] * 20, id(p.get('mat')) % 997]).astype(int)), (p, []))[1].append(q)
    res = []
    for p, L in K.values():
        q = shapely.set_precision(shapely.unary_union([shapely.set_precision(x, 1e-4) for x in L]), 1e-4).buffer(-.004, join_style='mitre').buffer(.004, join_style='mitre')
        res += [(p, Polygon(r[0], r[1:])) for r in polys(q) if abs(area(r[0])) > .01]
    return res


class Slopes(roofs.Roof):
    """A kit roof whose slopes are cut already; vals: valleys to draw besides its own ridges."""
    def build(s): s.valleys = list(s.valleys) + s.vals; super().build()


def roofscape(b, m, S, mat, cap='zinc', tint=None, rows=True, thick=.05, only=None):
    """Draw envelope(S) as kit roofs, one for each material (a slope may carry 'mat'). Returns the roof that has the most slopes: r.z(x, y) for the whole."""
    E = envelope(S); G = {}
    for p, q in E: G.setdefault(str(p.get('mat', mat)), (p.get('mat', mat), []))[1].append((p, q))
    out = []
    for M, L in G.values():
        F = []
        for p, q in L: d = arr([-p['n'][1], p['n'][0]]); F.append(roofs.Face(q, p['p'], p['p'] + d, p['z'], p['tan']))
        r = Slopes(b, m, F, min(p['z'] for p, _ in L), mat=M, eave=None, overhang=0, verge=0, cap=cap, join=False, rows=rows, thick=thick, tint=tint); r.own = True; r.kid = False; r.ring = m.R; r.vals = []; out.append(r)
        for i, f in enumerate(F):   # lines where a dormer's slope runs into the big one
            for o in F:
                if o is f or o.poly.area < f.poly.area or (np.allclose(o.pl, f.pl)): continue
                for a, c in seg(arr(f.poly.exterior.coords)[:-1]):
                    q = (a + c) / 2
                    if np.linalg.norm(c - a) > .25 and o.poly.buffer(-.02).contains(shapely.Point(q)) and max(abs(o.z(*a) - f.z(*a)), abs(o.z(*c) - f.z(*c))) < .02: r.vals.append((f, o, a, c))
    out.sort(key=lambda r: -len(r.faces)); r = out[0]; r.all = [f for q in out for f in q.faces]; return r


def height(r, x, y):
    p = shapely.Point(x, y); q = [f.z(x, y) for f in r.all if f.poly.distance(p) < .02]; return max(q) if q else r.ze


# ------------------------------------------------------------------ eaves and rakes
def eave(b, P, z, ov, mat=None, wood=TIMBER, closed=False, strap=.62, drop=.30, trough=True, soffit=True):
    """Boxed eave under slates that end on the line P (outside on its right) at height z: metal trough with straps, fascia, soffit back to the wall ov behind the line."""
    g = b.g; m = mat or b.sty['gutter']
    if b.lod == 2: return
    if b.lod: g.sweep(P, [(-ov, -drop), (.02, -drop), (.15, -.12), (.15, .01), (-.02, .0)], wood, z=z, closed=closed); return
    if trough: g.sweep(P, [(-.02, -.05), (.004, -.05), (.004, -.17), (.09, -.175), (.135, -.135), (.15, -.05), (.155, .012), (.138, .014), (.13, -.06), (.03, -.10), (.0, -.06)], m, z=z, closed=closed, bevel=.003, smooth=30)
    g.sweep(P, [(-.035, -drop), (.0, -drop), (.0, -drop + .03), (-.008, -drop + .035), (-.008, -.16), (-.035, -.16)], wood, z=z, closed=closed, bevel=.004)
    if soffit: g.sweep(P, [(-ov - .02, -drop + .02), (-.03, -drop + .02)], wood, z=z, closed=closed, bevel=0)
    if trough and strap:
        def st(p): p.box(-.016, .016, -.158, .0, .008, .016, m, bevel=0, skip='b')
        for a, c in seg(arr(P), closed):
            L = np.linalg.norm(c - a)
            for u in spread_(L, strap): g.merge(b.cached(('strap', str(m)), st), Frame.wall(a, c, z).at(u + g.rng.uniform(-.02, .02), 0, 0) * Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)))


def spread_(L, step): n = max(1, int(round(L / step))); return (np.arange(n) + .5) * L / n


def rake(b, F, T, out, mat=TIMBER, w=.32, back=0., lod2=False, soffit=True):
    """Moulded bargeboards along T (right foot, apex, left foot; heights of the slates' underside) in a wall frame, standing `out` in front of it. soffit: boards from the wall (depth back) out to them."""
    g = b.g
    if b.lod == 2: return
    T = arr(T)
    if b.lod: g.sweep(T, [(-w, out - .03), (-w, out + .02), (0, out + .06), (0, back)][::-1], mat, F=F, caps=False); return
    g.sweep(T, [(-w, out - .055), (-w, out - .012), (-w + .03, out - .004), (-w + .16, out - .004), (-w + .165, out + .018), (-w + .20, out + .026), (-w + .235, out + .026), (-.055, out + .034), (-.03, out + .062), (-.004, out + .068), (0, out + .068), (0, out - .055)][::-1], mat, F=F, turn=20, bevel=.004)      # listed from the top down: the other way round the boards come out inside out and nobody sees them
    if soffit: g.sweep(T, [(-.012, back), (-.012, out - .05)][::-1], mat, F=F, bevel=0, caps=False)


# ------------------------------------------------------------------ fish-scale shingles
def scales(b, F, P, mat, wide=.165, high=.122, out=.0, tones=None, vary=.12, holes=(), lod1=None):
    """Fish-scale shingles hung one by one over the outline P (x, y of the frame F, y up). mat: (name, colour). tones: list of colours that replace it at random."""
    g = b.g; P = poly(P); name, base = mat if isinstance(mat, (tuple, list)) else (mat, (1, 1, 1)); base = rgb(base); C = arr([rgb(t) for t in tones]) if tones else base[None]
    for h in holes: P = P.difference(poly(h))
    if P.is_empty: return
    if g.lod: g.plate(P, out - .02, out + .008, lod1 or (name, C.mean(0)), F=F, sides=False, bevel=0); return
    g.plate(P, out - .01, out, (name, C.mean(0) * .62), F=F, sides=False, bevel=0); r = g.rng; x0, y0, x1, y1 = P.bounds; nr, nc = int((y1 - y0) / high) + 2, int((x1 - x0) / wide) + 3; J, I = [a.ravel() for a in np.meshgrid(np.arange(nr), np.arange(nc), indexing='ij')]
    cx = x0 + (I - .5 + .5 * (J % 2)) * wide + r.uniform(-.003, .003, len(J)); cy = y0 + (J - .15) * high + r.uniform(-.003, .003, len(J)); h = wide / 2 - .0025; S = arr([(-h, high * 1.45), (-h, high * .52), (-h * .80, high * .20), (-h * .34, .004), (h * .34, .004), (h * .80, high * .20), (h, high * .52), (h, high * 1.45)])
    V = np.stack([cx[:, None] + S[None, :, 0], cy[:, None] + S[None, :, 1]], 2); Q = shapely.polygons(V); shapely.prepare(P); full = shapely.covers(P, Q); part = np.nonzero(shapely.intersects(P, Q) & ~full)[0]; n = len(cx); t = C[r.integers(len(C), size=n)] * r.uniform(1 - vary, 1 + vary, (n, 1)) * r.uniform(.97, 1.03, (n, 3)); lift = .014 * r.uniform(.8, 1.2, n); top = S[:, 1].max(); Z = lambda y, c, l: out + .002 + l * (1 - (y - c) / top); ix = np.nonzero(full)[0]; k = len(ix)
    if k:
        Y = V[ix]; z = Z(Y[..., 1], cy[ix][:, None], lift[ix][:, None]) + r.uniform(-.0008, .0008, (k, 1)); A = np.concatenate([Y, z[..., None]], 2)
        if g.mid: A[:, 3, 0], A[:, 4, 0] = A[:, 0, 0], A[:, 7, 0]      # middle level: straight below
        sl = r.normal(0, .035, k); N = unit(np.stack([sl, lift[ix] / top, np.ones(k)], 1)); tr = arr([(0, 3, 4), (0, 4, 7)] if g.mid else [(0, 1, 6), (0, 6, 7), (1, 2, 5), (1, 5, 6), (2, 3, 4), (2, 4, 5)]).astype(int); g.add(A.reshape(-1, 3), np.repeat(N, 8, 0), (Y + r.uniform(0, 2, (k, 1, 2))).reshape(-1, 2), (tr[None] + 8 * np.arange(k)[:, None, None]).reshape(-1, 3), name, np.repeat(t[ix] * (.92 if g.mid else 1), 8, 0), .4, F)
    if k and not g.mid:      # the dark lower edges; from afar they are only a tone
        a, c = A[:, [2, 3, 4]], A[:, [3, 4, 5]]; d = unit((c - a)[..., :2]); nn = np.concatenate([d[..., 1:], -d[..., :1], 0 * d[..., :1]], 2); lo = arr([0, 0, -.013]); B = np.stack([a, c, c + lo, a + lo], 2).reshape(-1, 3); q = 3 * k; g.add(B, np.repeat(nn.reshape(-1, 3), 4, 0), np.tile(arr([(0, 0), (.05, 0), (.05, .01), (0, .01)]), (q, 1)), (np.array([[0, 1, 2, 0, 2, 3]]) + 4 * np.arange(q)[:, None]).reshape(-1, 3), name, np.repeat(t[ix] * .42, 12, 0), .5, F)
    for i in part:
        for R in polys(P.intersection(Q[i])):
            if abs(area(R[0])) < .0012: continue
            v, tri_ = tri(R[0]); g.add(np.c_[v, Z(v[:, 1], cy[i], lift[i])], (0, lift[i] / top, 1), v, tri_, name, t[i], .4, F)


def tri(R): from kit.core import tri2d; return tri2d([R])


# ------------------------------------------------------------------ rock faces, stone by stone
def rocky(b, w, k=1., v0=-99, v1=99, u0=0, u1=None, amp=.04, bold=True, keep=(), tint=.06, chance=1.):
    """A broken face for every stone the texture shows on this wall between two heights. k: the texture is used k times finer than it is (see finer()). bold: 18 facets a stone, else 10. chance: share of the stones that get one, the others keep the texture's own relief."""
    if b.lod: return
    def draw():
        import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materials')); import layout
        if not w.on: return
        g = b.g; r = g.rng; m = w.mat if isinstance(w.mat, str) else w.mat[0]; o = arr([w.u0, -w.m.v0]); lo, hi = max(v0, w.z0), min(v1, max(p[1] for p in (w.top or [(0, w.z1)]))); a, c = max(u0, w.cut[0]), min(w.L if u1 is None else u1, w.L - w.cut[1]); kx, ky = (k, k) if np.ndim(k) == 0 else k; S = arr([s[:4] for s in layout.stones(m, (a + w.u0) * kx, (c + w.u0) * kx, (lo - w.m.v0) * ky, (hi - w.m.v0) * ky)]) / [kx, ky, kx, ky] - [*o, *o]; R = np.stack([np.clip(S[:, 0], a, c), np.clip(S[:, 1], lo, hi), np.clip(S[:, 2], a, c), np.clip(S[:, 3], lo, hi)], 1); R = R[(R[:, 2] - R[:, 0] > .05) & (R[:, 3] - R[:, 1] > .04)]; gz = np.interp((R[:, 0] + R[:, 2]) / 2, w.gu, w.gv); R = R[R[:, 3] > gz - .12]; R = R[r.random(len(R)) < chance]
        H = [poly(q.ring + [u, v]) for op_, u, v in w.ops for q in op_.cuts(0)] + [poly(q.ring + [u, v]) for q, u, v in w.holes] + [poly(q) for q in keep]; H += [Polygon(rect(u - 1e-3, v, u + 1e-3, v + 1e-3)) for _, u, v in []]; X = shapely.unary_union(H).buffer(.006, join_style='mitre') if H else Polygon(); top = poly(w.outline()).buffer(-.004, join_style='mitre'); shapely.prepare(X); shapely.prepare(top); B = shapely.box(*R.T); ok = ~shapely.intersects(X, B) & shapely.covers(top, B); L = [tuple(q) for q in R[ok]]
        for q in B[~ok]:
            for p in polys(q.intersection(top).difference(X)):
                x0, y0, x1, y1 = bbox(p[0])
                if min(x1 - x0, y1 - y0) < .045: continue
                if abs(area(p[0])) > .97 * (x1 - x0) * (y1 - y0): L.append((x0, y0, x1, y1))
                else: g.plate(p[0], .0, r.uniform(.004, .016), w.mat, F=w.F, chamfer=(.012, .01), uv=(w.u0, -w.m.v0), tint=tn(g, tint), w=.4)
        if not L: return
        R = arr(L); N = len(R); J = .007 if ky > 1.2 else .009; W, Hh = R[:, 2] - R[:, 0] - 2 * J, R[:, 3] - R[:, 1] - 2 * J; A = amp * r.uniform(.4, 1.15, (N, 1)) * np.clip(np.minimum(W, Hh) / .18, .5, 1.15)[:, None]
        a_ = arr([(0, 0), (.45, 0), (1, 0), (1, 1), (.55, 1), (0, 1)]) if bold else arr([(0, 0), (1, 0), (1, 1), (0, 1)]); K = len(a_); O = np.stack([R[:, :1] + J + a_[None, :, 0] * W[:, None], R[:, 1:2] + J + a_[None, :, 1] * Hh[:, None], np.full((N, K), .002)], 2); O[:, :, :2] += r.uniform(-.003, .003, (N, K, 2)); c = O[:, :, :2].mean(1, keepdims=True)
        sx = np.clip(1 - (.012 + r.uniform(0, .04, (N, K))) / (W[:, None] / 2), .25, .95); sy = np.clip(1 - (.008 + r.uniform(0, .028, (N, K))) / (Hh[:, None] / 2), .25, .93); hz = A * r.uniform(.25, 1., (N, K)); hz *= np.where(a_[None, :, 1] < .3, r.uniform(.7, 1.35, (N, 1)), 1)   # the lower edge often hangs over
        I_ = np.stack([c[:, :, 0] + (O[:, :, 0] - c[:, :, 0]) * sx, c[:, :, 1] + (O[:, :, 1] - c[:, :, 1]) * sy, hz], 2); i = np.arange(K); j = (i + 1) % K; T = [np.stack([i, j, K + j], 1), np.stack([i, K + j, K + i], 1)]
        if bold: M = np.stack([c[:, 0, 0] + W * r.uniform(-.22, .22, N), c[:, 0, 1] + Hh * r.uniform(-.16, .16, N), A[:, 0] * r.uniform(.7, 1.15, N)], 1)[:, None]; P = np.concatenate([O, I_, M], 1); T.append(np.stack([K + i, K + j, np.full(K, 2 * K)], 1))
        else: P = np.concatenate([O, I_], 1); T.append(arr([(4, 5, 6), (4, 6, 7)]).astype(int))
        if g.mid:      # middle level (75 m and more): the same stones in the same colours, each one face that leans the way its highest point lies
            from kit_ext import quarry; P, T = quarry.lean(O[:, [0, 2, 3, 5] if bold else [0, 1, 2, 3]], P[:, -1] if bold else np.concatenate([c[:, 0, :2], hz.max(1)[:, None]], 1)); T = [T]
        T = np.concatenate(T); V = P[:, T].reshape(-1, 3); n = unit(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); n = np.where(n[:, 2:] < 0, -n, n); f = unit(np.repeat(n, 3, 0) + [0, 0, .22]); t = np.repeat((1 + r.uniform(-tint, tint, (N, 1))) * np.where(r.random((N, 1)) < .16, r.uniform(.55, .8, (N, 1)), 1) * (1 + r.uniform(-.03, .03, (N, 3))), len(T) * 3, 0) * (1 if w.m.tint is None else w.m.tint) * (1 if isinstance(w.mat, str) else rgb(w.mat[1]))
        if g.mid: t = t * np.tile(quarry.MID_TONE[:, None], (N, 1))
        g.add(V, f, V[:, :2] + o, np.arange(len(V)).reshape(-1, 3), m, t, w.weather(V[:, 0], V[:, 1]), w.F)
    b.extras.append(draw)


def finer(b, K):
    """Use textures finer or coarser than they are: {material: factor}. Call it last in build()."""
    ids = {parts_id(n): v for n, v in K.items()}; done = b.finish
    def fin():
        done()
        for i, c in enumerate(b.g.op):
            f = ids.get(int(c[4][0])) if len(c[4]) else None
            if f is not None: b.g.op[i] = (c[0], c[1], c[2] * f, c[3], c[4], c[5])
        return b
    b.finish = fin


def parts_id(n): from kit.core import mat_id; return mat_id(n)


def lump(g, F, x0, x1, y0, y1, d, amp=.03, mat=None, back=.06, tint=None, cell=.095, lod1=True):
    """One rock-faced block standing d in front of a wall frame: lintels, bands, corner stones."""
    from kit_ext import quarry
    t = tn(g, .07) if tint is None else tint
    if g.lod: (g.plate(rect(x0, y0, x1, y1), 0, d + amp * .5, mat, F=F, bevel=0, sides=g.lod == 1, tint=t) if g.lod == 1 or lod1 else None); return
    g.plate(rect(x0, y0, x1, y1), -back, d - .004, mat, F=F, front=False, bevel=0, tint=t * .92); quarry.block(g, F, d, x0, x1, y0, y1, amp=amp, mat=mat, tint=t, cell=cell)


def at(m, x, y): w = m.at(x, y); return w, float((arr((x, y)) - w.p0) @ w.d)


def put(m, op_, pts, z):
    for x, y in pts:
        w, u = at(m, x, y); w.put(op_, u, z)


def words(b, F, text, h, mat, raised=.02, font='sans', track=.12):
    """Raised letters with no more corners than the eye can see."""
    if b.lod: return
    n = len(b.g.op)
    for q in parts.glyphs(text, h, font, track)[0]:
        for R in polys(q.simplify(h * .012)): b.g.plate(Polygon(R[0], R[1:]), 0, raised, mat, F=F, bevel=0)
    for i in range(n, len(b.g.op)): b.g.src[i] = 'letters'      # front and sides: the middle level leaves small parts out, but never writing
