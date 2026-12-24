"""A roof as a few overlapping blocks. Each block is a rectangle in the building's axes with a simple roof (types in prim.py); the roof you see is the
highest of them at every point, so an L, T or cross plan is two or three gables running into each other and a dormer is a small gable on a big one.
Blocks are added one at a time where they explain the most survey points, then every edge, slope and type is re-tried until nothing improves.
  fit(F, U, V, Z, W, G, ...) -> [Block]    costs are negative log likelihoods: a point off by more than 30 cm costs 7, a block about 40."""
import math, numpy as np, numba as nb
from scipy import ndimage as ndi
from shapely.geometry import Polygon, box
from shapely import contains_xy
import prim
SIG2 = 2*.08**2; TT = .30**2; LAM = 42.; CG = 5.; CU = 1.6; CO = 1.1
PEN = np.array([0., 7., 3., 4., 6., 13., 13.])          # on top of LAM, by type

@nb.njit(cache=True, fastmath=True)
def zrow(P, k, r, U, V, out):
    for i in range(len(U)):
        u = U[i]; v = V[i]
        if u < r[0] or u > r[1] or v < r[2] or v > r[3]: out[i] = -1e9; continue
        m = 1e9
        for j in range(k):
            q = P[j, 0]*u+P[j, 1]*v+P[j, 2]
            if q < m: m = q
        out[i] = m

@nb.njit(cache=True, fastmath=True)
def cost(s, z, w, kind):
    if kind == 0:
        if s < -1e8: return w*6.4
        d = z-s
        if d >= 0: d = d*d; return w*(d if d < TT else TT)/SIG2
        d = 1.5*d*d; return w*(d if d < 2*TT else 2*TT)/SIG2
    if kind == 1: return 0. if s < -1e8 else w*CG
    if kind == 2: return w*CU if s < -1e8 else 0.
    return 0. if s < -1e8 else w*CO

@nb.njit(cache=True, fastmath=True)
def energy(ZB, n, skip, row, Z, W, K):
    """total cost with block `skip` replaced by `row`"""
    E = 0.
    for i in range(len(Z)):
        s = row[i]
        for k in range(n):
            if k != skip and ZB[k, i] > s: s = ZB[k, i]
        E += cost(s, Z[i], W[i], K[i])
    return E

@nb.njit(cache=True, fastmath=True)
def top(ZB, n, skip, out):
    for i in range(ZB.shape[1]):
        s = -1e9
        for k in range(n):
            if k != skip and ZB[k, i] > s: s = ZB[k, i]
        out[i] = s

@nb.njit(cache=True, fastmath=True)
def hipset(P, r, e, g, m):
    """planes rising from the sides named by the bits of m (1 u0, 2 u1, 4 v0, 8 v1)"""
    k = 0
    if m & 1: P[k, 0] = g; P[k, 1] = 0; P[k, 2] = e-g*r[0]; k += 1
    if m & 2: P[k, 0] = -g; P[k, 1] = 0; P[k, 2] = e+g*r[1]; k += 1
    if m & 4: P[k, 0] = 0; P[k, 1] = g; P[k, 2] = e-g*r[2]; k += 1
    if m & 8: P[k, 0] = 0; P[k, 1] = -g; P[k, 2] = e+g*r[3]; k += 1
    return k
@nb.njit(cache=True, fastmath=True)
def side(U, V, r, m, d):
    for i in range(len(U)):
        q = 1e9
        if m & 1: q = min(q, U[i]-r[0])
        if m & 2: q = min(q, r[1]-U[i])
        if m & 4: q = min(q, V[i]-r[2])
        if m & 8: q = min(q, r[3]-V[i])
        d[i] = q

MASKS = np.array([15, 13, 14, 7, 11])
@nb.njit(cache=True, fastmath=True)
def propose(U, V, Z, r, hyp, full, seed, T, PP, KK, MM, LL):
    """robust candidate roofs on rectangle r from the points given. Returns how many; sorted out by the caller with the true cost"""
    n = len(Z); a = r[1]-r[0]; b = r[3]-r[2]; c = 0; d = np.empty(n)
    def put(t, k, m, L): T[c] = t; KK[c] = k; MM[c] = m; LL[c] = L/n
    L, z0 = prim.level(Z); PP[c] = 0; PP[c, 0, 2] = z0; put(0, 1, 0, L); c += 1
    if n < 6: return c
    for k in range(2):
        W = U if k == 0 else V; w0 = r[2*k]
        for i in range(n): d[i] = W[i]-w0
        L, e, g = prim.lin(d, Z, hyp, -1.1, 1.1, seed)
        if L < 1e17 and abs(g) > .03: PP[c] = 0; PP[c, 0, k] = g; PP[c, 0, 2] = e-g*w0; put(1, 1, k, L); c += 1
    for k in range(2):                       # gables: k = 0 ridge along u
        W, w0, w1 = (V, r[2], r[3]) if k == 0 else (U, r[0], r[1]); ax = 1-k; m = 12 if k == 0 else 3
        if w1-w0 < 1.4: continue
        side(U, V, r, m, d); L, e, g = prim.lin(d, Z, hyp, .1, 2.6, seed)
        if L < 1e17: PP[c] = 0; hipset(PP[c], r, e, g, m); put(2, 2, m, L); c += 1
        if full and w1-w0 > 2.4:             # ridge anywhere, slopes free
            bl = 1e18; bv = (0., 0., 0., 0., 0.)
            for iq in range(9):
                x = w0+(.1+.1*iq)*(w1-w0); lo = W < x; hi = ~lo
                if lo.sum() < 6 or hi.sum() < 6: continue
                L1, e1, g1 = prim.lin(W[lo]-x, Z[lo], hyp, .08, 2.8, seed); L2, e2, g2 = prim.lin(W[hi]-x, Z[hi], hyp, -2.8, -.08, seed)
                if L1 > 1e17 or L2 > 1e17: continue
                q = (e2-e1)/(g1-g2)
                if q+x < w0+.1*(w1-w0) or q+x > w1-.1*(w1-w0): continue
                L = 0.
                for i in range(n): t = W[i]-x; e_ = Z[i]-min(e1+g1*t, e2+g2*t); L += min(e_*e_, TT)
                if L < bl: bl = L; bv = (e1-g1*x, g1, e2-g2*x, g2, x)
            if bl < 1e17: PP[c] = 0; PP[c, 0, ax] = bv[1]; PP[c, 0, 2] = bv[0]; PP[c, 1, ax] = bv[3]; PP[c, 1, 2] = bv[2]; put(2, 2, 0, bl); c += 1
    if min(a, b) > 2.6:
        for q in range(5):
            m = MASKS[q]; side(U, V, r, m, d); L, e, g = prim.lin(d, Z, hyp, .1, 2.8, seed)
            if L < 1e17: PP[c] = 0; k = hipset(PP[c], r, e, g, m); put(3 if q == 0 else 4, k, m, L); c += 1
            if full and q == 0 and n > 20:
                S = np.sort(Z); bl = 1e18; bv = (0., 0., 0.)
                for f in (.3, .45, .6, .75, .88):
                    z1 = S[int(f*(n-1))]; lo = Z < z1-.12
                    if lo.sum() < 8: continue
                    L2, e2, g2 = prim.lin(d[lo], Z[lo], hyp, .25, 4.5, seed)
                    if L2 > 1e17: continue
                    z1 = prim.level(Z[Z >= z1-.12])[1]
                    if (z1-e2)/g2 > .45*min(a, b) or (z1-e2)/g2 < .3: continue
                    L = 0.
                    for i in range(n): e_ = Z[i]-min(e2+g2*d[i], z1); L += min(e_*e_, TT)
                    if L < bl: bl = L; bv = (e2, g2, z1)
                if bl < 1e17: PP[c] = 0; hipset(PP[c], r, bv[0], bv[1], 15); PP[c, 4] = 0; PP[c, 4, 2] = bv[2]; put(5, 5, 15, bl); c += 1
    if full and n > 24:
        for k in range(2):
            m = 12 if k == 0 else 3; w = b if k == 0 else a
            if w < 5: continue
            side(U, V, r, m, d); bl = 1e18; bv = (0., 0., 0., 0.)
            for f in (.12, .17, .22, .28):
                q = f*w; lo = d < q; hi = ~lo
                if lo.sum() < 8 or hi.sum() < 8: continue
                L1, e1, g1 = prim.lin(d[lo], Z[lo], hyp, .8, 6., seed); L2, e2, g2 = prim.lin(d[hi], Z[hi], hyp, .12, .8, seed)
                if L1 > 1e17 or L2 > 1e17 or g1 < 1.7*g2: continue
                L = 0.
                for i in range(n): e_ = Z[i]-min(e1+g1*d[i], e2+g2*d[i]); L += min(e_*e_, TT)
                if L < bl: bl = L; bv = (e1, g1, e2, g2)
            if bl < 1e17: PP[c] = 0; hipset(PP[c], r, bv[0], bv[1], m); hipset(PP[c, 2:], r, bv[2], bv[3], m); put(6, 4, m, bl); c += 1
    return c

@nb.njit(cache=True, fastmath=True)
def refit(t, m, P, k, r, U, V, Z, own):
    """least squares on the points a block owns, keeping its structure. Changes P in place"""
    n = len(Z); Q = P.copy(); d = np.empty(n)
    for w in (.34, .2):
        if t == 0:
            s = 0.; c = 0
            for i in range(n):
                if own[i] and abs(Z[i]-Q[0, 2]) < w: s += Z[i]; c += 1
            if c > 2: Q[0, 2] = s/c
        elif t == 1 or (t == 2 and m == 0):
            for j in range(k):
                ax = 1 if abs(Q[j, 1]) > abs(Q[j, 0]) else 0; c = 0; sx = sz = sxx = sxz = 0.; lo = 1e9; hi = -1e9
                for i in range(n):
                    x = U[i] if ax == 0 else V[i]; z = Q[j, ax]*x+Q[j, 2]
                    if not own[i] or abs(Z[i]-z) > w: continue
                    if k == 2 and z > Q[1-j, ax]*x+Q[1-j, 2]+.02: continue
                    c += 1; sx += x; sz += Z[i]; sxx += x*x; sxz += x*Z[i]; lo = min(lo, x); hi = max(hi, x)
                q = c*sxx-sx*sx
                if c > 8 and hi-lo > 1.2 and q > 1e-6: g = (c*sxz-sx*sz)/q; Q[j, ax] = g; Q[j, 2] = (sz-g*sx)/c
            if t == 2:
                ax = 1 if abs(Q[0, 1]) > abs(Q[0, 0]) else 0; g1 = Q[0, ax]; g2 = -Q[1, ax]
                if g1 < .05 or g2 < .05: return
                if abs(g1-g2) < .1*max(g1, g2)+.02:
                    x = (Q[1, 2]-Q[0, 2])/(g1+g2); zr = g1*x+Q[0, 2]; g = (g1+g2)/2; Q[0, ax] = g; Q[1, ax] = -g; Q[0, 2] = zr-g*x; Q[1, 2] = zr+g*x
        elif t in (2, 3, 4, 5):
            g = max(abs(Q[0, 0]), abs(Q[0, 1])); side(U, V, r, m, d); e = Q[0, 2]+(Q[0, 0]*(r[0] if m & 1 else r[1] if m & 2 else 0) if m & 3 else Q[0, 1]*(r[2] if m & 4 else r[3])); cap = Q[4, 2] if t == 5 else 1e9
            c = 0; sx = sz = sxx = sxz = 0.; lo = 1e9; hi = -1e9; sc = 0.; cc = 0
            for i in range(n):
                if not own[i]: continue
                z = e+g*d[i]
                if z > cap-.03:
                    if abs(Z[i]-cap) < w: sc += Z[i]; cc += 1
                    continue
                if abs(Z[i]-z) > w: continue
                c += 1; sx += d[i]; sz += Z[i]; sxx += d[i]*d[i]; sxz += d[i]*Z[i]; lo = min(lo, d[i]); hi = max(hi, d[i])
            q = c*sxx-sx*sx
            if c > 8 and hi-lo > .8 and q > 1e-6:
                g = (c*sxz-sx*sz)/q
                if g < .06: return
                e = (sz-g*sx)/c
            hipset(Q, r, e, g, m)
            if t == 5 and cc > 4: Q[4, 2] = sc/cc
        else: return
    P[:] = Q

class Block:
    def __init__(s, r, t, m, P, k): s.r = np.array(r, float); s.t = int(t); s.m = int(m); s.P = np.array(P, float).copy(); s.k = int(k)
    def z(s, u, v):
        u, v = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(v, float)); o = np.empty(len(u)); zrow(s.P, s.k, np.array([-1e9, 1e9, -1e9, 1e9]), u, v, o); return o
    def copy(s): return Block(s.r, s.t, s.m, s.P, s.k)
    @property
    def ridge(s):
        if s.t in (2, 6): return 0 if abs(s.P[0, 1]) > abs(s.P[0, 0]) else 1
        if s.t == 4: return 0 if (s.m & 12) == 12 else 1
        if s.t in (3, 5): return 0 if s.r[1]-s.r[0] >= s.r[3]-s.r[2] else 1
        return None
    @property
    def area(s): return (s.r[1]-s.r[0])*(s.r[3]-s.r[2])

class Fitter:
    """points: U, V, Z, weight W, kind K (0 roof or tree, 1 bare ground, 2 cell inside the outline, 3 cell outside it)"""
    def __init__(s, U, V, Z, W, K, lines, maxb=14, minw=1.5, step=1.0):
        s.U, s.V, s.Z, s.W, s.K = [np.ascontiguousarray(a) for a in (U.astype(float), V.astype(float), Z.astype(float), W.astype(float), K.astype(np.int64))]
        s.lines = lines; s.B = []; s.ZB = np.full((maxb+14, len(U)), -1e9); s.maxb = maxb; s.minw = minw; s.step = step; s.row = np.empty(len(U)); s.none = np.full(len(U), -1e9); s.lam = LAM; s.dorm = []; s.T = np.empty(24, np.int64); s.PP = np.zeros((24, 5, 3)); s.KK = np.empty(24, np.int64); s.MM = np.empty(24, np.int64); s.LL = np.empty(24); s.E = energy(s.ZB, 0, -1, s.none, s.Z, s.W, s.K); s.S = s.none.copy(); s.rng = np.random.default_rng(5)
    def prior(s, r, t, m):
        """what a block costs before any data: rectangles on the outline's own lines are cheaper"""
        c = s.lam+PEN[t]+(5 if t == 2 and m == 0 else 0)
        for k in range(4):
            q = s.lines[k//2]; c += 0 if len(q) and np.abs(q-r[k]).min() < .06 else 7.
        return c
    def put(s, i, b): zrow(b.P, b.k, b.r, s.U, s.V, s.ZB[i])
    def sync(s):
        for i, b in enumerate(s.B): s.put(i, b)
        s.E = energy(s.ZB, len(s.B), -1, s.none, s.Z, s.W, s.K); top(s.ZB, len(s.B), -1, s.S)
    def pts(s, r, S, cap):
        """roof points in r that nothing explains yet"""
        k = (s.K == 0) & (s.U >= r[0]) & (s.U <= r[1]) & (s.V >= r[2]) & (s.V <= r[3]) & ((s.Z > S+.16) | (S < -1e8) | (s.Z < S-.3)) & (s.W > .25); i = np.flatnonzero(k)
        if len(i) > cap: i = i[s.rng.permutation(len(i))[:cap]]
        return i
    def best(s, r, S, skip, hyp, full, cap=220, keep=3, idx=None):
        """best roof on rectangle r given the others. -> (energy including prior, Block) or None"""
        i = s.pts(r, S, cap) if idx is None else idx
        if len(i) < 4: return None
        r = np.array(r, float); c = propose(s.U[i], s.V[i], s.Z[i], r, hyp, full, int(s.rng.integers(1, 1 << 30)), s.T, s.PP, s.KK, s.MM, s.LL); q = s.LL[:c]*len(i)/SIG2+PEN[s.T[:c]]; out = None
        for j in np.argsort(q)[:keep]:
            zrow(s.PP[j], s.KK[j], r, s.U, s.V, s.row); E = energy(s.ZB, len(s.B), skip, s.row, s.Z, s.W, s.K)+s.prior(r, s.T[j], s.MM[j])
            if out is None or E < out[0]: out = (E, Block(r, s.T[j], s.MM[j], s.PP[j], s.KK[j]))
        return out
    def rects(s, S):
        """rectangles worth trying: all pairs of outline lines, one side free on a grid, and boxes round what is left over"""
        L0, L1 = s.lines; R = set(); mw = s.minw
        A = [(a, b) for i, a in enumerate(L0) for b in L0[i+1:] if b-a > mw]; B = [(a, b) for i, a in enumerate(L1) for b in L1[i+1:] if b-a > mw]
        if len(A)*len(B) > 900: A = sorted(A, key=lambda a: a[0]-a[1])[:30]; B = sorted(B, key=lambda a: a[0]-a[1])[:30]
        for a in A:
            for b in B: R.add((*a, *b))
        full = [r for r in R]
        if len(full)*20 > 2200: full = [full[i] for i in s.rng.permutation(len(full))[:110 if s.step < 2 else 50]]
        for a0, a1, b0, b1 in full:
            for x in np.arange(a0+1.5, a1-1.4, s.step): R.add((a0, round(x, 2), b0, b1)); R.add((round(x, 2), a1, b0, b1))
            for x in np.arange(b0+1.5, b1-1.4, s.step): R.add((a0, a1, b0, round(x, 2))); R.add((a0, a1, round(x, 2), b1))
        # left-over patches
        k = (s.K == 0) & (s.W > .5) & ((s.Z > S+.28) | (S < -1e8))
        if k.sum() > 5:
            c = .7; u0, v0 = s.U.min(), s.V.min(); i = ((s.U-u0)/c).astype(int)+1; j = ((s.V-v0)/c).astype(int)+1; m = np.zeros((i.max()+2, j.max()+2), bool); m[i[k], j[k]] = True; lab, n = ndi.label(m); q = lab[i, j]
            for a in range(1, n+1):
                w = np.flatnonzero(k & (q == a))
                if len(w) < 6: continue
                x0, x1 = np.percentile(s.U[w], [2, 98]); y0, y1 = np.percentile(s.V[w], [2, 98]); z = [x0-.2, x1+.2, y0-.2, y1+.2]
                for e in range(4):
                    g = s.lines[e//2]
                    if len(g):
                        h = g[np.abs(g-z[e]).argmin()]
                        if abs(h-z[e]) < .55: z[e] = h
                if z[1]-z[0] < 1 or z[3]-z[2] < 1: continue
                R.add(tuple(round(float(x), 2) for x in z)); s.left.append(tuple(round(float(x), 2) for x in z))
                for e in range(4):                          # a dormer or wing goes on under the bigger roof until it disappears
                    y = list(z); y[e] += (-1 if e % 2 == 0 else 1)*2.5; R.add(tuple(round(float(x), 2) for x in y))
        return list(R)
    def add(s, hyp=22):
        if len(s.B) >= s.maxb: return False
        top(s.ZB, len(s.B), -1, s.S); s.left = []; C = []
        base = s.E
        for r in s.rects(s.S):
            q = s.best(r, s.S, -1, hyp, False, 150, 2)
            if q: C.append(q)
        C.sort(key=lambda a: a[0]); out = None
        for E, b in C[:6]:                                   # the promising ones again, thoroughly
            q = s.best(b.r, s.S, -1, 70, True, 500, 4)
            for p in ((E, b), q):
                if p and (out is None or p[0] < out[0]): out = p
        if not out or out[0] > base-1: return False
        s.B.append(out[1]); s.put(len(s.B)-1, out[1]); s.sync(); return True
    def total(s): return s.E+sum(s.prior(b.r, b.t, b.m) for b in s.B)
    def own(s, i, S):
        b = s.B[i]; z = s.ZB[i]; return (s.K == 0) & (z > -1e8) & (z >= S-.06) & (np.abs(s.Z-z) < .45)
    def tune(s, sweeps=3):
        """try every edge, slope and type of every block again"""
        for _ in range(sweeps):
            ch = False; i = 0
            while i < len(s.B):
                b = s.B[i]; S = np.empty(len(s.U)); top(s.ZB, len(s.B), i, S); E0 = s.E+s.prior(b.r, b.t, b.m)
                if len(s.B) > 1:                             # do we need it at all?
                    E = energy(s.ZB, len(s.B), i, s.none, s.Z, s.W, s.K)
                    if E < E0: s.B.pop(i); s.sync(); ch = True; continue
                own = s.own(i, S); q = b.copy(); refit(q.t, q.m, q.P, q.k, q.r, s.U, s.V, s.Z, own)
                def tryit(q, eps=.4):
                    nonlocal E0, b, own, ch
                    zrow(q.P, q.k, q.r, s.U, s.V, s.row); E = energy(s.ZB, len(s.B), i, s.row, s.Z, s.W, s.K)+s.prior(q.r, q.t, q.m)
                    if E < E0-eps: s.B[i] = b = q; s.ZB[i] = s.row; E0 = E; own = s.own(i, S); ch = True; return True
                    return False
                tryit(q, .05)
                for e in range(4):
                    g = s.lines[e//2]; x = b.r[e]; C = [x+d for d in (-.25, .25, -.5, .5, -1, 1, -2, 2)]+[y for y in g if abs(y-x) < 2.2 and abs(y-x) > .01]
                    for y in C:
                        q = b.copy(); q.r[e] = y
                        if q.r[1]-q.r[0] < 1 or q.r[3]-q.r[2] < 1: continue
                        if q.m: refit(q.t, q.m, q.P, q.k, q.r, s.U, s.V, s.Z, own)
                        tryit(q)
                p = s.best(b.r, S, i, 60, True, 400, 4)
                if p: tryit(p[1])
                s.sync(); i += 1
            # two blocks that one could replace
            i = 0
            while i < len(s.B):
                j = i+1
                while j < len(s.B):
                    a, b = s.B[i], s.B[j]; r = [min(a.r[0], b.r[0]), max(a.r[1], b.r[1]), min(a.r[2], b.r[2]), max(a.r[3], b.r[3])]
                    if (r[1]-r[0])*(r[3]-r[2]) < 1.25*(a.area+b.area):
                        keep = [k for k in range(len(s.B)) if k not in (i, j)]; f = [s.B[k] for k in keep]; old = (s.B, s.ZB.copy(), s.E); tot = s.total(); s.B = f; s.ZB[:] = -1e9; s.sync(); q = s.best(r, s.S, -1, 60, True, 400, 4)
                        if q and q[0]+sum(s.prior(b.r, b.t, b.m) for b in f) < tot-.5: s.B.append(q[1]); s.sync(); ch = True; j = i+1; continue
                        s.B, s.ZB, s.E = old; top(s.ZB, len(s.B), -1, s.S)
                    j += 1
                i += 1
            if not ch: break
    def dormers(s, most=10):
        """small roofs standing on a slope: every stretch of eave is tried for raised points that make a gable or a shallower shed"""
        got = []; main = len(s.B)
        for i in range(main):
            b = s.B[i]
            if b.t not in (2, 3, 4, 5, 6): continue
            for j in range(b.k):
                g = b.P[j, :2]; sl = float(np.hypot(*g))
                if sl < .35: continue
                ax = 1 if abs(g[1]) > abs(g[0]) else 0; o = 1-ax; sg = 1. if g[ax] > 0 else -1.; A = s.V if ax == 0 else s.U; D = ((s.U if ax == 0 else s.V)-(b.r[2*ax] if sg > 0 else b.r[2*ax+1]))*sg
                for _ in range(most):
                    if len(s.B) >= s.ZB.shape[0]-1: return
                    top(s.ZB, len(s.B), -1, s.S); z = b.P[0, 0]*s.U+b.P[0, 1]*s.V+b.P[0, 2] if b.k == 1 else np.min([p[0]*s.U+p[1]*s.V+p[2] for p in b.P[:b.k]], 0); mine = (s.K == 0) & (s.S > -1e8) & (np.abs(z-s.S) < .02) & (np.abs(b.P[j, 0]*s.U+b.P[j, 1]*s.V+b.P[j, 2]-z) < .02) & (s.W > .4)
                    up = mine & (s.Z-s.S > .28) & (s.Z-s.S < 3.4)
                    if up.sum() < 6: break
                    au = np.sort(A[up]); am = np.sort(A[mine]); a0, a1 = au[0]-.2, au[-1]+.2; C = []; lo = np.arange(a0, a1, .4)
                    for w in (1.4, 1.9, 2.5, 3.2, 4.2, 5.6, 7.5):
                        nu = np.searchsorted(au, lo+w)-np.searchsorted(au, lo); nm = np.searchsorted(am, lo+w)-np.searchsorted(am, lo)
                        for q in np.flatnonzero(nu >= 6): C.append((nu[q]-.45*nm[q], lo[q], lo[q]+w))
                    C.sort(reverse=True); best = None; s.lam = 16.
                    for _, x0, x1 in C[:40]:
                        k = up & (A > x0) & (A < x1); d = D[k]
                        if k.sum() < 6: continue
                        for f in (max(.1, np.percentile(d, 3)-.35), max(.1, np.percentile(d, 12)-.2)):
                            y0 = f; y1 = min(np.percentile(d, 97)+1.2, (b.r[2*ax+1]-b.r[2*ax])*(.5 if b.t != 1 else 1)+.2)
                            if y1-y0 < 1.: continue
                            e = b.r[2*ax] if sg > 0 else b.r[2*ax+1]; r = [0.]*4; r[2*o], r[2*o+1] = x0, x1; q0, q1 = e+sg*y0, e+sg*y1; r[2*ax], r[2*ax+1] = min(q0, q1), max(q0, q1); idx = np.flatnonzero(k & (D > y0-.05))
                            if len(idx) < 6: continue
                            q = s.best(r, s.S, -1, 24, False, 200, 3, idx)
                            if q and (best is None or q[0] < best[0]) and not (q[1].t == 2 and q[1].ridge != ax) and not (q[1].t == 1 and abs(q[1].P[0, o]) > .05): best = q
                    if best is None or best[0] > s.E-1: s.lam = LAM; break
                    q = best[1]; s.B.append(q); s.put(len(s.B)-1, q); s.sync(); s.lam = 16.; i0 = len(s.B)-1
                    for _ in range(2):                    # settle its edges
                        for e in range(4):
                            for dx in (-.6, -.3, -.15, .15, .3, .6):
                                c = s.B[i0].copy(); c.r[e] += dx
                                if c.r[1]-c.r[0] < 1. or c.r[3]-c.r[2] < .9: continue
                                S = np.empty(len(s.U)); top(s.ZB, len(s.B), i0, S)
                                if c.m: refit(c.t, c.m, c.P, c.k, c.r, s.U, s.V, s.Z, s.own(i0, S))
                                zrow(c.P, c.k, c.r, s.U, s.V, s.row); E = energy(s.ZB, len(s.B), i0, s.row, s.Z, s.W, s.K)
                                if E < s.E-.3: s.B[i0] = c; s.put(i0, c); s.E = E
                    s.sync(); s.lam = LAM; got.append(i0)
        s.dorm = got
    def run(s, dormers=True):
        while s.add():
            s.tune(1 if len(s.B) > 1 else 2)
        s.tune(3)
        if dormers and s.B: s.dormers()
        return s.B

def rectify(F, tol=9., jog=.45, snap=.3):
    """square up an outline that is nearly square: edges within tol degrees of an axis become exact, short jogs go, almost equal lines agree"""
    c = np.array(F.simplify(.1).exterior.coords[:-1])
    if Polygon(c).exterior.is_ccw is False: c = c[::-1]
    def cls(d): a = math.degrees(math.atan2(abs(d[1]), abs(d[0]))); return 0 if a < tol else 1 if a > 90-tol else 2          # 0 runs along u, 1 along v, 2 oblique
    for _ in range(40):
        n = len(c)
        if n <= 4: break
        d = np.roll(c, -1, 0)-c; L = np.hypot(*d.T); k = [cls(x) for x in d]; j = int(np.argmin(L)); best = None
        for i in np.argsort(L):
            if L[i] > jog: break
            p, q = (i-1) % n, (i+1) % n
            if k[p] == k[q] != 2 and k[i] != k[p]: best = ("jog", i); break
            if L[i] < .25: best = ("pt", i); break
        if best is None:
            same = [i for i in range(n) if k[i] == k[(i+1) % n] != 2]
            if not same: break
            c = np.delete(c, (same[0]+1) % n, 0); continue
        i = best[1]; p, q = (i-1) % n, (i+1) % n
        if best[0] == "jog":
            ax = 1-k[p]; x = (c[p][ax]*L[p]+c[(q+1) % n][ax]*L[q])/(L[p]+L[q]); c[p][ax] = x; c[(q+1) % n][ax] = x; c = np.delete(c, [i, q], 0)
        else: c[i] = (c[i]+c[q])/2; c = np.delete(c, q, 0)
    n = len(c); d = np.roll(c, -1, 0)-c; k = [cls(x) for x in d]; L = np.hypot(*d.T); pos = {}
    for i in range(n):
        if k[i] < 2: pos[i] = (c[i][1-k[i]]+c[(i+1) % n][1-k[i]])/2
    for ax in (0, 1):                                        # lines of one direction that nearly agree
        I = sorted([i for i in pos if k[i] == 1-ax], key=lambda i: pos[i]); g = []
        for i in I:
            if g and pos[i]-pos[g[-1][-1]] < snap and pos[i]-pos[g[-1][0]] < snap*1.4: g[-1].append(i)
            else: g.append([i])
        for q in g:
            x = sum(pos[i]*L[i] for i in q)/sum(L[i] for i in q)
            for i in q: pos[i] = x
    out = c.copy()
    for i in range(n):
        p = (i-1) % n
        for e in (p, i):
            if e in pos: out[i][1-k[e]] = pos[e]
    P = Polygon(out).buffer(0)
    if P.geom_type != "Polygon" or P.area < .8*F.area or P.symmetric_difference(F).area > .16*F.area+2: return F
    H = [h for h in F.interiors if Polygon(h).area > 6]; Q = P.difference(Polygon()) if not H else P
    for h in H: Q = Q.difference(rectify(Polygon(h), tol, jog, snap) if Polygon(h).area > 12 else Polygon(h))
    return Q if Q.geom_type == "Polygon" else F

def outline_lines(F, merge=.3):
    L = [[], []]
    for r in [F.exterior, *F.interiors]:
        q = np.array(r.coords)
        for a, b in zip(q, q[1:]):
            d = np.abs(b-a)
            if d.max() < .7: continue
            if d[0] < .1*d[1]: L[0].append(((a[0]+b[0])/2, d[1]))
            elif d[1] < .1*d[0]: L[1].append(((a[1]+b[1])/2, d[0]))
    b = F.bounds; out = []
    for ax, q in enumerate(L):
        q += [(b[ax], .01), (b[ax+2], .01)]; q.sort(); g = []
        for x, w in q:
            if g and x-g[-1][0] < merge: g[-1] = [(g[-1][0]*g[-1][1]+x*w)/(g[-1][1]+w), g[-1][1]+w]
            else: g.append([x, w])
        out.append(np.array([a[0] for a in g]))
    return out
