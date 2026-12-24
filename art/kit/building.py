"""Building, Mass, Wall: outlines become walls, walls take openings and bands, and everything is cut and joined at the end."""
import json, math, os, zlib
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box as sbox
from .core import *
from .core import seg, seg_normals
from . import profiles as pf

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
WHITE, CREAM, STONE_WHITE, DARK, BRONZE, GREEN, SAGE, RED = '#efece2', '#e6dcc4', '#d9d3c4', '#22211f', '#3a2f25', '#1f3a2e', '#7d8a74', '#6a221c'


def spread(n, L, left=0, right=0): return left + (np.arange(n) + .5) * (L - left - right) / n


def grid(P, us, vs):
    """Cut a polygon along grid lines. Returns shared vertices and triangles without cracks."""
    us, vs = np.unique(np.round(us, 5)), np.unique(np.round(vs, 5)); x0, y0 = [a.ravel() for a in np.meshgrid(us[:-1], vs[:-1])]; x1, y1 = [a.ravel() for a in np.meshgrid(us[1:], vs[1:])]
    B = shapely.box(x0, y0, x1, y1); shapely.prepare(P); full = shapely.covers(P, B); part = shapely.intersects(P, B) & ~full; V, I, n = [], [], 0
    if full.any():
        q = np.stack([np.stack([x0, y0], 1), np.stack([x1, y0], 1), np.stack([x1, y1], 1), np.stack([x0, y1], 1)], 1)[full].reshape(-1, 2)
        I.append((np.array([[0, 1, 2, 0, 2, 3]]) + 4 * np.arange(len(q) // 4)[:, None]).reshape(-1, 3)); V.append(q); n = len(q)
    if part.any():
        for c in shapely.intersection(P, B[part]):
            for R in polys(c):
                if abs(area(R[0])) < 1e-6: continue
                v, t = tri2d(R); V.append(v); I.append(t + n); n += len(v)
    if not V: return np.zeros((0, 2)), np.zeros((0, 3), int)
    V, inv = np.unique(np.round(np.concatenate(V), 5), axis=0, return_inverse=True); return V, inv.ravel()[np.concatenate(I)]


class Cut:
    """One hole in a wall: ring in wall metres round the opening's own origin, depth to the frame, splay = how much it narrows on the way in."""
    def __init__(s, ring, depth=.15, splay=0, mat=None, bottom=True): s.ring, s.depth, s.splay, s.mat, s.bottom = ccw(arr(ring)), depth, splay, mat, bottom


class Wall:
    def __init__(s, m, i, p0, p1, z0, z1):
        s.m, s.b, s.i = m, m.b, i; s.p0, s.p1 = arr(p0), arr(p1); s.d = unit(s.p1 - s.p0); s.n = arr([s.d[1], -s.d[0]]); s.L = float(np.linalg.norm(s.p1 - s.p0))
        s.F = Frame.wall(p0, p1); s.z0, s.z1 = z0, z1; s.top = None; s.ops = []; s.drips = []; s.on = True; s.mat = m.mat; s.u0 = 0; s.parapet = None; s.nl = s.nr = None; s.holes = []; s.az = math.degrees(math.atan2(s.n[1], s.n[0])) % 360

    def bays(s, n, left=0, right=0): return spread(n, s.L, left, right)
    def frame(s, u=0, v=0, out=0): return s.F.at(u, v, out)
    def xy(s, u, out=0): return s.p0 + s.d * u + s.n * out

    def put(s, op, u, v=0.0):
        """Place an opening: bottom centre at u (from the left, seen from outside) and height v. Lists give every combination."""
        for x in np.atleast_1d(u):
            for y in np.atleast_1d(v):
                if x - op.w / 2 < -.01 or x + op.w / 2 > s.L + .01: s.b.warn(f"{s}: opening {op.w:.2f} wide at u={x:.2f} runs past the wall (length {s.L:.2f})")
                s.ops.append((op, float(x), float(y)))
        return s

    def hole(s, ring, depth=.3, mat=None, u=0, v=0):
        """Plain hole, nothing in it (archways, belfries). ring in wall metres."""
        s.holes.append((Cut(ring, depth, 0, mat), u, v)); return s

    def off(s): s.on = False; return s

    def band(s, prof, v, u0=0, u1=None, mat=None, **k):
        """A moulding on this wall only."""
        P = pf.get(prof, **{q: k.pop(q) for q in ('h', 'out') if q in k}); u1 = s.L if u1 is None else u1
        s.b.g.sweep([s.xy(u0), s.xy(u1)], P, mat or s.b.sty['trim'], z=v, **k); return s

    def __repr__(s): return f"{s.m.name}[{s.i}] facing {'E NE N NW W SW S SE'.split()[int((s.az + 22.5) // 45) % 8]}"

    # ---- building
    def outline(s): return arr([(0, s.z0), (s.L, s.z0)] + list(reversed(s.top or [(0, s.z1), (s.L, s.z1)])))

    def weather(s, U, V):
        """Weathering at wall points: splash at the ground, streaks under everything that sheds water."""
        b = s.b.g.base; w = np.full(len(U), b); h = V - np.interp(U, s.gu, s.gv); w = np.maximum(w, np.where(h < .62, lerp(.72, b, np.clip(h / .6, 0, 1)), 0))
        for u, hw, v, k, ln in s.drips:
            q = np.clip(1 - np.maximum(0, abs(U - u) - hw) / .14, 0, 1) * np.where(V <= v + 1e-3, np.clip(1 - (v - V) / ln, 0, 1), 0); w = np.maximum(w, b + (k - b) * q)
        return np.clip(w, 0, 1)

    def build(s):
        b, g, lod, L = s.b, s.b.g, s.b.lod, s.L; s.gu = np.linspace(0, L, max(2, int(L / 2) + 2)); s.gv = arr([b.ground(*s.xy(u, .4)) for u in s.gu]); b.stats['wall'] += L * (s.z1 - s.z0)
        s.edge = [np.array([s.z0, s.z1]), np.array([s.z0, s.z1])]; s.ends = [s.outline()[-1][1], s.outline()[2][1]]
        if not s.on: return
        co = .007 if lod == 0 else 0; cuts = [(c, u, v) for op, u, v in s.ops for c in op.cuts(lod)] + (s.holes if lod < 2 else [])
        if lod == 0:
            for op, u, v in s.ops: s.drips += [(u + x, hw, v + y, k, ln) for x, hw, y, k, ln in op.drips()]
        P = Polygon(s.outline()).intersection(sbox(s.cut[0], -99, L - s.cut[1], 999)); U = [s.cut[0], L - s.cut[1]]; bb = P.bounds; Vv = [bb[1], bb[3]]; H = []
        for c, u, v in cuts:
            R = c.ring + [u, v]; B = offset(R, co) if co else R; x0, y0, x1, y1 = bbox(B); U += [x0, x1]; Vv += [y0, y1]; H.append((c, R, B))
        if H: P = P.difference(shapely.unary_union([poly(h[2]) for h in H]))
        if lod == 0:
            for u, hw, v, k, ln in s.drips: U += [u - hw - .14, u - hw, u + hw, u + hw + .14]; Vv += [v, v - .35 * ln, v - ln]
        def lines(a, lo, hi, gap):
            a = np.sort([x for x in a if lo - 1e-9 <= x <= hi + 1e-9]); keep = [a[0]]
            for x in a[1:]:
                if x - keep[-1] > gap: keep.append(x)
            if hi - keep[-1] < gap and len(keep) > 1: keep[-1] = hi
            return arr(keep)
        # lines that belong to openings must stay exact
        U, Vv = (np.unique(np.round(U, 5)), np.unique(np.round(Vv, 5))) if lod else (lines(U, s.cut[0], L - s.cut[1], .02), lines(Vv, bb[1], bb[3], .02))
        parts = [P]
        if lod == 0 and s.gv.min() + .6 > s.z0:
            low = Polygon([(-1, s.z0 - 9), (L + 1, s.z0 - 9)] + [(u, v + .6) for u, v in [(L + 1, s.gv[-1])] + list(zip(s.gu, s.gv))[::-1] + [(-1, s.gv[0])]]); parts = [P.intersection(low), P.difference(low)]
        E = [[], []]
        for Q in parts:
            if Q.is_empty: continue
            if lod == 0: V, I = grid(Q, U, Vv)
            else:
                V, I, n = [], [], 0
                for R in polys(Q): v, t = tri2d(R); V.append(v); I.append(t + n); n += len(v)
                if not V: continue
                V, I = np.concatenate(V), np.concatenate(I)
            if not len(I): continue
            N = arr([0, 0, 1.]) if s.nl is None else unit(s.nl * (1 - V[:, :1] / L) + s.nr * V[:, :1] / L)
            g.add(np.c_[V, np.zeros(len(V))], N, V + [s.u0, -s.m.v0], I, s.mat, s.m.tint, s.weather(V[:, 0], V[:, 1]) if lod == 0 else None, s.F)
            for k, x in enumerate((s.cut[0], L - s.cut[1])): E[k].append(V[abs(V[:, 0] - x) < 1e-4, 1])
        s.edge = [np.unique(np.round(np.concatenate(e), 5)) if e else s.edge[k] for k, e in enumerate(E)]
        if lod == 2: return
        for c, R, B in H:
            k = len(R); A, C = [], []
            for i in range(k):
                a0, a1, c0, c1 = R[i], R[(i + 1) % k], B[i], B[(i + 1) % k]; t = [0.]
                if lod == 0:
                    for ax, ln in ((0, U), (1, Vv)):
                        d = c1[ax] - c0[ax]
                        if abs(d) > 1e-6: q = (ln - c0[ax]) / d; t += list(q[(q > 1e-4) & (q < 1 - 1e-4)])
                for q in np.unique(np.round(t, 6)): A.append(lerp(a0, a1, q)); C.append(lerp(c0, c1, q))
            A, C = arr(A), arr(C); inn = offset(A, -c.splay) if c.splay else A; N, _ = seg_normals(A, True, 35); N3 = np.concatenate([-N, np.zeros(N.shape[:2] + (1,))], 2); S, T, Q = seg(A), seg(C), seg(inn)
            d = S[:, 1] - S[:, 0]; keep = np.linalg.norm(d, axis=1) > 1e-6
            if not c.bottom: keep &= ~((abs(d[:, 1]) < 1e-5) & (d[:, 0] > 0) & (S[:, 0, 1] < bbox(R)[1] + 1e-4))
            z = lambda X, h: np.concatenate([X, np.full(X.shape[:2] + (1,), h)], 2); o = arr([s.u0, -s.m.v0]); S, T, Q, N3, d = S[keep], T[keep], Q[keep], N3[keep], d[keep]; vert = abs(d[:, 1]) > abs(d[:, 0]); n = N3[:, 0, :2]
            shift = lambda h: np.where(vert[:, None], np.stack([np.sign(n[:, 0]), 0 * n[:, 0]], 1), np.stack([0 * n[:, 0], np.sign(n[:, 1])], 1))[:, None] * -h; Tu = lambda X, h: X + o + shift(h)
            wt = lambda X: np.stack([s.weather(X[:, e, 0], X[:, e, 1]) for e in (0, 1)], 1) * .9
            if co: g.quads(z(S, -co), z(T, 0), N3, arr([0, 0, 1.]), Tu(S, co), T + o, s.mat, s.m.tint, (wt(S), wt(T)), s.F)
            sl = unit(N3 * c.depth + arr([0, 0, c.splay])) if c.splay else N3; mt = b.sty['trim'] if isinstance(c.mat, str) and c.mat == 'trim' else c.mat or s.mat; dd = c.depth + (.01 if g.lod == 0 and not c.splay and c.depth > .05 else 0)      # a centimetre behind the front of the frame: its bevelled edge left a crack one could see the sky through
            g.quads(z(S, -co), z(Q, -dd), sl, sl, Tu(S, co), Tu(Q, dd), mt, s.m.tint if c.mat is None else None, (wt(S), wt(Q)), s.F)


class Mass:
    """A solid with vertical walls on an outline. m['W'] is the longest wall facing west, m['W2'] the second from the left, m[3] by edge."""

    def __init__(s, b, ring, top, bottom=None, wall=None, tint=None, name=None, smooth=False, v0=None, rough=None, corner=None):
        s.b = b; s.R = ccw(tidy(poly_ring(ring))); s.top = top; s.name = name or f"mass{len(b.masses)}"; s.mat = wall or b.sty['wall']; s.smooth = smooth; s.bands = []; s.rough = rough; s.corner = corner; s.capped = None; s.lip = 0
        if isinstance(s.mat, (tuple, list)): s.mat, c = s.mat; tint = rgb(c) if tint is None else rgb(c) * tint
        s.tint = None if tint is None else rgb(tint); n = len(s.R); gr = [b.ground(*p) for p in s.R]; s.auto = bottom is None; s.z0 = min(gr) - .6 if bottom is None else bottom; s.v0 = s.z0 if v0 is None else v0
        s.walls = [Wall(s, i, s.R[i], s.R[(i + 1) % n], s.z0, top) for i in range(n)]; u = float(b.g.rng.uniform(0, 40))
        for w in s.walls: w.u0 = u; u += w.L
        s.poly = Polygon(s.R); b.masses.append(s)

    def facing(s, side):
        a = {'E': 0, 'NE': 45, 'N': 90, 'NW': 135, 'W': 180, 'SW': 225, 'S': 270, 'SE': 315}[side]; tol = 23 if len(side) == 2 else 44
        q = [w for w in s.walls if abs((w.az - a + 180) % 360 - 180) <= tol]
        if not q: raise KeyError(f"{s.name} has no wall facing {side}. It has: {[str(w) + f' L={w.L:.1f}' for w in s.walls]}")
        if len(side) == 1 and any(abs((w.az - a + 180) % 360 - 180) < 12 for w in q): q = [w for w in q if abs((w.az - a + 180) % 360 - 180) < 12]
        r = arr([-math.sin(rad(a)), math.cos(rad(a))]); return sorted(q, key=lambda w: (w.p0 + w.p1) @ r)

    def __getitem__(s, k):
        if isinstance(k, (int, np.integer)): return s.walls[k]
        side = k.rstrip('0123456789'); q = s.facing(side); i = k[len(side):]; return q[int(i) - 1] if i else max(q, key=lambda w: w.L)

    def at(s, x, y):
        """The wall nearest to a point."""
        return min(s.walls, key=lambda w: LineString([w.p0, w.p1]).distance(shapely.Point(x, y)))

    def hide(s, *sides):
        """Leave walls out (they stand inside another mass)."""
        for k in sides: s[k].off()
        return s

    def band(s, prof='string', v=0, mat=None, sides=None, skip=(), over=False, tint=None, lod=None, blocks=None, z=None, **k):
        """Moulding round the whole mass, mitred at corners, broken at doors and tall windows unless over=True. prof: name (h=, out= to size it) or points."""
        P = pf.get(prof, **k); W = [w for w in s.walls if w.on]; W = [s[q] if not hasattr(q, 'F') else q for q in sides] if sides else W; S = [s[q] if not hasattr(q, 'F') else q for q in skip]
        s.bands.append(dict(P=arr(P), v=v, mat=mat or s.b.sty['trim'], W={w.i for w in W if w not in S}, over=over, tint=tint, lod=lod, blocks=blocks)); return s

    def cornice(s, kind='classical', v=None, **k):
        """classical, dentil, modillion, bracket, corbel, block, gutter, eaves. h= and out= size it."""
        crown = v is None; v = s.top if v is None else v; mat = k.pop('mat', None); P, bl, hgt = pf.cornice(kind, **{q: k.pop(q) for q in ('h', 'out', 'step') if q in k})
        if crown and kind != 'gutter':
            s.lip = float(P[:, 0].max())
            if any(getattr(r, 'mass', None) is s for r in s.b.roofs): s.b.warn(f'{s.name}: call cornice() before roof(), so that the roof can start at its lip')
        return s.band(P, v - hgt, mat=mat, blocks=bl, over=True, **k)

    def roof(s, kind='hip', pitch=45, **k):
        from . import roofs; r = roofs.make(s.b, s, kind, pitch, **k); return r

    def cap(s, z=None, mat=None, tint=None):
        """Flat lid, no parapet."""
        s.capped = (s.top if z is None else z, mat or 'roof_gravel', tint); return s

    def runs(s, idx, lo, hi, over):
        """Stretches of the outline that carry a band: list of (points, closed)."""
        n = len(s.walls); out = []; cur = None; any_break = len(idx) < n
        iv = {}
        for i in idx:
            w = s.walls[i]; q = [(0., w.L)]
            if not over:
                for op, u, v in w.ops:
                    a, c = op.block(v, lo, hi)
                    if a is None: continue
                    a, c = u + a, u + c; q = [x for p in q for x in ((p[0], min(p[1], a)), (max(p[0], c), p[1])) if x[1] - x[0] > .02]
            iv[i] = q; any_break |= len(q) != 1 or q[0] != (0., w.L)
        if not any_break: return [(s.R, True)]
        start = next((i for i in range(n) if i not in iv or not iv[i] or iv[i][0][0] > 0), 0)
        for k in range(n):
            i = (start + k) % n; w = s.walls[i]
            for a, c in iv.get(i, []):
                if cur is not None and a == 0: cur.append(w.xy(c))
                else:
                    if cur: out.append(cur)
                    cur = [w.xy(a), w.xy(c)]
                if c < w.L: out.append(cur); cur = None
            if i not in iv or not iv[i]:
                if cur: out.append(cur)
                cur = None
        if cur: out.append(cur)
        return [(arr(p), False) for p in out]

    def build(s):
        b, g, lod = s.b, s.b.g, s.b.lod; n = len(s.walls); rf = MATBY[s.mat]['relief'] >= 50 if s.rough is None else s.rough
        c0 = s.corner if s.corner is not None else (.012 if MATBY[s.mat]['relief'] < 12 else .02); turn = []
        for i, w in enumerate(s.walls):
            q = s.walls[i - 1]; a = math.degrees(math.atan2(q.d[0] * w.d[1] - q.d[1] * w.d[0], q.d @ w.d)); turn.append(a)
        kind = ['flat' if s.smooth or abs(a) < 14 else 'convex' if a > 0 else 'concave' for a in turn]; cr = [(.11 if rf else c0) if lod == 0 and k == 'convex' and s.walls[i].on and s.walls[i - 1].on else 0 for i, k in enumerate(kind)]
        for i, w in enumerate(s.walls):
            w.cut = (cr[i], cr[(i + 1) % n])
            if s.smooth or kind[i] == 'flat' or kind[(i + 1) % n] == 'flat':
                f = lambda v: arr([v @ w.d, 0, v @ w.n]); w.nl = f(unit(w.n + s.walls[i - 1].n)) if kind[i] == 'flat' else arr([0, 0, 1.]); w.nr = f(unit(w.n + s.walls[(i + 1) % n].n)) if kind[(i + 1) % n] == 'flat' else arr([0, 0, 1.])
            w.build()
        if lod == 0:
            for i in range(n):
                if cr[i]: (s.rough_corner if rf else s.plain_corner)(s.walls[i - 1], s.walls[i], cr[i], turn[i])
        for B in s.bands: s.build_band(B)
        if s.capped: z, m, t = s.capped; g.prism(s.R, z - .05, z, m, sides=False, corner=0, bevel=0, tint=t)
        if all(w.on for w in s.walls): b.colliders.append((s.R, s.z0, s.top))

    def plain_corner(s, A, B, c, turn):
        va, vb = A.edge[1], B.edge[0]; pa, pb = A.xy(A.L - c), B.xy(c); P = [(*pa, v) for v in va] + [(*pb, v) for v in vb]; N = [(*A.n, 0)] * len(va) + [(*B.n, 0)] * len(vb); T = [(A.u0 + A.L - c, v - s.v0) for v in va] + [(A.u0 + A.L + c, v - s.v0) for v in vb]
        W = np.concatenate([A.weather(np.full(len(va), A.L - c), va), B.weather(np.full(len(vb), c), vb)]); I = []; i = j = 0; m = len(va)
        while i < len(va) - 1 or j < len(vb) - 1:
            if j == len(vb) - 1 or (i < len(va) - 1 and va[i + 1] <= vb[j + 1]): I.append((i, m + j, i + 1)); i += 1
            else: I.append((i, m + j, m + j + 1)); j += 1
        s.b.g.add(P, N, T, I, s.mat, s.tint, W)

    def rough_corner(s, A, B, c, turn):
        """Rock-faced arris: every stone bulges its own way and the joints pull back. Silhouette and highlights are real."""
        g = s.b.g; r = g.rng; lo, hi = max(A.edge[1][0], B.edge[0][0]), min(A.edge[1][-1], B.edge[0][-1]); k = s.b.relief; rows = []; z = lo; co = pf.courses(s.mat, A.u0 + A.L, lo - s.v0, hi - s.v0, r); fine = s.rough == 2
        for z0, z1 in co:
            z0, z1 = z0 + s.v0, z1 + s.v0; h = z1 - z0; a, e, f = r.uniform(.002, .034, 3) * k; m = r.uniform(.3, .6)
            rows += [(z0, -.006, .0), (z0 + .012, a * .55, .4 * f), (z0 + m * h, max(a, e), f), (z1 - .014, e * .6, .5 * f)] if h > .09 else [(z0, -.006, 0), (z0 + h * .5, a, f)]
        if g.mid: rows = [q for z0, z1 in co for k in [[i for i, x in enumerate(rows) if z0 + s.v0 - 1e-6 <= x[0] < z1 + s.v0 - 1e-6]] for q in ([rows[k[2]]] if len(k) > 2 else [rows[i] for i in k[-1:]])]; rows.insert(0, (lo, -.006, 0)); fine = False
        rows.append((hi, -.004, 0)); P, N, T, W, I = [], [], [], [], []; dg = unit(A.n + B.n); P0 = B.p0; q = c * .45
        for zz, d, e in rows:
            for x, off, u in (((-c - .003, -.0008, -c), (-q, e, -q), (0, d, 0), (q, e, q), (c + .003, -.0008, c)) if fine else ((-c - .003, -.0008, -c), (0, d, 0), (c + .003, -.0008, c))):
                p = P0 + (A.d * x + A.n * off if x < 0 else B.d * x + B.n * off if x > 0 else dg * off * 1.3); P.append((*p, zz)); T.append((A.u0 + A.L + u, zz - s.v0)); W.append(A.weather(arr([A.L + x]), arr([zz]))[0] if x < 0 else B.weather(arr([max(0, x)]), arr([zz]))[0])
        P = arr(P); K = 5 if fine else 3; M = len(rows); q = np.arange(M * K).reshape(M, K); a, b_, c_, d_ = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); I = np.concatenate([np.stack([a, b_, c_], 1), np.stack([a, c_, d_], 1)])
        fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P); [np.add.at(N, I[:, j], fn) for j in range(3)]; N = unit(N); N[q[:, 0]] = unit(N[q[:, 0]] * .25 + [*A.n, 0]); N[q[:, -1]] = unit(N[q[:, -1]] * .25 + [*B.n, 0]); g.add(P, N, T, I, s.mat, s.tint, W)

    def build_band(s, B):
        b, g, lod = s.b, s.b.g, s.b.lod; P = B['P']; out = P[:, 0].max(); need = B['lod'] if B['lod'] is not None else 2 if out > .24 else 1 if out > .05 else 0
        if lod > need: return
        if lod: i = P[:, 0] > out * .7; P = arr([(0, P[:, 1].min() if out < .2 else P[i, 1].min() - .3 * (P[i, 1].min() - P[:, 1].min())), (out, P[i, 1].min()), (out, P[i, 1].max()), (0, P[:, 1].max())])
        for path, closed in s.runs(B['W'], B['v'] + P[:, 1].min(), B['v'] + P[:, 1].max(), B['over']):
            g.sweep(path, P, B['mat'], z=B['v'], closed=closed, tint=B['tint'], turn=16 if not s.smooth else 40, wf=lambda X: np.where(X[..., 2] > B['v'] + P[:, 1].mean(), .55, .42))
            if B['blocks'] and lod == 0: b.blocks_along(path, closed, B['v'], B['mat'], B['tint'], **B['blocks'])


def poly_ring(g):
    if hasattr(g, 'exterior'): return arr(g.exterior.coords)[:-1]
    return arr(g)[:, :2]


class Building:
    def __init__(s, slug, lod=0, info=None, measure=None):
        s.slug, s.lod, s.info = slug, lod, info or {}; m = s.measure = measure if measure is not None else s.load(slug, s.info); s.origin = arr(s.info.get('origin', m.get('origin', (0, 0, 0)))); r = float(s.info.get('rotation', m.get('rotation', 0))); s.rot = (r + 45) % 90 - 45
        s.old = s.info.get('old', s.info.get('year', 1900) < 1945); s.g = Geo(lod, zlib.crc32(slug.encode()), .35 if s.old else .15, .008 if s.old else .005); s.masses, s.roofs, s.colliders, s.walks, s.lamps, s.clocks, s.logs, s.kept = [], [], [], [], [], [], [], {}
        s.extras = []; s.relief = 1.0; s.stats = dict(wall=0); s.dtm = None; s.anchors = []; s.parts_ = {}
        s.sty = dict(wall='limestone_ashlar', trim='limestone_smooth', roof='slate_grey', frame=('paint_smooth', WHITE), metal='lead', iron='iron_black', door='wood_door', gutter='copper_brown'); s.g.default = s.sty['trim']; s.g.sty = s.sty; s.g.wallmat = s.sty['wall']
        for k in ('box', 'prism', 'plate', 'sweep', 'lathe', 'tube', 'skin', 'ball', 'face'): setattr(s, k, getattr(s.g, k))

    @staticmethod
    def load(slug, info):
        for p in (info.get('measure'), os.path.join(ROOT, 'data', 'refs', slug, 'measure.json')):
            if p and os.path.exists(p): return json.load(open(p))
        return {}

    def style(s, **k):
        """Default materials: wall, trim, roof, frame, metal, iron, door, gutter. A material is a name or (name, colour)."""
        for q, v in k.items(): mat_id(v[0] if isinstance(v, (tuple, list)) else v); s.sty[q] = v
        s.g.default = s.sty['trim']; return s

    def warn(s, t): s.logs.append(t) if t not in s.logs else None

    # ---- survey
    def local(s, P):
        """Campus metres -> the building's own axes (origin at the footprint centre, z above the datum)."""
        P = arr(P); Q = P[..., :2] - s.origin[:2]; c, k = math.cos(rad(s.rot)), math.sin(rad(s.rot)); q = np.stack([Q[..., 0] * c + Q[..., 1] * k, -Q[..., 0] * k + Q[..., 1] * c], -1)
        return np.concatenate([q, P[..., 2:3] - s.origin[2]], -1) if P.shape[-1] > 2 else q
    def world(s, P):
        P = arr(P); c, k = math.cos(rad(s.rot)), math.sin(rad(s.rot)); q = np.stack([P[..., 0] * c - P[..., 1] * k, P[..., 0] * k + P[..., 1] * c], -1) + s.origin[:2]
        return np.concatenate([q, P[..., 2:3] + s.origin[2]], -1) if P.shape[-1] > 2 else q
    def footprint(s, i=0, square=True):
        """The measured outline in local metres. square: edges within 4 degrees of the axes are put on them."""
        R = s.local(ccw(tidy(arr(s.measure['footprint'][i])[:, :2]))); return ccw(tidy(squared(R) if square else R, eps=.05, colinear=.01))
    def ground(s, x, y):
        """Bare ground at a local point, metres above the datum."""
        if s.dtm is None: s.dtm = ground_patch(s.origin)
        Z, x0, y1, r = s.dtm; p = s.world((x, y)); i, j = (p[0] - x0) / r - .5, (y1 - p[1]) / r - .5; h, w = Z.shape; i, j = clamp(i, 0, w - 1.001), clamp(j, 0, h - 1.001); a, c = int(i), int(j); u, v = i - a, j - c
        return float((Z[c, a] * (1 - u) + Z[c, a + 1] * u) * (1 - v) + (Z[c + 1, a] * (1 - u) + Z[c + 1, a + 1] * u) * v - s.origin[2])

    # ---- masses and parts
    def mass(s, ring, top, bottom=None, **k): return Mass(s, ring, top, bottom, **k)
    def part(s): """A separate piece in its own frame, to be placed many times with b.place."""; g = Geo(s.lod, int(s.g.rng.integers(1 << 30)), s.g.base, s.g.bevel); g.default = s.g.default; g.sty = s.sty; g.wallmat = s.sty['wall']; return g
    def place(s, part, x=0, y=0, z=0, turn=0, F=None): s.g.merge(part, F or Frame((x, y, z)).turn(turn)); return s
    def cached(s, key, fn, variants=1):
        """Build a part once (or a few variants) and reuse it."""
        k = (key, int(s.g.rng.integers(variants)) if variants > 1 else 0)
        if k not in s.kept: p = s.part(); fn(p); s.kept[k] = p
        return s.kept[k]
    def blocks_along(s, path, closed, v, mat, tint, step=.3, w=.14, h=.14, d=.12, z=0, out=0, shape='box', **_):
        """Dentils, modillions, brackets: evenly spaced along a run, never on a corner."""
        from . import parts
        def make(p): parts.block(p, shape, w, h, d, mat, tint)
        q = s.cached(('blk', shape, w, h, d, str(mat)), make); S = seg(path, closed)
        for a, b in S:
            L = np.linalg.norm(b - a); n = max(1, int(round((L + (2 * out if closed or len(S) > 1 else 0)) / step))); e = out if (closed or len(S) > 1) else 0
            if L < w * 1.5: continue
            for u in spread(n, L + 2 * e) - e: s.g.merge(q, Frame.wall(a, b, v + z).at(u, 0, out))
    def walk(s, ring, z, surface='stone'): """Say that people can stand here (porch, terrace, landing). z: number or [a,b,c] plane."""; s.walks.append((poly_ring(ring), z, surface)); return s
    def solid(s, ring, z0, z1): """Extra collider."""; s.colliders.append((poly_ring(ring), z0, z1)); return s
    def lamp(s, x, y, z, power=1, warm=True): """A light on the building. The runtime glows it at dusk."""; s.lamps.append((x, y, z, power, warm)); return s

    # ---- finish
    def finish(s):
        from . import roofs; roofs.settle(s)
        for m in s.masses: m.build()
        for r in s.roofs: r.build()
        for f in s.extras: f()
        nv = 4 if s.lod == 0 else 1
        for m in s.masses:
            for w in m.walls:
                if not w.on: continue
                for op, u, v in w.ops: s.g.merge(s.cached(('op', id(op)), lambda p: (setattr(p, 'wallmat', w.mat), setattr(p, 'sty', s.sty), op.draw(p, s.lod)), nv if op.vary else 1), w.F.at(u, v))
        return s


def squared(R, tol=4.0):
    """Snap near-axis edges to the axes: shared coordinates are averaged by length."""
    R = arr(R); n = len(R); d = np.roll(R, -1, 0) - R; a = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90; hz = [min(x, 90 - x) < tol for x in a]; X, Y = list(range(n)), list(range(n))
    def find(p, i):
        while p[i] != i: i = p[i]
        return i
    for i in range(n):
        j = (i + 1) % n
        if hz[i]:
            p = Y if abs(d[i, 0]) > abs(d[i, 1]) else X; p[find(p, i)] = find(p, j)
    Q = R.copy()
    for p, k in ((X, 0), (Y, 1)):
        r = [find(p, i) for i in range(n)]
        for q in set(r): m = [i for i in range(n) if r[i] == q]; Q[m, k] = R[m, k].mean()
    return Q


_dtm = {}
def ground_patch(o, half=110):
    k = tuple(np.round(o, 2))
    if k in _dtm: return _dtm[k]
    f = os.path.expanduser('~/data/world/dtm.tif')
    if not os.path.exists(f): _dtm[k] = (np.full((4, 4), o[2]), o[0] - 2, o[1] + 2, 1.); return _dtm[k]
    import rasterio
    from rasterio.windows import from_bounds
    with rasterio.open(f) as r:
        w = from_bounds(o[0] - half, o[1] - half, o[0] + half, o[1] + half, r.transform).round_offsets().round_lengths(); Z = r.read(1, window=w, boundless=True, fill_value=o[2]); t = r.window_transform(w); _dtm[k] = (Z.astype(float), t.c, t.f, t.a)
    return _dtm[k]
