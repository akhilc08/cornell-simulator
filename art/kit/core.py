"""Far Above landmark kit: frames, 2-D outlines and the mesh builder. Metres, z up. Pure numpy and shapely.

Everything solid is drawn with a handful of primitives on Geo (plate, prism, box, sweep, lathe, tube, face).
Each takes F=Frame: local x, y in the plane, local z out of it. Winding is fixed from the normals, so only normals matter.
Bevels are thin strips whose normals run from one face to the next: a rounded arris that catches light for two triangles."""
import json, math, os, sys
import numpy as np
import shapely
import shapely.affinity as aff
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.geometry.polygon import orient
import mapbox_earcut as earcut

TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
MATERIALS = json.load(open(os.path.join(HERE, '..', 'materials.json')))['materials']
MATID = {m['name']: m['id'] for m in MATERIALS}
MATBY = {m['name']: m for m in MATERIALS}


def arr(x): return np.asarray(x, float)
def unit(v):
    v = arr(v); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.where(n < 1e-12, 1, n)
def rad(d): return d * math.pi / 180
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a, b): return max(a, min(b, x))


def rgb(c):
    """'#e9e4d6' or (r,g,b) already linear -> linear rgb"""
    if isinstance(c, str):
        c = c.lstrip('#'); v = arr([int(c[i:i + 2], 16) for i in (0, 2, 4)]) / 255
        return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    return arr(c)


def mat_id(name):
    if name not in MATID:
        import difflib
        raise KeyError(f"no material '{name}' in art/materials.json. Close: {difflib.get_close_matches(name, MATID, 5, .3)}")
    return MATID[name]


class Frame:
    """Origin and three unit axes. p() maps local points to the parent frame, v() maps directions."""
    __slots__ = ('o', 'A')

    def __init__(s, o=(0, 0, 0), x=(1, 0, 0), y=(0, 1, 0), z=None):
        x = unit(x); z = unit(np.cross(x, unit(y))) if z is None else unit(z); y = np.cross(z, x)
        s.o = arr(o); s.A = np.stack([x, y, z])
    def p(s, P): return s.o + arr(P) @ s.A
    def v(s, N): return arr(N) @ s.A
    def at(s, x=0, y=0, z=0):
        f = Frame.__new__(Frame); f.o = s.p((x, y, z)); f.A = s.A; return f
    def turn(s, deg, axis='z'):
        c, k = math.cos(rad(deg)), math.sin(rad(deg)); x, y, z = s.A; f = Frame.__new__(Frame); f.o = s.o
        f.A = {'z': lambda: np.stack([x * c + y * k, y * c - x * k, z]), 'x': lambda: np.stack([x, y * c + z * k, z * c - y * k]),
               'y': lambda: np.stack([x * c - z * k, y, z * c + x * k])}[axis](); return f
    def __mul__(s, f):
        g = Frame.__new__(Frame); g.o = s.p(f.o); g.A = f.A @ s.A; return g
    @staticmethod
    def wall(p0, p1, z=0):
        """Frame of a wall from p0 to p1 as seen from outside: x to the right, y up, z out. The solid is on the left of p0->p1."""
        d = unit([p1[0] - p0[0], p1[1] - p0[1], 0]); return Frame((p0[0], p0[1], z), d, (0, 0, 1))


WORLD = Frame()

# ------------------------------------------------------------------ outlines
def rect(x0, y0, x1, y1): return arr([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def circle(cx, cy, r, n=32, a0=0, a1=360):
    full = abs(a1 - a0) >= 360; t = np.radians(np.linspace(a0, a1, n + (0 if full else 1), endpoint=not full))
    return np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)
def ngon(cx, cy, r, n, turn=0, flat=True):
    """Regular polygon. r is to the flats if flat, else to the corners. First face looks along `turn` degrees."""
    R = r / math.cos(math.pi / n) if flat else r; t = np.radians(turn) + (np.arange(n) - .5) * TAU / n
    return np.stack([cx + R * np.cos(t), cy + R * np.sin(t)], 1)


def arch(w, spring, kind='round', rise=None, n=10):
    """Points of an arch head from the right springing to the left one, both included. kind: round, segmental, pointed, tudor, basket."""
    a = w / 2
    if kind == 'round': rise = a if rise is None else rise; t = np.linspace(0, math.pi, 2 * n + 1); return np.stack([a * np.cos(t), spring + rise * np.sin(t)], 1)
    if kind == 'segmental':
        rise = w * .14 if rise is None else rise; R = (a * a + rise * rise) / (2 * rise); h = math.asin(min(1, a / R))
        t = np.linspace(h, -h, max(3, n) + 1); return np.stack([R * np.sin(t), spring + rise - R + R * np.cos(t)], 1)
    if kind == 'pointed':
        rise = w * .866 if rise is None else rise; R = (a * a + rise * rise) / (2 * a); c = a - R   # centre of the right-hand arc
        e = math.atan2(rise, -c); t = np.linspace(0, e, n + 1); r = np.stack([c + R * np.cos(t), spring + R * np.sin(t)], 1); r[-1] = (0, spring + rise)
        return np.concatenate([r, (r * [-1, 1])[-2::-1]])
    if kind == 'tudor':
        rise = w * .28 if rise is None else rise; r1 = rise * .62; e = rad(62); t = np.linspace(0, e, max(3, n // 2) + 1)
        r = np.stack([a - r1 + r1 * np.cos(t), spring + r1 * np.sin(t)], 1); q = np.linspace(0, 1, max(3, n // 2) + 1)[1:, None]; s = r[-1]; top = arr([0, spring + rise])
        mid = (s + top) / 2 + arr([0.02, .035]) * w; b = (1 - q) ** 2 * s + 2 * q * (1 - q) * mid + q * q * top
        r = np.concatenate([r, b]); return np.concatenate([r, (r * [-1, 1])[-2::-1]])
    if kind == 'basket':
        rise = w * .3 if rise is None else rise; t = np.linspace(0, math.pi, 2 * n + 1); p = 2.6
        return np.stack([a * np.sign(np.cos(t)) * abs(np.cos(t)) ** (2 / p), spring + rise * np.sin(t) ** (2 / p)], 1)
    raise ValueError(f"arch kind '{kind}'")


def opening_ring(w, h, head='flat', rise=None, n=10):
    """Counter-clockwise outline of an opening, centred on x = 0, sill on y = 0, crown on y = h."""
    a = w / 2
    if head in ('flat', None): return arr([(-a, 0), (a, 0), (a, h), (-a, h)])
    if head == 'circle': return circle(0, h / 2, w / 2, 4 * n)
    d = {'round': a, 'segmental': w * .14, 'pointed': w * .866, 'tudor': w * .28, 'basket': w * .3}[head] if rise is None else rise
    return np.concatenate([[(-a, 0), (a, 0)], arch(w, h - d, head, d, n)])


def area(R): x, y = arr(R).T; return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
def ccw(R): R = arr(R); return R if area(R) > 0 else R[::-1]
def bbox(R): R = arr(R); return R[:, 0].min(), R[:, 1].min(), R[:, 0].max(), R[:, 1].max()


def tidy(R, eps=1e-4, colinear=1e-5):
    """Drop repeated and needless points of a closed ring."""
    R = arr(R)
    if len(R) > 1 and np.allclose(R[0], R[-1]): R = R[:-1]
    R = R[np.linalg.norm(R - np.roll(R, 1, 0), axis=1) > eps]
    if len(R) > 3 and colinear:
        a, b = R - np.roll(R, 1, 0), np.roll(R, -1, 0) - R; R = R[abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > colinear]
    return R


def polys(g):
    """Any outline (ring, shapely polygon, list of them) -> list of [outer ccw, holes cw...]"""
    if isinstance(g, np.ndarray) or (isinstance(g, (list, tuple)) and len(g) and np.ndim(g[0]) == 1): return [[ccw(tidy(g, colinear=0))]]
    if isinstance(g, (list, tuple)): return [q for x in g for q in polys(x)]
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.is_empty or not hasattr(p, 'exterior') or p.area < 1e-7: continue
        p = orient(p); out.append([tidy(p.exterior.coords, colinear=0)] + [tidy(i.coords, colinear=0) for i in p.interiors])
    return out


def poly(g):
    """Ring or shapely -> shapely polygon"""
    if hasattr(g, 'geom_type'): return g
    p = Polygon(arr(g)[:, :2]); return p if p.is_valid else p.buffer(0)


def seg(R, closed=True): R = arr(R); return np.stack([R, np.roll(R, -1, 0)], 1) if closed else np.stack([R[:-1], R[1:]], 1)


def seg_normals(R, closed=True, smooth=35):
    """Per segment end normals (k,2,2) to the right of travel (outside of a ccw ring), averaged where the turn is gentle."""
    S = seg(R, closed); d = unit(S[:, 1] - S[:, 0]); n = np.stack([d[:, 1], -d[:, 0]], 1); N = np.repeat(n[:, None], 2, 1).copy()
    nx = np.roll(n, -1, 0); m = (n * nx).sum(1) > math.cos(rad(smooth))
    if not closed: m[-1] = False
    a = unit(n + nx); N[m, 1] = a[m]; i = (np.nonzero(m)[0] + 1) % len(n); N[i, 0] = a[m]
    return N, n


def offset(R, d, closed=True, lim=.3):
    """Move a ring or polyline to the right of travel by d (outwards for ccw), mitred, point for point."""
    R = arr(R); _, n = seg_normals(R, closed, 0)
    a, b = (np.roll(n, 1, 0), n) if closed else (np.concatenate([n[:1], n]), np.concatenate([n, n[-1:]]))
    return R + d * (a + b) / np.maximum(1 + (a * b).sum(1), lim)[:, None]


def soften(R, c, closed=True, smooth=35):
    """Cut sharp corners of a ring by c. Returns points and per-segment normals that make the cut look round."""
    R = arr(R)
    if c <= 0: N, _ = seg_normals(R, closed, smooth); return R, N
    _, n = seg_normals(R, closed, 0); k = len(R); P = []; cut = []; L = np.linalg.norm(seg(R, closed)[:, 1] - seg(R, closed)[:, 0], axis=1)
    cs = math.cos(rad(smooth))
    for i in range(k):
        if not closed and i in (0, k - 1): P.append(R[i]); cut.append(False); continue
        a, b = n[i - 1], n[i % len(n)]
        if a @ b > cs: P.append(R[i]); cut.append(False); continue
        la, lb = L[i - 1], L[i % len(L)]; q = min(c, .35 * la, .35 * lb)
        P += [R[i] - unit(R[i] - R[i - 1]) * q, R[i] + unit(R[(i + 1) % k] - R[i]) * q]; cut += [True, None]
    P = arr(P); N, m = seg_normals(P, closed, 0)
    # plain segments: flat or smooth normals; cut segments: from one face's normal to the next
    K = len(N)
    for j in range(K):
        if cut[j] is True: continue
        nj = (j + 1) % K
        if not closed and j == K - 1: continue
        if cut[nj] is False and cut[j % len(cut)] is not True:   # next vertex uncut: smooth joint
            if m[j] @ m[nj] > cs: a = unit(m[j] + m[nj]); N[j, 1] = a; N[nj, 0] = a
    for j in range(K):
        if cut[j] is True: N[j, 0] = m[j - 1]; N[j, 1] = m[(j + 1) % K]
    return P, N


def runs_for(rings, run):
    """How far each ring of a plate may be bevelled before it meets its neighbour or itself."""
    if not run: return [0] * len(rings)
    L = [LineString(np.concatenate([r, r[:1]])) for r in rings]; out = []
    for i, r in enumerate(rings):
        d = min([L[i].distance(o) for j, o in enumerate(L) if j != i], default=9); q = min(run, .42 * d)
        if q > 1e-5:   # narrow necks and tight curves: back off until the moved ring is still a simple one
            for _ in range(4):
                m = offset(r, -q); p = Polygon(m)
                if p.is_valid and area(m) * area(r) > 0: break
                q *= .5
            else: q = 0
        out.append(q if q > 1e-5 else 0)
    return out


def tri_ok(V, I, rings):
    """Did ear clipping really leave the holes open?"""
    T = V[I]; a = .5 * np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])).sum(); w = abs(area(rings[0])) - sum(abs(area(r)) for r in rings[1:]); return abs(a - w) < .01 * abs(area(rings[0])) + 1e-6


def tri2d(rings):
    V = np.concatenate(rings); e = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    return V, earcut.triangulate_float64(V, e).reshape(-1, 3).astype(int)


def whence():
    """Name of the part being drawn, for the lint: 'sill', 'quoins', or the line of the building file."""
    f = sys._getframe(2); name = ''
    for _ in range(14):
        if f is None: break
        c = f.f_code; q = os.path.basename(c.co_filename)
        if q != 'core.py':
            if os.sep + 'heroes' + os.sep in c.co_filename or os.sep + 'kit_ext' + os.sep in c.co_filename: return (name + ' at ' if name else '') + f'{q}:{f.f_lineno}'
            if os.sep + 'kit' + os.sep not in c.co_filename: break
            if not name and not c.co_name.startswith('<'): name = c.co_name
        f = f.f_back
    return name


CREASE = 32.0
def settle_facets(P, N, I, crease=CREASE):
    """Broken stone comes as loose triangles with one normal each: lit by a low sun, one is white and the next black, with a ruler-straight edge between them.
    Here neighbours that meet at less than `crease` degrees share their normals, so that a face rolls; sharper breaks stay sharp. Positions never move.
    Runs by itself for every loose-triangle chunk of a wall material (Geo.add). Four triangles or fewer are left alone: diamond-pointed blocks are meant to be crisp."""
    T = P[I]; e = np.roll(T, -1, 1) - T; g = np.cross(e[:, 0], -e[:, 2]); ar = np.linalg.norm(g, axis=1); fn = g / np.maximum(ar, 1e-12)[:, None]; l = np.maximum(np.linalg.norm(e, axis=2), 1e-9); cos = -(e * np.roll(e, 1, 1)).sum(2) / (l * np.roll(l, 1, 1)); ang = np.arccos(np.clip(cos, -1, 1))
    c = I.ravel(); tri = np.repeat(np.arange(len(I)), 3); wt = ang.ravel() * np.minimum(ar[tri], .02) + 1e-12; _, gr = np.unique(np.round(P[c] * 5000).astype(np.int64), axis=0, return_inverse=True); gr = gr.ravel(); o = np.argsort(gr, kind='stable'); n = np.bincount(gr); st = np.concatenate([[0], np.cumsum(n)[:-1]]); k = n[gr]       # corners that lie in one point
    a = np.repeat(np.arange(len(c)), k); b = o[np.repeat(st[gr], k) + np.arange(len(a)) - np.repeat(np.cumsum(k) - k, k)]; q = (fn[tri[a]] * fn[tri[b]]).sum(1) > math.cos(rad(crease)); S = np.zeros((len(c), 3)); np.add.at(S, a[q], fn[tri[b[q]]] * wt[b[q], None]); M = np.array(N, float); ok = np.linalg.norm(S, axis=1) > 1e-14; M[c[ok]] = unit(S[ok]); return M


# ------------------------------------------------------------------ mesh builder
class Geo:
    """Triangles of one part in its own frame. op: opaque chunks, gl: glass chunks."""
    mid = bool(os.environ.get('FA_MID'))      # middle level: the finest one drawn with the same random numbers, so that every stone stays where it is, but without bevels and with fewer facets

    def __init__(s, lod=0, seed=0, base=.35, bevel=.008):
        s.lod, s.base, s.bevel = lod, base, bevel; s.rng = np.random.default_rng(seed); s.op = []; s.gl = []; s.src = {}; s.panes = 0; s.default = 'limestone_smooth'; s.tag = ''

    # -- raw
    def add(s, P, N, T, I, mat=None, tint=None, w=None, F=None):
        P = arr(P).reshape(-1, 3); N = arr(N); N = np.broadcast_to(N, P.shape) if N.ndim == 1 else N.reshape(-1, 3); T = arr(T).reshape(-1, 2); I = np.asarray(I, int).reshape(-1, 3)
        if not len(I): return
        if F is not None: P, N = F.p(P), F.v(N)
        mat, tint = s.paint(mat, tint)
        C = np.empty((len(P), 4)); C[:, :3] = 1 if tint is None else tint; C[:, 3] = s.base if w is None else w
        g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); f = (g * (N[I[:, 0]] + N[I[:, 1]] + N[I[:, 2]])).sum(1) < 0
        if f.any(): I = np.where(f[:, None], I[:, [0, 2, 1]], I)
        if s.lod == 0 and len(I) > 4 and len(P) == 3 * len(I) and MATBY[mat]['kind'] == 'wall': N = settle_facets(P, N, I, CREASE if MATBY[mat]['relief'] >= 12 else 70.)     # dressed stone rolls all the way, rough stone keeps its breaks
        s.op.append((P, np.array(N), T, C, np.full(len(P), mat_id(mat)), I)); s.src[len(s.op) - 1] = whence()

    def paint(s, mat, tint):
        """A material may be 'name' or ('name', colour)."""
        mat = mat or s.default
        if isinstance(mat, (tuple, list)): mat, c = mat; tint = rgb(c) if tint is None else rgb(c) * tint
        return mat, tint

    def uvo(s, mat):
        """Random texture shift for materials without joints, so equal pieces do not look equal."""
        mat = mat or s.default; m = MATBY[mat[0] if isinstance(mat, (tuple, list)) else mat]
        return s.rng.uniform(0, m['tile'][0], 2) if not m['joints'] else np.zeros(2)

    def quads(s, PA, PB, NA, NB, TA, TB, mat, tint=None, w=None, F=None):
        """Strip between two polylines given per segment: each (k,2,3) points, normals, (k,2,2) uv."""
        k = len(PA)
        if not k: return
        f = lambda a, b, d: np.stack([a[:, 0], a[:, 1], b[:, 1], b[:, 0]], 1).reshape(-1, d)
        b3 = lambda n: np.broadcast_to(arr(n), PA.shape)
        W = None if w is None or np.ndim(w) == 0 else f(w[0][..., None], w[1][..., None], 1)[:, 0]
        s.add(f(PA, PB, 3), f(b3(NA), b3(NB), 3), f(TA, TB, 2), (np.array([[0, 1, 2, 0, 2, 3]]) + 4 * np.arange(k)[:, None]).reshape(-1, 3), mat, tint, w if W is None else W, F)

    def face(s, P, mat=None, uv=None, tint=None, w=None, F=None, n=None, holes=()):
        """Flat polygon from 3-D points. uv: None = metres in the plane (u level, v uphill)."""
        P = arr(P); Q = [P] + [arr(h) for h in holes]
        if n is None: n = unit(np.cross(P - P[0], np.roll(P, -1, 0) - P[0]).sum(0))
        n = unit(n); u = unit(np.cross((0, 0, 1), n)) if abs(n[2]) < .999 else arr([1, 0, 0]); v = np.cross(n, u)
        V, I = tri2d([np.stack([q @ u, q @ v], 1) for q in Q]); A = np.concatenate(Q)
        s.add(A, n, V + s.uvo(mat) if uv is None else uv, I, mat, tint, w, F)

    # -- solids
    def plate(s, g, z0, z1, mat=None, F=None, bevel=None, corner=None, back=False, front=True, sides=True, smooth=35, tint=None, w=None, side=None, uv=None, hide=None, wrap=False, chamfer=None):
        """Outline in the xy plane of F, from depth z0 to z1, front (z1) edges bevelled. The workhorse: frames, tracery, slabs, blocks.
        corner: also soften the outline's own corners. chamfer=(run, depth): a splayed front edge. hide(mid)->True drops side strips. wrap: uv continues round the sides."""
        c = (s.bevel if bevel is None else bevel) if s.lod == 0 and not s.mid else 0; cc = (0 if corner is None else corner) if s.lod == 0 and not s.mid else 0; o = s.uvo(mat) if uv is None else arr(uv)
        run, dep = (c, c) if chamfer is None or s.mid else chamfer
        for R in polys(g):
            rs = [soften(r, cc, True, smooth) for r in R]; rn = runs_for([r for r, _ in rs], run); fr = [offset(r, -q) if q else r for (r, _), q in zip(rs, rn)]
            if front or back:
                try: V, I = tri2d(fr)
                except Exception: continue
                if run and front and not tri_ok(V, I, fr): rn = [0] * len(rs); fr = [r for r, _ in rs]; V, I = tri2d(fr)
                if front: s.add(np.c_[V, np.full(len(V), z1)], (0, 0, 1), V + o, I, mat, tint, w, F)
                if back: Vb, Ib = tri2d([r for r, _ in rs]); s.add(np.c_[Vb, np.full(len(Vb), z0)], (0, 0, -1), Vb + o, Ib, mat, tint, w, F)
            for (r, N), q, rq in zip(rs, fr, rn):
                k_ = rq / run if run else 0; dep_ = dep * k_; S = seg(r); Q = seg(q); L = np.linalg.norm(S[:, 1] - S[:, 0], axis=1); a = np.concatenate([[0], np.cumsum(L)]); U = np.stack([a[:-1], a[1:]], 1)
                keep = np.ones(len(S), bool) if hide is None else ~np.array([bool(hide(m)) for m in S.mean(1)])
                if not keep.any(): continue
                S, Q, U, N3 = S[keep], Q[keep], U[keep], np.concatenate([N, np.zeros(N.shape[:2] + (1,))], 2)[keep]
                z = lambda X, h: np.concatenate([X, np.full(X.shape[:2] + (1,), h)], 2); zf = z1 - dep_
                if wrap:   # courses run on into the reveal: vertical edges take v from y, level ones take u from x
                    d = S[:, 1] - S[:, 0]; vert = abs(d[:, 1]) > abs(d[:, 0]); n = np.stack([d[:, 1], -d[:, 0]], 1); sg = np.where(vert, np.sign(n[:, 0]), np.sign(n[:, 1]))
                    t = lambda X, h: X + o + np.where(vert[:, None], np.stack([-sg, 0 * sg], 1), np.stack([0 * sg, -sg], 1))[:, None] * h
                    T0, T1, T2 = t(S, z1 - z0), t(S, dep_), Q + o
                else: T0, T1 = np.stack([U, np.full_like(U, z0)], 2) + o, np.stack([U, np.full_like(U, zf)], 2) + o; T2 = T1 + [0, rq]
                if sides and zf > z0 + 1e-6: s.quads(z(S, z0), z(S, zf), N3, N3, T0, T1, side or mat, tint, w, F)
                if rq and front:
                    nf = arr([0, 0, 1.]) if chamfer is None else None
                    if nf is None: m = unit(N3 * dep_ + arr([0, 0, rq])); s.quads(z(S, zf), z(Q, z1), m, m, T1, T2, mat, tint, w, F)
                    else: s.quads(z(S, zf), z(Q, z1), N3, nf, T1, T2, mat, tint, w, F)

    def prism(s, g, z0, z1, mat=None, F=None, bottom=False, top=True, corner=None, **k):
        """Upright solid on an outline: plate laid flat, with its vertical corners softened too."""
        s.plate(g, z0, z1, mat, F, back=bottom, front=top, corner=s.bevel if corner is None else corner, **k)

    def box(s, x0, x1, y0, y1, z0, z1, mat=None, F=None, bevel=None, skip='', tint=None, w=None, uv=None):
        """Box with every edge bevelled. skip: any of l r (x), f b (y: front is -y), d u (z) leaves faces out."""
        c = (s.bevel if bevel is None else bevel) if s.lod == 0 and not s.mid else 0; lo, hi = arr([min(x0, x1), min(y0, y1), min(z0, z1)]), arr([max(x0, x1), max(y0, y1), max(z0, z1)]); d = hi - lo
        if d.min() <= 1e-6: return
        c = min(c, .3 * d.min()); names = {(0, -1): 'l', (0, 1): 'r', (1, -1): 'f', (1, 1): 'b', (2, -1): 'd', (2, 1): 'u'}; o = np.append(s.uvo(mat), 0)[:2] if uv is None else arr(uv)
        P, N, T, I, ix = [], [], [], [], {}
        for ax in range(3):
            for sg in (-1, 1):
                if names[ax, sg] in skip: continue
                a, b = (ax + 1) % 3, (ax + 2) % 3; n = np.zeros(3); n[ax] = sg; base = len(P)
                for i, (sa, sb) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                    q = np.empty(3); q[ax] = hi[ax] if sg > 0 else lo[ax]; q[a] = hi[a] - c if sa > 0 else lo[a] + c; q[b] = hi[b] - c if sb > 0 else lo[b] + c
                    corner = [0, 0, 0]; corner[ax], corner[a], corner[b] = sg, sa, sb; ix[ax, tuple(corner)] = len(P); P.append(q); N.append(n)
                    T.append((q[0], q[1]) if ax == 2 else (q[1 - ax], q[2]))
                I += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        if c > 0:
            for ax in range(3):   # edges along ax, between faces a and b
                a, b = (ax + 1) % 3, (ax + 2) % 3
                for sa in (-1, 1):
                    for sb in (-1, 1):
                        k = []
                        for f in (a, b):
                            for e in (-1, 1): q = [0, 0, 0]; q[ax], q[a], q[b] = e, sa, sb; k.append(ix.get((f, tuple(q))))
                        if None not in k: I += [(k[0], k[1], k[3]), (k[0], k[3], k[2])]
            for q in np.ndindex(2, 2, 2):
                q = tuple(2 * v - 1 for v in q); k = [ix.get((f, q)) for f in range(3)]
                if None not in k: I.append(k)
        if P: s.add(P, N, arr(T) + o, I, mat, tint, w, F)

    def sweep(s, path, prof, mat=None, F=None, closed=False, caps=True, bevel=None, smooth=35, turn=30, z=0, tint=None, w=None, u0=None, v0=0, wf=None):
        """Moulding: profile points (a, b), a = to the right of the path (outwards), b = along F's z, listed bottom-in, out, up, back in.
        Mitred at every corner. F=None: path in plan, b is height. In a wall frame it draws architraves, hood moulds and raking cornices."""
        path = arr(path); prof = arr(prof); c = (s.bevel if bevel is None else bevel) if s.lod == 0 and not s.mid else 0
        Np, n = seg_normals(path, closed, turn); a, b = (np.roll(n, 1, 0), n) if closed else (np.concatenate([n[:1], n]), np.concatenate([n, n[-1:]]))
        M = (a + b) / np.maximum(1 + (a * b).sum(1), .12)[:, None]; S = seg(path, closed); MS = seg(M, closed); D = unit(S[:, 1] - S[:, 0])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(S[:, 1] - S[:, 0], axis=1))[:-1]]); o = s.uvo(mat) + [0 if u0 is None else u0, v0]
        PR, NR = soften(prof, c, False, smooth); PS = seg(PR, False); pl = np.concatenate([[0], np.cumsum(np.linalg.norm(PS[:, 1] - PS[:, 0], axis=1))])
        J, I = np.meshgrid(np.arange(len(PS)), np.arange(len(S)), indexing='ij'); J, I = J.ravel(), I.ravel()
        def row(f):
            A, B = PS[J, f, 0][:, None, None], PS[J, f, 1]; XY = S[I] + A * MS[I]; P = np.concatenate([XY, np.broadcast_to((z + B)[:, None, None], XY.shape[:2] + (1,))], 2)
            nr = NR[J, f]; N = np.concatenate([Np[I] * nr[:, None, :1], np.broadcast_to(nr[:, None, 1:], Np[I].shape[:2] + (1,))], 2)
            u = L[I][:, None] + ((XY - S[I][:, :1]) * D[I][:, None]).sum(2); return P, N, np.stack([u, np.broadcast_to(pl[J + f][:, None], u.shape)], 2) + o
        (PA, NA, TA), (PB, NB, TB) = row(0), row(1)
        ww = w if wf is None else (wf(PA), wf(PB)); s.quads(PA, PB, NA, NB, TA, TB, mat, tint, ww, F)
        if caps and not closed:
            for i, sg in ((0, -1), (-1, 1)):
                q = tidy(prof, colinear=0)
                if len(q) < 3: continue
                q = ccw(q); V, t = tri2d([q]); d = D[i] * sg; e = path[i]; m = M[i]
                s.add(np.c_[e + V[:, :1] * m, z + V[:, 1]], (d[0], d[1], 0), V + o, t, mat, tint, w, F)

    def lathe(s, prof, mat=None, F=None, seg_=None, a0=0, a1=360, bevel=None, smooth=35, tint=None, w=None, flutes=0, depth=.0, caps=False):
        """Turned part round F's z axis. prof: (radius, z) from the bottom up."""
        prof = arr(prof); c = (s.bevel if bevel is None else bevel) if s.lod == 0 and not s.mid else 0; rm = prof[:, 0].max(); full = abs(a1 - a0) >= 360
        n = seg_ or [int(clamp(12 + rm * 30, 10, 48)), 10, 6][s.lod]; n = max(3, int(round(n * abs(a1 - a0) / 360))) if not full else n
        PR, NR = soften(prof, c, False, smooth); PS = seg(PR, False); pl = np.concatenate([[0], np.cumsum(np.linalg.norm(PS[:, 1] - PS[:, 0], axis=1))])
        t = np.radians(np.linspace(a0, a1, n + 1)); C = np.stack([np.cos(t), np.sin(t)], 1); CS = np.stack([C[:-1], C[1:]], 1); A = np.stack([t[:-1], t[1:]], 1) * rm; o = s.uvo(mat)
        J, I = np.meshgrid(np.arange(len(PS)), np.arange(n), indexing='ij'); J, I = J.ravel(), I.ravel()
        def row(f):
            r, h = PS[J, f, 0][:, None, None], PS[J, f, 1]; P = np.concatenate([CS[I] * r, np.broadcast_to(h[:, None, None], (len(I), 2, 1))], 2)
            nr = NR[J, f]; N = np.concatenate([CS[I] * nr[:, None, :1], np.broadcast_to(nr[:, None, 1:], (len(I), 2, 1))], 2); return P, N, np.stack([A[I], np.broadcast_to(pl[J + f][:, None], A[I].shape)], 2) + o
        (PA, NA, TA), (PB, NB, TB) = row(0), row(1); s.quads(PA, PB, NA, NB, TA, TB, mat, tint, w, F)

    def skin(s, rings, mat=None, F=None, closed=True, smooth=35, tint=None, w=None, uvs=None, up=True):
        """Smooth surface through equal-length 3-D rings (shafts with entasis, flutes, shells). up: smooth along the stack too."""
        R = arr(rings); K, n = R.shape[:2]; X = np.concatenate([R, R[:, :1]], 1) if closed else R; m = X.shape[1]
        du = np.gradient(X, axis=1) if not closed else np.concatenate([(np.roll(R, -1, 1) - np.roll(R, 1, 1)), (np.roll(R, -1, 1) - np.roll(R, 1, 1))[:, :1]], 1); dv = np.gradient(X, axis=0) if K > 2 else np.repeat((X[-1] - X[0])[None], K, 0)
        N = unit(np.cross(du, dv)); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X[0], axis=0), axis=1))]); H = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X.mean(1), axis=0), axis=1))]); o = s.uvo(mat)
        T = np.stack(np.broadcast_arrays(L[None], H[:, None]), 2) + o if uvs is None else uvs; q = np.arange(K * m).reshape(K, m); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel()
        s.add(X.reshape(-1, 3), N.reshape(-1, 3), T.reshape(-1, 2), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]), mat, tint, w, F)

    def tube(s, path, r, mat=None, F=None, n=None, closed=False, tint=None, w=None, caps=True, square=False):
        """Round (or square) bar along a 3-D path, mitred at the bends."""
        P = arr(path); n = 4 if square else n or [8, 5, 3][s.lod]; k = len(P); D = unit(np.diff(P, axis=0)) if not closed else unit(np.roll(P, -1, 0) - P)
        a, b = (np.roll(D, 1, 0), D) if closed else (np.concatenate([D[:1], D]), np.concatenate([D, D[-1:]])); T = unit(a + b); up = arr([0, 0, 1.]) if abs(T[0][2]) < .9 else arr([1., 0, 0]); R = []
        x = unit(np.cross(up, T[0])); t = np.arange(n) * TAU / n + (math.pi / 4 if square else 0); rr = r * (math.sqrt(2) if square else 1)
        for i in range(k):
            x = unit(x - T[i] * (x @ T[i])); y = np.cross(T[i], x); c = 1 / max(.35, math.sqrt(max(1e-6, (1 + a[i] @ b[i]) / 2))); bend = unit(b[i] - a[i]) if c > 1.001 else None
            Q = np.outer(np.cos(t), x) + np.outer(np.sin(t), y)
            if bend is not None: Q = Q + np.outer(Q @ bend, bend) * (c - 1)
            R.append(P[i] + rr * Q)
        R = arr(R); X = np.concatenate([R, R[:1]]) if closed else R; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([P, P[:1]]) if closed else P, axis=0), axis=1))]); o = s.uvo(mat)
        for i in range(len(X) - 1):
            A, B = seg(X[i]), seg(X[i + 1]); ca, cb = X[i].mean(0), X[i + 1].mean(0); u = np.stack([np.arange(n), np.arange(n) + 1], 1) * TAU * r / n; q = lambda h: np.stack([u, np.full_like(u, h)], 2) + o
            if square: m = unit((A.mean(1) - ca)); s.quads(A, B, m[:, None], m[:, None], q(L[i]), q(L[i + 1]), mat, tint, w, F)
            else: s.quads(A, B, unit(A - ca), unit(B - cb), q(L[i]), q(L[i + 1]), mat, tint, w, F)
        if caps and not closed:
            for i, sg in ((0, -1), (-1, 1)): s.add(R[i], T[i] * sg, np.stack([np.cos(t), np.sin(t)], 1) * r + o, [(0, j, j + 1) for j in range(1, n - 1)], mat, tint, w, F)

    def ball(s, c, r, mat=None, F=None, n=None, squash=1, tint=None, w=None):
        n = n or [12, 6, 4][s.lod]; t = np.linspace(-math.pi / 2, math.pi / 2, n // 2 + 2); f = (F or WORLD).at(*c)
        s.lathe(np.stack([r * np.cos(t), r * squash * np.sin(t)], 1), mat, f, seg_=n, bevel=0, smooth=80, tint=tint, w=w)

    # -- glass
    def glass(s, g, z, size, F=None, org=None, lights=None, bar=0, frame=0, color='#e8e4da', lit=None, blind=None, frost=0, room=None, n=None):
        """Panes seen as one opening: size (w, h) and org = its lower left in the xy plane. bar, frame > 0: the shader draws the glazing bars (LOD1, LOD2)."""
        if room is None: s.panes += 1; room = s.panes
        w, h = size; x0, y0 = (-w / 2, 0) if org is None else org
        for R in polys(g):
            V, I = tri2d(R); m = len(V); P = np.c_[V, np.full(m, z)]; N = np.broadcast_to(arr([0, 0, 1.]), P.shape)
            if F is not None: P, N = F.p(P), F.v(N)
            q = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]) @ N[0] < 0; I = np.where(q[:, None], I[:, [0, 2, 1]], I)
            C = np.tile([0, np.nan if lit is None else lit, np.nan if blind is None else blind, frost], (m, 1)); li = lights or (max(1, round(w / .55)), max(1, round(h / .65)))
            s.gl.append((P, np.array(N), V - [x0, y0], np.tile([w, h], (m, 1)).astype(float), C, np.tile([li[0], li[1], bar, frame], (m, 1)).astype(float), np.tile(rgb(color), (m, 1)), np.full(m, room), I))

    # -- parts
    def merge(s, o, F=None, tint=None):
        """Copy another Geo in. Every copy gets its own rooms behind the glass and a slightly different tone."""
        k = len(s.op); s.src.update({k + i: v for i, v in o.src.items()})
        for P, N, T, C, M, I in o.op: s.op.append((F.p(P) if F else P, F.v(N) if F else N, T, C if tint is None else C * np.append(tint, 1), M, I))
        for P, N, T0, T1, C, L, K, R, I in o.gl: s.gl.append((F.p(P) if F else P, F.v(N) if F else N, T0, T1, C, L, K, R + s.panes, I))
        s.panes += o.panes

    def tris(s): return sum(len(c[-1]) for c in s.op) + sum(len(c[-1]) for c in s.gl)
