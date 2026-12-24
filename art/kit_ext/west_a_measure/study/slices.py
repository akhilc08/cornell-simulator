"""slices.py name x0 y0 x1 y1 rot ox oy oz 'z0:z1,z0:z1,...' : lidar in local metres, one panel per height range"""
import sys, os, glob, numpy as np, laspy, math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
n = sys.argv[1]; x0, y0, x1, y1, rot, ox, oy, oz = map(float, sys.argv[2:10]); R = [tuple(map(float, q.split(':'))) for q in sys.argv[10].split(',')]; out = os.path.expanduser('~/scratch/west-a')
c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); f = f'{out}/pts_{ox:.0f}_{oy:.0f}.npy'
if not os.path.exists(f):
    P = []
    for t in glob.glob(os.path.expanduser('~/data/lidar/t_*.laz')):
        h = laspy.open(t).header
        if h.maxs[0] < ox - 80 or h.mins[0] > ox + 80 or h.maxs[1] < oy - 80 or h.mins[1] > oy + 80: continue
        p = laspy.read(t); X, Y, Z = np.asarray(p.x), np.asarray(p.y), np.asarray(p.z); k = (abs(X - ox) < 80) & (abs(Y - oy) < 80); P.append(np.stack([X, Y, Z, np.asarray(p.classification), np.asarray(p.return_number), np.asarray(p.number_of_returns), np.asarray(p.intensity)], 1)[k])
    np.save(f, np.concatenate(P))
P = np.load(f); q = P[:, :2] - [ox, oy]; L = np.stack([q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c, P[:, 2] - oz], 1); k = (L[:, 0] > x0) & (L[:, 0] < x1) & (L[:, 1] > y0) & (L[:, 1] < y1) & (P[:, 3] != 7) & (P[:, 3] != 18); L = L[k]
nc = min(4, len(R)); nr = math.ceil(len(R) / nc); w = 5.2; fig, ax = plt.subplots(nr, nc, figsize=(w * nc, w * nr * (y1 - y0) / (x1 - x0) + .4 * nr), dpi=95, squeeze=False)
for a in ax.ravel()[len(R):]: a.axis('off')
for a, (z0, z1) in zip(ax.ravel(), R):
    m = (L[:, 2] >= z0) & (L[:, 2] < z1); h = a.scatter(L[m, 0], L[m, 1], c=L[m, 2], s=7, cmap='turbo', vmin=z0, vmax=z1); a.set_title(f'{z0}..{z1} ({m.sum()})', fontsize=9); a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect('equal'); a.set_xticks(np.arange(math.ceil(x0), x1 + .01, 1), minor=True); a.set_yticks(np.arange(math.ceil(y0), y1 + .01, 1), minor=True); a.grid(alpha=.5); a.grid(which='minor', alpha=.18)
fig.tight_layout(); fig.savefig(f'{out}/{n}.jpg'); print(f'{out}/{n}.jpg', len(L))
