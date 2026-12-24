"""Shared parts of the quad-east group (Goldwin Smith, Stimson, Klarman).
    from kit import *
    from kit_ext import quad_east as qe

bellcast   slate hip roof in two pitches with a standing-seam metal strip at the eave, from measured eave edge, break and pitch
eaves      deep boarded eave on shaped rafter ends, gutter in front (cream joinery under a dark metal edge)
dress      smooth ashlar lying on a rock-faced wall (strips, bands, piers), every other stone of that wall with its own broken face
FWin, FVent   openings for such walls: splayed rough arch, sill; at LOD2 they lie on the wall instead of cutting it"""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box as sbox
from kit import *
from kit.core import WORLD, seg
from kit import openings as op_, roofs, skeleton
from kit.building import grid
from kit.roofs import Face, Roof
from kit.openings import Window, Door, Louvre, Opening, Cut, glazed, sill, voussoirs, rock, tone, around, head_path
from kit_ext import quarry

ROCK, ASH, SMOOTH = 'sandstone_buff_rockface', 'sandstone_buff_ashlar', 'sandstone_buff_smooth'
T = lambda d: math.tan(math.radians(d))


# ------------------------------------------------------------------ roofs
def bellcast(b, m, E, z0, p1, z1, p2, strip=1.3, mat=None, metal=None, deck=None, deck_mat=None, seam=.5, own=True, gables=None):
    """E: measured roof edge (ccw). z0 height of that edge, p1 pitch up to the break at height z1, p2 pitch above. strip: width in plan of the metal at the eave.
    deck: height of a flat top. Three roofs over one mass, so that everything else still cuts them properly. Returns the main one."""
    E = ccw(arr(E)); n = len(E); t1, t2 = T(p1), T(p2); G = set(gables or ()); d = (z1 - z0) / t1 if z1 > z0 else 0; inn = lambda R, q: roofs.shift_ring(R, [0. if i in G else -q for i in range(n)]); I = inn(E, d) if d else E; quad = lambda A, B, i: Polygon([A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]]); K = [i for i in range(n) if i not in G]
    metal = metal or ('standing_seam', '#5a5a5c'); out = []
    def roof(F, mt, **k): r = Roof(b, m, F, z0, mat=mt, eave=None, overhang=0, verge=0, valley=False, **k); r.own, r.kid, r.ring = own, False, E; out.append(r); return r
    if strip and d:
        S = inn(E, strip); a = roof([Face(quad(E, S, i), E[i], E[(i + 1) % n], z0, t1) for i in K], metal, rows=False, cap=None); roof([Face(quad(S, I, i), S[i], S[(i + 1) % n], z0 + strip * t1, t1) for i in K], mat, cap='metal'); a.seams = seams(b, a, strip, seam, metal)
    elif strip:
        S = inn(E, strip); a = roof([Face(quad(E, S, i), E[i], E[(i + 1) % n], z0, t2) for i in K], metal, rows=False, cap=None); a.seams = seams(b, a, strip, seam, metal); I = S; z1 = z0 + strip * t2
    _, Q = skeleton.faces(I, [None if i in G else p2 for i in range(n)]); F = []; top = Polygon(inn(I, (deck - z1) / t2)) if deck else None
    for i, q in Q:
        if top is not None: q = q.difference(top)
        for g in shapely.get_parts(q):
            if g.area > 1e-3: F.append(Face(g, I[i], I[(i + 1) % n], z1, t2))
    r = roof(F, mat, cap='metal')
    if deck: R = arr(top.exterior.coords)[:-1]; roof([Face(top, R[0], R[1], deck, 0.)], deck_mat or 'roof_membrane', rows=False, cap=None)
    return r


class Sweeper:
    """Runs before the roofs are drawn: throws away the slivers they leave when they cut each other (the kit stops at rings of two points)."""
    kid = False; join = False; faces = (); own = False
    def __init__(s, b): s.b = b; b.roofs.append(s)
    def z(s, x=0, y=0): return 0
    def build(s):
        for r in s.b.roofs:
            for f in getattr(r, 'faces', ()):
                if not f.poly.is_empty: f.poly = shapely.union_all([Polygon(q[0], q[1:]) for q in polys(shapely.set_precision(f.poly, 1e-4)) if len(q[0]) > 2 and abs(area(q[0])) > .004 and all(len(h) > 2 for h in q[1:])] or [Polygon()])


def planes(b, m, F, mat, ring, kid=False, **k):
    """Loose roof planes over a mass. F: [(outline, eave p0, p1, height there, tangent)]."""
    r = Roof(b, m, [Face(poly(a), p, q, z, t) for a, p, q, z, t in F], F[0][3], mat=mat, eave=None, overhang=0, verge=0, valley=False, **dict(dict(cap='metal'), **k)); r.own, r.kid, r.ring = False, kid, arr(ring); return r


def seams(b, r, strip, step, mat):
    """Real ribs on the metal strip, clipped to what is left of each face after the roofs have cut each other."""
    def go():
        g = b.g
        if g.lod: return
        q = {}
        for f in r.faces:
            if f.poly.is_empty: continue
            F = f.frame(); L = np.linalg.norm(f.p1 - f.p0); d = unit(f.p1 - f.p0); inn = arr([-d[1], d[0]]); k = max(1, int(round(L / step))); s = math.hypot(1, f.tan)
            for u in (np.arange(k) + .5) * L / k:
                p = f.p0 + d * u; c = f.poly.intersection(LineString([p - inn * .01, p + inn * (strip + .01)]))
                for ln in shapely.get_parts(c):
                    if ln.geom_type != 'LineString' or ln.length < .25: continue
                    a, e = sorted((arr(ln.coords[0]) - f.p0) @ inn * s if False else (arr(c_) - f.p0) @ inn * s for c_ in (ln.coords[0], ln.coords[-1])); g.box(u - .011, u + .011, a + .004, e - .004, -.004, .034, mat, F=F, skip='d', bevel=0, w=.5)
    b.extras.append(go); return go


def rafter(p, L, t, dep=.2, w=.085, mat=None):
    """One exposed rafter end in a frame with x = out from the wall, y = up from the soffit line at the wall, z = along the wall. Shaped like the ones on the hall: a step, then an ogee."""
    top = lambda u: -t * u; q = [(0, 0, 0), (0, dep, 1), (L - .34, dep, 1), (L - .31, dep * .78, 1), (L - .22, dep * .82, 1), (L - .12, dep * .62, 1), (L - .06, dep * .3, 1), (L, dep * .24, 1), (L, 0, 0)]
    p.plate(ccw(arr([(u, top(u) - d_) for u, d_, _ in q])), -w / 2, w / 2, mat, back=True, bevel=0, smooth=30)


def eaves(b, path, z0, t, over, closed=False, step=.58, bed=.72, mat=None, gut=None, tails=True, corners=True, gutter=True):
    """Everything below the roof edge. path: the edge in plan, solid on the left. z0: its height, t: tangent of the slope just above it, over: distance to the wall."""
    m = mat or b.sty['frame']; gm = gut or b.sty['gutter']; P = arr(path)
    def go():
        g = b.g; lod = b.lod; th = .1; hs = lambda a: z0 - th - a * t; o = over
        if lod == 2: g.sweep(P, [(-o, hs(-o)), (0, z0 - .16), (.05, z0 - .02)], m, closed=closed, bevel=0, caps=False); return
        g.sweep(P, [(-o - .02, hs(-o) - bed), (-o + .045, hs(-o) - bed), (-o + .045, hs(-o + .045)), (-.055, hs(-.055)), (-.055, z0 - .2), (-.012, z0 - .2), (-.012, z0 - .03)] if lod == 0 else [(-o + .045, hs(-o) - bed), (-o + .045, hs(-o)), (-.03, hs(-.03)), (-.012, z0 - .2), (-.012, z0 - .03)], m, closed=closed, bevel=0, w=.35)
        if gutter: g.sweep(P, [(-.03, z0 - .155), (.045, z0 - .155), (.1, z0 - .11), (.115, z0 - .03), (.115, z0 + .012), (.09, z0 + .012), (.075, z0 - .03), (-.03, z0 - .012)] if lod == 0 else [(-.02, z0 - .155), (.1, z0 - .13), (.115, z0 + .01), (-.03, z0 + .005)], gm, closed=closed, bevel=0, w=.5, caps=lod == 0)
        if lod or not tails: return
        L = o - .15; q = b.cached(('raft', round(L, 3), round(t, 3), str(m)), lambda p: rafter(p, L, t, mat=m)); S = seg(P, closed); k = len(S)
        for i, (a, c) in enumerate(S):
            ln = np.linalg.norm(c - a); d = (c - a) / ln; nn = arr([d[1], -d[0]]); turn = lambda e, f: e[0] * f[1] - e[1] * f[0]
            pr = unit(S[i - 1][1] - S[i - 1][0]) if closed or i else None; nx = unit(S[(i + 1) % k][1] - S[(i + 1) % k][0]) if closed or i < k - 1 else None
            c0 = pr is not None and turn(pr, d) > .5; c1 = nx is not None and turn(d, nx) > .5; u0, u1 = (o + .12 if c0 else .25), ln - (o + .12 if c1 else .25)
            if u1 <= u0: continue
            n = max(1, int(round((u1 - u0) / step)))
            for u in np.linspace(u0, u1, n + 1): x = a + d * u - nn * o; g.merge(q, Frame((*x, hs(-o)), (*nn, 0), (0, 0, 1)))
            if c1 and corners:   # one on the diagonal
                h = unit(nn + arr([unit(S[(i + 1) % k][1] - S[(i + 1) % k][0])[1], -unit(S[(i + 1) % k][1] - S[(i + 1) % k][0])[0]])); s2 = math.sqrt(2); qd = b.cached(('raftd', round(L, 3), round(t, 3), str(m)), lambda p: rafter(p, L * s2, t / s2, mat=m)); x = c - h * o * s2; g.merge(qd, Frame((*x, hs(-o)), (*h, 0), (0, 0, 1)))
    b.extras.append(go)


# ------------------------------------------------------------------ smooth dressings on rock-faced walls
def U(w, x=None, y=None):
    """Wall metres of a point given by its x or y in the building's own axes."""
    return float((x - w.p0[0]) / w.d[0]) if x is not None else float((y - w.p0[1]) / w.d[1])


def span(w, a, c, z0, z1, ax='x'):
    """Rectangle on a wall between two building coordinates and two heights."""
    u = sorted(U(w, **{ax: v}) for v in (a, c)); return rect(u[0], z0, u[1], z1)


def jack_ring(op, u, v): w, h, d = op.w, op.h, op.jack; return arr([(u - w / 2, v + h), (u + w / 2, v + h), (u + w / 2 + d * .32, v + h + d), (u - w / 2 - d * .32, v + h + d)])


def holes(w, lod, grow=0.):
    H = [poly(c.ring + [u, v]) for op, u, v in w.ops for c in op.cuts(lod)] + [poly(c.ring + [u, v]) for c, u, v in w.holes]; H = shapely.unary_union(H) if H else Polygon(); return H.buffer(grow, join_style='mitre') if grow and not H.is_empty else H


def dress(b, w, smooth, less=(), out=.014, mat=ASH, rocks=(None, None), lod=1, joints=True, min_=.01):
    """Finish one rock-faced wall. smooth: outlines (wall metres) of dressed ashlar lying on it. less: more places where no rough stones go (arches drawn elsewhere).
    Every other stone of the wall gets a real broken face between the heights in `rocks`: (z0, z1) or [(z0, z1, share of the stones), ...]; False = none."""
    S = shapely.unary_union([poly(s) for s in smooth]) if len(smooth) else Polygon(); X = [S] + [poly(s) for s in less]
    def go():
        if b.lod > lod or S.is_empty: return
        P = S.intersection(Polygon(w.outline())).difference(holes(w, b.lod))
        for q in shapely.get_parts(P):
            if q.geom_type == 'Polygon' and q.area > min_: b.g.plate(q if b.lod == 0 else q.simplify(.01), 0, out, mat, F=w.F, bevel=.004, uv=(w.u0, -w.m.v0), w=.36)
    b.extras.append(go)
    if rocks and b.lod == 0:
        X += [poly(jack_ring(op, u, v)) for op, u, v in w.ops if getattr(op, 'jack', 0)]; K = shapely.unary_union(X)
        for v0, v1, *ch in ([rocks] if not isinstance(rocks[0], (tuple, list)) else rocks): quarry.proud(b, w, v0, v1, keep=K, chance=ch[0] if ch else 1.)


def slab(w, P, out, mat=SMOOTH, z0=0., tint=None, bevel=.008, lod=1, w_=None, cut=False):
    """Flat dressed stone on a wall: bands, surrounds, frames. P in wall metres. cut: leave the openings out."""
    b = w.b
    if b.lod <= lod: b.extras.append(lambda: b.g.plate(poly(P).difference(holes(w, b.lod)) if cut else poly(P), z0, out, mat, F=w.F, bevel=bevel, tint=tint, w=w_))


def corner_strip(b, m, i, wide, z0, z1, wide2=None, out=.014, mat=ASH, lod=2):
    """Smooth ashlar round corner i of a mass, `wide` metres back on the wall before it and wide2 on the one after."""
    n = len(m.R); p = m.R[i]; a = m.walls[i - 1]; c = m.walls[i]; P = [p - a.d * wide, p, p + c.d * (wide2 or wide)]
    def go(): b.g.sweep(P, [(-.002, 0), (out, 0), (out, z1 - z0), (-.002, z1 - z0)], mat, z=z0, u0=a.u0 + a.L - wide, v0=z0 - m.v0 - out, w=.36, caps=True, bevel=.004)
    if b.lod <= lod: b.extras.append(go)


# ------------------------------------------------------------------ openings
class Lies:
    """At LOD2 the opening is a picture on the wall, not a hole."""
    proud = .02
    def cuts(s, lod): return [] if lod == 2 else super().cuts(lod)
    def drips(s): return []            # run-off is baked from the real sills by tools/weather


class FWin(Lies, Window):
    """Window in a rock-faced field. jack: depth of a splayed rock-faced arch over it. slab_: smooth sill stone."""
    def __init__(s, *a, jack=0, proud=.02, ext=.12, **k): super().__init__(*a, **k); s.jack, s.proud, s.ext = jack, proud, ext; s.vary = bool(jack)
    def fill(s, g, lod):
        if lod == 2: glazed(g, s.ring(2), s.proud + .02, s.kind, s.lights, s.fw, s.bar, s.frame, s.meet, s.frost, s.lit, transom=s.transom, light_n=s.light_n)
        else: Window.fill(s, g, lod)
    def trimwork(s, g, lod):
        if s.sil and lod == 0: sill(g, s.w, s.recess, s.trim or g.sty['trim'], s.sill_h, s.sill_out + s.proud, s.ext)
        elif s.sil: e = s.w / 2 + s.ext; g.box(-e, e, -s.sill_h, 0, 0, s.sill_out + s.proud, s.trim or g.sty['trim'], skip='bd')
        if s.jack and lod == 0: voussoirs(g, s.w - .008, s.h - .004, 'flat', None, s.jack, s.arch_n, ROCK, out=s.proud + .004, z0=.0, rough=.022)
        if s.sur: q = s.sil; s.sil = None; Window.trimwork(s, g, lod); s.sil = q


class FVent(Lies, Louvre):
    def __init__(s, *a, proud=.02, **k): super().__init__(*a, **k); s.proud = proud
    def fill(s, g, lod):
        if lod == 2: g.plate(s.ring(2), 0, s.proud + .02, s.blade or s.frame or g.sty['frame'], sides=False)
        else: Louvre.fill(s, g, lod)


def lathed_lamp(b, x, y, z, r=.13, power=1): b.g.ball((x, y, z), r, ('paint_smooth', '#f3f0e6'), n=12) if b.lod == 0 else None; b.lamp(x, y, z, power)
