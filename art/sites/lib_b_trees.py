"""Trees standing in a rectangle, from gen/trees (main forge):  lib_b_trees.py x0 y0 x1 y1 -> x, y, height, crown radius, trunk in cm, species"""
import json, sys, numpy as np, os
d = os.path.expanduser('~/far-above/web/public/gen/trees/'); J = json.load(open(d + 'trees.json')); B = np.fromfile(d + 'trees.bin', 'u1').reshape(-1, J['stride']); F = J['fields']; W = dict(uint16=2, uint8=1, int8=1); D = dict(uint16='<u2', uint8='u1', int8='i1')
f = lambda q: np.frombuffer(B[:, F[q][1]:F[q][1] + W[F[q][0]]].tobytes(), D[F[q][0]]).astype(float); x, y, h, r, s, t = f('x') * .1 + J['origin'][0], f('y') * .1 + J['origin'][1], f('h') * .2, f('r') * .06, f('sp').astype(int), f('dbh'); x0, y0, x1, y1 = map(float, sys.argv[1:5]); k = (x > x0) & (x < x1) & (y > y0) & (y < y1); S = J['species']; print(int(k.sum()), 'trees', str(J['units'].get('dbh')))
for a, b, c, e, q, u in sorted(zip(x[k], y[k], h[k], r[k], s[k], t[k])): n = S[q] if isinstance(S, list) else S.get(str(q), q); print(f'{a:.1f},{b:.1f} h{c:.0f} r{e:.1f} d{u:.0f} {n if isinstance(n, str) else n.get("name", n) if isinstance(n, dict) else n}', end='; ')
print()
