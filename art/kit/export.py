"""Building -> clean vertex buffers in world axes: hidden faces out, vertices welded, glass seeded; then the lint that finds flicker and stray parts."""
import json, math, os, subprocess
import numpy as np
import shapely
from .core import *

BUDGET = {0: (500000, 200000), 1: (25000, 25000), 2: (2500, 2500)}   # raised by the lead, see docs/notes/detail.md


def buffers(b, cull=True, log=print):
    O = b.g.op; G = b.g.gl; o = 0; idx = []
    src = []
    for i, c in enumerate(O): idx.append(c[5] + o); o += len(c[0]); src.append(np.full(len(c[5]), i))
    P, N, T, C, M = (np.concatenate([c[k] for c in O]) for k in range(5)); I = np.concatenate(idx); K_ = np.concatenate(src)
    if G:
        o = 0; idx = []
        for c in G: idx.append(c[8] + o); o += len(c[0])
        gl = [np.concatenate([c[k] for c in G]) for k in range(8)]; GI = np.concatenate(idx)
    else: gl = [np.zeros((0, k)) for k in (3, 3, 2, 2, 4, 4, 3)] + [np.zeros(0, int)]; GI = np.zeros((0, 3), int)
    bad = ~np.isfinite(P).all(1)
    if bad.any(): b.warn(f"{bad.sum()} broken vertices dropped"); K_ = K_[~bad[I].any(1)]; I = I[~bad[I].any(1)]; P[bad] = 0
    A = .5 * np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1); K_ = K_[A > 2e-7]; I = I[A > 2e-7]; gz = ground_z(b, P[:, :2]); A = A[A > 2e-7]; q = (P[I, 2] > gz[I] - .45).any(1) | ((A > .1) & (P[I, 2].max(1) > gz[I].min(1) - 2.5))      # big ones may dip under the ground at every corner and still show between
    I, K_ = I[q], K_[q]; before = len(I)
    if cull: q = visible(b, P, I, gl[0], GI); I, K_ = I[q], K_[q]
    b.stats['hidden'] = before - len(I)
    # weld
    key = np.concatenate([np.round(P * 5000), np.round(N * 120), np.round(T * 2000), np.round(C * 255), M[:, None]], 1).astype(np.int64); used = np.unique(I); _, first, inv = np.unique(key[used], axis=0, return_index=True, return_inverse=True); mp = np.zeros(len(P), int); mp[used] = inv.ravel(); keep = used[first]; I = mp[I]; q = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); I, K_ = I[q], K_[q]
    c, s = math.cos(rad(b.rot)), math.sin(rad(b.rot)); R = arr([[c, s, 0], [-s, c, 0], [0, 0, 1]]); C[:, :3] = np.clip(C[:, :3], 0, 1)
    out = dict(P=(P @ R)[keep], N=(unit(N) @ R)[keep], T=T[keep], C=C[keep], M=M[keep], I=I, K=K_)
    r = np.random.default_rng(b.g.rng.integers(1 << 30)); nr = int(gl[7].max()) + 1 if len(gl[7]) else 1; seed, lit, bl = r.random(nr), r.choice([.15, .35, .6, .8], nr, p=[.3, .3, .25, .15]), np.where(r.random(nr) < .62, 0, r.choice([.15, .3, .5, .75, 1.], nr, p=[.25, .3, .25, .15, .05])); K = gl[4].copy()
    if len(K): rm = gl[7].astype(int); K[:, 0] = seed[rm]; K[:, 1] = np.where(np.isnan(K[:, 1]), lit[rm], K[:, 1]); K[:, 2] = np.where(np.isnan(K[:, 2]), bl[rm], K[:, 2])
    out.update(gP=gl[0] @ R, gN=gl[1] @ R, gT=gl[2], gS=gl[3], gC=np.clip(K, 0, 1), gL=gl[5], gK=np.clip(gl[6], 0, 1), gI=GI); return out


def ground_z(b, XY):
    """Ground height under many local points."""
    b.ground(0, 0); Z, x0, y1, r = b.dtm; p = b.world(XY); h, w = Z.shape; i = np.clip((p[:, 0] - x0) / r - .5, 0, w - 1.001); j = np.clip((y1 - p[:, 1]) / r - .5, 0, h - 1.001); a, c = i.astype(int), j.astype(int); u, v = i - a, j - c
    return (Z[c, a] * (1 - u) + Z[c, a + 1] * u) * (1 - v) + (Z[c + 1, a] * (1 - u) + Z[c + 1, a + 1] * u) * v - b.origin[2]


def ground_mesh(b, pad=6, step=1.0):
    q = np.concatenate([m.R for m in b.masses]) if b.masses else np.zeros((1, 2)); x0, y0 = q.min(0) - pad; x1, y1 = q.max(0) + pad; X, Y = np.meshgrid(np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step)); V = np.stack([X.ravel(), Y.ravel()], 1); z = ground_z(b, V) - .25; n, m = X.shape; k = np.arange(n * m).reshape(n, m); a, c, d, e = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel()
    return np.c_[V, z], np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, e], 1)])


def visible(b, P, I, GP, GI):
    """Keep triangles that at least one ray can leave from. Everything buried in the building goes."""
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    V2, F2 = ground_mesh(b); nO, nG = len(I), len(GI); V = np.concatenate([P, GP, V2]); F = np.concatenate([I, GI + len(P), F2 + len(P) + len(GP)]); E = RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); foot = shapely.unary_union([m.poly for m in b.masses if not getattr(m, 'is_part', 0)] or [Polygon()]); shapely.prepare(foot)
    c2 = V2[F2].mean(1); inside = shapely.contains_xy(foot, c2[:, 0], c2[:, 1]); a, e, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = unit(np.cross(e - a, c - a)); vis = np.zeros(nO, bool); rng = np.random.default_rng(1)
    t = unit(np.cross(n, np.where(abs(n[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]))); s = np.cross(n, t)
    def shoot(ids, W, dirs):
        k, m = len(ids), len(dirs); w = np.broadcast_to(arr(W), (k, 3)); o = (a[ids] * w[:, :1] + e[ids] * w[:, 1:2] + c[ids] * w[:, 2:] + n[ids] * 2e-3)[:, None].repeat(m, 1).reshape(-1, 3); d = (dirs[None, :, :1] * t[ids][:, None] + dirs[None, :, 1:2] * s[ids][:, None] + dirs[None, :, 2:] * n[ids][:, None]).reshape(-1, 3); f = E.intersects_first(o, d); g = f - nO - nG; ok = (f < 0) | ((g >= 0) & ~inside[np.maximum(g, 0)] & (d[:, 2] < 0)); return ok.reshape(k, m).any(1)
    def hemi(m, seed): r = np.random.default_rng(seed); u = (np.arange(m) + r.random(m)) / m; ph = TAU * ((np.arange(m) * .618034 + r.random()) % 1); q = np.sqrt(u) * .995; return np.stack([q * np.cos(ph), q * np.sin(ph), np.sqrt(1 - q * q)], 1)
    size = np.linalg.norm(np.cross(e - a, c - a), axis=1) / 2
    for k in range(34):   # centre, corners, then scattered points: big triangles that only peep out somewhere need many
        ids = np.nonzero(~vis & (size > [0, 0, 0, 0, 1e-5, 1e-4, 1e-3, 4e-3][min(7, k // 3)]))[0]
        if not len(ids): break
        q = rng.random((len(ids), 2)); q = np.where(q.sum(1, keepdims=True) > 1, 1 - q, q); W = [(1 / 3,) * 3, (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)][k] if k < 4 else np.c_[1 - q.sum(1), q] if k % 3 else (lambda z: z / z.sum(1, keepdims=True))(rng.random((len(ids), 3)) ** 5 + 1e-3); m = 14 if k < 4 else 28
        for i in np.array_split(np.arange(len(ids)), max(1, len(ids) * m // 1500000)): vis[ids[i]] |= shoot(ids[i], W if np.ndim(W) == 1 or isinstance(W, tuple) else W[i], hemi(m, int(rng.integers(1 << 30))))
    for ids in [np.nonzero(same_stone(P, I, n, vis) & ~vis)[0]]:   # faces that run on from a seen one get a second, thorough look
        for k in range(40):
            ids = ids[~vis[ids]]
            if not len(ids): break
            q = rng.random((len(ids), 3)) ** (1 if k % 2 else 6) + 1e-3; vis[ids] |= shoot(ids, q / q.sum(1, keepdims=True), hemi(48, int(rng.integers(1 << 30))))
    return from_outside(b, P, I, E, vis, foot, a, e, c, n)


def from_outside(b, P, I, E, vis, foot, a, e, c, n):
    """The last word: what a visitor sees stays. Rays from places all round the building into the complete model: the triangle hit first is visible, whatever the test above says. Then every
    triangle still to be taken away is looked at from those places directly, at its corners, along its edges and across its face. In doubt it stays."""
    from scipy.spatial import cKDTree
    vis = vis.copy(); nO = len(I); base = foot if not foot.is_empty else shapely.MultiPoint(P[I[::max(1, nO // 4000), 0], :2]).convex_hull; S = []
    for d, step, hs in ((1.2, 2.5, (1.65, 4.)), (3.5, 4., (1.65, 7., 14.)), (10., 8., (1.65, 9., 20.)), (30., 16., (2., 25., 45.))):
        R = base.buffer(d); rings = [q for g in getattr(R, 'geoms', [R]) for q in [g.exterior, *g.interiors]]
        for q in rings: S += [(*np.array(q.interpolate(x).coords[0]), h) for x in np.arange(0, q.length, step) for h in hs]
    r_ = np.random.default_rng(5)
    for d in (.7, 1.8, 2.6, 5., 7., 15., 22.):      # a second round from places in between, at any height
        R = base.buffer(d); rings = [q for g in getattr(R, 'geoms', [R]) for q in [g.exterior, *g.interiors]]
        for q in rings: S += [(*np.array(q.interpolate(x).coords[0]), h) for x in np.arange(.6, q.length, 1.6 + d * .7) for h in (1.6, r_.uniform(2.5, 9), r_.uniform(9, 24))]
    S = np.array(S); S[:, 2] += np.array([float(b.ground(x, y)) for x, y in S[:, :2]]); S = S[E.intersects_first(S, np.tile([[0, 0, 1.]], (len(S), 1))) < 0]; before = int(vis.sum())
    g = (np.arange(40000) + .5) / 40000; z = 1 - 1.75 * g; ph = np.arange(40000) * 2.39996323; q = np.sqrt(np.maximum(0, 1 - z * z)); D = np.stack([q * np.cos(ph), q * np.sin(ph), z], 1)
    for k, p in enumerate(S): f = E.intersects_first(np.tile(p, (len(D), 1)), D @ np.array([[math.cos(k), -math.sin(k), 0], [math.sin(k), math.cos(k), 0], [0, 0, 1.]])); f = f[(f >= 0) & (f < nO)]; vis[f] = True
    big = np.linalg.norm(np.cross(e - a, c - a), axis=1) / 2 > .012; more = int((big & ~vis).sum()); vis |= big      # a large one may show as a sliver that no ray finds, and there are few of them: they all stay
    swept = int(vis.sum()); T = cKDTree(S)
    for w in [(1/3, 1/3, 1/3), (.94, .03, .03), (.03, .94, .03), (.03, .03, .94), (.49, .49, .02), (.02, .49, .49), (.49, .02, .49), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.75, .23, .02), (.02, .75, .23), (.23, .02, .75), (.23, .75, .02), (.02, .23, .75), (.75, .02, .23)]:
        ids = np.nonzero(~vis)[0]
        if not len(ids): break
        x = a[ids] * w[0] + e[ids] * w[1] + c[ids] * w[2] + n[ids] * 1e-3; _, near = T.query(x, k=min(24, len(S)))
        for j in range(near.shape[1]):
            u = S[near[:, j]] - x; u /= np.linalg.norm(u, axis=1, keepdims=True); k = np.nonzero(((u * n[ids]).sum(1) > .02) & ~vis[ids])[0]
            if len(k): vis[ids[k[E.intersects_first(x[k], u[k]) < 0]]] = True
    print(f'    from outside: {len(S)} places, {swept - before - more} triangles put back by the sweep, {more} large ones kept, {int(vis.sum()) - swept} by looking straight at them', flush=True); return vis


def same_stone(P, I, n, vis, bend=50.):
    """Faces that run on from one that is seen, over an edge that hardly bends: the same stone. The first rays are few, and a triangle that only peeps out beside a tap
    or over the ground slips through; what then shows in the hole is the buried wall behind, which the weathering rightly paints black."""
    _, w = np.unique(np.round(P[I].reshape(-1, 3) * 5000).astype(np.int64), axis=0, return_inverse=True); J = w.reshape(-1, 3); f = np.tile(np.arange(len(I)), 3); e = np.sort(np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]), 1); o = np.lexsort((e[:, 1], e[:, 0])); q = (e[o[1:]] == e[o[:-1]]).all(1); a, b = f[o[:-1][q]], f[o[1:][q]]
    k = (vis[a] != vis[b]) & ((n[a] * n[b]).sum(1) > math.cos(rad(bend))); out = vis.copy(); out[a[k]] = True; out[b[k]] = True; return out


def lint(b, B, limit=8):
    """Surfaces lying in each other: the ones that flicker. Prints where."""
    from shapely.strtree import STRtree
    P, I = np.concatenate([B['P'], B['gP']]), np.concatenate([B['I'], B['gI'] + len(B['P'])]); M = np.concatenate([B['M'], np.full(len(B['gP']), -1)]); a, e, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; g = np.cross(e - a, c - a); A = np.linalg.norm(g, axis=1) / 2; k = A > .004; n = unit(g[k]); a, e, c, m, K_ = a[k], e[k], c[k], M[I[k, 0]], np.concatenate([B['K'], np.full(len(B['gI']), -1)])[k]; d = (n * a).sum(1); out = []
    key = np.concatenate([np.round(n * 60), np.round(d / .003)[:, None]], 1).astype(int); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); order = np.argsort(inv); st = np.concatenate([[0], np.cumsum(cnt)])
    for q in np.nonzero(cnt > 1)[0]:
        ids = order[st[q]:st[q + 1]]; w = n[ids[0]]; x = unit(np.cross(w, (0, 0, 1) if abs(w[2]) < .9 else (1, 0, 0))); y = np.cross(w, x); T = np.stack([np.stack([v[ids] @ x, v[ids] @ y], 1) for v in (a, e, c)], 1); S = shapely.polygons(T); S = shapely.make_valid(S); tr = STRtree(S); i, j = tr.query(S, predicate='intersects'); z = i < j; i, j = i[z], j[z]
        if not len(i): continue
        ar = shapely.area(shapely.intersection(S[i], S[j])); h = ar > .0025
        for u, v, r in zip(i[h], j[h], ar[h]): out.append((r, (a[ids[u]] + e[ids[u]] + c[ids[u]]) / 3, m[ids[u]], m[ids[v]], K_[ids[u]], K_[ids[v]]))
    nm = {q['id']: q['name'] for q in MATERIALS}; nm[-1] = 'glass'; out.sort(key=lambda t: -t[0]); seen = []; tot = sum(t[0] for t in out)
    for r, p, u, v, ku, kv in out:
        if all(np.linalg.norm(p - s) > 1.0 for s in seen):
            seen.append(p); l = b.local(p + b.origin)
            if len(seen) <= limit: b.warn(f"flicker risk: {b.g.src.get(ku, '')} ({nm[u]}) and {b.g.src.get(kv, '')} ({nm[v]}) lie in one plane at local ({l[0]:.1f}, {l[1]:.1f}, {l[2]:.1f})")
    return len(seen), tot


def write(b, B, path):
    """GLB with EXT_meshopt_compression, through node."""
    raw = path + '.raw'; os.makedirs(os.path.dirname(path), exist_ok=True); spec = dict(meshes=[], out=path); blob = []; off = 0
    def put(a, t): nonlocal off; a = np.ascontiguousarray(a, t); q = a.tobytes(); q += b'\0' * (-len(q) % 4); blob.append(q); r = off; off += len(q); return dict(offset=r, n=1 if a.ndim == 1 else a.shape[1], t=np.dtype(t).name)
    ax = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    for name, p, i, at in (('opaque', B['P'], B['I'], dict(NORMAL=(ax(B['N']), 'f4'), TEXCOORD_0=(B['T'], 'f4'), COLOR_0=(np.round(B['C'] * 255), 'u1'), _MATID=(B['M'], 'u1'))), ('glass', B['gP'], B['gI'], dict(NORMAL=(ax(B['gN']), 'f4'), TEXCOORD_0=(B['gT'], 'f4'), TEXCOORD_1=(B['gS'], 'f4'), COLOR_0=(np.round(B['gC'] * 255), 'u1'), _LIGHTS=(B['gL'], 'f4'), _FRAME=(np.round(B['gK'] * 255), 'u1')))):
        if not len(i): continue
        spec['meshes'].append(dict(name=name, count=len(p), index=dict(put(i.ravel(), 'u4'), count=i.size), attributes=dict(POSITION=put(ax(p), 'f4'), **{k: put(*v) for k, v in at.items()})))
    open(raw, 'wb').write(b''.join(blob)); json.dump(spec, open(raw + '.json', 'w')); r = subprocess.run(['node', os.path.join(HERE, 'pack.mjs'), raw], capture_output=True, text=True); os.remove(raw); os.remove(raw + '.json')
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return os.path.getsize(path)
