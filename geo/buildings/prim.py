"""Roof primitives fitted to survey points. A primitive is a rectangle in the building's own axes (u, v) and a concave roof z = min_k(a u + b v + c).
Types: 0 flat, 1 shed, 2 gable, 3 hip, 4 one-end hip, 5 hip with a flat top (mansard, deck), 6 gambrel."""
import numpy as np, numba as nb
TAU = 0.30          # truncation of the loss, metres
NAMES = ["flat", "shed", "gable", "hip", "halfhip", "deck", "gambrel"]
QS = np.array([0.5, 0.42, 0.58, 0.34, 0.66])
PEN = np.array([1.0, 3.2, 2.2, 2.8, 3.2, 4.2, 5.0])

@nb.njit(cache=True, fastmath=True)
def loss2(d, z, e, s):
    t = TAU * TAU; L = 0.0
    for i in range(len(d)):
        r = z[i] - e - s * d[i]; r *= r; L += r if r < t else t
    return L

@nb.njit(cache=True, fastmath=True)
def lin(d, z, hyp, smin, smax, seed):
    """robust z = e + s d by random pairs, then least squares on the inliers"""
    n = len(d); best = 1e18; be = bs = 0.0; x = seed
    for h in range(hyp):
        x = (x * 1103515245 + 12345) & 0x7fffffff; i = x % n; x = (x * 1103515245 + 12345) & 0x7fffffff; j = x % n; q = d[j] - d[i]
        if abs(q) < 0.4: continue
        s = (z[j] - z[i]) / q
        if s < smin or s > smax: continue
        e = z[i] - s * d[i]; L = loss2(d, z, e, s)
        if L < best: best, be, bs = L, e, s
    if best > 1e17: return best, be, bs
    for w in (0.25, 0.15, 0.12):
        m = 0; sd = sz = sdd = sdz = 0.0
        for i in range(n):
            if abs(z[i] - be - bs * d[i]) < w: m += 1; sd += d[i]; sz += z[i]; sdd += d[i]*d[i]; sdz += d[i]*z[i]
        q = m * sdd - sd * sd
        if m < 4 or q < 1e-6: break
        s = (m * sdz - sd * sz) / q; e = (sz - s * sd) / m
        if s < smin or s > smax: break
        L = loss2(d, z, e, s)
        if L <= best * 1.02: best, be, bs = L, e, s
    return best, be, bs

@nb.njit(cache=True)
def setp(P, i, a, b, c): P[i, 0] = a; P[i, 1] = b; P[i, 2] = c

@nb.njit(cache=True, fastmath=True)
def level(z):
    """robust constant: densest 0.24 m window, then its mean"""
    q = np.sort(z); n = len(q); j = 0; b = -1; bi = 0; bj = 0
    for i in range(n):
        while q[i] - q[j] > 0.24: j += 1
        if i - j > b: b, bi, bj = i - j, j, i
    c = q[bi:bj+1].mean(); L = 0.0; t = TAU * TAU
    for i in range(n): r = (z[i] - c) ** 2; L += r if r < t else t
    return L, c

@nb.njit(cache=True, fastmath=True)
def fit(U, V, Z, u0, u1, v0, v1, hyp, full, wt, seed=7):
    """best primitive on [u0,u1]x[v0,v1]. Returns type, planes (5,3), number of planes, mean loss, score"""
    n = len(Z); P = np.zeros((5, 3)); bt, bk, bl, bs = 0, 1, 1e9, 1e18; ne = n * wt; a = u1 - u0; b = v1 - v0
    def score(L, t): return ne * np.log((L / n + 0.002) / 0.002) + 7.0 * PEN[t]
    L, c = level(Z); s = score(L, 0)
    if s < bs: bt, bk, bl, bs = 0, 1, L / n, s; setp(P, 0, 0, 0, c)
    if n < 8 or min(a, b) < 1.2: return bt, P, bk, bl, bs
    du = np.minimum(U - u0, u1 - U); dv = np.minimum(V - v0, v1 - V)
    # sheds
    for k in range(2):
        d = (U - u0) if k == 0 else (V - v0); w = a if k == 0 else b
        L, e, g = lin(d, Z, hyp, -1.2, 1.2, seed); s = score(L, 1) + (9 if abs(g) < 0.035 else 0) + (6 if w > 11 and abs(g) > .3 else 0)
        if s < bs:
            bt, bk, bl, bs = 1, 1, L / n, s
            if k == 0: setp(P, 0, g, 0, e - g * u0)
            else: setp(P, 0, 0, g, e - g * v0)
    # gables, ridge along u (k = 0) or v (k = 1)
    for k in range(2):
        W, w0, w1, w = (V, v0, v1, b) if k == 0 else (U, u0, u1, a)
        if w < 2.2: continue
        for iq in range(5 if full else 1):
            q = QS[iq]; r = w0 + q * w; d = -np.abs(W - r); L, e, g = lin(d, Z, hyp, 0.12, 2.2, seed); s = score(L, 2) + (0 if q == 0.5 else 5 + 30 * abs(q - .5)) + (4 if (w > (b if k else a) * 1.35) else 0)
            if s < bs:
                bt, bk, bl, bs = 2, 2, L / n, s
                if k == 0: setp(P, 0, 0, g, e - g * r); setp(P, 1, 0, -g, e + g * r)
                else: setp(P, 0, g, 0, e - g * r); setp(P, 1, -g, 0, e + g * r)
        if full and w > 3.0:
            for iq in range(7):
                r = w0 + (0.2 + 0.1 * iq) * w; lo = W < r; hi = ~lo
                if lo.sum() < 8 or hi.sum() < 8: continue
                L1, e1, g1 = lin(W[lo] - r, Z[lo], hyp, 0.1, 2.4, seed); L2, e2, g2 = lin(W[hi] - r, Z[hi], hyp, -2.4, -0.1, seed)
                if L1 > 1e17 or L2 > 1e17: continue
                x = (e2 - e1) / (g1 - g2)
                if x + r < w0 + .12 * w or x + r > w1 - .12 * w: continue
                L = 0.0; T = TAU * TAU
                for i in range(n): d_ = W[i] - r; q_ = (Z[i] - min(e1 + g1 * d_, e2 + g2 * d_)) ** 2; L += q_ if q_ < T else T
                s = score(L, 2) + 7
                if s < bs:
                    bt, bk, bl, bs = 2, 2, L / n, s
                    if k == 0: setp(P, 0, 0, g1, e1 - g1 * r); setp(P, 1, 0, g2, e2 - g2 * r)
                    else: setp(P, 0, g1, 0, e1 - g1 * r); setp(P, 1, g2, 0, e2 - g2 * r)
    if min(a, b) > 3.0:
        # hips: both ends, or one end only
        for k in range(5):
            if k == 0: d = np.minimum(du, dv)
            elif k == 1: d = np.minimum(dv, U - u0)
            elif k == 2: d = np.minimum(dv, u1 - U)
            elif k == 3: d = np.minimum(du, V - v0)
            else: d = np.minimum(du, v1 - V)
            t = 3 if k == 0 else 4; L, e, g = lin(d, Z, hyp, 0.12, 2.6, seed); s = score(L, t)
            if s < bs:
                bt, bl, bs = t, L / n, s; m = 0
                if k in (0, 1, 3, 4) : setp(P, m, g, 0, e - g * u0); m += 1
                if k in (0, 2, 3, 4) : setp(P, m, -g, 0, e + g * u1); m += 1
                if k in (0, 1, 2, 3) : setp(P, m, 0, g, e - g * v0); m += 1
                if k in (0, 1, 2, 4) : setp(P, m, 0, -g, e + g * v1); m += 1
                bk = m
            if full and (k == 0):
                # flat deck on top: try caps between the levels
                q = np.sort(Z)
                for f in (0.35, 0.5, 0.65, 0.8, 0.9):
                    c = q[int(f * (n - 1))]; lo = Z < c - 0.12
                    if lo.sum() < 10: continue
                    L2, e2, g2 = lin(d[lo], Z[lo], hyp, 0.25, 4.0, seed)
                    if L2 > 1e17: continue
                    c = level(Z[Z >= c - 0.12])[1]; L = 0.0; T = TAU * TAU
                    for i in range(n): r = (Z[i] - min(e2 + g2 * d[i], c)) ** 2; L += r if r < T else T
                    s = score(L, 5)
                    if s < bs and (c - e2) / g2 < 0.42 * min(a, b) and (c - e2) / g2 > .35:
                        bt, bk, bl, bs = 5, 5, L / n, s; setp(P, 0, g2, 0, e2 - g2 * u0); setp(P, 1, -g2, 0, e2 + g2 * u1); setp(P, 2, 0, g2, e2 - g2 * v0); setp(P, 3, 0, -g2, e2 + g2 * v1); setp(P, 4, 0, 0, c)
        if full:
            for k in range(2):           # gambrel: steep below, shallow above
                D, w0, w1 = (dv, v0, v1) if k == 0 else (du, u0, u1); w = w1 - w0
                if w < 5: continue
                for f in (0.14, 0.2, 0.26):
                    q = f * w; lo = D < q; hi = ~lo
                    if lo.sum() < 10 or hi.sum() < 10: continue
                    L1, e1, g1 = lin(D[lo], Z[lo], hyp, 0.8, 5.0, seed); L2, e2, g2 = lin(D[hi], Z[hi], hyp, 0.15, 0.8, seed)
                    if L1 > 1e17 or L2 > 1e17 or g1 < g2 * 1.6: continue
                    L = 0.0; T = TAU * TAU
                    for i in range(n): r = (Z[i] - min(e1 + g1 * D[i], e2 + g2 * D[i])) ** 2; L += r if r < T else T
                    s = score(L, 6)
                    if s < bs:
                        bt, bk, bl, bs = 6, 4, L / n, s
                        for m, (e, g) in enumerate(((e1, g1), (e2, g2))):
                            if k == 0: setp(P, 2*m, 0, g, e - g * w0); setp(P, 2*m+1, 0, -g, e + g * w1)
                            else: setp(P, 2*m, g, 0, e - g * w0); setp(P, 2*m+1, -g, 0, e + g * w1)
    return bt, P, bk, bl, bs

@nb.njit(cache=True, fastmath=True)
def refine_gable(W, Z, P, ax, r0):
    """free both slopes and the ridge line of a gable; snap to symmetric when close. ax = 1 slopes along v, 0 along u"""
    out = P.copy(); fitd = np.zeros((2, 2)); ok = True
    for k in range(2):
        g, c = P[k, ax], P[k, 2]; o = 1 - k
        for w in (0.3, 0.18, 0.14):
            m = 0; sx = sz = sxx = sxz = 0.0; lo = 1e9; hi = -1e9
            for i in range(len(Z)):
                z = g * W[i] + c
                if z <= P[o, ax] * W[i] + P[o, 2] + 0.02 and abs(Z[i] - z) < w: m += 1; sx += W[i]; sz += Z[i]; sxx += W[i]*W[i]; sxz += W[i]*Z[i]; lo = min(lo, W[i]); hi = max(hi, W[i])
            q = m * sxx - sx * sx
            if m < 10 or hi - lo < 1.4 or q < 1e-6: ok = False; break
            g = (m * sxz - sx * sz) / q; c = (sz - g * sx) / m
        fitd[k, 0] = g; fitd[k, 1] = c
    if not ok or fitd[0, 0] < .05 or fitd[1, 0] > -.05: return out, False
    g1, c1, g2, c2 = fitd[0, 0], fitd[0, 1], -fitd[1, 0], fitd[1, 1]; r = (c2 - c1) / (g1 + g2)
    if abs(g1 - g2) < 0.09 * max(g1, g2) + 0.03:
        g = (g1 + g2) / 2; zr = (g1 * r + c1); g1 = g2 = g
        if abs(r - r0) < 0.3: r = r0
        c1 = zr - g * r; c2 = zr + g * r
    out[0] = 0; out[1] = 0; out[0, ax] = g1; out[0, 2] = c1; out[1, ax] = -g2; out[1, 2] = c2
    return out, True

@nb.njit(cache=True, fastmath=True)
def evalp(P, k, U, V):
    z = np.empty(len(U))
    for i in range(len(U)):
        m = 1e9
        for j in range(k): m = min(m, P[j, 0] * U[i] + P[j, 1] * V[i] + P[j, 2])
        z[i] = m
    return z
