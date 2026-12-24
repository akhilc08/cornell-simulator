"""Points from picks in two photographs (windows of beside.py)."""
import sys, os, numpy as np
from fit import cams, w
V = cams(w); AIM = {}; exec([l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beside.py')).read().split('\n') if l.startswith('AIM')][0]); AIM = AIM[w]
def frame(n, k): v = V[n]; c = AIM[k]; p = v[0] @ np.array(c[:3]) + v[1]; f = v[4]; return v, p[0] / p[2] * f + v[6], p[1] / p[2] * f + v[7], c[3] * f / p[2]
def ray(n, k, x, y): v, u, t, r = frame(n, k); d = np.array([(u - r + x / 640 * 2 * r - v[6]) / v[4], (t - r + y / 640 * 2 * r - v[7]) / v[5], 1.]); d = v[0].T @ d; return -v[0].T @ v[1], d / np.linalg.norm(d)
def meet(P):
    M, b, L = np.zeros((3, 3)), np.zeros(3), []
    for q in P: O, d = ray(*q); Q = np.eye(3) - np.outer(d, d); M += Q; b += Q @ O; L.append((O, d))
    X = np.linalg.solve(M, b); print('  point', X.round(3), 'miss mm', [round(np.linalg.norm(np.cross(X - o, d)) * 1000, 1) for o, d in L]); return X
