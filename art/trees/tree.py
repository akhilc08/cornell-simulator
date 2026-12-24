"""Build one tree: skeleton (growth.py or conifer.py) -> radii, sag -> bark tubes, twig ribbons, leaf sprays, two levels of detail -> raw GLB.
usage: tree.py <key> <n> [seed] [out name]     Writes ~/scratch/trees/raw/<key>_<n>.lod{0,1}.glb and .json"""
import sys, os, json, struct, zlib, time, numpy as np
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from species import SPECIES
import growth as G; from conifer import conifer
TEX = os.path.expanduser('~/scratch/trees/tex/'); RAW = os.path.expanduser('~/scratch/trees/raw'); os.makedirs(RAW, exist_ok=True)
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def skeleton(sp, v, rng, seed):
    c = {**sp, **v}
    if 'con' in c: return conifer(c, rng)
    H, Rr, base = c['h'], c['r'], c['base']; d, w = G.sky_dirs(); vs = max(H / 58, .16) if H > 3 else H / 26
    lob = np.array([c['lob'], rng.uniform(0, 6.28), c['lob'], rng.uniform(0, 6.28), c['lob'] * .7, rng.uniform(0, 6.28)]); s = np.clip((H / 18) ** .5, .45, 1.2)
    P, par, od, born, dead, ln = G.grow(seed, c['K'], H, Rr, base, c['clear'] if c['clear'] < base or 'cl' not in c else base * c['cl'], np.array(c['prof'], float), lob, c['il'][0] * s, c['il'][1] * s, c['alpha'], c['lam'][0], c['lam'][1], c['lead'], np.radians(c['a'][0]), np.radians(c['a'][1]), np.radians(c['atw']), c['opp'], c['dist'],
        c['light'], c['up'][0], c['up'][1], c['up'][2], c['wob'], c['shed'], c['leafA'], c['fork'][0], c['fork'][1], np.radians(c['fork'][2]), int(c['fork'][3]) if len(c['fork']) > 3 else 1, c['stems'], c['stemr'], c['steml'], vs, d, w, c['nmax'], c['dorm'], c['tmin'], c['gap'], 900000)
    par = par.copy(); ok = ~dead; idx = np.cumsum(ok) - 1; P = P[ok]; par = par[ok]; par = np.where(par >= 0, idx[np.maximum(par, 0)], -1); return P, par, od[ok], born[ok]

@njit(cache=True)
def _main(par, rad, P):
    N = len(par); best = np.zeros(N); mn = np.full(N, -1, np.int64)
    for i in range(N):
        p = par[i]
        if p >= 0 and rad[i] > best[p]: best[p] = rad[i]; mn[p] = i
    return mn

@njit(cache=True)
def _smooth(P, par, mn, n):
    for _ in range(n):
        Q = P.copy()
        for i in range(len(P)):
            if par[i] >= 0 and mn[i] >= 0: Q[i] = .5 * P[i] + .25 * P[par[i]] + .25 * P[mn[i]]
        P = Q
    return P

def rdp(p, tol):
    """Keep the points a polyline needs. tol per point."""
    keep = np.zeros(len(p), bool); keep[[0, -1]] = True; st = [(0, len(p) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; l2 = d @ d; q = p[a + 1:b] - p[a]; t = np.clip((q @ d) / max(l2, 1e-12), 0, 1); e = np.linalg.norm(q - t[:, None] * d, axis=1) / tol[a + 1:b]; k = int(e.argmax())
        if e[k] > 1: k += a + 1; keep[k] = True; st += [(a, k), (k, b)]
    return np.nonzero(keep)[0]

def chains(par, mn, rad, rmin):
    heads = np.nonzero(((par < 0) | (mn[np.maximum(par, 0)] != np.arange(len(par)))) & (rad > rmin))[0]
    for h in heads:
        c = [h] if par[h] < 0 else [par[h], h]; i = mn[h]
        while i >= 0 and rad[i] > rmin: c.append(i); i = mn[i]
        if len(c) > 1: yield h, np.array(c)

class Mesh:
    def __init__(s): s.p = []; s.n = []; s.u = []; s.c = []; s.f = []; s.k = 0
    def add(s, p, n, u, c, f): s.p.append(p); s.n.append(n); s.u.append(u); s.c.append(c); s.f.append(f + s.k); s.k += len(p)
    def out(s): return [np.concatenate(x) for x in (s.p, s.n, s.u, s.c, s.f)] if s.p else [np.zeros((3, 3)), np.tile([0, 0, 1.], (3, 1)), np.zeros((3, 2)), np.zeros((3, 4)), np.array([[0, 1, 2]])]

def tubes(P, par, mn, rad, col, sp, rmin, sides, tolk, rng, dbh, minrow=0.):
    M = Mesh()
    for h, c in chains(par, mn, rad, rmin):
        root = par[h] < 0; r = rad[c].copy(); p = P[c].copy()
        if not root:                                # the joint: start inside the parent, swell into a collar
            rp = rad[c[0]]; r[0] = min(r[1] * 1.5, rp * .85); d0 = np.linalg.norm(p[1] - p[0])
            if rp > .02 and d0 > rp * 1.6 and r[1] > .012:   # extra ring just outside the parent's bark
                t = min(rp * 1.25 / d0, .8); p = np.insert(p, 1, p[0] + (p[1] - p[0]) * t, 0); r = np.insert(r, 1, min(r[1] * 1.22, rp * .8)); c = np.insert(c, 1, c[1])
        keep = rdp(p, np.maximum(r * tolk, .004)); 
        if root:
            z = p[:, 2]; keep = np.union1d(keep, [int(np.argmin(abs(z - q))) for q in (-.1, .08, .25, .5, .9, 1.6)] if tolk < .5 else [int(np.argmin(abs(z - q))) for q in (0, .35, 1.2)])
        elif len(p) > 2 and len(p) != len(P[c]) : keep = np.union1d(keep, [1])
        p = p[keep]; r = r[keep]; cc = c[keep]; big = r.max(); n = sides(big)
        t = nz(np.gradient(p, axis=0)); u = nz(np.cross(t[0], [.31, .92, .23])); rep = max(1, round(2 * np.pi * big * .75 / sp['tile'])); th = np.arange(n + 1) * 2 * np.pi / n; ph = rng.uniform(0, 6.28, 4); v = rng.uniform(0, 1); rows = []
        for k in range(len(p)):
            u = nz(u - t[k] * (u @ t[k])); w = np.cross(t[k], u); rr = np.full(n + 1, r[k])
            if root:
                fl = np.exp(-max(p[k][2], 0) / (dbh * .62)); rr = rr * (1 + fl * sp['flare'] * (1 + .55 * np.cos(5 * th + ph[0]) + .35 * np.cos(3 * th + ph[1])))
            if big > .08: rr = rr * (1 + .035 * np.cos(3 * th + ph[2] + v * 1.3) + .03 * np.cos(2 * th + ph[3] - v * .9))
            dv = np.outer(np.cos(th), u) + np.outer(np.sin(th), w); circ = max(2 * np.pi * r[k] / rep, .10)
            if k: v += np.linalg.norm(p[k] - p[k - 1]) / circ
            C = col[cc[k]]; rows.append((p[k] + dv * rr[:, None], dv, np.c_[th / (2 * np.pi) * rep, np.full(n + 1, v)], np.tile(np.r_[C[0], min(1, r[k] / .25), C[2], C[3]], (n + 1, 1))))
        q = np.arange(n); F = [np.r_[np.c_[a + q, a + q + 1, a + q + n + 1], np.c_[a + q + 1, a + q + n + 2, a + q + n + 1]] for a in range(0, (len(p) - 1) * (n + 1), n + 1)]
        M.add(*[np.concatenate(x) for x in zip(*rows)], np.concatenate(F))
    return M.out()

def ribbons(lines, first=0, rng=None):
    """lines: (points, radii, colour rows[, length of a sprig]). Two vertices per point; sorted thick to thin, sprigs last. uv = side, radius in mm (sprigs: minus half their length in cm); uv1 = along, column of the sprig / 8."""
    lines.sort(key=lambda l: (len(l) > 3, -l[1][0])); M = Mesh(); u1 = []
    for l in lines:
        p, r, c = l[:3]; n = len(p); t = nz(np.gradient(p, axis=0)); q = np.arange(n - 1)[:, None] * 2; rr = np.repeat(r * 1000, 2) if len(l) < 4 else np.full(2 * n, -l[3] * 50.)
        M.add(np.repeat(p, 2, 0), np.repeat(t, 2, 0), np.c_[np.tile([-1., 1.], n), rr], np.repeat(c, 2, 0), np.c_[q, q + 1, q + 2, q + 1, q + 3, q + 2].reshape(-1, 3)); u1.append(np.c_[np.repeat(np.linspace(0, 1, n), 2), np.full(2 * n, 0 if len(l) < 4 else (first + rng.integers(0, 4) + .5) / 8)])
    return M.out() + [np.concatenate(u1)]

def density(C, area, G_, pad=2.0):
    o = C.min(0) - pad; o[2] = max(o[2], -.2); dim = np.ceil((C.max(0) + pad * .5 - o) / G_).astype(int) + 1; D = np.zeros(dim[::-1], np.float32); i = ((C - o) / G_).astype(int); np.add.at(D, (i[:, 2], i[:, 1], i[:, 0]), area / G_ ** 3); return D, o

def sample(T, o, g, Q):
    i = np.clip(((Q - o) / g), 0, np.array(T.shape[2::-1]) - 1.001); a = i.astype(int); f = i - a; out = 0
    for z in (0, 1):
        for y in (0, 1):
            for x in (0, 1):
                w = (f[:, 0] if x else 1 - f[:, 0]) * (f[:, 1] if y else 1 - f[:, 1]) * (f[:, 2] if z else 1 - f[:, 2]); v = T[a[:, 2] + z, a[:, 1] + y, a[:, 0] + x]; out = out + (w[:, None] * v if v.ndim > 1 else w * v)
    return out

def hedge(c, rng):
    """One metre of clipped hedge: stems, and shoots to the faces. Everything wraps round at x = +-0.5, so that pieces join."""
    H, W = c['h'], c['r']; P = []; par = []; od = []
    for k in range(6):
        x = -.5 + (k + rng.uniform(.2, .8)) / 6; y = rng.normal(0, W * .3); P.append([x, y, -.1]); par.append(-1); od.append(0); j = len(P) - 1
        for z in np.arange(.08, H * .8, .09): P.append([P[-1][0] + rng.normal(0, .014), P[-1][1] + rng.normal(0, .014), z]); par.append(j if z < .1 else len(P) - 2); od.append(0)
    Q = np.array(P); n = int(c['cards'] * .5); f = rng.uniform(size=n); a = np.array([H, W * 2, H]); a = np.cumsum(a / a.sum()); side = np.searchsorted(a, f); x = rng.uniform(-.5, .5, n); wob = lambda x, z: .012 * np.sin(6.2832 * (x * 2 + z * 1.3)) + .010 * np.sin(6.2832 * (x * 3 - z * 2.1) + 1)
    z = np.where(side == 1, H, rng.uniform(.02, 1, n) ** .9 * H); y = np.where(side == 0, W, np.where(side == 2, -W, rng.uniform(-W, W, n))); d = np.where((side != 1)[:, None], np.stack([0 * y, np.sign(y), 0 * y], 1), np.array([0, 0, 1.])); T = np.stack([x, y, z], 1) + d * (wob(x, z + y)[:, None] - .10 - np.abs(rng.normal(0, .035, n))[:, None]); T[:, 2] = np.maximum(T[:, 2], .04)
    from scipy.spatial import cKDTree
    ii = cKDTree(Q).query(T - d * .1)[1]; P = list(map(list, Q)); N0 = len(P); nor = [np.zeros(3)] * N0
    for t, i, q in zip(T, ii, d): m = Q[i] * .35 + t * .65; P.append(list(m)); par.append(int(i)); od.append(1); nor.append(q); P.append(list(t)); par.append(len(P) - 2); od.append(1); nor.append(q)
    return np.array(P), np.array(par), np.array(od), np.array(nor)

def build(key, n, seed=None, name=None, lods=(0, 1)):
    t00 = time.time(); sp = SPECIES[key]; v = sp['v'][n - 1]; c = {**sp, **v}; seed = seed or v['seed']; rng = np.random.default_rng(zlib.crc32(f'{key}{n}{seed}'.encode())); H, Rr, base, dbh = c['h'], c['r'], c['base'], c['dbh']
    hed = c['form'] == 'hedge'; P, par, od, born = hedge(c, rng) if hed else skeleton(sp, v, rng, seed); N = len(P)
    kids = np.bincount(par[par >= 0], minlength=N); tips = kids == 0; r0 = c['r0']; ib = np.nonzero((od == 0))[0]; ib = ib[np.argmin(abs(P[ib, 2] - min(1.3, H * .2)))]; lo, hi = 1.05, 4.5
    for _ in range(40):                              # exponent of the pipe model that gives the measured trunk
        e = (lo + hi) / 2; rad = G.pipe(par, r0, e)
        if rad[ib] > dbh / 2: lo = e
        else: hi = e
    mn = _main(par, rad, P); P = _smooth(P, par, mn, 0 if hed else 3)
    if not hed and c['sag'] > 0 and 'con' not in c: P = G.sag(P, par, rad, c['tipkg'], c['sag'], c['saglim'], 0.)
    if c['skirt']:
        dead = (P[:, 2] < base * c['skirt'] + rng.normal(0, .12, N) * min(1, base)) & (od > 0) & (rad < max(.02, dbh * .12)); dead[tips & (P[:, 2] < base * c['skirt'])] = True
        for i in range(N): dead[i] |= par[i] >= 0 and dead[par[i]] and od[i] > 0
        ok = ~dead; idx = np.cumsum(ok) - 1; par = np.where(par[ok] >= 0, idx[np.maximum(par[ok], 0)], -1); P, od, rad = P[ok], od[ok], rad[ok]; N = len(P); mn = _main(par, rad, P); tips = np.bincount(par[par >= 0], minlength=N) == 0
    below = np.array([P[0] + [0, 0, -.6]]) if c['stems'] == 1 else None
    D = nz(P - P[np.maximum(par, 0)]); D[par < 0] = [0, 0, 1]
    # limb id and how far a point swings with its limb
    limb = np.zeros(N); run = np.zeros(N)
    lr = rng.uniform(.06, 1, N)
    for i in range(N):
        j = par[i]
        if j < 0: continue
        limb[i] = limb[j] if limb[j] > 0 else (0 if od[i] == 0 and rad[i] > .3 * dbh / 2 else lr[i])
        run[i] = 0 if limb[i] == 0 else run[j] + np.linalg.norm(P[i] - P[j])
    swing = np.clip(run / max(np.percentile(run, 99.5), .3), 0, 1) ** 1.3
    # leaf sprays on the young shoots
    FM = json.load(open(f"{TEX}{c['leaf']}.json")); F0, F1 = FM['0'], FM['1']; s = F0['diag'] * c['size']; seg = np.nonzero((par >= 0) & (rad < .009) & (P[:, 2] > min(.25, H * .04)))[0]; L = np.linalg.norm(P[seg] - P[par[seg]], axis=1)
    gs = max(H / 60, .15 if H > 3 else .05); A0, o0 = density(P[seg], L * .3, gs); T0, L0 = G.sky_light(A0, gs, .5, *G.sky_dirs()); q = sample(T0, o0, gs, P[seg])
    wt = np.where(tips[seg], c['tipw'], 1.) * np.where(od[seg] == 1, c['stemw'], 1.) * np.clip(q, .03, 1) ** .6 * np.clip(L / np.median(L), .3, 2); a0 = F0['cover'] * s * s * .5; want = min(c['cards'], int(c['lai'] * np.pi * Rr ** 2 / a0)); cs = np.cumsum(wt) / wt.sum() * want; m = np.diff(np.floor(np.r_[0, cs] + rng.uniform())).astype(int); I = np.repeat(seg, m); K = np.concatenate([np.arange(x) for x in m]) if len(m) else np.zeros(0, int); M = len(I)
    main = (K == 0) & tips[I]; d = D[I]; Lv = nz(sample(L0, o0, gs, P[I])); side = nz(np.cross(d, nz(Lv + rng.normal(0, .35, (M, 3))))) * rng.choice([-1, 1], M)[:, None]
    ang = np.where(main, rng.normal(0, .18, M), np.radians(c['atw']) * rng.uniform(.75, 1.35, M)); dr = np.zeros((M, 3)); dr[:, 2] = -c['droop']; dirn = nz(d * np.cos(ang)[:, None] + side * np.sin(ang)[:, None] + .16 * Lv + dr + rng.normal(0, .08, (M, 3)))
    up = nz(Lv * c['flat'] + np.array([0, 0, .55]) * c['flat'] + c['face'] * nz(P[I] * [1, 1, 0] + 1e-6) + (born[I] * 1.6 if hed else 0) + rng.normal(0, 1 - c['flat'] * .62, (M, 3))); nn = nz(up - dirn * (up * dirn).sum(1)[:, None]); ln = s * rng.uniform(.74, 1.18, M) * np.where(main, 1.05, .95); b = P[I] - D[I] * (rng.uniform(0, 1, M) * np.where(main, .25, 1.) * np.linalg.norm(P[I] - P[par[I]], axis=1))[:, None]
    var = rng.integers(0, 4, M); flip = rng.integers(0, 2, M); rnd = rng.uniform(size=M); C = b + dirn * (ln * .5)[:, None]
    # light in the finished crown
    g = max(H / 64, .12 if H > 3 else .045); area = ln ** 2 * .5 * F0['cover']; De, o = density(C, area, g); T, Lx = G.sky_light(De, g, .5, *G.sky_dirs()); vc = sample(T, o, g, C); nc = nz(nz(sample(Lx, o, g, C)) * .75 + .25 * nz(C - [0, 0, base + (H - base) * .45])); vn = sample(T, o, g, P)
    col = np.stack([vn, lr, limb, swing], 1)
    out = {}
    if 'bend' in c: pass
    for lod in lods:
        rmin = c['rtube'] if lod == 0 else min(.022, dbh * .3)
        P2, par2, mn2, rad2, col2 = P, par, mn, rad, col
        if below is not None: P2 = np.r_[P, below]; par2 = np.r_[par, -1]; par2[0] = N; mn2 = np.r_[mn, 0]; rad2 = np.r_[rad, rad[0]]; col2 = np.r_[col, col[:1]]
        bark = tubes(P2, par2, mn2, rad2, col2, c, rmin, (lambda r: int(np.clip(round(3.1 + 34 * r), 3, 18))) if lod == 0 else (lambda r: int(np.clip(round(2.6 + 14 * r), 3, 8))), c['btol'] if lod == 0 else 1.3, np.random.default_rng(7), dbh)
        # twigs: everything thinner than the tubes as ribbons. A twig stays only if the one it grows on stays, so nothing floats.
        lines = []; line_of = np.full(N, -1); th = np.nonzero((par >= 0) & (rad <= rmin) & ((mn[np.maximum(par, 0)] != np.arange(N)) | (rad[np.maximum(par, 0)] > rmin)))[0]
        for h in th:
            ch = [par[h], h]; i = mn[h]
            while i >= 0: ch.append(i); i = mn[i]
            ch = np.array(ch); line_of[ch[1:]] = len(lines); p = P[ch]; r = np.minimum(rad[ch], rad[h] * 1.1); k = rdp(p, np.maximum(r * 2.4, .020 if H > 3 else .008) if lod == 0 else np.full(len(p), .075 if H > 3 else .03)); cc = col[ch[k]].copy(); cc[:, 1] = lr[h]; lines.append((p[k], r[k] * np.where(np.arange(len(k)) == len(k) - 1, .7, 1), cc))
        ns = min(M, c['sprigs']) if lod == 0 else 0; room = (c['twt'] - 2 * ns) // 2 if lod == 0 else c['k1t']
        if lines:
            sg = np.array([len(l[1]) - 1 for l in lines]); r1 = np.array([l[1][0] for l in lines]); ar = np.array([np.linalg.norm(np.diff(l[0], axis=0), axis=1).sum() * l[1].mean() for l in lines]); up_ = np.array([line_of[par[h]] for h in th]); imp_ = np.log(r1 / r0 + .2) + rng.normal(0, .55, len(r1)); order = np.argsort(-r1); lo_, hi_ = -9., 9.
            for _ in range(26):
                cut = (lo_ + hi_) / 2; keep = imp_ > cut
                for i in order: keep[i] &= up_[i] < 0 or keep[up_[i]]
                if sg[keep].sum() > room: lo_ = cut
                else: hi_ = cut
            gain = min((ar.sum() / max(ar[keep].sum(), 1e-9)) ** .9, 5.) if lod == 1 else 1.                # fewer twigs, the same darkness
            if lod == 0:
                pl = line_of[I]; good = (pl < 0) | keep[np.maximum(pl, 0)]; wp = np.clip(vc, .05, 1) * good; pick = rng.choice(M, min(ns, int((wp > 0).sum())), replace=False, p=wp / wp.sum()) if ns else []
            lines = [(l[0], np.where(l[1] < .006, l[1] * gain, l[1] * min(gain, 1.25)), l[2]) for l, k in zip(lines, keep) if k]
            if lod == 0:
                for j in pick: L_ = ln[j] * c['sprig'] * rng.uniform(.75, 1.3); dv = nz(dirn[j] * .75 + D[I[j]] * .75 + np.array([0, 0, .22 - c['droop'] * .5])); lines.append((np.stack([b[j], b[j] + dv * L_]), np.array([r0 * .95, r0 * .55]), np.stack([np.r_[vc[j], rnd[j], limb[I[j]], swing[I[j]]]] * 2), L_))
        else: lines = [(np.stack([P[-1], P[-1] + .02]), np.array([.0004, .0002]), np.stack([col[-1]] * 2))]
        tw = ribbons(lines, 4 if c['opp'] else 0, rng)
        # sprays: a quad folded along the twig; level 1 gathers them into boughs
        if lod == 0: B, Dn, Nn, Ln, Va, Fl, Rn, Vc, Nc, Ii = b, dirn, nn, ln, var, flip, rnd, vc, nc, I
        else:
            s1 = F1['diag'] * c['size'] * c['s1']; tgt = int(np.clip(area.sum() / (F1['cover'] * s1 * s1 * .5) * 1.05, 260, c['k1'])); ce = (np.prod(C.max(0) - C.min(0)) / tgt) ** (1 / 3) * .62
            for _ in range(10):
                _, inv = np.unique(((C - o) / ce).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); ng = inv.max() + 1; ce *= (ng / tgt) ** .4
            ct = np.bincount(inv).astype(float); av = lambda a: np.stack([np.bincount(inv, a[:, i]) for i in range(a.shape[1])], 1) / ct[:, None]; cen = av(C); nm = nz(av(nc)); first = np.zeros(ng, int); first[inv] = np.arange(M)
            Nn = nz(nm + rng.normal(0, .55, (ng, 3))); Dn = nz(np.cross(Nn, rng.normal(size=(ng, 3)))); sc = np.clip((ct / ct.mean()) ** .5, .55, 1.25); Ln = s1 * sc * np.sqrt(area.sum() / (F1['cover'] * .5 * ((s1 * sc) ** 2).sum())); B = cen - Dn * Ln[:, None] * .5; Va = rng.integers(0, 4, ng); Fl = rng.integers(0, 2, ng); Rn = rng.uniform(size=ng); Vc = np.bincount(inv, vc) / ct; Nc = nm; Ii = I[first]
        mm = len(B); sd = np.cross(Nn, Dn); hw = Ln[:, None] * .5; f = Nn * Ln[:, None] * c['fold'] * .5 * (1 if lod == 0 else .8); X = np.stack([B, B + Dn * hw + sd * hw - f, B + Dn * hw - sd * hw - f, B + Dn * Ln[:, None]], 1).reshape(-1, 3)
        uv = np.repeat(np.array([[0, 0], [1, 0], [0, 1], [1, 1]], float)[None], mm, 0); uv[Fl == 1] = uv[Fl == 1][:, :, ::-1]; uv = uv * .5; uv[:, :, 0] += .5 * (Va % 2)[:, None]; uv[:, :, 1] += .5 * (Va // 2)[:, None]; q4 = np.arange(mm)[:, None] * 4
        cl = np.stack([Vc, Rn, limb[Ii], swing[Ii]], 1); lf = [X, np.repeat(Nc, 4, 0), uv.reshape(-1, 2), np.repeat(cl, 4, 0), np.c_[q4, q4 + 2, q4 + 1, q4 + 1, q4 + 2, q4 + 3].reshape(-1, 3), np.tile([[0, 0], [.6, 0], [.6, 1], [1, 0]], (mm, 1))]
        out[lod] = dict(bark=bark, twigs=tw, leaves=lf)
    rr = np.hypot(C[:, 0], C[:, 1]); name = name or f'{key}_{n}'; J = dict(file=name, form=c['form'], h=round(float(np.percentile(C[:, 2], 99.8) + s * .35), 2), r=round(float(np.percentile(rr, 95) + s * .3), 2), base=round(float(np.percentile(C[:, 2], 1.5)), 2), dbh=dbh, tris=[[len(out[l][k][4]) for k in ('bark', 'twigs', 'leaves')] for l in lods])
    for lod in lods: write(f'{RAW}/{name}.lod{lod}.glb', out[lod])
    tw = out[lods[0]]['twigs']; sp_ = tw[2][:, 1] < 0; tw[2][sp_, 1] = r0 * 2600.
    yup = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]; np.savez(f'{RAW}/{name}.npz', **{f'{k}_{q}': (yup(v[i]) if q in 'pn' else v[i]).astype(np.int32 if q == 'f' else np.float32) for k, v in out[lods[0]].items() for i, q in enumerate('pnucf') if i < len(v)})
    json.dump(J, open(f'{RAW}/{name}.json', 'w')); print(name, '%.0f s' % (time.time() - t00), 'cards', M, 'lai %.1f' % (area.sum() / np.pi / Rr ** 2), 'seed', seed, 'nodes', N, 'tips', int(tips.sum()), 'pipe %.2f' % e, 'h', J['h'], 'r', J['r'], 'base', J['base'], J['tris'], flush=True)

def write(fn, parts):
    """Raw glTF: positions in millimetres (node scale .001), UV times 512, colours and normals in bytes."""
    buf = bytearray(); views = []; acc = []; meshes = []; nodes = []
    def put(a, ct, ty, norm=False, stride=None, tgt=34962, mm=False):
        b = a.tobytes(); v = dict(buffer=0, byteOffset=len(buf), byteLength=len(b), target=tgt)
        if stride: v['byteStride'] = stride
        views.append(v); buf.extend(b + b'\0' * (-len(b) % 4)); d = dict(bufferView=len(views) - 1, componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty)
        if norm: d['normalized'] = True
        if mm: d['min'] = a[:, :3].min(0).tolist(); d['max'] = a[:, :3].max(0).tolist()
        acc.append(d); return len(acc) - 1
    yup = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]]
    for name, part in parts.items():
        p, n, u, c, f = part[:5]; u1 = part[5] if len(part) > 5 else None
        if not len(f): continue
        at = dict(POSITION=put(np.c_[np.round(yup(p) * 1000), np.zeros(len(p))].astype('<i2'), 5122, 'VEC3', stride=8, mm=True), NORMAL=put(np.c_[np.round(yup(n) * 127), np.zeros(len(p))].astype('i1'), 5120, 'VEC3', True, 4), TEXCOORD_0=put(np.round(np.clip(u, -63, 63) * 512).astype('<i2'), 5122, 'VEC2', stride=4), COLOR_0=put(np.clip(np.round(c * 255), 0, 255).astype('u1'), 5121, 'VEC4', True, 4))
        if u1 is not None: at['TEXCOORD_1'] = put(np.c_[np.round(u1 * 255), np.zeros((len(p), 2))].astype('u1'), 5121, 'VEC2', True, 4)
        big = len(p) > 65535; ix = put(f.ravel().astype('<u4' if big else '<u2'), 5125 if big else 5123, 'SCALAR', tgt=34963); meshes.append(dict(name=name, primitives=[dict(attributes=at, indices=ix)])); nodes.append(dict(name=name, mesh=len(meshes) - 1, scale=[.001] * 3))
    j = dict(asset=dict(version='2.0', generator='far-above trees'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    b = json.dumps(j, separators=(',', ':')).encode(); b += b' ' * (-len(b) % 4); open(fn, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(b) + len(buf)) + struct.pack('<I4s', len(b), b'JSON') + b + struct.pack('<I4s', len(buf), b'BIN\0') + bytes(buf))
if __name__ == '__main__': build(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else None, sys.argv[4] if len(sys.argv) > 4 else None)
