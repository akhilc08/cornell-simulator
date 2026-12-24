#!/usr/bin/env python3
"""A camera line down a creek that keeps as far as possible from walls, leaves and bridges. Forge: $GEO geo/places/creek.py <fall|cascadilla> x_from x_to [height] -> keys every ~40 m.
Needs ~/scratch/places/<fall|cascadilla>.json, the creek's course in campus metres, upstream first (from data/raw/osm_core.json)."""
import json, os, sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from world import World, GEN
name, xa, xb = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); want = float(sys.argv[4]) if len(sys.argv) > 4 else 12
L = np.array(json.load(open(os.path.expanduser(f'~/scratch/places/{name}.json')))); W = World(); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
q = np.arange(0, s[-1], 8.); X, Y = np.interp(q, s, L[:, 0]), np.interp(q, s, L[:, 1])
def g(a, k):
    r = int(np.ceil(k * 3)); w = np.exp(-.5 * (np.arange(-r, r + 1) / k) ** 2); return np.convolve(np.pad(np.asarray(a, 'f8'), r, 'edge'), w / w.sum(), 'valid')
X, Y = g(X, 2), g(Y, 2); m = (X <= xa) & (X >= xb); X, Y = X[m], Y[m]
B = json.loads((GEN / 'bridges/bridges.json').read_text())['bridges']
T = np.c_[np.gradient(X), np.gradient(Y)]; T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]
O = np.arange(-18, 19, 1.5); H = np.arange(7, 25, 1.5); wat = np.minimum.accumulate(W.at(W.ground, X, Y)); C = np.zeros((len(X), len(O), len(H)))
for i in range(len(X)):
    P = np.array([[X[i] + N[i, 0] * o, Y[i] + N[i, 1] * o, wat[i] + h] for o in O for h in H]); c = W.crown(P); c = np.minimum(c, 9)
    for j, p in enumerate(P):
        a = W.win(W.solid, p[0], p[1], 6); r, k = np.indices(a.shape); d = np.hypot(r - a.shape[0] / 2 + .5, k - a.shape[1] / 2 + .5) * .5; hit = d[a > p[2] - 1.2]
        c[j] = min(c[j], hit.min() if hit.size else 6, p[2] - a[d < 2].max())
        for b in B:
            v = p[:2] - np.array(b['a']); u = np.array(b['u']); al = v @ u; ac = v @ np.array([-u[1], u[0]]) - b['tc']
            if b['s'][0] - 3 < al < b['s'][1] + 3 and abs(ac) < b['hw'] + 4: c[j] = min(c[j], abs(np.polyval(b['prof'], al) - 1 - p[2]) - 1)
    C[i] = c.reshape(len(O), len(H))
cost = 40 * np.exp(-C / 1.8) + .015 * (H[None, None] - want) ** 2 + .004 * O[None, :, None] ** 2
D = cost[0].copy(); back = []
do = .10 * (O[:, None] - O[None]) ** 2; dh = .16 * (H[:, None] - H[None]) ** 2
for i in range(1, len(X)):
    A = D[:, :, None] + dh[None]; k1 = A.argmin(1); A = A.min(1); Bm = A[:, None, :] + do[:, :, None]; k0 = Bm.argmin(0); Bm = Bm.min(0); back.append((k0, k1)); D = Bm + cost[i]
o, h = np.unravel_index(D.argmin(), D.shape); path = [(o, h)]
for k0, k1 in reversed(back): o2 = k0[o, h]; h = k1[o2, h]; o = o2; path.append((o, h))
path = np.array(path[::-1]); oo, hh = g(O[path[:, 0]], 1.5), g(H[path[:, 1]], 1.5); px, py, pz = X + N[:, 0] * oo, Y + N[:, 1] * oo, g(wat + hh, 2)
cl = [C[i, path[i, 0], path[i, 1]] for i in range(len(X))]; sl = np.r_[0, np.cumsum(np.sqrt(np.diff(px) ** 2 + np.diff(py) ** 2 + np.diff(pz) ** 2))]
print(f'{name}: {sl[-1]:.0f} m, clearance min {min(cl):.1f} mean {np.mean(cl):.1f}')
for d in np.r_[np.arange(0, sl[-1], 32), sl[-1]]:
    e, n, z = (np.interp(d, sl, a) for a in (px, py, pz)); i = int(np.argmin(np.abs(sl - d))); a = min(d + 48, sl[-1] + 30)
    le, ln, lz = (np.interp(min(a, sl[-1]), sl, v) for v in (px, py, pz)); print(f'{d:5.0f} m  p ({e:.0f}, {n:.0f}, {z:.1f})  look ({le:.0f}, {ln:.0f}, {lz-3:.1f})  clear {cl[i]:.1f}  water {wat[i]:.1f}')
