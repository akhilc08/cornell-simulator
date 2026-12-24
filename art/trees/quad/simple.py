"""Limbs for trees that the photographs hardly show: a stem (or several), leaders into the crown that the lidar saw. Same output as limbs.py.
usage: simple.py <id>"""
import numpy as np, os, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from quad import trees, S
EV = S + 'ev/'
def crown(t, rng, X):
    """lidar returns of this tree, or points of an ellipsoid when it was planted after the flight or is too small"""
    d = np.hypot(X[:, 0] - t['fx'], X[:, 1] - t['fy']); hh = X[:, 2] - t['z']; c = X[(d < t['r'] * 1.15) & (hh > max(1.1, .75 * t['base'])) & (hh < t['h'] * 1.05) & (X[:, 6] != 2)][:, :3]
    if len(c): # neighbours keep theirs
        o = np.full(len(c), 9.)
        for q in T:
            if q['id'] != t['id'] and np.hypot(q['fx'] - t['fx'], q['fy'] - t['fy']) < t['r'] + q['r'] + 2: o = np.minimum(o, np.hypot(c[:, 0] - q['fx'], c[:, 1] - q['fy']) / max(q['r'], .7) + 3. * np.maximum(c[:, 2] - t['z'] - q['h'] * 1.05, 0))
        c = c[np.hypot(c[:, 0] - t['fx'], c[:, 1] - t['fy']) / t['r'] < o]
    n = int(np.clip(9 * t['r'] ** 2 * 1.6, 60, 500))
    if len(c) < .35 * n or t['fill']:
        k = max(n - len(c), 380 if t['fill'] else 0); u = rng.normal(size=(k, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; u *= rng.uniform(.35, 1, k)[:, None] ** .5; tall = t['kind'] in ('arborvitae', 'larch', 'white_pine', 'scots_pine'); mid = (t['base'] + t['h']) / 2; half = (t['h'] - t['base']) / 2; e = np.c_[u[:, 0] * t['r'], u[:, 1] * t['r'], mid + u[:, 2] * half]; w = np.clip((t['h'] - e[:, 2]) / (t['h'] - t['base']), .05, 1) ** (.8 if tall else .28); e[:, :2] *= w[:, None]; c = np.r_[c, e + [t['fx'], t['fy'], t['z']]]
    return c
def limbs(t, X):
    rng = np.random.default_rng(zlib.crc32(t['id'].encode())); c = crown(t, rng, X); foot = np.array([t['fx'], t['fy'], t['z']]); q = c - foot; H, R, B = t['h'], t['r'], t['base']; multi = 'ultistem' in t['note'] or 'stems' in t['note'] or t['kind'] in ('magnolia',) or (t['kind'] == 'small' and zlib.crc32(t['id'].encode()) % 3 == 0); P = []; par = []; w = []; ds = .2
    def go(p, d, L, to, j, wt, bend=.12):
        n = max(2, int(L / ds))
        for k in range(n):
            g = to - p; g = g / max(np.linalg.norm(g), 1e-6); d = d + bend * g + rng.normal(0, .035, 3); d /= np.linalg.norm(d); p = p + d * ds; P.append(p); par.append(j); w.append(wt * (1 - .6 * k / n)); j = len(P) - 1
            if np.linalg.norm(to - p) < .4: break
        return p, d, j
    lead = t['kind'] in ('pin_oak', 'ginkgo', 'sweetgum', 'larch', 'white_pine', 'scots_pine', 'arborvitae', 'linden', 'katsura', 'hickory'); top = q[np.argsort(q[:, 2])[-max(3, len(q) // 20):]].mean(0)
    P.append(np.zeros(3)); par.append(-1); w.append(999.); starts = []
    stems = 1
    if multi:
        m = int(rng.integers(3, 6)); stems = m; a0 = rng.uniform(0, 6.28)
        for k in range(m): a = a0 + 6.28 * k / m + rng.normal(0, .25); d = np.array([np.cos(a) * .5, np.sin(a) * .5, 1.]); d /= np.linalg.norm(d); s = q[np.argmax((q / np.linalg.norm(q, axis=1)[:, None]) @ d - .02 * np.abs(q[:, 2] - .75 * H))]; go(np.array([np.cos(a), np.sin(a), 0]) * .06, d, np.linalg.norm(s) * .8, s, 0, 200.)
    else:
        fork = t['stem'] or np.clip(B * rng.uniform(.62, .85), .7, H * .45); p = np.zeros(3); d = np.array([top[0] * .3 / H, top[1] * .3 / H, 1.]); d /= np.linalg.norm(d); hs = H * .86 if lead else fork + (H - fork) * rng.uniform(.25, .5); p, d, j = go(p, d, hs, top if lead else np.array([top[0] * .6, top[1] * .6, H]), 0, 600., .05); z = np.array(P)[:, 2]; m = int(np.clip(R * (2.6 if lead else 1.5), 4, 16)); a = rng.uniform(0, 6.28)
        for k in range(m): # limbs in turn round the stem, lower ones flatter
            f = (k + rng.uniform(.1, .9)) / m; zb = fork * .9 + (min(hs, H * .8) - fork * .9) * f ** (.9 if lead else .7); a += 2.4 + rng.normal(0, .3); i = int(np.argmin(abs(z - zb))); el = np.radians((22 if t['kind'] == 'pin_oak' else 34) + 38 * f + rng.normal(0, 5)); d = np.array([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)]); v = q - P[i]; l = np.linalg.norm(v, axis=1); s = q[np.argmax((v / l[:, None]) @ d - .04 * abs(l - R * .8))]; go(P[i].copy(), d, np.linalg.norm(s - P[i]) * .85, s, i, 120.)
    np.savez_compressed(f"{EV}{t['id']}_limbs.npz", P=np.array(P) + foot, par=np.array(par), w=np.array(w), s=np.ones(len(P)), T=foot[:2], axis=np.array(P)[:3] + foot, pts=c, z0=t['z'], h=H, r=R, dbh=t['girth'], base=B, stems=stems); print(t['id'], t['kind'], 'simple', 'returns', len(c), 'nodes', len(P), 'multi' if multi else '')
T = trees()
if __name__ == '__main__':
    X = np.load(S + 'lidar.npz')['X']; by = {t['id']: t for t in T}
    for i in sys.argv[1:]: limbs(by[i], X)
