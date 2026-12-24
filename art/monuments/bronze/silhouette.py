"""A photograph whose camera disagrees with the others is set by its outline: the figure's hull from the good cameras must fill it.   ./py silhouette.py ezra 2542 2543 2538 4140 ...
Writes the camera back into dense/sparse (originals kept)."""
import sys, os, numpy as np, torch, torch.nn.functional as F, cv2
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import distance_transform_edt as edt, map_coordinates as mc
a = sys.argv; w = a[1]; fixs = a[2:]; sys.argv = ['x', w, 'a', 'b']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fit import *; D = f'{H}/{w}/dense/sparse'
for f in ('images.txt', 'cameras.txt'):
    if not os.path.exists(f'{D}/{f}.orig'): os.rename(f'{D}/{f}', f'{D}/{f}.orig')
    open(f'{D}/{f}', 'w').write(open(f'{D}/{f}.orig').read())
V = cams(w); GOOD = '5497 5498 2533 2534 2535 2536 2540 1539 3914'.split(); v = .012; lo, hi = np.array([-.75, -.95, 1.0]), np.array([.95, .75, 2.95]); n = ((hi - lo) / v).astype(int); X = torch.stack(torch.meshgrid(*[torch.arange(int(q), device=dev) * v + float(l) for q, l in zip(n, lo)], indexing='ij'), -1).view(-1, 3); h = torch.ones(len(X), device=dev); fg = {}
def mask(k): fg.setdefault(k, np.load(f'{B}/{w}/n_{k}.npz')['fg'].astype('f4')); return fg[k]
for k in GOOD:
    c = V[k]; m = T(mask(k)); C = X @ T(c[0]).T + T(c[1]); g = torch.stack([(C[:, 0] / C[:, 2] * c[4] + c[6]) / m.shape[1] * 2 - 1, (C[:, 1] / C[:, 2] * c[5] + c[7]) / m.shape[0] * 2 - 1], -1)[None, None]; r = F.grid_sample(m[None, None], g, align_corners=False, padding_mode='border')[0, 0, 0]; r[(g.abs() > .99).any(-1)[0, 0]] = 1
    if k in ('1539', '3914'): r[(X[:, 0] > -.2) & (X[:, 2] < 1.5)] = 1
    h = torch.minimum(h, r)
P = X[h > .4].cpu().numpy(); print('hull points', len(P), P.min(0).round(2), P.max(0).round(2)); O = {}
for k in fixs:
    c = V[k]; m = mask(k); H_, W_ = m.shape; din, dout = edt(m > .5), edt(m <= .5); R0 = Ro.from_matrix(c[0]); f0 = c[4]; s = 6; rgx = np.random.default_rng(0)
    def sil(p):
        Rr = Ro.from_rotvec(p[:3]) * R0; Y = Rr.apply(P) + c[1] + p[3:6]; f = f0 * (1 + p[6]); return Y[:, 0] / Y[:, 2] * f + c[6], Y[:, 1] / Y[:, 2] * f + c[7]
    ang = np.linspace(0, 2 * np.pi, 97)[:-1]
    def cost(p):
        """Hull points outside the outline, and outline points the hull does not reach (the front side: arm, hat, chest, head)."""
        u, y = sil(p); ok = (u > 0) & (u < W_ - 1) & (y > 0) & (y < H_ - 1); o = np.zeros(len(u)); o[ok] = mc(dout, [y[ok], u[ok]], order=1); img = np.zeros((H_ // s + 1, W_ // s + 1), 'f4'); np.maximum.at(img, ((y[ok] / s).astype(int), (u[ok] / s).astype(int)), 1); img = cv2.dilate(img, np.ones((3, 3))); d = edt(img < .5) * s; lim = np.percentile(y, 97); q = E[E[:, 0] < lim]; r = mc(d, [q[:, 0] / s, q[:, 1] / s], order=1, mode='nearest'); return np.minimum(o, 40).mean() * 3 + np.minimum(r, 25).mean() + .5 * (abs(p[6]) / .03 + np.linalg.norm(p[:3]) / .02 + np.linalg.norm(p[3:6]) / .5) * .3
    cs, _ = cv2.findContours((m > .5).astype('u1'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); E = max(cs, key=len)[:, 0, ::-1][::5].astype(float); best = None
    from scipy.optimize import minimize
    for z0 in ([0] * 7, [.003, 0, 0, 0, 0, 0, 0], [-.003, 0, 0, 0, 0, 0, 0], [0, .003, 0, 0, 0, 0, 0], [0, -.003, 0, 0, 0, 0, 0]):
        S0 = np.vstack([z0, *[np.array(z0) + np.eye(7)[i] * d for i, d in enumerate((.006, .006, .006, .06, .06, .1, .01))]]); q = minimize(cost, z0, method='Nelder-Mead', options=dict(initial_simplex=S0, maxiter=320, xatol=1e-5, fatol=1e-3))
        if best is None or q.fun < best.fun: best = q
    p = best.x; print(k, 'cost', round(cost(np.zeros(7)), 2), '->', round(best.fun, 2), 'turn deg', np.degrees(np.linalg.norm(p[:3])).round(2), 'shift', p[3:6].round(3), 'focal', round(1 + p[6], 4), flush=True); O[k] = p
A = np.load(f'{H}/{w}_align.npz'); L = open(f'{D}/images.txt').read().split('\n'); G, idf = [], {}
for l in L:
    q = l.split()
    if l and l[0] != '#' and len(q) >= 10 and q[-1].endswith('.jpg') and q[9][:4] in O:
        k = q[9][:4]; p = O[k]; Rl = (Ro.from_rotvec(p[:3]) * Ro.from_matrix(V[k][0])).as_matrix(); tl = V[k][1] + p[3:6]; Rw = Rl @ A['R']; t = tl - Rl @ (A['R'] @ A['o'] + 0 * A['c']) + Rl @ A['c'] * 0; t = tl - Rw @ (A['o'] + A['R'].T @ A['c']); b = Ro.from_matrix(Rw).as_quat(); q[1:8] = [repr(float(x)) for x in (b[3], b[0], b[1], b[2], *t)]; idf[int(q[8])] = 1 + p[6]; l = ' '.join(q)
    G.append(l)
open(f'{D}/images.txt', 'w').write('\n'.join(G)); open(f'{D}/cameras.txt', 'w').write('\n'.join(l if not l or l[0] == '#' else ' '.join([*l.split()[:4], *[repr(float(x * idf.get(int(l.split()[0]), 1.))) for x in l.split()[4:6]], *l.split()[6:]]) for l in open(f'{D}/cameras.txt.orig').read().split('\n'))); V2 = cams(w); print('check', [float(abs(V2[k][0] - (Ro.from_rotvec(O[k][:3]) * Ro.from_matrix(V[k][0])).as_matrix()).max().round(6)) for k in O], [float(abs(V2[k][1] - V[k][1] - O[k][3:6]).max().round(6)) for k in O])
