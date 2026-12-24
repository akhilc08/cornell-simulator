"""Growth of a crown from measured limbs, bud by bud, year by year. Buds see the free points of the crown inside a cone in front of them; each point feeds only the
nearest bud (cosc: half angle of the cone of side buds, cosa: of leaders, narrower, so that they stop at the crown's edge and do not turn along it); vigour runs from the root to the buds that see something (Palubicki et al. 2009, free points = where the lidar found crown). z up, metres."""
import numpy as np
from numba import njit

@njit(cache=True, fastmath=True)
def _n(x, y, z):
    l = 1. / max(np.sqrt(x * x + y * y + z * z), 1e-9); return x * l, y * l, z * l
@njit(cache=True, fastmath=True)
def _perp(dx, dy, dz, rx, ry, rz):
    q = dx * rx + dy * ry + dz * rz; return _n(rx - q * dx, ry - q * dy, rz - q * dz)
@njit(cache=True, fastmath=True)
def _rot(dx, dy, dz, rx, ry, rz, a):
    c = np.cos(a); s = np.sin(a); cx = dy * rz - dz * ry; cy = dz * rx - dx * rz; cz = dx * ry - dy * rx; return rx * c + cx * s, ry * c + cy * s, rz * c + cz * s

@njit(cache=True, fastmath=True)
def grow(P0, par0, open0, A, seed, K, il, ang, angs, opp, rp, cosc, cosa, rho, alpha, lam, xi, up, wob, nmax, vmin, acro, floor, cx, cy, cz, out, maxn, big0):
    """open0[i]: number of side buds that may sprout on a measured limb node. floor: no growth below it. Returns P, par, year (0 = measured), order"""
    np.random.seed(seed); n0 = len(P0); P = np.zeros((maxn, 3)); P[:n0] = P0; par = np.full(maxn, -1, np.int64); par[:n0] = par0; D = np.zeros((maxn, 3)); Rf = np.zeros((maxn, 3)); mn = np.full(maxn, -1, np.int64)
    B = np.zeros((maxn, 2), np.int8); born = np.zeros(maxn, np.int16); od = np.zeros(maxn, np.int16); lat = np.zeros(maxn, np.bool_); N = n0; best = np.zeros(n0)
    for i in range(n0):
        p = par[i]
        if p < 0: D[i, 2] = 1.; Rf[i, 0] = 1.; continue
        D[i, 0], D[i, 1], D[i, 2] = _n(P[i, 0] - P[p, 0], P[i, 1] - P[p, 1], P[i, 2] - P[p, 2]); a, b, c = _perp(D[i, 0], D[i, 1], D[i, 2], Rf[p, 0], Rf[p, 1], Rf[p, 2]); Rf[i, 0], Rf[i, 1], Rf[i, 2] = _rot(D[i, 0], D[i, 1], D[i, 2], a, b, c, 1.5708 if opp else 2.4)
        if big0[i] > best[p]: best[p] = big0[i]; mn[p] = i
        B[i, 0] = 1 if open0[i] > 0 else 0; B[i, 1] = 1 if open0[i] > 1 else 0
    for i in range(1, n0): lat[i] = mn[par[i]] != i; od[i] = od[par[i]] + (1 if lat[i] else 0)
    m = len(A); alive = np.ones(m, np.bool_); lo = np.array([A[:, 0].min() - rp, A[:, 1].min() - rp, A[:, 2].min() - rp]); gx = int((A[:, 0].max() - lo[0]) / rp) + 2; gy = int((A[:, 1].max() - lo[1]) / rp) + 2; gz = int((A[:, 2].max() - lo[2]) / rp) + 2
    ac = np.zeros(m, np.int64); cnt = np.zeros(gx * gy * gz + 1, np.int64)
    for a in range(m): ac[a] = (int((A[a, 2] - lo[2]) / rp) * gy + int((A[a, 1] - lo[1]) / rp)) * gx + int((A[a, 0] - lo[0]) / rp); cnt[ac[a] + 1] += 1
    cs = np.cumsum(cnt); ai = np.zeros(m, np.int64); fill = cs.copy()
    for a in range(m): ai[fill[ac[a]]] = a; fill[ac[a]] += 1
    maxb = maxn * 2; bi = np.zeros(maxb, np.int64); bk = np.zeros(maxb, np.int8); bd = np.zeros((maxb, 3)); V = np.zeros((maxb, 3)); C = np.zeros(maxb); nxt = np.zeros(maxb, np.int64); new = np.zeros((maxn, 3)); nn = n0
    new[:n0] = P0
    for year in range(1, K + 1):
        # clear the free points round last year's growth
        for q_ in range(nn):
            x, y, z = new[q_, 0], new[q_, 1], new[q_, 2]; i0 = int(np.floor((x - lo[0]) / rp)); j0 = int(np.floor((y - lo[1]) / rp)); k0 = int(np.floor((z - lo[2]) / rp))
            for k in range(max(0, k0 - 1), min(gz, k0 + 2)):
                for j in range(max(0, j0 - 1), min(gy, j0 + 2)):
                    for i in range(max(0, i0 - 1), min(gx, i0 + 2)):
                        c = (k * gy + j) * gx + i
                        for q in range(cs[c], cs[c + 1]):
                            a = ai[q]
                            if alive[a] and (A[a, 0] - x) ** 2 + (A[a, 1] - y) ** 2 + (A[a, 2] - z) ** 2 < rho * rho: alive[a] = False
        nn = 0; nb = 0; head = np.full(gx * gy * gz, -1, np.int64)
        for i in range(N):
            for k in range(3):
                if k == 0:
                    if mn[i] >= 0: continue
                    dx, dy, dz = D[i, 0], D[i, 1], D[i, 2]
                else:
                    if B[i, k - 1] != 1: continue
                    if born[i] > 0 and year - born[i] > 5: B[i, k - 1] = 0; continue
                    aa = ang + angs * np.random.normal(); s = np.sin(aa) * (1. if k == 1 else -1.); c = np.cos(aa); dx, dy, dz = _n(D[i, 0] * c + Rf[i, 0] * s, D[i, 1] * c + Rf[i, 1] * s, D[i, 2] * c + Rf[i, 2] * s)
                a = int(np.floor((P[i, 0] - lo[0]) / rp)); b = int(np.floor((P[i, 1] - lo[1]) / rp)); c_ = int(np.floor((P[i, 2] - lo[2]) / rp))
                if a < 0 or b < 0 or c_ < 0 or a >= gx or b >= gy or c_ >= gz or nb >= maxb - 1: continue
                bi[nb] = i; bk[nb] = k; bd[nb, 0] = dx; bd[nb, 1] = dy; bd[nb, 2] = dz; V[nb] = 0; C[nb] = 0; h = (c_ * gy + b) * gx + a; nxt[nb] = head[h]; head[h] = nb; nb += 1
        left = 0
        for a in range(m):
            if not alive[a]: continue
            left += 1; x, y, z = A[a, 0], A[a, 1], A[a, 2]; i0 = int((x - lo[0]) / rp); j0 = int((y - lo[1]) / rp); k0 = int((z - lo[2]) / rp); bd2 = rp * rp; bb = -1
            for k in range(max(0, k0 - 1), min(gz, k0 + 2)):
                for j in range(max(0, j0 - 1), min(gy, j0 + 2)):
                    for i in range(max(0, i0 - 1), min(gx, i0 + 2)):
                        q = head[(k * gy + j) * gx + i]
                        while q >= 0:
                            t = bi[q]; dx = x - P[t, 0]; dy = y - P[t, 1]; dz = z - P[t, 2]; d2 = dx * dx + dy * dy + dz * dz
                            if d2 < bd2 and d2 > 1e-6:
                                if dx * bd[q, 0] + dy * bd[q, 1] + dz * bd[q, 2] > (cosa if bk[q] == 0 else cosc) * np.sqrt(d2): bd2 = d2; bb = q
                            q = nxt[q]
            if bb >= 0: t = bi[bb]; l = 1 / np.sqrt(bd2); V[bb, 0] += (x - P[t, 0]) * l; V[bb, 1] += (y - P[t, 1]) * l; V[bb, 2] += (z - P[t, 2]) * l; C[bb] += 1
        Qm = np.zeros(N); Ql = np.zeros(N); Q = np.zeros(N); bq = np.zeros(nb)
        for q in range(nb):
            v = min(1., C[q] / 3.); bq[q] = v
            if bk[q] == 0: Qm[bi[q]] += v
            else: Ql[bi[q]] += v
        for i in range(N - 1, -1, -1):
            Q[i] = Qm[i] + Ql[i]; p = par[i]
            if p >= 0:
                if lat[i]: Ql[p] += Q[i]
                else: Qm[p] += Q[i]
        va = np.zeros(N); va[0] = alpha * Q[0]
        for i in range(1, N):
            p = par[i]; t = lam * Qm[p] + (1 - lam) * Ql[p]
            if t <= 0: continue
            va[i] = va[p] * (((1 - lam) * Q[i]) if lat[i] else (lam * Q[i])) / t
        N1 = N
        for q in range(nb):
            if C[q] == 0: continue
            i = bi[q]; t = lam * Qm[i] + (1 - lam) * Ql[i]; v = va[i] * bq[q] * ((lam if bk[q] == 0 else 1 - lam)) / max(t, 1e-9); n = int(v + np.random.random() * .6)
            if n < 1 or v < vmin: continue
            n = min(n, nmax); l = il * min(1.35, max(.7, v / n * .9)) * np.random.uniform(.85, 1.2); dx, dy, dz = bd[q, 0], bd[q, 1], bd[q, 2]; vx, vy, vz = _n(V[q, 0], V[q, 1], V[q, 2]); j = i; o = od[i] + (0 if bk[q] == 0 else 1)
            if bk[q] == 0: rx, ry, rz = Rf[i, 0], Rf[i, 1], Rf[i, 2]
            else: B[i, bk[q] - 1] = 0; rx, ry, rz = _perp(dx, dy, dz, np.random.normal(), np.random.normal(), np.random.normal())
            for g in range(n):
                if N >= maxn - 2: break
                ox, oy, oz = _n(P[j, 0] - cx, P[j, 1] - cy, P[j, 2] - cz); dx, dy, dz = _n(dx + xi * vx + out * ox + wob * np.random.normal(), dy + xi * vy + out * oy + wob * np.random.normal(), dz + xi * vz + out * oz + up + wob * np.random.normal())
                if P[j, 2] + dz * l < floor and dz < 0: dx, dy, dz = _n(dx, dy, .08)
                k = N; N += 1; P[k, 0] = P[j, 0] + dx * l; P[k, 1] = P[j, 1] + dy * l; P[k, 2] = P[j, 2] + dz * l; D[k, 0] = dx; D[k, 1] = dy; D[k, 2] = dz; par[k] = j; born[k] = year; od[k] = o; lat[k] = g == 0 and bk[q] != 0
                a_, b_, c__ = _perp(dx, dy, dz, rx, ry, rz); rx, ry, rz = _rot(dx, dy, dz, a_, b_, c__, 1.5708 if opp else 2.4 + .35 * np.random.normal()); Rf[k, 0] = rx; Rf[k, 1] = ry; Rf[k, 2] = rz
                if not (g == 0 and bk[q] != 0): mn[j] = k
                last = g == n - 1; B[k, 0] = 1 if last or np.random.random() < acro else 0; B[k, 1] = 1 if (opp and B[k, 0]) or (last and np.random.random() < .75) else 0; new[nn, 0] = P[k, 0]; new[nn, 1] = P[k, 1]; new[nn, 2] = P[k, 2]; nn += 1; j = k
        if N == N1 or left == 0: break
    return P[:N], par[:N], born[:N], od[:N], alive
