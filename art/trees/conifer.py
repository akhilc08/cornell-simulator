"""Conifers: a straight leader, branches in whorls or singly, side shoots left and right, all by species habit. Returns the same arrays as growth.py. z up, metres.
con = dict(gap whorl spacing, n per whorl, inter single branches between, pitch degrees above the horizon at base, middle, top, arc (sag along the branch, lift at its tip),
           side spacing of side shoots, sa their angle, sl length share, smax longest, hang degrees they drop, u0 bare inner share, miss share of missing branches, var spread of lengths, up side shoots lift, sub third order)"""
import numpy as np
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def conifer(c, rng):
    H, R, base, k = c['h'], c['r'], c['base'], c['con']; P = []; par = []; od = []; st = .22 if H > 9 else .12
    def add(p, j, o): P.append(p); par.append(j); od.append(o); return len(P) - 1
    lean = rng.normal(0, k.get('lean', .006), 2); n = int(H / st); z = np.arange(n + 1) * H / n; w = np.cumsum(rng.normal(0, k.get('wob', .004) * st * 4, (n + 1, 2)), 0); tr = []
    for i in range(n + 1): tr.append(add(np.array([lean[0] * z[i] + w[i, 0], lean[1] * z[i] + w[i, 1], z[i]]), tr[-1] if tr else -1, 0))
    prof = np.array(c['prof']); width = lambda t: np.interp(t, np.linspace(0, 1, len(prof)), prof) * R; b = rng.uniform(0, 6.28); zz = max(base, .10); lob = rng.uniform(0, 6.28, 3); L_ = c['lob']
    levels = []
    while zz < H - .10:
        t = (zz - base) / (H - base); g = k['gap'] * (1.12 - .5 * t) * rng.uniform(.75, 1.25); m = int(rng.integers(k['n'][0], k['n'][1] + 1)); levels += [(zz + rng.normal(0, .03), 1.)] * m
        for q in range(int(k['inter'] * (1 if t < .85 else .4) + rng.uniform())): levels.append((zz + g * rng.uniform(.2, .9), rng.uniform(.35, .75)))
        zz += g
    whorl = -1
    for zb, sc in levels:
        t = np.clip((zb - base) / (H - base), 0, 1)
        if rng.uniform() < k['miss'] * (1 if sc == 1 else 1.4) * (1 - .5 * t): b += 2.4; continue
        b += 2.39996 + rng.normal(0, .25); L = width(t) * sc * rng.uniform(1 - k['var'], 1 + k['var'] * .35) * (1 + L_ * np.cos(2 * b + lob[0]) + L_ * np.cos(3 * b + lob[1] + 4 * t)); L = max(L / (np.cos(np.radians(np.interp(t, [0, .5, 1], k['pitch']))) if k.get('steep') else 1), .12); j = tr[min(n, max(1, int(round(zb / H * n))))]
        pit = np.radians(np.interp(t, [0, .5, 1], k['pitch']) + rng.normal(0, k.get('pj', 6))); m = max(2, int(L / (st * .95))); hd = np.array([np.cos(b), np.sin(b), 0]); sd = np.array([-np.sin(b), np.cos(b), 0]); p = P[j] * 1.; ids = [j]; dirs = []; dev = 0.; sagk = np.radians(k['arc'][0]) * min(1, L / 2.5) * (1 - .6 * t); lift = np.radians(k['arc'][1]) * min(1., L / 1.2)
        for q in range(m):
            u = (q + .5) / m; dev += rng.normal(0, .035); a = pit + sagk * np.sin(min(u * 1.25, 1) * np.pi / 2) + lift * max(u - .45, 0) / .55; d = nz(hd * np.cos(a) + sd * np.sin(dev) + np.array([0, 0, np.sin(a)])); p = p + d * L / m; p[2] = min(max(p[2], .12), H); ids.append(add(p, ids[-1], 1)); dirs.append(d)
        # side shoots
        s = k['u0'] * L + rng.uniform(0, k['side']); sg = 1
        while s < L - .04:
            u = s / L; q = min(m, 1 + int(u * m)); sg = -sg; l = min(L * k['sl'] * (1.08 - u) ** .8 + .10, k['smax']) * rng.uniform(.6, 1.15) * min(1, .35 + u * 1.6)
            if rng.uniform() > k['miss'] * .6 and l > .07:
                a = np.radians(k['sa'] + rng.normal(0, 7)); d = dirs[q - 1]; f = nz(d * np.cos(a) + sg * nz(np.cross([0, 0, 1.], d)) * np.sin(a) + np.array([0, 0, k['up']])); hang = np.radians(k['hang']) * rng.uniform(.6, 1.25) * (1 - .7 * t); mm = max(1, int(l / st * 1.05 + .5)); r = ids[q]; pp = P[r] * 1.
                for e in range(mm):
                    y = (e + .6) / mm; h = -np.sin(min(hang * min(1, y * 1.6), 1.5)); f2 = nz(f * [np.sqrt(max(1 - h * h, .02)), np.sqrt(max(1 - h * h, .02)), 1] + np.array([0, 0, h])) if hang > 0 else nz(f + np.array([0, 0, k['up'] * y])); pp = pp + f2 * l / mm; pp[2] = max(pp[2], .06); r = add(pp, r, 2)
                    if k['sub'] and l > k['sub'] and e < mm - 1:
                        for sg2 in (1, -1):
                            if rng.uniform() < .75: ff = nz(f2 * .7 + sg2 * nz(np.cross([0, 0, 1.], f2) + 1e-6) * .75 + np.array([0, 0, k['up'] * .7])); add(np.maximum(pp + ff * min(.34, l * .35) * rng.uniform(.7, 1.2), [-1e9, -1e9, .06]), r, 3)
            s += k['side'] * rng.uniform(.7, 1.3)
    return np.array(P), np.array(par), np.array(od), np.zeros(len(P), int)
