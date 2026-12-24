"""Shared parts of the icons group: modern buildings of cast concrete, steel and glass.
    from kit import *
    from kit_ext import icons as ic

wbox      box in a wall frame whose skip letters mean what they say.
Cast      a body made of boxes, added and cut in order. Every face, reveal and arris comes out by itself, watertight.
          Lift joints (grooves), pour seams, a tone per pour, streaks from copings and splash at the ground.
side      frame of a wall that faces E, W, N or S: x right seen from outside, y up, z out.
pane      glass in such a wall, with butt joints or slim frames."""
import math
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon, box as sbox
from kit import *
from kit.building import grid
from kit.core import MATBY, WORLD, polys, tri2d, unit

BIG = 1e3


def side(d, at, u=0, v=0):
    """Frame of the plane that faces d ('E' at x = at, 'N' at y = at ...). u is the world coordinate along the wall."""
    return {'E': lambda: Frame((at, u, v), (0, 1, 0), (0, 0, 1)), 'W': lambda: Frame((at, u, v), (0, -1, 0), (0, 0, 1)), 'N': lambda: Frame((u, at, v), (-1, 0, 0), (0, 0, 1)), 'S': lambda: Frame((u, at, v), (1, 0, 0), (0, 0, 1))}[d]()


def span(d, a, c):
    """World interval -> interval in the frame side(d, at) with u = 0."""
    a, c = min(a, c), max(a, c); return (a, c) if d in 'ES' else (-c, -a)


WB = str.maketrans(dict(b='d', d='f', u='b', f='u', l='l', r='r'))
def wbox(g, u0, u1, y0, y1, z0, z1, mat=None, skip='', **k):
    """Box in a wall frame (x right, y up, z out). skip in plain words: b back, d down, u up, f front, l, r."""
    g.box(u0, u1, y0, y1, z0, z1, mat, skip=skip.translate(WB), **k)


def pane(g, d, at, a, c, z0, z1, n=1, m=1, bar=.012, frame=.0, mat=('metal_dark', (.5, .5, .5)), depth=.05, lit=None, blind=0, frost=0, room=None, rooms=1, proud=0):
    """Glass on the plane that faces d, between world coordinates a..c and heights z0..z1. n x m lights with bars of width bar (0: none).
    rooms: split a long strip into this many rooms."""
    u0, u1 = span(d, a, c); F = side(d, at)
    for k in range(rooms):
        a0, a1 = u0 + (u1 - u0) * k / rooms, u0 + (u1 - u0) * (k + 1) / rooms; nn = max(1, round(n / rooms))
        g.glass(rect(a0, z0, a1, z1), 0, (a1 - a0, z1 - z0), F=F, org=(a0, z0), lights=(nn, m), bar=0 if g.lod == 0 else bar, frame=0 if g.lod == 0 else frame, color=mat[1] if isinstance(mat, (tuple, list)) else MATBY[mat]['albedo'], lit=lit, blind=blind, frost=frost, room=room)
    if g.lod: return
    if bar:
        for k in range(1, n): x = u0 + (u1 - u0) * k / n; g.box(x - bar / 2, x + bar / 2, z0, z1, -.01, .012 + proud, mat, F=F, bevel=0, skip='bfd')
        for k in range(1, m): y = z0 + (z1 - z0) * k / m; g.box(u0, u1, y - bar / 2, y + bar / 2, -.01, .012 + proud, mat, F=F, bevel=0, skip='lrd')
    if frame:
        f = frame; g.plate(sbox(u0, z0, u1, z1).difference(sbox(u0 + f, z0 + f, u1 - f, z1 - f)), -depth, .02 + proud, mat, F=F, bevel=.003)


class Cast:
    """b, mats: materials ('name' or ('name', tint)). lifts: heights of the level joints. seams(axis, value, sign, z0, z1) -> upright pour joints (world coordinates) or None.
    add(x0, x1, y0, y1, z0, z1, m=0) and cut(...) in order, then build()."""

    def __init__(s, b, mats, lifts=(), seams=None, chamfer=.012, groove=(.024, .018), tone=.05, tops=(), under=(), upright=True, split=None, joints=(0,), base=None):
        s.b, s.g, s.mats, s.lifts, s.seams, s.c, s.gr, s.tone, s.tops, s.under, s.upright, s.split, s.joints = b, b.g, mats, sorted(lifts), seams, chamfer if b.lod == 0 else 0, groove, tone, tuple(tops), tuple(under), upright, split, joints; s.ops = []; s.base = b.g.base if base is None else base
        s.rng = np.random.default_rng(7)

    def add(s, x0, x1, y0, y1, z0, z1, m=0): s.ops.append((m + 1, np.round([min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)], 4))); return s
    def cut(s, x0, x1, y0, y1, z0, z1): s.add(x0, x1, y0, y1, z0, z1, -1); return s

    # ---- cells
    def cells(s):
        s.C = [np.unique(np.concatenate([o[1][2 * k:2 * k + 2] for o in s.ops])) for k in range(3)]; s.C = [np.concatenate([[c[0] - 1], c, [c[-1] + 1]]) for c in s.C]; A = np.zeros([len(c) - 1 for c in s.C], np.int8)
        for m, q in s.ops: i = [slice(*np.searchsorted(s.C[k], q[2 * k:2 * k + 2])) for k in range(3)]; A[tuple(i)] = m
        s.A = A

    def arrises(s):
        """Outward edges: exactly one of the four cells round a grid line is solid."""
        s.E = []; A = s.A > 0
        for c in range(3):
            a, e = [k for k in range(3) if k != c]; S = np.moveaxis(A, (a, e, c), (0, 1, 2)); q = [S[:-1, :-1], S[1:, :-1], S[:-1, 1:], S[1:, 1:]]; n = sum(v.astype(int) for v in q)
            for k, (sa, se) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
                M = (n == 1) & q[k]
                for i, j in zip(*np.nonzero(M.any(2))):
                    r = np.concatenate([[0], M[i, j].astype(int), [0]]); d = np.diff(r); st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; line = S[i + (sa < 0), j + (se < 0)]
                    for t0, t1 in zip(st, en): s.E.append((c, a, e, s.C[a][i + 1], s.C[e][j + 1], sa, se, s.C[c][t0], s.C[c][t1], not (t0 > 0 and line[t0 - 1]), not (t1 < len(line) and line[t1])))

    def vertical_kind(s, x, y, z):
        """Solid cells round the upright line at (x, y), height z."""
        i, j = [np.searchsorted(s.C[k], v - 1e-6) for k, v in ((0, x), (1, y))]; k = np.searchsorted(s.C[2], z) - 1; return int((s.A[i - 1:i + 1, j - 1:j + 1, k] > 0).sum())

    # ---- faces
    def build(s):
        s.cells(); s.arrises() if s.c else setattr(s, 'E', [])
        A = s.A
        for a in range(3):
            p, q = [k for k in range(3) if k != a]; T = np.moveaxis(A, (a, p, q), (0, 1, 2)); Cp, Cq = s.C[p], s.C[q]
            for i in range(1, T.shape[0]):
                lo, hi = T[i - 1], T[i]
                for sg, own, other in ((1, lo, hi), (-1, hi, lo)):
                    M = (own > 0) & (other == 0)
                    if not M.any(): continue
                    for m in np.unique(own[M]): s.face(a, float(s.C[a][i]), sg, cellpoly(M & (own == m), Cp, Cq), int(m) - 1)
        s.edges() if s.c else None; return s

    def put(s, a, v, sg, V, I, m, tint, w, off=0.0):
        P = np.empty((len(V), 3)); p, q = [k for k in range(3) if k != a]; P[:, a] = v; P[:, p] = V[:, 0]; P[:, q] = V[:, 1]; N = np.zeros(3); N[a] = sg
        T = V[:, ::-1] if s.upright else V   # boards run along u: turned upright on walls
        s.g.add(P, N, T + [3.1 * a + off, .7 * sg + .37 * a], I, s.mats[m], tint, w)

    def face(s, a, v, sg, G, m):
        g, lod = s.g, s.b.lod; p, q = [k for k in range(3) if k != a]
        for c, ea, ee, va, ve, sa, se, t0, t1, _, _ in s.E:   # shrink along outward edges
            if ea == a and abs(va - v) < 1e-6 and sa == sg: o, w, so = ee, ve, se
            elif ee == a and abs(ve - v) < 1e-6 and se == sg: o, w, so = ea, va, sa
            else: continue
            lo, hi = sorted((w, w - so * s.c)); R = sbox(lo, t0, hi, t1) if o == p else sbox(t0, lo, t1, hi); G = G.difference(R)
        if a == 2:
            for R in polys(G): V, I = tri2d(R); s.put(a, v, sg, V, I, m, tonev(s, a, v, sg, 0, R[0].mean(0)), s.wv(a, v, sg, V))
            return
        z0, z1 = G.bounds[1], G.bounds[3]; J = [h for h in s.lifts if z0 + .1 < h < z1 - .1] if m in s.joints else []; gw, gd = s.gr; H = [-BIG] + J + [BIG]
        for k in range(len(H) - 1):
            lo, hi = H[k] + (gw / 2 if lod == 0 and k else 0), H[k + 1] - (gw / 2 if lod == 0 and k < len(H) - 2 else 0); T = G.intersection(sbox(-BIG, lo, BIG, hi))
            if T.is_empty: continue
            for comp in shapely.get_parts(T):
                if comp.geom_type != 'Polygon' or comp.area < 1e-5: continue
                b0, b1 = comp.bounds[0], comp.bounds[2]; X = [x for x in (s.seams(a, v, sg, max(lo, z0), min(hi, z1)) or []) if b0 + .35 < x < b1 - .35] if s.seams and m in s.joints and lod < 2 else []; X = [-BIG] + sorted(X) + [BIG]; L = .006 if lod == 0 else 0
                for i in range(len(X) - 1):
                    Q = comp.intersection(sbox(X[i] + (L / 2 if i else 0), -BIG, X[i + 1] - (L / 2 if i < len(X) - 2 else 0), BIG))
                    if not Q.is_empty: s.panel(a, v, sg, Q, m, k * 31 + i)
                    if L and i:
                        for R in polys(comp.intersection(sbox(X[i] - L / 2, -BIG, X[i] + L / 2, BIG))): V, I = tri2d(R); s.put(a, v, sg, V, I, m, arr([.62] * 3), .45)
        if lod == 0 and J: [s.groove(a, v, sg, G, h, m) for h in J]

    def panel(s, a, v, sg, Q, m, key):
        t = tonev(s, a, v, sg, key, Q.centroid.coords[0]); lod = s.b.lod; z0, z1 = Q.bounds[1], Q.bounds[3]; top = next((h for h in s.tops if abs(z1 - h) < .03 + s.c), None); und = next((h for h in s.under if abs(z1 - h) < .03 + s.c), None)
        zl = []
        if lod == 0:
            if top or und: zl = [z1 - .28, z1 - .75, z1 - 1.25]
            gz = [s.b.ground(*((v, u) if a == 0 else (u, v))) for u in (Q.bounds[0], (Q.bounds[0] + Q.bounds[2]) / 2, Q.bounds[2])]
            if z0 < max(gz) + .05 and m in s.joints: zl += [max(gz) + .05, max(gz) + .6]
        zl = [z for z in zl if z0 + .04 < z < z1 - .04]
        if not zl:
            for R in polys(Q):
                V, I = tri2d(R); s.put(a, v, sg, V, I, m, t, s.wv(a, v, sg, V))
            return
        W = Q.bounds[2] - Q.bounds[0]; us = np.linspace(Q.bounds[0], Q.bounds[2], max(2, int(round(W / .75)) + 1)) if top or und else [Q.bounds[0], Q.bounds[2]]; V, I = grid(Q, us, [z0, *zl, z1])
        if not len(I): return
        w = s.wv(a, v, sg, V)
        if top or und:
            r = np.random.default_rng(int(abs(v) * 97 + sg * 13 + a * 7 + z1 * 11)); k0 = r.uniform(.45, 1, 4096); xi = np.round((V[:, 0] - Q.bounds[0]) / max(W, 1e-3) * (len(us) - 1)).astype(int) % 4096; f = np.clip(1 - (z1 - V[:, 1]) / 1.25, 0, 1); w = np.maximum(w, s.base + (.88 - s.base) * f ** 1.25 * k0[xi] * (1 if top else .8))
        s.put(a, v, sg, V, I, m, t, w)

    def wv(s, a, v, sg, V):
        """Weathering at points of a face: splash at the ground, a little more on soffits and ledges."""
        if a == 2: return s.base + (.12 if sg > 0 else .05)
        if s.b.lod: return s.base + .05
        gz = np.array([s.b.ground(*((v, u) if a == 0 else (u, v))) for u in np.unique(V[:, 0])]); h = V[:, 1] - np.interp(V[:, 0], np.unique(V[:, 0]), gz); return np.where(h < .62, np.clip(.62 - (h - .05) * .8, s.base, .62), s.base + .03)

    def groove(s, a, v, sg, G, h, m):
        gw, gd = s.gr; lo, hi = h - gw / 2, h + gw / 2; o = 1 - a; D = v - sg * gd; mat = s.mats[m]; dk = arr([.6] * 3)
        for c in shapely.get_parts(G.intersection(sbox(-BIG, lo, BIG, hi))):
            if c.is_empty or c.geom_type != 'Polygon' or c.bounds[3] - c.bounds[1] < gw * .98: continue
            u0, u1 = c.bounds[0], c.bounds[2]; e = []
            for u, k in ((u0, -1), (u1, 1)):
                uu = u + k * s.c; q = max((s.vertical_kind(*((v, x) if a == 0 else (x, v)), h) for x in (u, uu)), key=lambda n: (n in (1, 3), n)); e.append(u + k * (s.c if q == 1 else 0) - k * (gd if q == 1 else -gd if q == 3 else 0))
            def P(d, u, z): r = [0, 0, z]; r[a] = d; r[o] = u; return r
            n = [0, 0, 0]; n[a] = sg; Q = arr([[0, 1, 2], [0, 2, 3]]).astype(int); T = arr([(lo, e[0]), (lo, e[1]), (hi, e[1]), (hi, e[0])]); s.g.add([P(D, e[0], lo), P(D, e[1], lo), P(D, e[1], hi), P(D, e[0], hi)], n, T, Q, mat, dk, .5)
            for z, nz in ((hi, -1), (lo, 1)): s.g.add([P(v, u0, z), P(v, u1, z), P(D, e[1], z), P(D, e[0], z)], (0, 0, nz), T, Q, mat, dk * 1.25, .5)

    def edges(s):
        """Softened arrises, split at the lift joints, and the little triangles where three meet."""
        c = s.c; V = {}
        for ax, a, e, va, ve, sa, se, t0, t1, f0, f1 in s.E:
            cut = [h for h in s.lifts if t0 + .1 < h < t1 - .1] if ax == 2 else []; T = [t0 + (c if f0 else 0)] + [x for h in cut for x in (h - s.gr[0] / 2, h + s.gr[0] / 2)] + [t1 - (c if f1 else 0)]
            i = [np.clip(np.searchsorted(s.C[k], x) - 1, 0, None) for k, x in ((a, va - sa * 1e-3), (e, ve - se * 1e-3), (ax, (t0 + t1) / 2))]; ix = [0, 0, 0]; ix[a], ix[e], ix[ax] = i; m = max(0, int(s.A[tuple(ix)]) - 1)
            def P(x, y, t): r = [0, 0, 0]; r[a], r[e], r[ax] = x, y, t; return r
            na, ne = np.zeros(3), np.zeros(3); na[a], ne[e] = sa, se
            for x0, x1 in zip(T[::2], T[1::2]): s.g.add([P(va, ve - se * c, x0), P(va, ve - se * c, x1), P(va - sa * c, ve, x1), P(va - sa * c, ve, x0)], [na, na, ne, ne], [(x0, 0), (x1, 0), (x1, c), (x0, c)], [(0, 1, 2), (0, 2, 3)], s.mats[m], tonev(s, a, va, sa, 0, (0, 0)) * 1.02, min(1, s.base + .15))
            for t, f, st in ((t0, f0, -1), (t1, f1, 1)):
                if f: k = [0, 0, 0]; k[a], k[e], k[ax] = va, ve, t; sn = [0, 0, 0]; sn[a], sn[e], sn[ax] = sa, se, st; V.setdefault((*k, *sn), []).append(m)
        for (x, y, z, sx, sy, sz), m in V.items():
            if len(m) == 3: s.g.add([(x, y - sy * c, z - sz * c), (x - sx * c, y, z - sz * c), (x - sx * c, y - sy * c, z)], [(sx, 0, 0), (0, sy, 0), (0, 0, sz)], [(0, 0), (c, 0), (0, c)], [(0, 1, 2)], s.mats[m[0]], None, .3)


def tonev(s, a, v, sg, key, c):
    """Each pour has its own tone."""
    r = np.random.default_rng(int(abs(v * 100) + 1000 * a + 500 * (sg + 1) + 77 * key + int(abs(c[0]) * 3) * 13) % (1 << 31)); k = 1 + r.normal(0, s.tone) if s.tone else 1; k = clamp(k, 1 - 1.8 * s.tone, 1 + 1.6 * s.tone); return arr([k, k * (1 + r.normal(0, .006)), k * (1 + r.normal(0, .014))])


def cellpoly(M, X, Y):
    """Cells of a mask -> one shape. Runs along the second axis first, so that few boxes are joined."""
    B = []
    for i in np.nonzero(M.any(1))[0]:
        d = np.diff(np.concatenate([[0], M[i].astype(int), [0]])); B += [sbox(X[i], Y[j0], X[i + 1], Y[j1]) for j0, j1 in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0])]
    return shapely.union_all(B).simplify(1e-6)


def ghost(b, ring, top, bottom=None, name='body', part=False):
    """Mass without walls: tells the kit where the building stands."""
    m = b.mass(ring, top, bottom, name=name); [w.off() for w in m.walls]
    if part: m.is_part = True
    return m


def slab(g, P, mat, th=.05, n=None, tint=None, w=None, uv=None):
    """One flat polygon in space."""
    g.face(P, mat, tint=tint, w=w, n=n, uv=uv)
