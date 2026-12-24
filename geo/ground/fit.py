"""Clean outlines from noisy traces: best chain of straight pieces (least squares inside each, a price for every extra piece), corners where the fitted lines meet, gentle bends rounded."""
import numpy as np, numba as nb
@nb.njit(cache=True)
def _dp(p, lam, sig, mx):
    n = len(p); c = np.zeros((n+1, 5))
    for i in range(n): x, y = p[i]; c[i+1] = c[i]+np.array([x, y, x*x, y*y, x*y])
    best = np.full(n, 1e18); prev = np.zeros(n, np.int64); best[0] = 0.
    for j in range(1, n):
        for i in range(max(0, j-mx), j):
            m = j-i+1; s = c[j+1]-c[i]; a, b = s[0]/m, s[1]/m; xx, yy, xy = s[2]/m-a*a, s[3]/m-b*b, s[4]/m-a*b; e = max(.5*(xx+yy-np.sqrt((xx-yy)**2+4*xy*xy)), 0.)*m
            v = best[i]+e/(sig*sig)+lam
            if v < best[j]: best[j] = v; prev[j] = i
    k = [n-1]
    while k[-1] > 0: k.append(prev[k[-1]])
    return np.array(k[::-1])
def _line(q):
    m = q.mean(0); u, s, vt = np.linalg.svd(q-m, full_matrices=False); d = vt[0]; d = d if (q[-1]-q[0])@d > 0 else -d; return m, d
def _meet(a, b, at, lim):
    (m, d), (n, e) = a, b; c = d[0]*e[1]-d[1]*e[0]
    if abs(c) > .17:
        t = ((n[0]-m[0])*e[1]-(n[1]-m[1])*e[0])/c; x = m+d*t
        if np.linalg.norm(x-at) < lim: return x
    return (m+d*((at-m)@d)+n+e*((at-n)@e))/2
def seglines(p, closed=False, sig=.12, lam=6., mx=400, lim=1.2):
    """p (n,2) evenly spaced trace -> fewer points on straight pieces"""
    p = np.asarray(p, float)
    if closed:
        p = p[:-1] if np.allclose(p[0], p[-1]) else p
        if len(p) < 8: return np.vstack([p, p[:1]])
        # start at the sharpest corner so that the seam is a true vertex
        k = 4; a = p-np.roll(p, k, 0); b = np.roll(p, -k, 0)-p; t = np.abs(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0])/(np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1)+1e-9)+(((a*b).sum(1) < 0)*1.); p = np.roll(p, -int(t.argmax()), 0); p = np.vstack([p, p[:1]])
    if len(p) < 4: return p
    k = _dp(p, lam, sig, mx); L = [_line(p[a:b+1]) if b-a > 1 else (p[[a, b]].mean(0), (p[b]-p[a])/(np.linalg.norm(p[b]-p[a])+1e-9)) for a, b in zip(k[:-1], k[1:])]; o = []
    e = lambda l, x: l[0]+l[1]*((x-l[0])@l[1])
    if closed: o.append(_meet(L[-1], L[0], p[0], lim))
    else: o.append(e(L[0], p[0]))
    for i in range(1, len(k)-1): o.append(_meet(L[i-1], L[i], p[k[i]], lim))
    o.append(o[0] if closed else e(L[-1], p[-1])); return np.array(o)
def rounded(p, closed=False, sharp=28., step=1.2, rounds=2):
    """bends of less than `sharp` degrees become curves (corner cutting), sharper corners stay"""
    p = np.asarray(p, float)
    for _ in range(rounds):
        n = len(p); q = p[:-1] if closed else p; m = len(q)
        if m < 3: return p
        d = np.roll(q, -1, 0)-q; a = np.degrees(np.arctan2(d[:, 1], d[:, 0])); t = np.abs((a-np.roll(a, 1)+180) % 360-180); l = np.linalg.norm(d, axis=1); o = []
        for i in range(m):
            if (not closed and i in (0, m-1)) or t[i] > sharp or t[i] < 1.5: o.append(q[i]); continue
            r0, r1 = min(.25*l[i-1], 2.5), min(.25*l[i], 2.5); o += [q[i]-d[i-1]/(l[i-1]+1e-9)*r0, q[i]+d[i]/(l[i]+1e-9)*r1]
        p = np.array(o+([o[0]] if closed else []))
    return p
def resample(p, step):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(np.ceil(s[-1]/step))+1); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1), t
