#!/usr/bin/env python3
"""Finds straight camera moves with a clear view of something all the way. On the forge:
  $GEO geo/places/dolly.py --target e,n,z0,z1[,halfwidth] [--target ...] --box e0,n0,e1,n1 [--len 8,20] [--dist 20,200] [--up 1.7] [--from az0,az1] [--winter] [--top 8]
A move is good when every target is seen from every metre of it, nothing thin is within 1.4 m and no leaf within 1 m. `from` = bearing of the camera as seen from the first target."""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from world import World
a = sys.argv[1:]; T = []; o = dict(len='8,20', dist='15,250', up='1.7', top='8', step='1.5'); o['from'] = '0,360'
i = 0
while i < len(a):
    k = a[i][2:]
    if k == 'target': T.append([float(x) for x in a[i + 1].split(',')]); i += 2
    elif k == 'winter': o[k] = 1; i += 1
    else: o[k] = a[i + 1]; i += 2
W = World(); f = lambda k: [float(x) for x in o[k].split(',')]
e0, n0, e1, n1 = f('box'); st = float(o['step']); up = float(o['up']); E = np.arange(e0, e1, st); N = np.arange(n0, n1, st); dmin, dmax = f('dist'); az0, az1 = f('from'); t0 = T[0]
V = np.full((len(N), len(E)), -1.); G = np.zeros_like(V)
for r, n in enumerate(N):
    for c, e in enumerate(E):
        d = np.hypot(e - t0[0], n - t0[1]); az = np.degrees(np.arctan2(e - t0[0], n - t0[1])) % 360
        if not dmin <= d <= dmax or not (az0 <= az <= az1 if az0 <= az1 else az >= az0 or az <= az1): continue
        g = float(W.at(W.ground, e, n)); s = W.win(W.dtm, e, n, 1); G[r, c] = g
        if W.win(W.house, e, n, 2.).any() or (up < 4 and s.max() - s.min() > 1.1) or W.trunk([[e, n]])[0] < 1.6 or W.thing([[e, n]])[0] < 1.6 or W.crown([[e, n, g + up]])[0] < (0.2 if 'winter' in o else 1.0): continue
        q = []
        for t in T:
            hw = t[4] if len(t) > 4 else 0; dx, dy = t[0] - e, t[1] - n; L = np.hypot(dx, dy); sx, sy = -dy / L, dx / L
            q.append(W.sees([e, n, g + up], [[t[0] + sx * hw * k, t[1] + sy * hw * k, z] for k in ((-1, 0, 1) if hw else (0,)) for z in np.linspace(t[2], t[3], 3)], skip=max(6, hw), leaves='winter' not in o).mean())
        V[r, c] = np.mean(q) if min(q) > .3 else 0
ok = V >= 0; print('cells', V.size, 'free', ok.sum(), 'best', V.max(), 'share over .8:', (V > .8).mean().round(3))
best = []; l0, l1 = f('len'); cand = np.argwhere(V > .55)
rng = np.random.default_rng(1); cand = cand[rng.permutation(len(cand))[:1500]]
for r, c in cand:
    for th in range(0, 360, 15):
        for L in np.linspace(l0, l1, 3):
            m = int(L / st) + 1; rr = np.round(r + np.sin(np.radians(th)) * np.arange(m)).astype(int); cc = np.round(c + np.cos(np.radians(th)) * np.arange(m)).astype(int)
            if rr.min() < 0 or cc.min() < 0 or rr.max() >= len(N) or cc.max() >= len(E): continue
            v = V[rr, cc]
            if v.min() < .5: continue
            g = G[rr, cc]; best.append((v.mean() + .3 * v.min() + .004 * L - .02 * np.abs(np.diff(g)).max(), r, c, rr[-1], cc[-1], v.min(), v.mean()))
best.sort(reverse=True); shown = []
for b in best:
    p = np.array([E[b[2]], N[b[1]], E[b[4]], N[b[3]]])
    if any(np.abs(p - s).max() < max(6, l0 * .6) for s in shown): continue
    shown.append(p); m = (p[:2] + p[2:]) / 2; d = np.hypot(m[0] - t0[0], m[1] - t0[1]); az = np.degrees(np.arctan2(m[0] - t0[0], m[1] - t0[1])) % 360
    print(f'({p[0]:6.1f},{p[1]:6.1f}) -> ({p[2]:6.1f},{p[3]:6.1f})  {np.hypot(*(p[2:]-p[:2])):4.0f} m  sees min {b[5]:.2f} mean {b[6]:.2f}  from {az:3.0f} at {d:4.0f} m  ground {G[b[1],b[2]]:.1f} to {G[b[3],b[4]]:.1f}')
    if len(shown) >= int(o['top']): break
