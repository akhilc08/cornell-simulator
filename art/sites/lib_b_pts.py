"""Lidar points of one place, close up. Runs on a forge.
  lib_b_pts.py <out.jpg> x0 y0 x1 y1 [--px 30] [--lo -.3 --hi 2.5] [--prof 'x0,y0,x1,y1,half' ...]
Plan: every return as a dot, coloured by its height above the drawn ground (terrain.tif). --prof draws a section along a line (points within `half` metres of it), with a 10 cm grid."""
import sys, os, glob, argparse, numpy as np, laspy, rasterio, cv2
from rasterio.windows import from_bounds
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.expanduser('~/far-above/geo')); from frame import PROJ
H = os.path.expanduser('~'); p = argparse.ArgumentParser(); p.add_argument('out'); [p.add_argument(k, type=float) for k in ('x0', 'y0', 'x1', 'y1')]; p.add_argument('--px', type=float, default=26); p.add_argument('--lo', type=float, default=-.3); p.add_argument('--hi', type=float, default=2.5); p.add_argument('--prof', action='append', default=[]); p.add_argument('--grid', type=float, default=1); p.add_argument('--zr'); v = sys.argv[1:]; v = [f'{x}={v[i + 1]}' if x in ('--prof', '--zr', '--lo', '--hi') else x for i, x in enumerate(v) if i == 0 or v[i - 1] not in ('--prof', '--zr', '--lo', '--hi')]; a = p.parse_args(v)
def points(x0, y0, x1, y1):
    f = f'{H}/scratch/sites-b/pts_{x0:g}_{y0:g}_{x1:g}_{y1:g}.npy'
    if os.path.exists(f): return np.load(f)
    out = []
    for t in sorted(glob.glob(f'{H}/data/lidar/t_*.laz')):
        with laspy.open(t) as r:
            h = r.header
            if h.x_min > x1 or h.x_max < x0 or h.y_min > y1 or h.y_max < y0: continue
            for c in r.chunk_iterator(3_000_000): x, y, z = np.asarray(c.x), np.asarray(c.y), np.asarray(c.z); k = (x > x0) & (x < x1) & (y > y0) & (y < y1); out.append(np.stack([x[k], y[k], z[k], np.asarray(c.intensity)[k].astype(float), np.asarray(c.classification)[k].astype(float)], 1))
    P = np.concatenate(out) if out else np.zeros((0, 5)); np.save(f, P); return P
P = points(a.x0, a.y0, a.x1, a.y1)
with rasterio.open(f'{H}/data/world/ground/terrain.tif') as d: Z = d.read(1, window=from_bounds(a.x0 - 2, a.y0 - 2, a.x1 + 2, a.y1 + 2, d.transform)); X0, Y1 = a.x0 - 2, a.y1 + 2
def g(x, y): i, j = (np.asarray(x) - X0) / .5 - .5, (Y1 - np.asarray(y)) / .5 - .5; i, j = np.clip(i, 0, Z.shape[1] - 1.001), np.clip(j, 0, Z.shape[0] - 1.001); c, r = i.astype(int), j.astype(int); u, v = i - c, j - r; return (Z[r, c] * (1 - u) + Z[r, c + 1] * u) * (1 - v) + (Z[r + 1, c] * (1 - u) + Z[r + 1, c + 1] * u) * v
h = P[:, 2] - g(P[:, 0], P[:, 1]); W, Hh = int((a.x1 - a.x0) * a.px), int((a.y1 - a.y0) * a.px); im = np.full((Hh, W, 3), 25, 'u1'); o = np.argsort(h); cm = cv2.applyColorMap((np.clip((h - a.lo) / (a.hi - a.lo), 0, 1) * 255).astype('u1')[:, None], cv2.COLORMAP_TURBO)[:, 0]
for k in o:
    if h[k] > a.hi * 1.6: continue
    cv2.circle(im, (int((P[k, 0] - a.x0) * a.px), int((a.y1 - P[k, 1]) * a.px)), max(1, int(a.px * .08)), tuple(int(v) for v in cm[k]), -1, cv2.LINE_AA)
for v in np.arange(np.ceil(a.x0 / a.grid) * a.grid, a.x1, a.grid): u = int((v - a.x0) * a.px); im[:, u] = im[:, u] * .7 + 60; cv2.putText(im, f'{v:g}', (u + 2, 11), 0, .38, (255, 255, 255), 1, cv2.LINE_AA)
for v in np.arange(np.ceil(a.y0 / a.grid) * a.grid, a.y1, a.grid): w = min(Hh - 1, int((a.y1 - v) * a.px)); im[w] = im[w] * .7 + 60; cv2.putText(im, f'{v:g}', (2, w - 2), 0, .38, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(a.out, im, [1, 90]); print(len(P), 'points', round(len(P) / ((a.x1 - a.x0) * (a.y1 - a.y0)), 1), 'per m2')
if a.prof:
    fig, ax = plt.subplots(len(a.prof), 1, figsize=(16, 3.4 * len(a.prof)), squeeze=False)
    for q, s in zip(ax[:, 0], a.prof):
        x0, y0, x1, y1, hw = map(float, s.split(',')); d = np.array([x1 - x0, y1 - y0]); L = np.hypot(*d); d /= L; r = P[:, :2] - [x0, y0]; t = r @ d; n = abs(r @ [-d[1], d[0]]); k = (n < hw) & (t > 0) & (t < L); q.scatter(t[k], P[k, 2], c=P[k, 4], s=5, cmap='tab10', vmin=0, vmax=9); u = np.linspace(0, L, 200); q.plot(u, g(x0 + u * d[0], y0 + u * d[1]), 'k-', lw=.6); lo = np.nanpercentile(P[k, 2], 1) - .2 if k.any() else 0; q.set_ylim(lo, lo + max(2.2, min(7, np.ptp(P[k, 2]) if k.any() else 2))); (q.set_ylim(*map(float, a.zr.split(','))) if a.zr else None); q.set_title(s, fontsize=8); q.set_xticks(np.arange(0, L + .01, max(1, round(L / 24)))); q.yaxis.set_major_locator(plt.MultipleLocator(.5)); q.yaxis.set_minor_locator(plt.MultipleLocator(.1)); q.grid(which='both', alpha=.3)
    plt.tight_layout(); plt.savefig(a.out.replace('.jpg', '_p.jpg'), dpi=80)
