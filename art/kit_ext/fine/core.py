"""Fine parts: shared tools. The recorder that remembers long runs, the mason who lays them in single stones, mouldings round holes, rock faces, height fields.
(This file is called core.py on purpose: the kit's flicker report skips files of that name and shows the part that called.)"""
import functools, math, os
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box as sbox
from kit.core import *
from kit.core import MATBY, TAU, WORLD, Geo, seg, seg_normals, soften, tri2d
from kit import profiles as pf

DIR = os.path.dirname(os.path.abspath(__file__))
STONE = {'sandstone_buff_smooth', 'sandstone_red', 'limestone_smooth', 'granite_grey', 'marble_white', 'concrete_precast', 'bluestone_smooth', 'sandstone_buff_rock'}
STEEL, BRASS, BRONZE_, WHITE_, BLACK_, RUBBER = ('aluminium', '#c9c9c5'), ('aluminium', '#7f6536'), ('metal_dark', (1.5, 1.05, .7)), ('paint_smooth', '#e4e1d8'), ('metal_dark', (.8, .8, .8)), ('canvas', '#232322')
mname = lambda m: m[0] if isinstance(m, (tuple, list)) else m


# ------------------------------------------------------------------ remember what was drawn, so that it can be laid again in stones
def _record(name):
    fn = getattr(Geo, name)
    if hasattr(fn, 'fine_'): return
    @functools.wraps(fn)
    def f(s, *a, **k):
        d = s.__dict__; deep = d.get('deep_', 0); d['deep_'] = deep + 1; n = len(s.op)
        try: return fn(s, *a, **k)
        finally:
            d['deep_'] = deep
            if not deep and s.lod == 0 and len(s.op) > n and not d.get('mute_'): d.setdefault('runs_', []).append((name, a, k, n, len(s.op), whence_()))
    f.fine_ = True; setattr(Geo, name, f)


def whence_():
    import sys
    f = sys._getframe(2)
    for _ in range(12):
        if f is None: return ''
        q = f.f_code.co_filename
        if os.sep + 'heroes' + os.sep in q or 'proof' in q: return f'{os.path.basename(q)}:{f.f_lineno}'
        f = f.f_back
    return ''


for _n in ('sweep', 'box', 'prism', 'plate'): _record(_n)


def erase(g, a, b):
    """Take drawn chunks away again."""
    for i in range(a, b): c = g.op[i]; g.op[i] = (*c[:5], np.zeros((0, 3), int))


# ------------------------------------------------------------------ small helpers
def tone(g, k=.06, warm=.02):
    """Colour of one stone. The exporter cuts everything above 1, so the middle lies a little below."""
    v = .95 + g.rng.uniform(-k, k * .8); return arr([v * (1 + g.rng.uniform(-warm, warm)), v, v * (1 + g.rng.uniform(-1.6 * warm, warm))])


def mortar(mat):
    """Joint filler that suits a stone."""
    a = arr(MATBY[mname(mat)]['albedo']); t = arr(rgb(mat[1])) if isinstance(mat, (tuple, list)) else arr([1, 1, 1]); c = np.clip(a * t * .8 + .02, 0, 1); return ('stucco', tuple(c / .72))


def place(b, key, make, F, variants=1, tint=None):
    """Draw a part once, put copies where they are needed."""
    b.g.merge(b.cached(('fine',) + key, make, variants), F, tint)


def spots(L, step, end=0.):
    """Evenly spaced positions along L, about `step` apart, `end` from both ends."""
    n = max(1, int(round((L - 2 * end) / step))); return np.linspace(end, L - end, n + 1) if L > 2 * end + .05 else arr([L / 2])


def ring3(P):  # closed 2-D ring -> closed polyline
    P = arr(P); return np.concatenate([P, P[:1]])


def pipe(g, path, r, mat=None, F=None, n=None, closed=False, tint=None, w=None, caps=True, square=False):
    """Round or square bar along a 3-D path with true mitres and no twist (the kit's tube collapses when two bends lie in one plane)."""
    P = arr(path); P = P[np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6])]; n = 4 if square else n or [8, 5, 3][g.lod]; k = len(P)
    if k < 2: return
    D = unit((np.roll(P, -1, 0) - P) if closed else np.diff(P, axis=0)); m = len(D); up = arr([0, 0, 1.]) if abs(D[0][2]) < .9 else arr([1., 0, 0]); x = unit(np.cross(up, D[0])); X = [x]
    for i in range(1, m):   # smallest turn from one length to the next
        a, b = D[i - 1], D[i]; v = np.cross(a, b); c = float(a @ b); X.append(unit(X[-1] * c + np.cross(v, X[-1]) + v * (v @ X[-1]) / max(1 + c, .02)))
    X = arr(X); Y = np.cross(D, X); t = np.arange(n) * TAU / n + (math.pi / 4 if square else 0); rr = r * (math.sqrt(2) if square else 1); C = np.cos(t)[None, :, None] * X[:, None] + np.sin(t)[None, :, None] * Y[:, None]
    def ring(i, s):   # end of length s at point i, cut by the plane that halves the bend
        a = D[(i - 1) % m] if closed or i > 0 else D[0]; b = D[i % m] if closed or i < m else D[-1]; T = unit(a + b) if np.linalg.norm(a + b) > .2 else D[s]; q = C[s] * rr; return P[i % k] + q - np.outer(q @ T, D[s]) / max(.3, D[s] @ T)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm((np.roll(P, -1, 0) - P) if closed else np.diff(P, axis=0), axis=1))]); o = g.uvo(mat); u = np.stack([np.arange(n), np.arange(n) + 1], 1) * TAU * r / n; A, B, NA, NB, TA, TB = [], [], [], [], [], []
    for s in range(m):
        p, q = ring(s, s), ring(s + 1, s); na = nb = C[s]
        if not square:
            if (closed or s > 0) and D[s - 1] @ D[s] > .7: na = unit(C[s] + C[s - 1])
            if (closed or s < m - 1) and D[s] @ D[(s + 1) % m] > .7: nb = unit(C[s] + C[(s + 1) % m]) if not (closed and s == m - 1) else C[s]
            A.append(seg(p)); B.append(seg(q)); NA.append(seg(na)); NB.append(seg(nb))
        else: f = unit(C[s] + np.roll(C[s], -1, 0)); A.append(seg(p)); B.append(seg(q)); NA.append(np.repeat(f[:, None], 2, 1)); NB.append(NA[-1])
        TA.append(np.stack([u, np.full_like(u, L[s])], 2) + o); TB.append(np.stack([u, np.full_like(u, L[s + 1])], 2) + o)
    g.quads(*[np.concatenate(v) for v in (A, B, NA, NB, TA, TB)], mat, tint, w, F)
    if caps and not closed:
        for i, s, sg in ((0, 0, -1), (k - 1, m - 1, 1)): g.add(ring(i, s), D[s] * sg, np.stack([np.cos(t), np.sin(t)], 1) * r + o, [(0, j, j + 1) for j in range(1, n - 1)], mat, tint, w, F)


def screw(g, x, y, z, r=.004, mat=STEEL, F=None): g.lathe([(r, 0), (r * .8, r * .45), (0, r * .5)], mat, (F or WORLD).at(x, y, z), seg_=6, bevel=0, smooth=60)


def cylinder(g, r, z0, z1, mat, F, n=14, bev=.002, r1=None, tint=None): r1 = r if r1 is None else r1; b = min(bev, .4 * abs(z1 - z0)); g.lathe([(r, z0), (r1, z1 - b), (max(r1 - b, 0), z1), (0, z1)], mat, F, seg_=n, bevel=0, smooth=30, tint=tint)


def face_dir(F, axis): return {'x': Frame(F.o, F.A[1], F.A[2]), 'y': Frame(F.o, F.A[0], -F.A[2]), 'z': F}[axis]   # frame whose z points along the given axis of F (y: up)


def lie(F):
    """Wall frame (x right, y up, z out) -> plan frame at the same spot (x right, y into the wall, z up)."""
    return Frame(F.o, F.A[0], -F.A[2], F.A[1])


# ------------------------------------------------------------------ mouldings round a hole or a panel
PUTTY = arr([(0, 0), (-.0025, -.001), (-.012, -.0125), (-.0125, -.02)])                                       # outside of an old sash: putty slope
OVOLO = arr([(0, 0), (-.002, -.0015), (-.002, -.004), (-.0055, -.0055), (-.009, -.009), (-.011, -.0135), (-.0115, -.022)])   # sticking of doors and inside of sashes
BOLECTION = arr([(.016, -.001), (.015, .006), (.008, .011), (0, .009), (-.006, .002), (-.012, -.006), (-.015, -.013), (-.0155, -.024)])


def inside(g, R, z, prof, mat, F=None, tint=None, smooth=50):
    """Moulding along the inner edge of a hole: prof (a, b), a < 0 towards the middle of the hole, b = depth from z, listed from the face inwards."""
    g.sweep(ccw(arr(R)), prof, mat, F, closed=True, bevel=0, smooth=smooth, z=z, tint=tint)


def panel(g, R, z, mat, kind='raised', F=None, tint=None, deep=.016):
    """Door panel in the hole R of a frame whose face is at z. raised (fielded), flat, bead (flush bead)."""
    q = ccw(arr(R)); inside(g, q, z, OVOLO if kind != 'bolection' else BOLECTION, mat, F, tint); g.plate(offset(q, .002), z - deep - .02, z - deep, mat, F=F, sides=False, bevel=0, tint=tint); x0, y0, x1, y1 = bbox(q); m = min(x1 - x0, y1 - y0)
    if kind in ('raised', 'bolection') and m > .13: g.plate(offset(q, -.02 if m < .3 else -.026), z - deep - .004, z - deep + .010, mat, F=F, chamfer=(min(.034, m * .16), .0085), tint=tint)


# ------------------------------------------------------------------ the mason
def joints(P, closed, length, rng, g0=None, corner=38, short=.55):
    """Where to cut a run into stones: distances along the path. Corners stay whole, a stone turns them."""
    P = arr(P); S = seg(P, closed); d = S[:, 1] - S[:, 0]; L = np.linalg.norm(d, axis=1); d = d / L[:, None]; s = np.concatenate([[0], np.cumsum(L)]); n = len(S); brk = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        if d[i] @ d[j] < math.cos(rad(corner)): brk.append(s[i + 1])
    T = s[-1]; brk = sorted(x % T if closed else x for x in brk); ends = ([brk[-1] - T] + brk if closed and brk else [0.] + brk + [T] if not closed else [0., T]); out = []
    for k, (a, b) in enumerate(zip(ends[:-1], ends[1:])):
        w = b - a; free0, free1 = (not closed and k == 0), (not closed and k == len(ends) - 2)
        if w < short * 2 and not (closed and not brk): continue
        m = max(1, int(round(w / length)))
        if m == 1 and (w > 1.5 * length): m = 2
        if m == 1 and not (free0 or free1) and w > 1.1: m = 2          # at least one joint between two corners
        c = np.linspace(a, b, m + 1); c[1:-1] += rng.uniform(-.16, .16, m - 1) * w / m; out += list(c[1:-1])
        if closed and not brk: out.append(0.)
    return np.unique(np.round(np.mod(out, T) if closed else out, 4)), T


def lay(g, path, prof, mat=None, F=None, closed=False, z=0., length=1.15, joint=.006, wear=.35, tint=None, w=None, wf=None, k=.055, bed=True, turn=30, smooth=35, caps=True, bevel=None, slip=.0015, at=None, v0=0, hold=None, rear=True):
    """A long moulding laid in single stones. path and prof as for g.sweep. length: usual stone, corners are turned by one stone.
    joint: gap, with mortar standing back in it (rear=False: none on the hidden back). wear 0..1: worn arrises and chips. slip: how far stones sit out of line. at: your own joint positions."""
    if g.lod: return g.sweep(path, prof, mat, F, closed=closed, z=z, tint=tint, w=w, wf=wf, turn=turn, smooth=smooth)
    P = arr(path); pr = arr(prof); r = g.rng; mat = mat or g.default; c = .006 if bevel is None else bevel; J, T = joints(P, closed, length, r) if at is None else (arr(at), float(np.linalg.norm(np.diff(ring3(P) if closed else P, axis=0), axis=1).sum()))
    _, n = seg_normals(P, closed, 0); a_, b_ = (np.roll(n, 1, 0), n) if closed else (np.concatenate([n[:1], n]), np.concatenate([n, n[-1:]])); M = (a_ + b_) / np.maximum(1 + (a_ * b_).sum(1), .12)[:, None]
    Q = np.concatenate([P, P[:1]]) if closed else P; MM = np.concatenate([M, M[:1]]) if closed else M; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); K = len(s)
    if len(J) == 0: cuts = [(0., T)]
    elif closed: cuts = [(J[i], J[i + 1] if i + 1 < len(J) else J[0] + T) for i in range(len(J))]
    else: e = np.concatenate([[0.], J, [T]]); cuts = list(zip(e[:-1], e[1:]))
    whole = len(J) == 0 and closed; PR, NR = soften(pr, c, False, smooth); PS = seg(PR, False); m = len(PS); pl = np.concatenate([[0], np.cumsum(np.linalg.norm(PS[:, 1] - PS[:, 0], axis=1))])
    # which profile points are arrises that wear: ends of a cut corner
    dd = unit(PS[:, 1] - PS[:, 0]); nn = np.stack([dd[:, 1], -dd[:, 0]], 1); conv = np.zeros(len(PR)); inn = np.zeros((len(PR), 2))
    for i in range(1, len(PR) - 1):
        t = dd[i - 1][0] * dd[i][1] - dd[i - 1][1] * dd[i][0]
        if t > .25: conv[i] = 1
        inn[i] = -unit(nn[i - 1] + nn[i])
    if wear > 0:   # a line a finger's breadth from every arris on both faces: chips stay local
        ln_ = np.linalg.norm(PS[:, 1] - PS[:, 0], axis=1); Q_, N_ = [PR[0]], []
        for j in range(m):
            a, b_1 = PS[j]; na, nb = NR[j]; cut = []
            if ln_[j] > .055:
                if j > 0 and conv[j]: cut.append(.021 / ln_[j])
                if j < m - 1 and conv[j + 1]: cut.append(1 - .021 / ln_[j])
            T_ = [0.] + cut + [1.]
            for t0, t1 in zip(T_[:-1], T_[1:]): Q_.append(a + (b_1 - a) * t1); N_.append([unit(na + (nb - na) * t0), unit(na + (nb - na) * t1)])
        PR, NR = arr(Q_), arr(N_); PS = seg(PR, False); m = len(PS); pl = np.concatenate([[0], np.cumsum(np.linalg.norm(PS[:, 1] - PS[:, 0], axis=1))]); dd = unit(PS[:, 1] - PS[:, 0]); nn = np.stack([dd[:, 1], -dd[:, 0]], 1); conv = np.zeros(len(PR)); inn = np.zeros((len(PR), 2))
        for i in range(1, len(PR) - 1): conv[i] = dd[i - 1][0] * dd[i][1] - dd[i - 1][1] * dd[i][0] > .25; inn[i] = -unit(nn[i - 1] + nn[i])
    big = np.zeros(len(PR))
    ln_ = np.linalg.norm(PS[:, 1] - PS[:, 0], axis=1)
    for i in range(1, len(PR) - 1): big[i] = conv[i] and max(ln_[max(0, i - 2):i]) > .02 and max(ln_[i:i + 2]) > .02      # only between two real faces
    if hold is not None: big = big * arr([1. if hold(p) else 0. for p in PR])
    cap_ring = tidy(PR, colinear=0); capV = capI = None
    if caps and len(cap_ring) > 2 and abs(area(cap_ring)) > 1e-6:
        try: capV, capI = tri2d([ccw(cap_ring)])
        except Exception: capV = None
    at_ = lambda x, X: np.stack([np.interp(x, s, X[:, q]) for q in range(2)], -1)
    for i, (s0, s1) in enumerate(cuts):
        free0, free1 = (not closed and i == 0), (not closed and i == len(cuts) - 1); e0 = s0 if free0 or whole else s0 + joint / 2; e1 = s1 if free1 or whole else s1 - joint / 2
        if e1 - e0 < .02: continue
        inner = [x for q in ((0, T) if closed else (0,)) for x in s[(0 if closed else 1):(K if closed else K - 1)] + q if e0 + .012 < x < e1 - .012]; ar = .0035 if not whole else 0; st = {round(e0, 5): 1, round(e1, 5): 1}
        X = [e0, e1] + ([] if whole else [e0 + ar, e1 - ar]) + inner; chips = []
        if wear > 0:
            X += list(np.arange(e0 + .1, e1 - .08, .22 - .1 * wear) + r.uniform(-.02, .02))
            for _ in range(r.poisson(wear * (e1 - e0) * .9)):
                x = r.uniform(e0 + .05, e1 - .05); h = r.uniform(.008, .026); chips.append((x, h, r.uniform(.004, .013), r.integers(0, max(1, int(big.sum()))))); X += [x - h, x, x + h * r.uniform(.6, 1.3)]
            if not whole and r.random() < wear * .5: chips.append(((e0 if r.random() < .5 else e1), .022, r.uniform(.006, .016), r.integers(0, max(1, int(big.sum())))))
        X = np.unique(np.round(X, 5)); X = X[np.concatenate([[True], np.diff(X) > .0015])]
        if X[-1] < e1 - 1e-6: X = np.append(X[:-1] if e1 - X[-1] < .002 else X, e1)
        x = np.mod(X, T) if closed else X; x = np.where((x < 1e-9) & (X > e0 + 1e-6), T, x) if closed else x; C = at_(x, Q); mi = at_(x, MM)
        # directions: exact mitre at path corners, plain normal elsewhere
        si = np.clip(np.searchsorted(s, x, 'right') - 1, 0, K - 2); nx = n[si % len(n)]; near = np.abs(x[:, None] - s[None]).min(1) < 2e-3; vi = np.abs(x[:, None] - s[None]).argmin(1); mi = np.where(near[:, None], MM[vi], nx); C = np.where(near[:, None], Q[vi], C)
        k_ = len(X); dis = np.zeros((k_, len(PR), 2)); lin = (X - e0) / max(e1 - e0, 1e-6); da, db = np.clip(r.normal(0, slip, 2), -1.5 * slip, 1.8 * slip) if not whole else (0, 0); ya = 0; lean = r.normal(0, .0075, 3) if not whole else np.zeros(3)
        if not whole and ar:
            for q in (0, k_ - 1): dis[q] += inn * .0022
        if wear > 0 and big.any():
            ln = np.nonzero(big)[0]; o = np.abs(r.normal(0, .0011 * wear, (k_, len(ln)))); dis[:, ln] += o[..., None] * inn[ln][None]
            for cx, h, dp, which in chips: q = np.clip(1 - np.abs(X - cx) / (h * 1.02), 0, 1) ** .7 * dp; j = ln[which % len(ln)]; dis[:, j] += q[:, None] * inn[j][None]; jj = j + 1 if j + 1 < len(PR) and conv[min(j + 1, len(PR) - 1)] else j - 1; dis[:, jj] += q[:, None] * inn[jj][None] * .75
        pts = PR[None] + dis + arr([da, db]) + np.stack([ya * (2 * lin - 1), 0 * lin], 1)[:, None]; base = PR[None] + arr([da, db]) + np.stack([ya * (2 * lin - 1), 0 * lin], 1)[:, None]
        to3 = lambda q: np.concatenate([C[:, None] + q[..., :1] * mi[:, None], q[..., 1:] + z], 2); G, B0 = to3(pts), to3(base); Nx = np.stack([nx[:-1], nx[1:]], 1)   # normals per segment of the path
        sg = np.clip(np.searchsorted(s, (x[:-1] + np.where(x[1:] < x[:-1] - 1e-9, x[1:] + T, x[1:])) / 2 % T if closed else (x[:-1] + x[1:]) / 2, 'right') - 1, 0, K - 2) % len(n); ns = n[sg]; soft = np.repeat(ns[:, None], 2, 1).copy()
        for q in range(k_ - 1):
            if q and ns[q - 1] @ ns[q] > math.cos(rad(turn)) and (ns[q - 1] != ns[q]).any(): v = unit(ns[q - 1] + ns[q]); soft[q - 1, 1] = v; soft[q, 0] = v
        A, B = G[:-1, :-1], G[:-1, 1:]; A2, B2 = G[1:, :-1], G[1:, 1:]; NA = NR[None, :, 0], NR[None, :, 1]
        n3 = lambda nr, e: np.concatenate([soft[:, None, e] * nr[..., :1], np.broadcast_to(nr[..., 1:], (k_ - 1, m, 1))], 2)
        N00, N01, N10, N11 = n3(NA[0], 0), n3(NA[1], 0), n3(NA[0], 1), n3(NA[1], 1)
        if np.abs(dis).max() > .0012:   # tilt the normals where edges are worn
            cr = lambda a, bb, a2: unit(np.cross(a2 - a, bb - a)); g0 = cr(B0[:-1, :-1], B0[:-1, 1:], B0[1:, :-1]); g1 = cr(A, B, A2); g0 = np.where(np.isfinite(g0), g0, 0); t = (g1 - g0) * np.where((g1 * g0).sum(2, keepdims=True) > -.2, 1, 0); f = np.where(np.linalg.norm(np.cross(A2 - A, B - A), axis=2, keepdims=True) > 1e-7, 1., 0.); sgn = np.sign((g0 * N00).sum(2, keepdims=True)); t = t * f * sgn * .9; N00, N01, N10, N11 = [unit(q + t) for q in (N00, N01, N10, N11)]
        if lean.any(): N00, N01, N10, N11 = [unit(q + lean) for q in (N00, N01, N10, N11)]      # a hair of rotation for the light, not for the geometry
        fl = lambda *q: np.stack(q, 2).reshape(-1, q[0].shape[-1]); o = g.uvo(mat); u = X[:, None] + 0 * pl[None]; uv = np.stack([u, np.broadcast_to(pl[None], u.shape)], 2) + o + [0, v0]
        tn = tone(g, k) if tint is None else tone(g, k) * arr(tint); W = w if wf is None else wf(fl(A, A2, B2, B).reshape(-1, 1, 3)).ravel(); q4 = (np.array([[0, 1, 2, 0, 2, 3]]) + 4 * np.arange((k_ - 1) * m)[:, None]).reshape(-1, 3)
        g.add(fl(A, A2, B2, B), fl(N00, N10, N11, N01), fl(uv[:-1, :-1], uv[1:, :-1], uv[1:, 1:], uv[:-1, 1:]), q4, mat, tn, W, F)
        if capV is not None and not whole:
            for q, sgm in ((0, -1), (k_ - 1, 1)):
                sh = arr([da, db + z]) + [ya * (2 * lin[q] - 1), 0]; V = capV; e = C[q]; mv = mi[q]; d3 = arr([-nx[q][1], nx[q][0]]) * sgm; V2 = V + sh
                # pull the cap in by the arris so that it meets the worn end ring
                i2 = [int(np.argmin(np.abs(PR - p).sum(1))) for p in V]; V2 = V2 + dis[q][i2]; g.add(np.c_[e + V2[:, :1] * mv, V2[:, 1]], (d3[0], d3[1], 0), V + o, capI, mat, tn, w if wf is None else None, F)
    if bed and not whole and len(J):
        d = .0095; ring = len(pr) > 3 and np.allclose(pr[0], pr[-1]); q = ring3(offset(pr[:-1], -d)) if ring else offset(pr, -d, closed=False) if len(pr) > 2 else pr - [d, 0]
        if not ring: q[0], q[-1] = pr[0], pr[-1]
        if np.isfinite(q).all():
            e = q[1:] - q[:-1]; nq = unit(np.stack([e[:, 1], -e[:, 0]], 1)); use = (nq[:, 1] > -.72) & ((nq[:, 0] > -.72) | (rear and ring)); j = 0
            while j < len(use):   # nothing in beds that lie on another stone
                if not use[j]: j += 1; continue
                i = j
                while j < len(use) and use[j]: j += 1
                g.sweep(P, q[i:j + 1], mortar(mat), F, closed=closed, caps=False, bevel=0, z=z, w=.5, turn=turn)


def relay(g, run, length=1.15, wear=.3, joint=.006, least=1.7, **k):
    """Take one recorded call and lay it again in stones, if it is a long stone run. True when it did."""
    name, a, kw, i0, i1, src = run
    sig = {'sweep': ('path', 'prof', 'mat', 'F', 'closed', 'caps', 'bevel', 'smooth', 'turn', 'z', 'tint', 'w', 'u0', 'v0', 'wf'), 'box': ('x0', 'x1', 'y0', 'y1', 'z0', 'z1', 'mat', 'F', 'bevel', 'skip', 'tint', 'w', 'uv'), 'prism': ('g', 'z0', 'z1', 'mat', 'F', 'bottom', 'top', 'corner'), 'plate': ('g', 'z0', 'z1', 'mat', 'F')}[name]
    q = dict(zip(sig, a)); q.update(kw); mat = q.get('mat') or g.default
    if mname(mat) not in STONE: return False
    if name == 'sweep':
        P = arr(q['path']); closed = q.get('closed', False); L = np.linalg.norm(np.diff(ring3(P) if closed else P, axis=0), axis=1); pr = arr(q['prof']); h = np.ptp(pr[:, 1]); out = np.ptp(pr[:, 0])
        if L.sum() < least or P.shape[1] != 2 or max(h, out) > 1.4 or len(pr) < 3 or (len(P) > 6 and L.max() < .12): return False
        erase(g, i0, i1); lay(g, P, pr, mat, q.get('F'), closed=closed, z=q.get('z', 0), tint=q.get('tint'), w=q.get('w'), wf=q.get('wf'), turn=q.get('turn', 30), smooth=q.get('smooth', 35), caps=q.get('caps', True), length=length, wear=wear, joint=joint, **k); return True
    if name == 'box' or (name in ('prism', 'plate') and is_rect(q['g'])):
        if name == 'box': lo, hi = arr([min(q[c + '0'], q[c + '1']) for c in 'xyz']), arr([max(q[c + '0'], q[c + '1']) for c in 'xyz']); skip = q.get('skip', '')
        else: x0, y0, x1, y1 = bbox(q['g']); lo, hi = arr([x0, y0, q['z0']]), arr([x1, y1, q['z1']]); skip = ('' if q.get('bottom') or q.get('back') else 'd') + ('' if q.get('top', True) and q.get('front', True) else 'u')
        d = hi - lo; ax = int(np.argmax(d[:2])); o = 1 - ax
        if d[ax] < least or min(d[o], d[2]) < .05 or d[2] > 1.1 or d[o] > 1.3 or not q.get('sides', True): return False
        F = q.get('F') or WORLD; erase(g, i0, i1)
        names = {(0, 0): 'l', (0, 1): 'r', (1, 0): 'f', (1, 1): 'b'}
        # run along +x (or +y): right of travel is -y (or +x)
        if ax == 0: path = [(lo[0], lo[1]), (hi[0], lo[1])]; dep = d[1]; near, far = 'f', 'b'
        else: path = [(hi[0], lo[1]), (hi[0], hi[1])]; dep = d[0]; near, far = 'r', 'l'
        ring = arr([(-dep, lo[2]), (0, lo[2]), (0, hi[2]), (-dep, hi[2]), (-dep, lo[2])]); use = [c not in skip for c in ('d', near, 'u', far)]; pr = ring if all(use) else open_ring(ring, use)
        for p in pr if isinstance(pr, list) else [pr]: lay(g, path, p, mat, F, tint=q.get('tint'), w=q.get('w'), length=length, wear=wear, joint=joint, **k)
        return True
    return False


def open_ring(R, use):
    """The sides of a rectangular profile that are wanted, as one or two polylines."""
    n = 4; st = next((i for i in range(n) if use[i] and not use[i - 1]), 0); out = []; cur = [R[st]]
    for q in range(n):
        i = (st + q) % n
        if use[i]: cur.append(R[i + 1])
        else:
            if len(cur) > 1: out.append(arr(cur))
            cur = [R[i + 1]]
    if len(cur) > 1: out.append(arr(cur))
    return out


def is_rect(R):
    if hasattr(R, 'geom_type') or not isinstance(R, (np.ndarray, list, tuple)): return False
    try: R = tidy(arr(R)[:, :2])
    except Exception: return False
    return len(R) == 4 and all(min(abs(d)) < 1e-6 for d in seg(R)[:, 1] - seg(R)[:, 0])


# ------------------------------------------------------------------ height fields and stored carvings
def relief(g, X, Y, Z, mat, F=None, tint=None, w=None, tris=None, uv=None):
    """Mesh of a height field Z over the grid X, Y (2-D arrays), thinned to about `tris` triangles. Normals come from the full field."""
    ny, nx = Z.shape; gy, gx = np.gradient(Z); dx, dy = np.gradient(X)[1], np.gradient(Y)[0]; N = unit(np.stack([-gx / dx, -gy / dy, np.ones_like(Z)], -1)).reshape(-1, 3); P = np.stack([X, Y, Z], -1).reshape(-1, 3); q = np.arange(nx * ny).reshape(ny, nx); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); I = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    if tris and len(I) > tris:
        import fast_simplification as fs; from scipy.spatial import cKDTree
        V, T = fs.simplify(P.astype('f4'), I.astype('i4'), target_reduction=1 - tris / len(I), agg=4); k = cKDTree(P).query(V)[1]; P, N, I = arr(V), N[k], T
    g.add(P, N, P[:, :2] + g.uvo(mat) if uv is None else uv, I, mat, tint, w, F)


def boxmap(P, N, I):
    """Split a mesh by the axis its triangles face, so that every part gets an undistorted texture in metres. -> P, N, uv, I"""
    fn = np.abs(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])); ax = np.argmax(fn * [1, 1, 1.15], 1); key = I * 3 + ax[:, None]; u, inv = np.unique(key, return_inverse=True); v, a = u // 3, u % 3; Q = P[v]; uv = np.where((a == 0)[:, None], Q[:, [1, 2]], np.where((a == 1)[:, None], Q[:, [0, 2]], Q[:, [0, 1]])); return Q, N[v], uv, inv.reshape(-1, 3)


_carved = {}
def carved(name, lod=0):
    """A stored carving from fine/carved/<name>.npz: unit size, see carve.py for what is there."""
    k = (name, lod)
    if k not in _carved:
        f = os.path.join(DIR, 'carved', name + '.npz')
        if not os.path.exists(f): raise KeyError(f"no carving '{name}'. Have: {sorted(x[:-4] for x in os.listdir(os.path.join(DIR, 'carved')) if x.endswith('.npz'))}")
        z = np.load(f); l = min(lod, int(z['n']) - 1); P, N, I = z[f'P{l}'].astype(float) * float(z['k']), z[f'N{l}'].astype(float) / 127, z[f'I{l}'].astype(int); _carved[k] = boxmap(P, unit(N), I)
    return _carved[k]


def sculpt(g, name, F, size=1., mat=None, tint=None, w=None, lod=None, stretch=None, flip=False):
    """Put a stored carving into the building. size scales its unit size to metres; stretch (sx, sy, sz) on top of that."""
    P, N, T, I = carved(name, g.lod if lod is None else lod); s = arr([1, 1, 1.]) * size * (1 if stretch is None else arr(stretch)); s = s * ([-1, 1, 1] if flip else [1, 1, 1]); g.add(P * s, unit(N / s), T * abs(s).mean() + g.uvo(mat), I, mat, tint, w, F)
