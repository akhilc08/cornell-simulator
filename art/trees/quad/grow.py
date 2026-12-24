"""One real tree: measured limbs (limbs.py) + growth into the crown that the lidar saw + annual shoots down to 3 mm.
usage: grow.py <id> <species> [seed]     reads ev/<id>_limbs.npz, writes sk/<id>.npz: P (metres from the foot of the trunk, z up), par, rad, od, kind"""
import numpy as np, os, sys, time, json
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import buds
EV = os.path.expanduser('~/scratch/quadtrees/ev'); SK = os.path.expanduser('~/scratch/quadtrees/sk'); os.makedirs(SK, exist_ok=True)
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

@njit(cache=True)
def sums(par, w):
    s = w.copy()
    for i in range(len(par) - 1, -1, -1):
        if par[i] >= 0: s[par[i]] += s[i]
    return s
@njit(cache=True)
def main_child(par, w):
    N = len(par); best = np.zeros(N); mn = np.full(N, -1, np.int64)
    for i in range(N):
        p = par[i]
        if p >= 0 and w[i] > best[p]: best[p] = w[i]; mn[p] = i
    return mn
@njit(cache=True)
def smooth(P, par, mn, n, fix):
    for _ in range(n):
        Q = P.copy()
        for i in range(len(P)):
            if par[i] >= 0 and mn[i] >= 0 and not fix[i]: Q[i] = .5 * P[i] + .25 * P[par[i]] + .25 * P[mn[i]]
            elif par[i] >= 0 and mn[i] < 0: Q[i] = .8 * P[i] + .2 * (2 * P[par[i]] - (P[par[par[i]]] if par[par[i]] >= 0 else P[par[i]]))
        P = Q
    return P
@njit(cache=True)
def _line(p, tol, keep):
    n = len(p); keep[0] = True; keep[n - 1] = True; st = np.zeros((n + 4, 2), np.int64); st[0, 0] = 0; st[0, 1] = n - 1; k = 1
    while k:
        k -= 1; a, b = st[k]
        if b - a < 2: continue
        d0 = p[b, 0] - p[a, 0]; d1 = p[b, 1] - p[a, 1]; d2 = p[b, 2] - p[a, 2]; l2 = d0 * d0 + d1 * d1 + d2 * d2 + 1e-12; best = 1.; bi = -1
        for i in range(a + 1, b):
            q0 = p[i, 0] - p[a, 0]; q1 = p[i, 1] - p[a, 1]; q2 = p[i, 2] - p[a, 2]; t = min(max((q0 * d0 + q1 * d1 + q2 * d2) / l2, 0.), 1.); e = np.sqrt((q0 - t * d0) ** 2 + (q1 - t * d1) ** 2 + (q2 - t * d2) ** 2) / tol[i]
            if e > best: best = e; bi = i
        if bi >= 0: keep[bi] = True; st[k, 0] = a; st[k, 1] = bi; k += 1; st[k, 0] = bi; st[k, 1] = b; k += 1
def straighten(P, par, mn, tol, soft=2):
    """every branch becomes a few straight runs with corners, as in an oak; children move with the spot they stand on. tol: metres per point"""
    N = len(P); Q = P.copy(); heads = [i for i in range(N) if par[i] < 0 or mn[par[i]] != i]
    for h in heads:                                    # parents come first, so a chain starts where its parent has already moved to
        c = [h]; i = mn[h]
        while i >= 0: c.append(i); i = mn[i]
        c = np.array(c); j = par[h]; X = P[c]; X = np.r_[P[j][None], X] if j >= 0 else X; t = np.r_[tol[c[0]], tol[c]] if j >= 0 else tol[c]
        if len(X) > 2:
            k = np.zeros(len(X), bool); _line(X, t, k); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; q = np.nonzero(k)[0]; X = np.stack([np.interp(s, s[q], X[q, a]) for a in range(3)], 1)
        d = (Q[j] - P[j]) if j >= 0 else np.zeros(3); f = np.linspace(1, 0, len(X))[:, None] ** 2; X = X + d * f; Q[c] = X[1:] if j >= 0 else X
    return smooth(Q, par, mn, soft, np.zeros(N, bool))
def straight_stem(P, par, mn, top):
    """the stem runs straight from its foot to where it divides, with a trace of sweep; limbs follow the spot they stand on and are back in place two metres out"""
    c = [int(np.nonzero(par < 0)[0][0])]
    while mn[c[-1]] >= 0 and P[mn[c[-1]], 2] < max(top, 1.5): c.append(int(mn[c[-1]]))
    if len(c) < 4: return P
    c = np.array(c); a = np.array([0, 0, min(P[c[0], 2], .3)]); b = P[c[-1]]; Q = P.copy(); t = np.clip((P[c, 2] - a[2]) / max(b[2] - a[2], .1), 0, 1)[:, None]; L = a + (b - a) * t; L[:, :2] = L[:, :2] * .9 + .1 * (P[c, :2] * t + L[:, :2] * (1 - t)); Q[c] = L; D = np.zeros_like(P); D[c] = Q[c] - P[c]; on = np.zeros(len(P), bool); on[c] = True; far = np.zeros(len(P))
    for i in range(len(P)):
        j = par[i]
        if j >= 0 and not on[i]: far[i] = far[j] + np.linalg.norm(P[i] - P[j]); D[i] = D[j] * max(0, 1 - np.linalg.norm(P[i] - P[j]) / max(2.2 - far[j], .3)); Q[i] = P[i] + D[i]
    return Q
def order(P, par, *more):
    """parents first"""
    N = len(par); d = np.zeros(N, int)
    for _ in range(N):
        q = par >= 0; n = np.where(q, d[np.maximum(par, 0)] + 1, 0)
        if (n == d).all(): break
        d = n
    o = np.argsort(d, kind='stable'); inv = np.empty(N, int); inv[o] = np.arange(N); p = par[o]; return (P[o], np.where(p >= 0, inv[np.maximum(p, 0)], -1), *[m[o] for m in more])
def keep(mask, P, par, *more): idx = np.cumsum(mask) - 1; p = par[mask]; return (P[mask], np.where(p >= 0, idx[np.maximum(p, 0)], -1), *[m[mask] for m in more])

def resample(P, par, w, ds):
    """chains cut to even steps of ds, forks kept"""
    mn = main_child(par, w); N = len(par); nid = np.full(N, -1, int); Q = []; pr = []; ww = []
    heads = [i for i in range(N) if par[i] < 0 or mn[par[i]] != i]
    for h in heads:
        c = [h]; i = mn[h]
        while i >= 0: c.append(i); i = mn[i]
        c = np.array(c); start = par[h]; pts = P[np.r_[[start] if start >= 0 else [], c].astype(int)]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; n = max(1, int(round(l[-1] / ds))); s = np.linspace(0, l[-1], n + 1); R = np.stack([np.interp(s, l, pts[:, k]) for k in range(3)], 1); wl = np.interp(s, l, w[np.r_[[h] if start >= 0 else [], c].astype(int)])
        ids = []; last = nid[start] if start >= 0 else -1
        for k in range(0 if start < 0 else 1, n + 1): Q.append(R[k]); pr.append(last); ww.append(wl[k]); last = len(Q) - 1; ids.append(last)
        a = l[(0 if start < 0 else 1):]; kk = np.clip(np.round(a / max(l[-1], 1e-6) * n).astype(int) - (0 if start < 0 else 1), 0, len(ids) - 1); nid[c] = np.array(ids)[kk]
    return np.array(Q), np.array(pr), np.array(ww)

@njit(cache=True, fastmath=True)
def colonise(P0, par0, D0, A, ds, di, dk, inertia, trop, wob, maxn, seed, free):
    """space colonisation: the crown's points pull the nearest branch towards them until one has come near. free[i]: node may sprout"""
    np.random.seed(seed); n0 = len(P0); P = np.zeros((maxn, 3)); P[:n0] = P0; par = np.full(maxn, -1, np.int64); par[:n0] = par0; D = np.zeros((maxn, 3)); D[:n0] = D0; nch = np.zeros(maxn, np.int64); n = n0; fr = np.ones(maxn, np.bool_); fr[:n0] = free
    for i in range(n0):
        if par[i] >= 0: nch[par[i]] += 1
    m = len(A); near = np.full(m, -1, np.int64); nd = np.full(m, 1e9); alive = np.ones(m, np.bool_)
    for a in range(m):
        for i in range(n0):
            if not fr[i]: continue
            d = (A[a, 0] - P[i, 0]) ** 2 + (A[a, 1] - P[i, 1]) ** 2 + (A[a, 2] - P[i, 2]) ** 2
            if d < nd[a]: nd[a] = d; near[a] = i
        if nd[a] < dk * dk: alive[a] = False
    V = np.zeros((maxn, 3)); cnt = np.zeros(maxn, np.int64)
    for it in range(400):
        V[:n] = 0; cnt[:n] = 0; any_ = False
        for a in range(m):
            if not alive[a] or nd[a] > di * di: continue
            i = near[a]; dx = A[a, 0] - P[i, 0]; dy = A[a, 1] - P[i, 1]; dz = A[a, 2] - P[i, 2]; l = 1 / np.sqrt(dx * dx + dy * dy + dz * dz + 1e-9); V[i, 0] += dx * l; V[i, 1] += dy * l; V[i, 2] += dz * l; cnt[i] += 1; any_ = True
        if not any_ or n > maxn - 4000: break
        n1 = n
        for i in range(n1):
            if cnt[i] == 0: continue
            if nch[i] >= 3: fr[i] = False; continue
            k = 1. / np.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2 + 1e-9); it_ = inertia if nch[i] == 0 else inertia * .55
            dx = V[i, 0] * k + it_ * D[i, 0] + wob * np.random.normal(); dy = V[i, 1] * k + it_ * D[i, 1] + wob * np.random.normal(); dz = V[i, 2] * k + it_ * D[i, 2] + trop + wob * np.random.normal(); l = 1 / np.sqrt(dx * dx + dy * dy + dz * dz + 1e-9); dx *= l; dy *= l; dz *= l
            P[n, 0] = P[i, 0] + dx * ds; P[n, 1] = P[i, 1] + dy * ds; P[n, 2] = P[i, 2] + dz * ds; D[n, 0] = dx; D[n, 1] = dy; D[n, 2] = dz; par[n] = i; nch[i] += 1; n += 1
            if n >= maxn - 2: break
        if n == n1: break
        for a in range(m):
            if not alive[a]: continue
            if not fr[near[a]]: nd[a] = 1e9; 
            for i in range(n1, n):
                d = (A[a, 0] - P[i, 0]) ** 2 + (A[a, 1] - P[i, 1]) ** 2 + (A[a, 2] - P[i, 2]) ** 2
                if d < nd[a]: nd[a] = d; near[a] = i
            if nd[a] >= 1e9:
                for i in range(n):
                    if fr[i]:
                        d = (A[a, 0] - P[i, 0]) ** 2 + (A[a, 1] - P[i, 1]) ** 2 + (A[a, 2] - P[i, 2]) ** 2
                        if d < nd[a]: nd[a] = d; near[a] = i
            if nd[a] < dk * dk: alive[a] = False
    return P[:n], par[:n], D[:n], alive

# habit: il length of an internode, ang angle of side shoots and its spread, rp how far a bud sees, cone half angle, rho free space round wood, K years, alpha vigour, lam share kept by the leader,
# xi pull of free space, up and out tropisms, wob crookedness, nmax internodes a year, acro chance that a bud in the middle of a shoot opens, mk free points per m3
BASE = dict(ds=.20, il=.13, ang=(44, 9), opp=0, rp=.75, cone=52, tip=34, rho=.185, K=13, alpha=2.1, lam=.52, xi=.13, up=.075, out=.12, wob=.04, nmax=4, vmin=.55, acro=.32, mk=48, r0=.0015, spread=.95, K1=16, il1=.33, rp1=1.7, rho1=.34, wob1=.028, xi1=.10, up1=.07, out1=.17, ang1=(41, 8), K2=6, wmin=4., tol=.12)
HABIT = dict(red_oak=dict(), white_oak=dict(wob=.085, ang=(52, 11), up=.04, tol=.15), pin_oak=dict(il=.11, ang=(55, 9), up=.0), elm=dict(up=.02, il=.12, ang=(38, 9), wob=.06), sugar_maple=dict(opp=1, il=.14, ang=(40, 7), up=.06, acro=.2), linden=dict(il=.11, wob=.06, up=.04))

def floor_of(pts, base, H):
    """height of the lowest foliage by direction (36 sectors), never under the measured base of the whole tree by more than a little, and only where several returns agree"""
    az = np.arctan2(pts[:, 1], pts[:, 0]); r = np.hypot(pts[:, 0], pts[:, 1]); f = np.full(36, base)
    for k in range(36):
        d = np.abs((az - (k + .5) * np.pi / 18 + np.pi) % (2 * np.pi) - np.pi); q = pts[(d < .45) & (r > 2.2), 2]
        if len(q) > 12: f[k] = np.clip(np.sort(q)[max(3, int(.05 * len(q)))], base - 1.2, base + .3 * H)
    f = np.r_[f, f, f]; f = np.convolve(f, np.ones(5) / 5, 'same')[36:72]; return f

def crown_points(pts, H, R, rng, mk, spread, fl):
    """free points of the crown: denser where the lidar had returns. The laser came from above, so what lies under other crown was seen less and is lifted."""
    from scipy import ndimage as ndi
    g = .5; lo = pts.min(0) - 2.5; dim = np.ceil((pts.max(0) + 2.5 - lo) / g).astype(int) + 1; V = np.zeros(dim); i = ((pts - lo) / g).astype(int); np.add.at(V, tuple(i.T), 1.)
    above = np.cumsum(V[:, :, ::-1], 2)[:, :, ::-1] - V; w = V * np.exp(np.minimum(.12 * ndi.gaussian_filter(above, (1.2, 1.2, 0)), 1.6)); F = ndi.gaussian_filter(w, spread / g); occ = F[V > 0]; hit = F > np.percentile(occ, 25) * .30; hit = ndi.binary_opening(hit, iterations=1); p = np.where(hit, np.clip(F / np.percentile(occ, 55), .12, 1.) ** .35, 0)
    c = np.stack(np.meshgrid(*[np.arange(d) for d in dim], indexing='ij'), -1) * g + lo + g / 2; rr = np.hypot(c[..., 0], c[..., 1]); depth = ndi.distance_transform_edt(hit) * g; az = (np.degrees(np.arctan2(c[..., 1], c[..., 0])) // 10).astype(int) % 36
    p *= np.clip(1.25 - depth / 5.5, .22, 1) * np.clip((rr - .6) / 2.2, .03, 1) * (c[..., 2] > fl[az])         # the core of the crown is bare, and nothing hangs below the measured foliage
    n = rng.poisson(p * mk * g ** 3); q = np.repeat(np.argwhere(n > 0), n[n > 0], 0); return lo + (q + rng.uniform(size=(len(q), 3))) * g, float((p > 0).sum() * g ** 3)

def main():
    t0 = time.time(); name, key = sys.argv[1:3]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1; over = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}; rng = np.random.default_rng(seed); c = {**BASE, **HABIT.get(key, {}), **over}; z = np.load(f'{EV}/{name}_limbs.npz'); foot = np.r_[z['T'], z['z0']]; P, par, w, s = z['P'] - foot, z['par'], z['w'].astype(float), z['s']; H, R, dbh = float(z['h']), float(z['r']), float(z['dbh']) / 100 / (float(z['stems']) ** .62 if 'stems' in z else 1.); pts = z['pts'] - foot; base = float(over.get('base', z['base'] if 'base' in z else H * .3))
    fl = floor_of(pts, base, H); far = np.hypot(pts[:, 0], pts[:, 1]) > 2.2; sec = (np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) // 10).astype(int) % 36; pts = pts[~far | (pts[:, 2] > fl[sec] - .3)]; print(name, 'base %.1f m' % base, 'floor by direction', fl[::3].round(1))
    # ---- the limbs: weak ends off, voxel steps smoothed away
    P, par, w, s = order(P, par, w, s); ok = w >= c['wmin']
    for i in range(len(P)):
        if par[i] >= 0 and not ok[par[i]]: ok[i] = False
    P, par, w, s = keep(ok, P, par, w, s); mn = main_child(par, w); bad = np.zeros(len(P), bool)
    for h_ in np.nonzero((par >= 0) & (mn[np.maximum(par, 0)] != np.arange(len(P))) & (w < 400))[0]:
        q = [par[h_], h_]; i = mn[h_]
        while i >= 0: q.append(i); i = mn[i]
        X = P[q]; l = np.linalg.norm(np.diff(X, axis=0), axis=1).sum(); ch = np.linalg.norm(X[-1] - X[0]); fall = X[0, 2] - X[-1, 2]
        if (l > 1.4 * ch and w[h_] < 40) or (fall > .35 * ch and (w[h_] < 25 or fall > 1.)) or (w[h_] < 14 and s[q[1:]].mean() < .30): bad[h_] = True
    for i in range(len(P)):
        if par[i] >= 0 and bad[par[i]]: bad[i] = True
    P, par, w, s = keep(~bad, P, par, w, s); mn = main_child(par, w); P = smooth(P, par, mn, 16, np.zeros(len(P), bool)); cut = np.zeros(len(P), bool)
    # nothing curls back: a branch ends at its farthest point from where it began, and the last hand's breadths, which wander from one lidar return to the next, are left to growth
    for h_ in np.nonzero((par < 0) | (mn[np.maximum(par, 0)] != np.arange(len(P))))[0]:
        q = [h_]; i = mn[h_]
        while i >= 0: q.append(i); i = mn[i]
        q = np.array(q); d = np.linalg.norm(P[q] - P[q[0]], axis=1); e = int(d.argmax()); thin = np.nonzero(w[q] < 9)[0]; e = min(e, max(len(q) - 1 - 6, len(q) * 2 // 3) if len(thin) > 6 else e)
        if e < len(q) - 1: cut[q[e + 1]] = True
    for i in range(len(P)):
        if par[i] >= 0 and cut[par[i]]: cut[i] = True
    P, par, w, s = keep(~cut, P, par, w, s); mn = main_child(par, w); P, par, w = resample(P, par, w, c['ds']); P, par, w = order(P, par, w); mn = main_child(par, w); P = straighten(P, par, mn, c['tol'] * np.clip(.6 + .4 * (w / 40) ** .55, .6, 3.6)); P = straight_stem(P, par, main_child(par, w), float(z['axis'][-1][2] - foot[2])); n0 = len(P)
    # ---- scaffold: branches a metre apart through the whole crown that was measured
    A1, vol = crown_points(pts, H, R, rng, 13., 1.0, fl); opn = np.where(w < 60, 2, np.where(w < 200, 1, (rng.uniform(size=n0) < .35).astype(int))); opn[P[:, 2] < base * .72] = 0
    P, par, b1, od, al = buds.grow(P, par, opn, A1, seed, c['K1'], c['il1'], np.radians(c['ang1'][0]), np.radians(c['ang1'][1]), 0, c['rp1'], np.cos(np.radians(56)), np.cos(np.radians(c['tip'])), c['rho1'], 1.6, .54, c['xi1'], c['up1'], c['wob1'], 3, .45, .45, base - .4, 0., 0., H * .30, c['out1'], 120000, w); print('scaffold nodes', len(P) - n0, 'per year', np.bincount(b1)[1:], 'free points left %.2f' % al.mean(), flush=True)
    P, par, b1 = order(P, par, b1); q = sums(par, (np.bincount(par[par >= 0], minlength=len(P)) == 0).astype(float)); P, par, q, b1 = [np.asarray(v) for v in (P, par, q, b1)]; P1 = P; P, par, q = resample(P, par, q, c['ds']); P, par, q = order(P, par, q); mn = main_child(par, q); P = straighten(P, par, mn, np.full(len(P), c['tol'] * .7)); n1 = len(P)
    # ---- the last years: fine shoots on everything thin
    A, vol = crown_points(pts, H, R, rng, c['mk'], c['spread'], fl); opn = np.where(q < 14, 2, np.where(q < 50, 1, (rng.uniform(size=n1) < .22).astype(int))); opn[P[:, 2] < base * .72] = 0
    P, par, born, od, alive = buds.grow(P, par, opn, A, seed + 1, c['K2'], c['il'], np.radians(c['ang'][0]), np.radians(c['ang'][1]), c['opp'], c['rp'], np.cos(np.radians(c['cone'])), np.cos(np.radians(c['tip'])), c['rho'], c['alpha'], c['lam'], c['xi'], c['up'], c['wob'], c['nmax'], c['vmin'], c['acro'], base - .6, 0., 0., H * .30, c['out'], 260000, q); kind = np.where(born > 0, 2, 0)
    print('crown volume %.0f m3' % vol, 'free points', len(A), 'left', int(alive.sum()), 'nodes', len(P), 'per year', np.bincount(born), '%.1f s' % (time.time() - t0), flush=True)
    P, par, kind, born = order(P, par, kind, born)
    # limb ends that carry nothing at all are cut back, so no bare poles stick out under the crown
    kids = np.bincount(par[par >= 0], minlength=len(P)); tip = kids == 0; q = sums(par, (tip & (kind == 2)).astype(float)); ok = (q > 0) | (kind == 2); P, par, kind, born = keep(ok, P, par, kind, born)
    # ---- radii: wood of a branch = wood of what it carries; exponent so that the trunk has the diameter that was taped
    kids = np.bincount(par[par >= 0], minlength=len(P)); tips = kids == 0; bh = np.argmin(np.where(kind == 0, abs(P[:, 2] - 1.35) + 3 * np.hypot(P[:, 0], P[:, 1]), 99)); lo_, hi_ = 1.2, 3.5
    for _ in range(40):
        e = (lo_ + hi_) / 2; a = sums(par, np.where(tips, c['r0'] ** e, (.35 * c['r0']) ** e)); r_ = a ** (1 / e)
        if r_[bh] > dbh / 2: lo_ = e
        else: hi_ = e
    rad = r_; od = np.zeros(len(P), int); mn = main_child(par, rad)
    for i in range(len(P)):
        if par[i] >= 0: od[i] = od[par[i]] + (mn[par[i]] != i)
    L = np.where(par >= 0, np.linalg.norm(P - P[np.maximum(par, 0)], axis=1), 0); np.savez_compressed(f'{SK}/{name}.npz', P=P.astype(np.float32), par=par.astype(np.int32), rad=rad.astype(np.float32), od=od.astype(np.int16), kind=kind.astype(np.int8), born=born, foot=foot, h=H, r=R, dbh=dbh, key=key, pts=pts, base=base, floor=fl)
    far = np.hypot(P[:, 0], P[:, 1]) > 2.5; print(name, key, 'nodes', len(P), 'tips', int(tips.sum()), 'pipe %.2f' % e, 'wood length %.0f m' % L.sum(), 'top %.1f' % P[:, 2].max(), 'reach %.1f' % np.percentile(np.hypot(P[:, 0], P[:, 1]), 99.5), 'lowest twigs 2.5 m or more from the trunk: %.1f' % (np.percentile(P[far & tips, 2], .5) if (far & tips).any() else -1), 'orders', np.bincount(od), '%.1f s' % (time.time() - t0), flush=True)
if __name__ == '__main__': main()
