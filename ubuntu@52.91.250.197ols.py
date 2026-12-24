import sys, os, json, math, numpy as np
sys.path.insert(0, os.path.expanduser('~/far-above/art'))
from kit import check
m = json.load(open(os.path.expanduser('~/far-above/data/refs/bailey-hall/measure.json'))); o = np.array(m['origin']); P = check.points('bailey-hall', o)[:, :3] - o; r = math.radians(.27); c, s = math.cos(r), math.sin(r); X, Y, Z = P[:, 0] * c + P[:, 1] * s, -P[:, 0] * s + P[:, 1] * c, P[:, 2]
# fit the horseshoe: eave points z 8.9..9.2
for lo, hi, r0 in ((8.85, 9.2, 23), (13.2, 13.6, 19.9), (19.0, 20.0, 11)):
    g = (Z > lo) & (Z < hi) & (Y < -3) & (np.hypot(X, Y + .85) > r0 - .8) & (np.hypot(X, Y + .85) < r0 + .6) & ((Y > -20) | (r0 < 21)); a, b = X[g], Y[g]; best = min(((np.percentile(np.abs(np.hypot(a - x0, b - y0) - R), 50), x0, y0, R) for x0 in np.arange(-.3, .31, .1) for y0 in np.arange(-3, 1.5, .1) for R in np.arange(r0 - .6, r0 + .6, .05))); print('ring z', lo, hi, 'n', g.sum(), 'median err, x0, y0, R', np.round(best, 2))
    g2 = (Z > lo) & (Z < hi) & (Y > 0) & (Y < 10) & (abs(X) > r0 - .8) & (abs(X) < r0 + .6); print('   straight part x: W', np.round(np.percentile(X[g2 & (X < 0)], [5, 50, 95]), 2), 'E', np.round(np.percentile(X[g2 & (X > 0)], [5, 50, 95]), 2))
YC = float(sys.argv[1]) if len(sys.argv) > 1 else -.85
for side in (1, -1):
    g = (Z > 2.7) & (Z < 7.9) & (X * side > 5) & (Y < 10.4); rr = np.where(Y > YC, X * side, np.hypot(X, Y - YC)); g &= (rr > 20.3) & (rr < 22.3); S = np.where(Y > YC, YC - Y, 21.2 * np.arctan2(YC - Y, X * side)); print('side', side)
    for q in np.argsort(S[g]): print(f'   s {S[g][q]:6.2f}  deg {math.degrees(S[g][q] / 21.2):5.1f}  r {rr[g][q]:.2f} z {Z[g][q]:.2f}  xy {X[g][q]:.2f} {Y[g][q]:.2f}')
