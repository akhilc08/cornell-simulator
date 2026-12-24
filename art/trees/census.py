"""What shapes the real trees have: per species, quantiles of height, r/h, base/h and trunk, from gen/trees/trees.bin. For choosing variants."""
import json, os, numpy as np
G = os.path.expanduser('~/far-above/web/public/gen/trees/'); J = json.load(open(G + 'trees.json')); n = J['count']; S = J['stride']; b = np.fromfile(G + 'trees.bin', np.uint8).reshape(n, S); f = {k: v[1] for k, v in J['fields'].items()}
x = J['origin'][0] + b[:, f['x']:f['x'] + 2].copy().view('<u2')[:, 0] * .1; y = J['origin'][1] + b[:, f['y']:f['y'] + 2].copy().view('<u2')[:, 0] * .1; h = b[:, f['h']] * .2; r = b[:, f['r']] * .06; ba = b[:, f['base']] * .1; d = b[:, f['dbh']] * .01; sp = b[:, f['sp']]; fl = b[:, f['flags']]
core = (np.abs(x - 100) < 900) & (np.abs(y - 100) < 700); woods = (fl & 8) > 0
q = lambda a: ' '.join('%5.2f' % v for v in np.percentile(a, [10, 50, 90]))
print('%-15s %6s | %-17s | %-17s | %-17s | %-17s' % ('campus, h > 5', 'n', 'height', 'r/h', 'base/h', 'dbh'))
for i, k in enumerate(J['species']):
    for t, m in (('open', core & ~woods), ('woods', core & woods)):
        m = m & (sp == i) & (h > 5)
        if m.sum() > 25: print('%-15s %6d | %s | %s | %s | %s' % (k + ' ' + t, m.sum(), q(h[m]), q(r[m] / h[m]), q(ba[m] / h[m]), q(d[m])))
m = (x > -50) & (x < 176) & (y > -10) & (y < 390) & (h > 9); print('Arts Quad, h > 9:', m.sum()); o = np.argsort(-h[m])[:45]
for i in np.nonzero(m)[0][o]: print('%-14s x %6.1f y %6.1f h %4.1f r %4.1f base %4.1f dbh %.2f' % (J['species'][sp[i]], x[i], y[i], h[i], r[i], ba[i], d[i]))
