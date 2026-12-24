"""Trunk width at breast height in the 2010 photographs, against the inventory. usage: girth.py    writes ~/scratch/quadtrees/girth.json {id: [cm in 2010, spread, photographs]}"""
import numpy as np, os, sys, json, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from views import Views; from quad import trees, S
from concurrent.futures import ProcessPoolExecutor
V = Views()
def one(t):
    f = f"{S}ev/{t['id']}_limbs.npz"; x, y = np.load(f)['T'] if os.path.exists(f) else (t['fx'], t['fy']); d = t['dbh'] / 100; W = []
    for i in V.ids:
        if V.session(i) in ('aug', 'apr'): continue
        dist = np.hypot(*(V.C[i][:2] - [x, y])); ppm = V.f(i) / max(dist, 1)
        if dist > 50 or dist < 4 or ppm * d < 11: continue
        uv, z = V.project(i, np.array([[x, y, t['z'] + h] for h in (1.1, 1.3, 1.5, 1.7)])); w, h = V.wh[i]; r = 2.1 * d * ppm / 2 + .5 * ppm
        if (z < 1).any() or uv[:, 0].min() < r + 3 or uv[:, 0].max() > w - r - 3 or uv[:, 1].min() < 5 or uv[:, 1].max() > h - 5 or V.blocked(i, [x, y]): continue
        im = V.image(i).astype(np.float32); n = int(r); o = np.arange(-n, n + 1); P = np.mean([im[int(v), np.clip((u + o).astype(int), 0, w - 1)] for u, v in uv], 0); P = cv2.GaussianBlur(P[None], (0, 0), max(.8, .012 * ppm))[0]; g = np.linalg.norm(np.gradient(P, axis=0), axis=1); g /= g.mean() + 1e-6; best = (-9, 0)
        for wd in np.arange(.65, 1.9, .03) * d * ppm:
            for c in np.arange(-.45, .46, .05) * ppm:
                a, b = n + c - wd / 2, n + c + wd / 2
                if a < 1 or b > 2 * n - 1: continue
                q = np.interp([a, b], np.arange(2 * n + 1), g); inside = g[int(a) + 2:int(b) - 1].mean() if b - a > 6 else 1; s = min(q) * 1. + .3 * max(q) - .8 * inside - .4 * abs(c) / ppm
                if s > best[0]: best = (s, wd / ppm)
        if best[0] > 1.6: W.append(best[1])
    return t['id'], [round(float(np.median(W)) * 100), round(float(np.percentile(W, 75) - np.percentile(W, 25)) * 100), len(W)] if len(W) >= 4 else None
if __name__ == '__main__':
    T = [t for t in trees() if t['dbh'] >= 30]
    with ProcessPoolExecutor(8) as ex: R = {k: v for k, v in ex.map(one, T) if v}
    json.dump(R, open(S + 'girth.json', 'w'))
    for t in sorted(T, key=lambda t: -t['dbh']):
        if t['id'] in R: v = R[t['id']]; print(t['id'], t['kind'], 'list', t['dbh'], 'photo', v[0], '+-', v[1], 'n', v[2], 'ratio %.2f' % (v[0] / t['dbh']))
