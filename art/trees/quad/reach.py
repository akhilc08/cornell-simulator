"""How far each crown really reaches: lidar returns out to 1.7 times the recorded radius, shared among neighbours, joined only while they stay connected to the crown. writes reach.json {id: radius}"""
import numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from quad import trees, S
from scipy.spatial import cKDTree
X = np.load(S + 'lidar.npz')['X']; X = X[X[:, 6] != 2]; T = trees(); R = {}
for t in T:
    if t['h'] < 7 or t['dbh'] < 15: continue
    d = np.hypot(X[:, 0] - t['fx'], X[:, 1] - t['fy']); hh = X[:, 2] - t['z']; m = (d < t['r'] * 1.7) & (hh > max(2.5, .7 * t['base'])) & (hh < t['h'] * 1.04); p = X[m, :3]; dm = d[m]; o = np.full(len(p), 99.)
    for q in T:
        D = np.hypot(q['fx'] - t['fx'], q['fy'] - t['fy'])
        if q['id'] != t['id'] and D < 2.7 * (t['r'] + q['r']) and q['h'] > 5: o = np.minimum(o, np.hypot(p[:, 0] - q['fx'], p[:, 1] - q['fy']) / q['r'] + 3 * np.maximum(p[:, 2] - t['z'] - q['h'] * 1.05, 0))
    k = dm / t['r'] < o; p, dm = p[k], dm[k]
    if len(p) < 40: continue
    tr = cKDTree(p); seen = dm < .6 * t['r']; fr = list(np.nonzero(seen)[0])
    while fr: nx = {j for l in tr.query_ball_point(p[fr], 1.1) for j in l if not seen[j]}; seen[list(nx)] = True; fr = list(nx)
    s = dm[seen]; R[t['id']] = round(float(np.sort(s)[-max(3, int(.03 * len(s)))]) + .3, 2)
json.dump(R, open(S + 'reach.json', 'w')); by = {t['id']: t for t in T}
for k in sorted(R, key=lambda k: -by[k]['dbh'])[:45]: print(k, 'r', by[k]['r'], '->', R[k])
print('median ratio %.2f' % np.median([R[k] / by[k]['r'] for k in R]))
