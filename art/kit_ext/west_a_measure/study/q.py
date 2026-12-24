"""q.py ox oy oz rot  'name:x0,y0,z0,x1,y1,z1' ... : lidar numbers inside boxes"""
import sys, os, math, numpy as np
ox, oy, oz, rot = map(float, sys.argv[1:5]); c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = np.load(os.path.expanduser(f'~/scratch/west-a/pts_{ox:.0f}_{oy:.0f}.npy')); k = (P[:, 3] != 7) & (P[:, 3] != 18); P = P[k]; q = P[:, :2] - [ox, oy]; L = np.stack([q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c, P[:, 2] - oz], 1)
for a in sys.argv[5:]:
    n, b = a.split(':'); b = list(map(float, b.split(','))); m = np.all((L >= b[:3]) & (L <= b[3:]), axis=1); Q = L[m]
    if not len(Q): print(n, 'nothing'); continue
    f = lambda v: ' '.join(f'{x:.2f}' for x in np.percentile(v, [0, 5, 25, 50, 75, 95, 100])); print(f'{n} n={len(Q)}\n   x {f(Q[:, 0])}\n   y {f(Q[:, 1])}\n   z {f(Q[:, 2])}')
