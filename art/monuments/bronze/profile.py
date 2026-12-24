"""Edges of a figure's outline in metres, row by row: x of front and back seen from the side, y of both sides seen from the front.  ./py profile.py ezra"""
import sys, os, numpy as np; w = sys.argv[1]; sys.argv = ['x', w, 'a', 'b']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fit import cams, B; V = cams(w)
def edge(n, axis, c, zs, lo, hi):
    """Runs of figure along `axis` (0 x, 1 y) at height z, other coordinate fixed at c."""
    v = V[n]; m = np.load(f'{B}/{w}/n_{n}.npz')['fg']; t = np.linspace(lo, hi, 700)
    for z in zs: X = np.full((700, 3), z); X[:, axis] = t; X[:, 1 - axis] = c; C = X @ v[0].T + v[1]; u, y = C[:, 0] / C[:, 2] * v[4] + v[6], C[:, 1] / C[:, 2] * v[5] + v[7]; ok = (u > 0) & (u < m.shape[1] - 1) & (y > 0) & (y < m.shape[0] - 1); f = np.zeros(700); f[ok] = m[y[ok].astype(int), u[ok].astype(int)]; d = np.diff(np.r_[0, f > .5, 0].astype(int)); print(n, 'xy'[axis], round(z, 2), [(round(float(t[a]), 3), round(float(t[min(b, 699)]), 3)) for a, b in zip(np.nonzero(d > 0)[0], np.nonzero(d < 0)[0]) if b - a > 12])
Z = np.arange(2.95, .8, -.1)
edge('2535', 0, -.12, Z, -.5, .8); edge('5498', 1, .33, Z, -.9, .7)
