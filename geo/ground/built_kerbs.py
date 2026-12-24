"""Kerb stones along every road edge that really steps in the lidar. Single castings of 2.4 to 3 m with open joints, rounded front edge, 15 cm wide, top a finger above the land behind."""
import numpy as np
from fit import resample
from scipy import ndimage as ndi
W = .15; BEV = .022
def runs(on):
    e = np.diff(np.r_[0, on.astype(int), 0]); return list(zip(np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]))
def build(T, K, info):
    r = np.random.default_rng(3); n = 0; tot = 0.
    for blk in K.values():
        for l in blk:
            on = ndi.binary_dilation(l["h"] > .012, iterations=1)
            for a, b in runs(on):
                if b-a < 3: continue
                p, h, zr = l["p"][a:b], l["h"][a:b], l["zr"][a:b]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
                if s[-1] < 2.: continue
                d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; tot += s[-1]; x = 0.; tone = r.uniform(.86, .97)
                while x < s[-1]-.05:
                    L = min(r.uniform(2.3, 3.05), s[-1]-x); L = s[-1]-x if s[-1]-x-L < .5 else L; at = np.array([x+.003, x+L/2, x+L-.003]) if L > 1 else np.array([x+.003, x+L-.003]); q = np.column_stack([np.interp(at, s, p[:, 0]), np.interp(at, s, p[:, 1])]); z0, hh = np.interp(at, s, zr), np.interp(at, s, h); m = T.at(0, *q[len(q)//2]); jz = r.normal(0, .0012); c = tuple(np.clip(np.array([.97, .96, .93])*tone*(1+r.normal(0, .03)), 0, 1)); top = z0+hh+.006+jz; j = len(at)
                    e = np.gradient(q, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]+1e-9; nl = np.stack([-e[:, 1], e[:, 0]], 1); nx = r.normal(0, .0015); P = lambda o, z: np.column_stack([q+nl*(o+nx), z]); up = np.tile([0, 0, 1.], (j, 1)); fr = np.column_stack([-nl, np.zeros(j)]); bk = -fr
                    A, B, C, D, E = P(0, z0-.12), P(.004, top-BEV), P(.004+BEV, top), P(W, top), P(W, top-.06); us = at-x+r.uniform(0, 3)
                    for lo, hi, na, nb, v0, v1, a0, a1 in ((A, B, fr, fr, 0, .2, .8, .45), (B, C, fr*.95+up*.3, up*.95+fr*.3, .2, .23, .5, .5), (C, D, up, up, .23, .23+W, .45, .5), (D, E, bk, bk, .4, .46, .6, .8)):
                        i = np.arange(j-1); Q = np.concatenate([np.stack([i, i+1, i+j+1], 1), np.stack([i, i+j+1, i+j], 1)]); V = np.vstack([lo, hi]); w = np.cross(V[Q[0, 1]]-V[Q[0, 0]], V[Q[0, 2]]-V[Q[0, 0]]); Q = Q if w@(na[0]+nb[0]) > 0 else Q[:, ::-1]; m.add(V, np.vstack([na, nb]), np.vstack([np.column_stack([us, np.full(j, v0)]), np.column_stack([us, np.full(j, v1)])]), "concrete_precast", Q, c, np.r_[np.full(j, a0), np.full(j, a1)])
                    for k, sg in ((0, -1), (j-1, 1)): V = [A[k], B[k], C[k], D[k], P(W, z0-.12)[k]]; nn = np.array([*e[k], 0])*sg; w = np.cross(V[2]-V[0], V[3]-V[0]); f = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]; m.add(V, nn, np.zeros((5, 2)), "concrete_precast", f if w@nn > 0 else [t[::-1] for t in f], tuple(np.array(c)*.8), .7)
                    n += 1; x += L
    print("kerb stones", n, "%.1f km" % (tot/1e3))
