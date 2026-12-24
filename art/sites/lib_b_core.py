"""What sites-b adds to the shared builder (lib.py): brick and sett patterns whose every piece sits on one brick of the texture, cast walks with tooled edges,
faced granite walls laid in panels, rock-faced walls, cut lettering, crumbled asphalt, marks on the ground. Use it as
    from lib_b_core import *
    def build(s): b = More(s); b.weave(region, deg=2.8); b.walk_slabs(region, along=(0, 1)); b.panel_wall(path, top=254.6)"""
from lib import *
from kit.core import soften
from kit.building import grid


# ------------------------------------------------------------------ small helpers
class Local:
    """A place's own axes. K = Local((x, y), turn): u to the right (east turned by `turn` degrees anticlockwise), v ahead. K(u, v) or K([(u, v), ...]) -> campus metres."""
    def __init__(s, o, turn=0.): s.o = arr(o); s.turn = turn; c, k = math.cos(rad(turn)), math.sin(rad(turn)); s.e = arr([c, k]); s.n = arr([-k, c])
    def __call__(s, u, v=None): q = arr(u) if v is None else np.stack(np.broadcast_arrays(arr(u), arr(v)), -1); return s.o + q[..., :1] * s.e + q[..., 1:2] * s.n
    def inv(s, P): d = arr(P)[..., :2] - s.o; return np.stack([d @ s.e, d @ s.n], -1)
    def rect(s, u0, u1, v0, v1): return s([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


class Noise:
    """Tiling fractal noise. n(x, y, size): about -1..1 with features of `size` metres. The same at every level."""
    def __init__(s, seed=7, n=512):
        r = np.random.default_rng(seed); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2; f[0, 0] = 1; s.T = []; s.n = n
        for k in range(4): z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) / f ** .85 * (f > (1.5 / n) ** 2)).real; s.T.append(z / z.std() / 2.2)
    def __call__(s, x, y, size=1., k=0):
        u, v = np.asarray(x) / size * 24 + 91.7 * k, np.asarray(y) / size * 24 + 37.3 * k; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; T = s.T[k % 4]; n = s.n
        return (T[j % n, i % n] * (1 - a) + T[j % n, (i + 1) % n] * a) * (1 - b) + (T[(j + 1) % n, i % n] * (1 - a) + T[(j + 1) % n, (i + 1) % n] * a) * b
NOISE = Noise()
def step01(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rounded(P, r, n=6, close=False):
    """Polyline or ring with round corners: radius r, one number or one per point."""
    P = arr(P); k = len(P); R = np.broadcast_to(r, k); out = []
    for i in range(k):
        if (i in (0, k - 1) and not close) or R[i] <= 0: out.append(P[i]); continue
        a, b, c = P[i - 1], P[i], P[(i + 1) % k]; u, v = unit(a - b), unit(c - b); th = math.acos(clamp(u @ v, -1, 1))
        if th > 3.12: out.append(b); continue
        t = min(R[i] / math.tan(th / 2), .49 * np.linalg.norm(a - b), .49 * np.linalg.norm(c - b)); q = np.linspace(0, 1, n + 1)[:, None]; p0, p2 = b + u * t, b + v * t; w = math.sin(th / 2); d = (1 - q) ** 2 + 2 * w * q * (1 - q) + q * q; out += list(((1 - q) ** 2 * p0 + 2 * w * q * (1 - q) * b + q * q * p2) / d)
    return arr(out)


def crumble(region, amp=.02, keep=None, step=.07, seed=0):
    """An outline that has broken off and been walked over: moved in and out by a few centimetres everywhere except along `keep` (a line or region it must still meet)."""
    P = poly_(region); out = []; n0 = Noise(seed + 11)
    for p in (P.geoms if hasattr(P, 'geoms') else [P]):
        rings = []
        for R in [p.exterior] + list(p.interiors):
            L = LineString(R.coords); t = np.arange(0, L.length, step); X = arr([L.interpolate(q).coords[0] for q in t]); _, n = seg_normals(X, True, 0); d = amp * (.8 * n0(t, t * 0, 1.1) + .6 * n0(t, t * 0 + 9, .28, 1)); d = np.where(d > 0, d * .6, d)
            if keep is not None: e = shapely.distance(shapely.points(X), keep); d = d * step01(.02, .3, e)
            rings.append(X + n * d[:, None])
        out.append(Polygon(rings[0], rings[1:]).buffer(0))
    return unary_union(out)


# colours of paving as seen in flat light, sRGB
BRICK_TERRACE = palette((4, '#93594a', .10), (3, '#864f41', .10), (2, '#a06650', .09), (2, '#744c43', .12), (1.4, '#625050', .12), (.4, '#ab7f68', .10))
BAND_OLD = palette((3, '#958e81', .05), (1, '#8a8377', .05), (1, '#9e978a', .04))
SETT_GREY = palette((4, '#a8a6a1', .10), (3, '#96948f', .10), (2, '#b9b6ae', .08), (1.2, '#7f7d7a', .12), (.8, '#b3a795', .10))
SETT_DARK = palette((4, '#67686e', .11), (3, '#5b5c63', .11), (2, '#74757b', .10), (1.2, '#4f5056', .12), (.8, '#6d6963', .12))
QUARRY = palette((3, '#7f7b74', .08), (2, '#74726f', .08), (1.4, '#8d8374', .08))
CONCRETE_NEW = palette((3, '#b7b1a3', .03), (1, '#aea798', .035), (1, '#beb8ab', .03))
CONCRETE_WALK = palette((3, '#a9a294', .045), (1.5, '#9d9688', .05), (1, '#b3ad9f', .04))


class More:
    """The extra tools, holding on to a lib.Site. Call done() at the end of build."""
    def __init__(b, s):
        b.s = s; b.g, b.f, b.lod, b.rng = s.g, s.f, s.lod, s.rng; b.laid = []; cut = s.cut
        def watch(region, inset=.03): b.laid.append(poly_(region)); return cut(region, inset)
        s.cut = watch
    def done(b):
        """Two pavings side by side leave a hand's width of drawn ground between their cuts: take that down too."""
        s = b.s
        if b.lod == 0 and b.laid:
            U = unary_union([p.buffer(.012, join_style='mitre') for p in b.laid]).buffer(-.042, join_style='mitre'); S = U.difference(unary_union([p.buffer(-.028, join_style='mitre') for p in b.laid])); s.cuts += [q for q in pieces(S) if abs(area(q)) > .002]
        return s

    # ---------------------------------------------------------- ground
    def level(b, region, plane, axis, fade=(0., 1.5)):
        """The survey near a house wall is made up: take the plane there, and the survey where it is good, with a smooth hand-over.
        plane: [a, b, c]; axis(x, y) -> metres measured into the region; between fade[0] and fade[1] the ground passes from the survey to the plane."""
        s = b.s; p = poly_(region).buffer(.02); shapely.prepare(p)
        def f(x, y): w = step01(*fade, axis(x, y)); return s.sv.bil(s.sv.S[.8], x, y) * (1 - w) + (plane[0] * x + plane[1] * y + plane[2]) * w
        s.level.append((p, f)); return s

    # ---------------------------------------------------------- paving
    def tiles(b, region, a, h, deg, o=None, off=0.):
        """Rectangles a (along deg) by h over a region: whole ones, their column and row, and the cut ones."""
        P = poly_(region); o = arr(P.envelope.exterior.coords[0]) if o is None else arr(o); d = arr([math.cos(rad(deg)), math.sin(rad(deg))]); c = arr([-d[1], d[0]]); E = np.concatenate([arr(q.exterior.coords) for q in (P.geoms if hasattr(P, 'geoms') else [P])]) - o; u, v = E @ d, E @ c
        i, j = [q.ravel() for q in np.meshgrid(np.arange(math.floor(u.min() / a) - 2, math.ceil(u.max() / a) + 2), np.arange(math.floor(v.min() / h) - 1, math.ceil(v.max() / h) + 1))]; x, y = i * a + (j % 2) * off * a, j * h; K = np.stack([np.stack([x, y], 1), np.stack([x + a, y], 1), np.stack([x + a, y + h], 1), np.stack([x, y + h], 1)], 1); Q = o + K[..., :1] * d + K[..., 1:] * c
        return b.sort(P, Q, i, j)
    def sort(b, P, Q, i, j):
        S = shapely.polygons(Q); G = P.buffer(1e-4); shapely.prepare(G); full = shapely.contains_properly(G, S); part = shapely.intersects(G, S) & ~full; cut = [(q, Q[k]) for k in np.nonzero(part)[0] for q in polys(shapely.intersection(P, S[k])) if abs(area(q[0])) > 4e-4]; return Q[full], i[full], j[full], cut

    def bricks(b, region, Q, i, j, cut, mat='brick_paver', colour=BRICK_TERRACE, lift=.014, joint=.005, bevel=.0045, depth=.008, jit=.0012, up=.0014, tilt=.007, crown=0., bed=('dirt', '#5f564a'), dirt=.10, smooth=.8, card=True, frame=True, cut_ground=True):
        """Many four-cornered pieces, each on its own brick of the texture (so that the arris, the grain and the wear of the picture fit the piece)."""
        s = b.s; P = poly_(region); r = b.rng; m = MATBY[mat]; mean = getattr(colour, 'mean', rgb('#9a6a58'))
        if card: s.card(P, mat, tint_for(mat, mean), lift, smooth)
        if cut_ground: s.cut(P)
        if s.lod: return s.sheet(P, mat, tint_for(mat, mean), lift, 3. if s.lod == 1 else 6., smooth)
        n = len(Q)
        if n: b.pieces(Q, b.brick_uv(Q, m) if frame else None, mat, tint_for(mat, colour(n, r)), lift, joint, bevel, depth, jit, up, tilt, crown, dirt, smooth)
        for R, K in cut: s._odd(tidy(R[0], .002, 1e-6), mat, tint_for(mat, colour(1, r)[0]), lift, joint, min(bevel, .003), depth, smooth, r.uniform(0, 3, 2)) if len(tidy(R[0], .002, 1e-6)) > 2 else None
        if bed: s.sheet(P, bed[0], tint_for(bed[0], rgb(bed[1])), lift - depth * .9, .45, smooth)
        return s
    def brick_uv(b, Q, m):
        """One brick, slab or sett of a jointed material for every piece, long side along long side."""
        n = len(Q); r = b.rng; a, h = m['module'], m['course']; L = np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2); long_ = L[:, 0] >= L[:, 1] if a >= h else L[:, 0] < L[:, 1]; k, l = r.integers(0, 60, n), r.integers(0, 60, n); bond = .5 if m['name'].startswith('brick') or m['name'] == 'precast_paver' else 0.
        u0, v0 = (k + (l % 2) * bond) * a, l * h; c = arr([(0, 0), (1, 0), (1, 1), (0, 1)]); flip = r.random((n, 2)) < .5; c = np.where(flip[:, None], 1 - c, c); c = np.where(long_[:, None, None], c, np.stack([c[..., 1], c[..., 0]], -1)); return np.stack([u0[:, None] + c[..., 0] * a, v0[:, None] + c[..., 1] * h], -1)

    def pieces(b, Q, uv, mat, tint, lift, joint=.006, bevel=.004, depth=.008, jit=0., up=.001, tilt=.002, crown=0., dirt=0., smooth=.8, w=.2):
        """Q (n, 4, 2) counterclockwise -> one bevelled block each, on its own plane. tilt: how far off level, metres per metre. crown: domed top."""
        s = b.s; r = b.rng; Q = arr(Q); n = len(Q); Q = Q + r.normal(0, jit, Q.shape) if jit else Q; c = Q.mean(1, keepdims=True); L = np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2); e = unit(np.roll(Q, -1, 1) - Q); nr = np.stack([e[..., 1], -e[..., 0]], -1); m = (np.roll(nr, 1, 1) + nr) / np.maximum(1 + (np.roll(nr, 1, 1) * nr).sum(-1), .35)[..., None]
        A = Q - m * joint / 2; B = A - m * bevel; zq = s.z(Q[..., 0], Q[..., 1], smooth); W = arr([1, -1, 1, -1]); zq = zq - (zq @ W)[:, None] / 4 * W + lift + r.normal(0, up, (n, 1)); T = r.normal(0, tilt, (n, 1, 2)); zB = zq + (T * (B - c)).sum(2); zA = zq + (T * (A - c)).sum(2) - depth; U = unit(np.cross(np.c_[B[:, 1] - B[:, 0], zB[:, 1] - zB[:, 0]], np.c_[B[:, 3] - B[:, 0], zB[:, 3] - zB[:, 0]]))
        if uv is None: a = np.arctan2(e[:, 0, 1], e[:, 0, 0]) + r.integers(0, 2, n) * math.pi; d = lambda X: X - c; ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; o = r.uniform(0, 5, (n, 1, 2)); f = lambda X: np.stack([d(X)[..., 0] * ca + d(X)[..., 1] * sa, -d(X)[..., 0] * sa + d(X)[..., 1] * ca], -1) + o; tA, tB = f(A), f(B)
        else: uc = uv.mean(1, keepdims=True); k = 1 - 2 * (joint / 2) / np.maximum(L.min(1), .02)[:, None, None]; k2 = 1 - 2 * (joint / 2 + bevel) / np.maximum(L.min(1), .02)[:, None, None]; tA, tB = uc + (uv - uc) * k, uc + (uv - uc) * k2
        C = np.broadcast_to(arr(tint).reshape(-1, 1, 3), (n, 4, 3)); C = C * np.exp(s.grime(B, dirt))[..., None] if dirt else C; NA = unit(np.concatenate([(np.roll(nr, 1, 1) + nr) * .55, np.full((n, 4, 1), .5)], -1)); NB = np.repeat(U[:, None], 4, 1); ring = [q for i in range(4) for q in ((4 + i, 4 + (i + 1) % 4, (i + 1) % 4), (4 + i, (i + 1) % 4, i))]
        PB, PA = np.concatenate([B, zB[..., None]], -1), np.concatenate([A, zA[..., None]], -1)
        if crown: ctr = PB.mean(1, keepdims=True) + [0, 0, crown]; NB = unit(NB + np.concatenate([m * crown * 12, np.zeros((n, 4, 1))], -1)); P = np.concatenate([PB, PA, ctr], 1); N = np.concatenate([NB, NA, U[:, None]], 1); t = np.concatenate([tB, tA, tB.mean(1, keepdims=True)], 1); C = np.concatenate([C, C * .7, C[:, :1]], 1); I = [(0, 1, 8), (1, 2, 8), (2, 3, 8), (3, 0, 8)] + ring; k = 9
        else: P, N, t, C, I, k = np.concatenate([PB, PA], 1), np.concatenate([NB, NA], 1), np.concatenate([tB, tA], 1), np.concatenate([C, C * .7], 1), [(0, 1, 2), (0, 2, 3)] + ring, 8
        b.f.add(P.reshape(-1, 3), N.reshape(-1, 3), t.reshape(-1, 2), (np.array(I)[None] + k * np.arange(n)[:, None, None]).reshape(-1, 3), mat, C.reshape(-1, 3), w)

    def weave(b, region, deg=0., cell=.209, o=None, **k):
        """Basket weave: two bricks side by side, the next pair turned."""
        Q, i, j, cut = b.tiles(region, cell, cell, deg, o); h = cell / 2; d = arr([math.cos(rad(deg)), math.sin(rad(deg))]); c = arr([-d[1], d[0]])
        def halves(q, odd): m = lambda x, y: .5 * (x + y); return (arr([q[0], m(q[0], q[1]), m(q[3], q[2]), q[3]]), arr([m(q[0], q[1]), q[1], q[2], m(q[3], q[2])])) if odd else (arr([q[0], q[1], m(q[1], q[2]), m(q[0], q[3])]), arr([m(q[0], q[3]), m(q[1], q[2]), q[2], q[3]]))
        P = poly_(region); odd = (i + j) % 2 == 1; H = np.concatenate([np.stack([p for q in Q[odd] for p in halves(q, True)]) if odd.any() else np.zeros((0, 4, 2)), np.stack([p for q in Q[~odd] for p in halves(q, False)]) if (~odd).any() else np.zeros((0, 4, 2))]); C = []
        org = arr(P.envelope.exterior.coords[0]) if o is None else arr(o)
        for g, q in cut:
            ij = np.round((q[0] - org) @ np.stack([d, c], 1) / cell).astype(int)
            for p in halves(q, (ij.sum() % 2) == 1): C += [(R, p) for R in polys(P.intersection(Polygon(p))) if abs(area(R[0])) > 6e-4]
        return b.bricks(region, H, None, None, C, **k)
    def running(b, region, deg=0., brick=(.206, .104), o=None, off=.5, **k): """Running bond, long side along deg."""; Q, i, j, cut = b.tiles(region, brick[0], brick[1], deg, o, off); return b.bricks(region, Q, i, j, cut, **k)
    def herringbone(b, region, deg=45., w=.104, o=None, **k):
        """90 degree herringbone, w = half a brick."""
        P = poly_(region); o = arr(P.centroid.coords[0]) if o is None else arr(o); R = max(np.linalg.norm(arr(P.envelope.exterior.coords) - o, axis=1)) / w + 4; n = int(R); Q = []
        for t in range(-n, n + 1):
            for q in range(-n // 2, n // 2 + 1): x, y = t + 2 * q, t - 2 * q; Q += [[(x, y), (x + 2, y), (x + 2, y + 1), (x, y + 1)], [(x + 2, y), (x + 3, y), (x + 3, y + 2), (x + 2, y + 2)]] if abs(x) <= R and abs(y) <= R else []
        Q = rot2(arr(Q) * w, deg) + o; q, i, j, cut = b.sort(P, Q, np.arange(len(Q)), np.arange(len(Q))); return b.bricks(region, q, i, j, cut, **k)
    def setts(b, region, deg=0., size=(.2, .105), o=None, off=.5, colour=SETT_GREY, mat='granite_grey', **k):
        """Split granite setts: uneven, domed, wide dark joints. deg: direction of the rows."""
        Q, i, j, cut = b.tiles(region, size[0], size[1], deg, o, off); q = dict(mat=mat, colour=colour, joint=.013, bevel=.011, depth=.014, jit=.0035, up=.003, tilt=.03, crown=.004, bed=('gravel', '#756e62'), frame=False, dirt=.12); q.update(k)
        if b.lod: s = b.s; P = poly_(region); s.card(P, mat, tint_for(mat, colour.mean), .014); s.cut(P); return s.sheet(P, 'cobble', None, .014, 3.)
        return b.bricks(region, Q, i, j, cut, **q)

    def cubes(b, region, deg=0., row=.112, length=(.082, .155), o=None, colour=None, mat='bluestone_smooth', **k):
        """Old split cubes in rows along deg: every row a little wider or narrower, every stone its own length."""
        if b.lod: s = b.s; P = poly_(region); s.card(P, mat, tint_for(mat, (colour or SETT_DARK).mean), .014); s.cut(P); return s.sheet(P, 'cobble', (.72, .75, .82), .014, 3.)
        P = poly_(region); o = arr(P.centroid.coords[0]) if o is None else arr(o); r = b.rng; q = rot2(np.concatenate([arr(g.exterior.coords) for g in (P.geoms if hasattr(P, 'geoms') else [P])]), -deg, o) - o; (x0, y0), (x1, y1) = q.min(0) - .2, q.max(0) + .2; n = int((y1 - y0) / row) + 2; y = y0 + np.cumsum(np.r_[0, row * (1 + r.normal(0, .05, n))]); m = int((x1 - x0) / length[0]) + 4; Q = []
        for j in range(n):
            x = x0 - r.uniform(0, length[1]) + np.cumsum(np.r_[0, r.triangular(length[0], sum(length) / 2 * .95, length[1], m)]); x = x[x < x1 + length[1]]; w = .004 * np.sin((x + r.uniform(0, 9)) * 2.1); Q.append(np.stack([np.stack([x[:-1], y[j] + w[:-1]], 1), np.stack([x[1:], y[j] + w[1:]], 1), np.stack([x[1:], y[j + 1] + w[1:]], 1), np.stack([x[:-1], y[j + 1] + w[:-1]], 1)], 1))
        Q = rot2(np.concatenate(Q), deg) + o; q, i, j, cut = b.sort(P, Q, np.arange(len(Q)), np.arange(len(Q))); kw = dict(mat=mat, colour=colour or SETT_DARK, joint=.013, bevel=.011, depth=.016, jit=.004, up=.0035, tilt=.045, crown=.005, bed=('dirt', '#3d382f'), frame=False, dirt=.14); kw.update(k); return b.bricks(region, q, i, j, cut, **kw)

    def walk_slabs(b, region, along=90., mod=(1.524, 1.524), o=None, colour=CONCRETE_WALK, lift=.014, joint=.006, mat='concrete_walk', renew=.0, up=.0018, tilt=.0012, bevel=.006, depth=.017, dirt=.10, off=0., smooth=.8, edge=True):
        """Cast walk, slab by slab. mod = (across, along the walk). Each slab takes one slab of the broomed texture, so tooled margins and saw cuts of the picture lie on ours. renew: share of slabs replaced later (paler)."""
        s = b.s; P = poly_(region); m = MATBY[mat]; r = b.rng; s.card(P, mat, tint_for(mat, colour.mean), lift, smooth); s.cut(P)
        Q, i, j, cut = b.tiles(P, mod[1], mod[0], along, o, off); M = m['module']; o2 = arr(P.envelope.exterior.coords[0]) if o is None else arr(o)
        if s.lod: d = arr([math.cos(rad(along)), math.sin(rad(along))]); c = arr([-d[1], d[0]]); V, I = s.mesh2(P, 4. * s.lod); b.sheet_uv(V, I, lift, mat, tint_for(mat, colour.mean), np.stack([(V - o2) @ c / mod[0], (V - o2) @ d / mod[1]], 1) * M, smooth); return s
        n = len(Q)
        def uv(q, K, k): e, f = K[1] - K[0], K[3] - K[0]; a, h = (q - K[0]) @ e / (e @ e), (q - K[0]) @ f / (f @ f); return np.stack([(k[0] + h) * M, (k[1] + a) * M], -1)      # broom marks run across the walk
        if n: k = r.integers(0, 30, (n, 2)); U = np.stack([uv(Q[t], Q[t], k[t]) for t in range(n)]); C = tint_for(mat, colour(n, r)); new = r.random(n) < renew; C[new] = np.clip(C[new] * [1.12, 1.12, 1.1], 0, 1); b.pieces(Q, U, mat, C, lift, joint, bevel, depth, 0., up, tilt, 0., dirt, smooth)
        for R, K in cut:
            k = r.integers(0, 30, 2); q = Polygon(R[0], R[1:]).buffer(-joint / 2, join_style='mitre'); C = tint_for(mat, colour(1, r)[0]) * float(np.exp(s.grime(arr([K.mean(0)]), dirt))[0])
            for R2 in polys(q):
                if abs(area(R2[0])) > .004: b.odd(R2, lambda V, K=K, k=k: uv(V, K, k), mat, C, lift + r.normal(0, up), bevel, depth, smooth)
        s.sheet(P, 'dirt', tint_for('dirt', rgb('#6a6256')), lift - .0135 - .035, .6, smooth); return s      # deep: see cast() in lib.py
    def odd(b, R, uv, mat, tint, lift, bevel, depth, smooth=.8):
        """A cut slab of any outline (rings: outer, holes) on the plane of its corners."""
        s = b.s; X = np.concatenate(R); z = s.z(X[:, 0], X[:, 1], smooth) + lift; c = X.mean(0); e = np.linalg.lstsq(np.c_[X - c, np.ones(len(X))], z, rcond=None)[0]; f = (lambda V: (V - c) @ e[:2] + e[2]) if np.abs((X - c) @ e[:2] + e[2] - z).max() < .012 else (lambda V: s.z(V[:, 0], V[:, 1], smooth) + lift); up = unit([-e[0], -e[1], 1.]); I_ = [offset(r, -bevel) for r in R]
        if not Polygon(I_[0], I_[1:]).is_valid: I_ = R
        try: V, I = tri2d(I_)
        except Exception as x: s.warn(f'slab lost at {c.round(1)}: {x}'); return
        if not len(I): s.warn(f'slab without triangles at {c.round(1)}'); return
        b.f.add(np.c_[V, f(V)], up, uv(V), I, mat, tint, .2)
        for r, q in zip(R, I_):
            n = len(r); d = unit(np.roll(r, -1, 0) - r); nr = np.stack([d[:, 1], -d[:, 0]], 1); NA = unit(np.c_[(np.roll(nr, 1, 0) + nr) * .55, np.full(n, .5)]); I = [t for i in range(n) for t in ((n + i, n + (i + 1) % n, (i + 1) % n), (n + i, (i + 1) % n, i))]; b.f.add(np.concatenate([np.c_[q, f(q)], np.c_[r, f(r) - depth]]), np.concatenate([np.tile(up, (n, 1)), NA]), np.concatenate([uv(q), uv(r)]), I, mat, np.concatenate([np.tile(tint, (n, 1)), np.tile(tint, (n, 1)) * .7]), .2)
    def sheet_uv(b, V, I, lift, mat, tint, uv, smooth=.8, w=None):
        s = b.s; gx = (s.z(V[:, 0] + .3, V[:, 1], smooth) - s.z(V[:, 0] - .3, V[:, 1], smooth)) / .6; gy = (s.z(V[:, 0], V[:, 1] + .3, smooth) - s.z(V[:, 0], V[:, 1] - .3, smooth)) / .6; b.f.add(np.c_[V, s.z(V[:, 0], V[:, 1], smooth) + lift], unit(np.c_[-gx, -gy, np.ones(len(V))]), uv, I, mat, tint, w)

    def asphalt(b, region, keep=None, mat='asphalt_path', tone='#6b6a68', lift=.012, amp=.022, vary=.16, step=.5, smooth=.8, patches=0, seed=1):
        """Old asphalt: broken edge where it meets grass (not along `keep`), paler where it is worn, darker in the hollows, a few squared-off repairs."""
        s = b.s; P = poly_(region); E = crumble(P, amp, keep, seed=seed) if s.lod == 0 else P; base = tint_for(mat, rgb(tone)); s.card(P, mat, base, lift, smooth); s.cut(P); V, I = s.mesh2(E, step * (1, 5, 10)[s.lod])
        d = s.sv.bil(s.sv.S[1.6], V[:, 0], V[:, 1]) - s.sv.bil(s.sv.S[.8], V[:, 0], V[:, 1]); k = np.exp(vary * (.7 * NOISE(V[:, 0], V[:, 1], 2.6) + .5 * NOISE(V[:, 0], V[:, 1], .8, 1)) - np.clip(d * 14, -.1, .25)); T = np.clip(base * k[:, None], 0, 1); b.sheet_uv(V, I, lift, mat, T, V, smooth)
        if s.lod == 0:   # the broken rim shows its thickness
            for R in polys(E):
                for r in R: n = len(r); e = unit(np.roll(r, -1, 0) - r); nr = np.stack([e[:, 1], -e[:, 0], 0 * e[:, 0]], 1); z = s.z(r[:, 0], r[:, 1], smooth) + lift; o = r + (np.roll(nr, 1, 0) + nr)[:, :2] * .006; Q = np.concatenate([np.c_[r, z], np.c_[o, z - .018], np.c_[o, z - .09]]); N = np.concatenate([np.tile([0, 0, 1.], (n, 1)), unit(np.roll(nr, 1, 0) + nr), unit(np.roll(nr, 1, 0) + nr)]); i = np.arange(n); j = (i + 1) % n; b.f.add(Q, N, np.concatenate([r, r + .02, r + .09]), np.concatenate([np.stack([n + i, n + j, j], 1), np.stack([n + i, j, i], 1), np.stack([2 * n + i, 2 * n + j, n + j], 1), np.stack([2 * n + i, n + j, n + i], 1)]), mat, base * .75, .2)
        return E

    # ---------------------------------------------------------- walls
    def panel_wall(b, path, top, t=.4, mat='granite_grey', colour=GRANITE, cope=.13, over=0., piece=(1.1, 1.6), panel=(1.2, 1.7), joint=.008, seal='#b7a98f', courses=None, rough=0., inner=None, close=False, ends=True, vary=1., foot=.3, back=True, w=.3, solid=True, cope_mat=None, cope_colour=None, bevel=.006, seal_foot=True):
        """Faced wall: panels with sealed joints under a coping laid in lengths. path: the outer face, wall t thick to its left. top: height of the coping, a number or one per point. inner: height of the soil behind it.
        courses: heights of the stones from the bottom up (repeated) instead of full-height panels. rough: depth of a rock face in metres."""
        s = b.s; X = arr(path); n = len(X) if close else len(X) - 1; tp = np.broadcast_to(arr(top), len(X)).astype(float); In = offset(X, -t, close); L_ = lambda k: (k + 1) % len(X)
        for k in range(n):
            q, p = X[k], X[L_(k)]; za, zb = tp[k], tp[L_(k)]
            for side in ((0, 1) if back else (0,)):
                A, B, zA, zB = (q, p, za, zb) if side == 0 else (In[L_(k)], In[k], zb, za); b.face(A, B, zA - cope, zB - cope, mat, colour, panel, joint, seal, courses, rough, None if side == 0 else inner, vary, foot, w)
                if seal_foot and side == 0 and b.lod == 0: b.bead(A, B, .012, seal)
        if ends and not close:
            for A, B, z in ((In[0], X[0], tp[0]), (X[-1], In[-1], tp[-1])): b.face(A, B, z - cope, z - cope, mat, colour, (9, 9), joint, seal, courses, rough, None, vary, foot, w)
        if cope: b.cope(X, tp, t, cope, over, cope_mat or mat, cope_colour or colour, piece, joint, close, bevel, seal)
        if solid and b.lod == 0:
            for k in range(n): Q = arr([X[k], X[L_(k)], In[L_(k)], In[k]]); s.solids.append((Q, float(np.min(s.z(Q[:, 0], Q[:, 1]))) - .3, float(max(tp[k], tp[L_(k)]))))
        return s
    def face(b, A, B, zA, zB, mat, colour, panel, joint, seal, courses, rough, level, vary, foot, w):
        s = b.s; r = b.rng; A, B = arr(A), arr(B); L = float(np.linalg.norm(B - A))
        if L < .04: return
        F = Frame.wall(A, B); t = np.linspace(0, L, max(2, int(L / .7) + 2)); q = A + np.outer(t / L, B - A) + F.A[2, :2] * .06 if hasattr(F, 'A') else A + np.outer(t / L, B - A); gr = s.z(q[:, 0], q[:, 1]) if level is None else np.full(len(t), float(level)); low = float(gr.min()) - foot; g = b.g; tm = lambda c: tint_for(mat, c)
        if b.lod: V = arr([(0, low), (L, low), (L, zB), (0, zA)]); g.add(np.c_[V, 0 * V[:, 0]], (0, 0, 1), V - [0, low], [(0, 1, 2), (0, 2, 3)], mat, tm(colour.mean), w, F); return
        g.add([(0, low, -.007), (L, low, -.007), (L, zB, -.007), (0, zA, -.007)], (0, 0, 1), [(0, 0), (L, 0), (L, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], 'concrete_precast', tint_for('concrete_precast', rgb(seal)), .4, F); gnd = lambda u: np.interp(u, t, gr); tz = lambda u: zA + (zB - zA) * u / L; lo, hi = panel
        if courses is None:
            m = max(1, int(round(L / ((lo + hi) / 2)))) if hi < 8.9 else 1; U = np.linspace(0, L, m + 1); U[1:-1] += r.uniform(-.1, .1, m - 1) * (hi - lo)
            for a, c in zip(U[:-1], U[1:]): b.stone(F, a, c, low, tz(a), tz(c), mat, tm(colour(1, r)[0]), joint, gnd, w, rough, (a < .01, c > L - .01))
            return
        v = low; k = 0; mx = max(zA, zB)
        while v < mx - .02:
            h = courses(r) if callable(courses) else courses[k % len(courses)]; v1 = v + h; v1 = mx if v1 > min(zA, zB) - .05 else v1; u = -r.uniform(0, .9) * lo if k % 2 else 0.; k += 1
            while u < L - .01:
                e = u + r.uniform(lo, hi); e = L if L - e < lo * .45 else e; a, c = max(0., u), min(L, e)
                if c - a > .03: b.stone(F, a, c, v, min(v1, tz(a)), min(v1, tz(c)), mat, tm(colour(1, r)[0]), joint, gnd, w, rough, (a < .01, c > L - .01))
                u = e
            v = v1
    def stone(b, F, u0, u1, y0, ya, yb, mat, tint, joint, gnd, w, rough=0., cap=(0, 0)):
        """One stone of a face with its own arris, darker and damper towards the ground. ya, yb: height of its top at both ends."""
        r = b.rng; j = joint / 2; c = .004; x0, x1 = u0 + (0 if cap[0] else j), u1 - (0 if cap[1] else j); yl = min(ya, yb); y0 = y0 + j; W, H = x1 - x0, yl - j - y0
        if W < .02 or H < .02: return
        G = float(gnd((x0 + x1) / 2)) - y0; xs = arr([0, c, W - c, W]) if not rough else np.unique(np.round(np.concatenate([[0, .012], np.linspace(.03, W - .03, max(2, int(W / .10) + 1)), [W - .012, W]]), 4)); ys = np.unique(np.round(np.concatenate([[0, c], [G + q for q in (0., .05, .16, .45) if 3 * c < G + q < H - 3 * c], np.linspace(.03, H - .03, max(2, int(H / .09) + 1)) if rough else [], [H - c, H]]), 4)); X, Y = np.meshgrid(xs, ys); lean = ((ya - yl) * (1 - (X + x0 - u0) / (u1 - u0)) + (yb - yl) * (X + x0 - u0) / (u1 - u0)) * Y / H
        ex, ey = np.minimum(X, W - X), np.minimum(Y, H - Y)
        if rough: q = r.uniform(0, 99); D = rough * (step01(0, min(.09, .35 * H), np.minimum(ex, ey)) * (.5 + .5 * NOISE(X + q, Y, .34)) + .22 * step01(0, .03, np.minimum(ex, ey)) * NOISE(X + q, Y, .12, 1)) - .004; dx, dy = np.gradient(D, xs, axis=1), np.gradient(D, ys, axis=0); N = np.stack([-dx, -dy, np.ones_like(D)], -1)
        else: E = (ex < 1e-6) | (ey < 1e-6); D = np.where(E, -c, 0.) + r.normal(0, .0011); N = np.stack([np.where(X < 1e-6, -1., np.where(X > W - 1e-6, 1., 0)), np.where(Y < 1e-6, -1., np.where(Y > H - 1e-6, 1., 0)), np.ones_like(X)], -1)
        a = Y + y0 - gnd(X + x0); wt = np.maximum(w, np.where(a < .45, .76 + (w - .76) * np.clip(a / .45, 0, 1), 0)); C = np.concatenate([np.clip(arr(tint) * (1 - .25 * np.clip(1 - np.clip(a, 0, 9) / .12, 0, 1))[..., None], 0, 1)], -1); m, n = X.shape; q = np.arange(m * n).reshape(m, n); i0, i1, i2, i3 = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel()
        b.g.add(np.stack([X + x0, Y + y0 + lean, D], -1).reshape(-1, 3), unit(N).reshape(-1, 3), np.stack([X, Y], -1).reshape(-1, 2) + r.uniform(0, 4, 2), np.concatenate([np.stack([i0, i1, i2], 1), np.stack([i0, i2, i3], 1)]), mat, C.reshape(-1, 3), wt.ravel(), F)
    def cope(b, X, z, t, h=.13, over=0., mat='granite_grey', colour=GRANITE, piece=(1.1, 1.6), joint=.008, close=False, bevel=.006, seal='#b7a98f'):
        """Coping in single lengths, mitred where the wall turns. X: outer face, wall to its left."""
        X = arr(X); z = np.broadcast_to(arr(z), len(X)).astype(float); n = len(X) if close else len(X) - 1; O, I = offset(X, over, close), offset(X, -t - over, close); r = b.rng; s = b.s
        for k in range(n):
            j = (k + 1) % len(X); a, c, d, e = O[k], O[j], I[j], I[k]; L = float(np.linalg.norm(c - a)); m = max(1, int(round(L / (sum(piece) / 2)))) if b.lod == 0 else 1; T = np.linspace(0, 1, m + 1); T[1:-1] += r.uniform(-.12, .12, m - 1) / m; jt = joint / 2 / max(L, .1) if b.lod == 0 else 0
            for t0, t1 in zip(T[:-1], T[1:]): p, q = t0 + (jt if t0 > 0 or close or k else 0), t1 - (jt if t1 < 1 or close or k < n - 1 else 0); Q = arr([a + (c - a) * p, a + (c - a) * q, e + (d - e) * q, e + (d - e) * p]); s.slab(Q, arr([z[k] + (z[j] - z[k]) * v for v in (p, q, q, p)]) + (r.normal(0, .0012) if b.lod == 0 else 0), h, mat, tint_for(mat, colour(1, r)[0]), bevel, 0, w=.4)
            if b.lod == 0: Q = arr([a, c, d, e]); Q = Q.mean(0) + (Q - Q.mean(0)) * (1 - .016 / np.linalg.norm(Q - Q.mean(0), axis=1, keepdims=True)); s.slab(Q, arr([z[k], z[j], z[j], z[k]]) - .007, h - .012, 'concrete_precast', tint_for('concrete_precast', rgb(seal)), 0)
    def bead(b, A, B, r, tint):
        """Sealant where a wall meets paving."""
        n = max(2, int(np.linalg.norm(B - A) / 1.2) + 2); q = A + np.linspace(0, 1, n)[:, None] * (B - A); d = unit(B - A); q = q + arr([d[1], -d[0]]) * r * .5; b.g.tube(np.c_[q, b.s.z(q[:, 0], q[:, 1]) + .016], r, ('concrete_precast', tint), n=6, caps=False)

    def quarry(b, centre, size, yaw=0., z=None, rough=.03, top=None, mat='sandstone_buff_rock', colour=None, sink=.25, step=.07, flat=.35, solid=True, top_mat='bluestone_smooth'):
        """A block as it came from the quarry: split sides, a nearly level cleft top, chipped arrises. size = (along, across, height above the ground)."""
        s = b.s; g = b.g; r = b.rng; c = arr(centre); L, W, H = size; q = r.uniform(0, 50, 3); z0 = (s.z(*c) if z is None else z); hue = (colour or QUARRY)(1, r)[0]; cs, sn = math.cos(rad(yaw)), math.sin(rad(yaw)); h = arr([L / 2, W / 2, (H + sink) / 2]); m = arr([0, 0, (H - sink) / 2]); st = step * (1, 3.5, 99)[b.lod]
        taper = r.normal(0, .035, 4)
        def warp(P):
            d = P - m; e = np.maximum(np.abs(d) - (h - .035), 0) * np.sign(d); l = np.linalg.norm(e, axis=-1, keepdims=True); n = e / np.maximum(l, 1e-6); base = np.where(np.abs(d) < h - .035, d, np.sign(d) * (h - .035)) + n * np.minimum(l, .035); up = np.abs(n[..., 2]); f = NOISE(P[..., 0] + .8 * P[..., 2] + q[0], P[..., 1] - .6 * P[..., 2] + q[1], .55) + .55 * NOISE(P[..., 0] - P[..., 2] + q[2], P[..., 1] + 1.3 * P[..., 2] + q[0], .19, 1); a = rough * ((1 - up) + up * flat); X = m + base + n * (a * f)[..., None] if b.lod < 2 else P
            k = np.clip((X[..., 2] - m[2]) / h[2], -1, 1); X = X.copy(); X[..., 0] += np.where(X[..., 0] > 0, taper[0], taper[1]) * k; X[..., 1] += np.where(X[..., 1] > 0, taper[2], taper[3]) * k; return X
        for ax in range(3):
            for sg in (-1, 1):
                if ax == 2 and sg < 0: continue
                i, j = (ax + 1) % 3, (ax + 2) % 3; u = np.linspace(-h[i], h[i], max(2, int(2 * h[i] / st) + 2)); v = np.linspace(-h[j], h[j], max(2, int(2 * h[j] / st) + 2)); U, V = np.meshgrid(u, v); P = np.zeros(U.shape + (3,)); P[..., i] = U; P[..., j] = V; P[..., ax] = sg * h[ax]; X = warp(P + m); du, dv = np.gradient(X, axis=1), np.gradient(X, axis=0); N = unit(np.cross(du, dv)) * sg; a, k = U.shape; I = np.arange(a * k).reshape(a, k); i0, i1, i2, i3 = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
                Y = X.reshape(-1, 3); Y = np.c_[c[0] + Y[:, 0] * cs - Y[:, 1] * sn, c[1] + Y[:, 0] * sn + Y[:, 1] * cs, z0 + Y[:, 2]]; M = N.reshape(-1, 3); M = np.c_[M[:, 0] * cs - M[:, 1] * sn, M[:, 0] * sn + M[:, 1] * cs, M[:, 2]]; uv = np.stack([U, V], -1).reshape(-1, 2)[:, ::-1 if ax == 0 else 1] + r.uniform(0, 3, 2); low = np.clip(1 - (X[..., 2].ravel()) / .12, 0, 1); mt = top_mat if ax == 2 else mat; g.add(Y, M, uv, np.concatenate([np.stack([i0, i1, i2], 1), np.stack([i0, i2, i3], 1)]), mt, np.clip(tint_for(mt, hue * (1.12 if ax == 2 else .85)) * (1 - .35 * low)[:, None], 0, 1), .45)
        if solid and b.lod == 0: s.solids.append((arr([(c[0] + x * cs - y * sn, c[1] + x * sn + y * cs) for x, y in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))]), z0 - .3, z0 + H))
        return s

    def chain(b, P, heights=(.755, .43), sag=(.13, .11), post='post_ball', close=False, link=(.046, .028, .0031), last=True):
        """Posts with chains hanging between them, link by link close up."""
        s = b.s; P = arr(P); n = len(P); r = b.rng
        for p in P: s.put(post, *p, r.uniform(0, 360))
        for i in range(n if close else n - 1):
            a, c = P[i], P[(i + 1) % n]; za, zc = s.z(*a), s.z(*c); D = float(np.linalg.norm(c - a)); d = (c - a) / D
            for h, sg in zip(heights, sag):
                sg = sg * D / 2.4 * (1 + r.normal(0, .12)); f = lambda t: np.c_[a[0] + d[0] * (.05 + t * (D - .1)), a[1] + d[1] * (.05 + t * (D - .1)), za + h + (zc - za) * t - 4 * sg * t * (1 - t)]
                if b.lod == 2: continue
                if b.lod == 1: b.g.tube(f(np.linspace(0, 1, 9)), .0075, 'iron_black', n=3, caps=False); continue
                L, W, w = link; m = max(4, int(math.hypot(D, 2 * sg) / (L - 2.6 * w))); C = f((np.arange(m) + .5) / m); T = unit(np.gradient(C, axis=0)); S = unit(np.cross(T, (0, 0, 1.))); U = np.cross(S, T); k = np.arange(m) % 2; A = np.where(k[:, None] == 0, S * .8 + U * .6, U * .8 - S * .6); B_ = np.cross(T, A)
                q = np.radians([0, 55, 125, 180, 235, 305]); cx, cy = np.sign(np.cos(q)) * (L / 2 - W / 2) + np.cos(q) * (W / 2 - w), np.sin(q) * (W / 2 - w); nr = np.stack([np.cos(q), np.sin(q)], 1); ph = np.radians([90, 210, 330]); V, N = [], []
                for t in ph: o = nr * math.cos(t); V.append(C[:, None] + T[:, None] * (cx + o[:, 0] * w)[None, :, None] + A[:, None] * (cy + o[:, 1] * w)[None, :, None] + B_[:, None] * (math.sin(t) * w)); N.append(T[:, None] * o[None, :, :1] + A[:, None] * o[None, :, 1:] + B_[:, None] * math.sin(t))
                V, N = np.stack(V, 2), np.stack(N, 2); I = []                                       # link, corner round the ring, corner of the wire
                for e in range(6):
                    for t in range(3): e1, t1 = (e + 1) % 6, (t + 1) % 3; I += [(e * 3 + t, e1 * 3 + t, e1 * 3 + t1), (e * 3 + t, e1 * 3 + t1, e * 3 + t1)]
                b.g.add(V.reshape(-1, 3), N.reshape(-1, 3), np.zeros((m * 18, 2)), (np.array(I)[None] + 18 * np.arange(m)[:, None, None]).reshape(-1, 3), 'iron_black')
        return s

    def letters(b, F, text, h, font='sans', cut=True, mat=None, tint='#45433f', depth=.012, track=.06):
        """Lettering on a face, centred on F, z outwards. cut: a dark sunk letter with a lit lower lip; else raised by depth."""
        from kit.parts import glyphs
        if b.lod > 1: return
        P, w = glyphs(text, h, font, track); m = mat or 'granite_grey'; T = tint_for(m, rgb(tint)) if mat is None else rgb(tint)
        for q in P:
            for R in polys(q):
                V, I = tri2d(R); b.g.add(np.c_[V, np.full(len(V), .0009 if cut else depth)], (0, 0, 1), V + [3, 2], I, m, T, .25, F)
                if b.lod: continue
                for r in R:
                    S = seg(r); e = unit(S[:, 1] - S[:, 0]); n = np.stack([e[:, 1], -e[:, 0]], 1); g3 = lambda X, z: np.concatenate([X, np.full(X.shape[:2] + (1,), z)], 2)
                    if not cut: b.g.quads(g3(S, 0), g3(S, depth), np.c_[n, 0 * n[:, 0]][:, None], np.c_[n, 0 * n[:, 0]][:, None], S, S + [0, depth], m, T, .25, F); continue
                    k = n @ arr([.35, -.94]) > .25
                    if k.any(): S, n = S[k], n[k]; b.g.quads(g3(S - n[:, None] * .004, .0012), g3(S, .0012), arr([0, .8, .6]), arr([0, .8, .6]), S + 1, S + 1, m, tint_for(m, rgb('#d8d6d0')), .1, F)
        return w
