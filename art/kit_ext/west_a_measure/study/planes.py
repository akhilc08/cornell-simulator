"""Fit big roof planes and long walls precisely. Local frame = campus axes minus origin."""
import numpy as np, os, math, sys
out = os.path.expanduser('~/scratch/west-a')
def load(ox, oy, oz): P = np.load(f'{out}/pts_{ox:.0f}_{oy:.0f}.npy'); k = (P[:, 3] != 7) & (P[:, 3] != 18); return P[k][:, :3] - [ox, oy, oz], P[k]
def fit(L, box, zr, up=True, tol=.07, it=600, seed=0, minnz=.45, maxnz=.8):
    k = (L[:, 0] > box[0]) & (L[:, 0] < box[2]) & (L[:, 1] > box[1]) & (L[:, 1] < box[3]) & (L[:, 2] > zr[0]) & (L[:, 2] < zr[1]); Q = L[k]; r = np.random.default_rng(seed); best = (0, None)
    for _ in range(it):
        a, b, c = Q[r.choice(len(Q), 3, False)]; n = np.cross(b - a, c - a); l = np.linalg.norm(n)
        if l < 1e-6: continue
        n = n / l; n = n * np.sign(n[2] or 1)
        if not minnz < n[2] < maxnz: continue
        d = abs((Q - a) @ n); m = (d < tol).sum()
        if m > best[0]: best = (m, (n, a))
    n, a = best[1]
    for _ in range(4): I = abs((Q - a) @ n) < tol; a = Q[I].mean(0); U, S, V = np.linalg.svd(Q[I] - a); n = V[2] * np.sign(V[2][2])
    return n, a, I.sum(), len(Q)
def show(name, L, boxes):
    for nm, box, zr in boxes:
        n, a, m, t = fit(L, box, zr); az = math.degrees(math.atan2(n[1], n[0])); print(f'{name} {nm}: slope {math.degrees(math.acos(n[2])):.2f} normal azimuth(ccw from E) {az:.2f}  n={n.round(4)} through {a.round(2)}  inliers {m}/{t}')
L, _ = load(-242.51, -5.83, 212.13)
show('lyon', L, [('N', (-16, 30.9, 7, 36), (10.5, 18)), ('S', (-16, 25.4, -2, 30.5), (10.5, 18))]); show('mcfaddin', L, [('S', (-15.5, -36, 8.5, -31), (10.5, 18)), ('N', (-15.5, -30, -2, -25), (10.5, 18))]); show('cloister', L, [('W n', (2.5, 3, 5.6, 17), (5.6, 8)), ('E n', (6.2, 3, 9, 17), (5.6, 8)), ('W s', (2.5, -17, 5.6, -3), (5.6, 8)), ('E s', (6.2, -17, 9, -3), (5.6, 8))])
L, _ = load(-239.29, 95.09, 212.08); show('founders', L, [('W', (-5, -12, 0, 10), (8.5, 14.6)), ('E', (.8, -12, 6, 10), (8.5, 14.6)), ('N wing', (-10, -18, -4, -14), (8.5, 13.2)), ('S wing', (-10, -22.5, -4, -18.6), (8.5, 13.2))])
L, _ = load(-247.37, 47.37, 210.43); show('mennen', L, [('W', (-5.5, -14, -.5, 16), (7.8, 13.6)), ('E', (.3, -17, 5, 16), (7.8, 13.6))])
