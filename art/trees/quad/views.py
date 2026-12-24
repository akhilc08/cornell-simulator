"""Cameras of the 2010 photographs of the Arts Quad in campus metres (darkroom's joint adjustment with the lidar, about half a pixel). Look and measure only: no pixel of them
goes into the app. A photograph is named by its number, as in docs/quadcams.json. see(tree) lists the photographs that show a tree; project() puts campus points into one."""
import numpy as np, os, json, cv2
from matplotlib.path import Path
Q = os.path.expanduser('~/data/quad')
class Views:
    def __init__(s):
        d = np.load(f'{Q}/sfm/cams.npz', allow_pickle=True); s.name = {int(str(n)[:4]): str(n) for n in d['name']}; ix = {int(str(n)[:4]): k for k, n in enumerate(d['name'])}; s.ids = sorted(ix); s.R = {i: d['R'][k] for i, k in ix.items()}; s.t = {i: d['t'][k] for i, k in ix.items()}; s.K = {i: d['K'][k] for i, k in ix.items()}; s.wh = {i: tuple(int(v) for v in d['wh'][k]) for i, k in ix.items()}; s.C = {i: -s.R[i].T @ s.t[i] for i in s.ids}
        s.fp = [Path(np.array(b['ring'])) for b in json.load(open(f'{Q}/footprints.json')) if b['name']]
    def f(s, i): return float(s.K[i][0])
    def size(s, i): return s.wh[i]
    def image(s, i): return cv2.imread(f'{Q}/img/{s.name[i]}')
    def project(s, i, W):
        """pixels (x right, y down) and depth in metres"""
        P = np.atleast_2d(W) @ s.R[i].T + s.t[i]; z = P[:, 2]; p = P[:, :2] / np.where(np.abs(z) < 1e-6, 1e-6, z)[:, None]; r2 = (p ** 2).sum(1); f, cx, cy, k1, k2 = s.K[i]; return p * (f * (1 + k1 * r2 + k2 * r2 * r2))[:, None] + [cx, cy], z
    def blocked(s, i, xy, pad=.03):
        a = s.C[i][:2]; k = np.linspace(pad, 1 - pad, 60)[:, None]; p = a + (np.asarray(xy) - a) * k; return any(g.contains_points(p).any() for g in s.fp)
    def session(s, i): return 'flickr' if i < 963 else 'mar5' if i < 2244 else 'mar6am' if i < 3170 else 'mar6pm' if i < 4100 else 'mar15' if i < 5160 else 'aug' if i < 5568 else 'apr'
    def see(s, x, y, z0, h, r, reach=75, leafless=True, need=.25):
        """photographs with at least a share `need` of the crown box in the picture: (number, distance, share, compass direction of the camera from the tree)"""
        g = np.array([[x + r * a, y + r * b, z0 + h * c] for a in (-.8, 0, .8) for b in (-.8, 0, .8) for c in (.05, .35, .65, .95)]); out = []
        for i in s.ids:
            if leafless and s.session(i) in ('aug', 'apr'): continue
            dist = np.hypot(*(s.C[i][:2] - [x, y]))
            if dist < 3 or dist > reach: continue
            uv, dep = s.project(i, g); w, hh = s.wh[i]; inn = (dep > .5) & (uv[:, 0] > 0) & (uv[:, 0] < w) & (uv[:, 1] > 0) & (uv[:, 1] < hh)
            if inn.mean() < need or s.blocked(i, [x, y]): continue
            out.append((i, float(dist), float(inn.mean()), float(np.degrees(np.arctan2(*(s.C[i][:2] - [x, y]))) % 360)))
        return out
