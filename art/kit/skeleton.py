"""Straight skeleton of a simple polygon with a speed per edge. A gable edge has speed 0.
faces(ring, pitch) gives one roof face per sloping edge, exact in plan; heights follow from each edge's own plane."""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon
from .core import arr, ccw, tidy, unit


def _run(R, sp):
    n = len(R); D = unit(np.roll(R, -1, 0) - R); N = np.stack([-D[:, 1], D[:, 0]], 1); c0 = (N * R).sum(1); arcs = []

    def vel(a, b):
        M = np.stack([N[a], N[b]]); det = M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]
        if abs(det) > 1e-7: return np.linalg.solve(M, [sp[a], sp[b]])
        return N[a] * max(sp[a], sp[b]) if N[a] @ N[b] > 0 else None
    mk = lambda a, b, p, t: [a, b, arr(p), t, vel(a, b)]
    pos = lambda v, t: v[2] if v[4] is None else v[2] + v[4] * (t - v[3])
    def arc(v, p):
        if np.linalg.norm(v[2] - p) > 1e-6: arcs.append((v[2], p))
    todo = [([mk((i - 1) % n, i, R[i], 0) for i in range(n)], 0.0)]; guard = 0
    while todo:
        V, t = todo.pop()
        while guard < 4000:
            guard += 1; m = len(V)
            if m < 3:
                if m == 2:
                    p, q = pos(V[0], t), pos(V[1], t); arc(V[0], p); arc(V[1], q)
                    if np.linalg.norm(p - q) > 1e-6: arcs.append((p, q))
                break
            Q = arr([pos(v, t) for v in V]); A = .5 * abs(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]))
            if A < 1e-6:
                for v, q in zip(V, Q): arc(v, q)
                d = Q - Q.mean(0); k = np.argmax((d ** 2).sum(1)); o = np.argsort(Q @ unit(d[k])) if (d ** 2).sum() > 1e-10 else [0]
                for a, b in zip(o[:-1], o[1:]):
                    if np.linalg.norm(Q[a] - Q[b]) > 1e-6: arcs.append((Q[a], Q[b]))
                break
            # opposite edges met: run the ridge back to the nearer neighbour
            s = next((i for i in range(m) if V[i][4] is None), None)
            if s is not None:
                a, b = (s - 1) % m, (s + 1) % m; da, db = np.linalg.norm(Q[a] - Q[s]), np.linalg.norm(Q[b] - Q[s])
                arc(V[s], Q[s]); k = a if da <= db else b; arc(V[k], Q[k])
                if np.linalg.norm(Q[k] - Q[s]) > 1e-6: arcs.append((Q[s], Q[k]))
                w = mk(V[a][0], V[s][1], Q[k], t) if k == a else mk(V[s][0], V[b][1], Q[k], t); V[s] = w; V.pop(k); continue
            best = (1e18, None)
            for i in range(m):
                a, b = V[i], V[(i + 1) % m]; e = a[1]; L = (Q[(i + 1) % m] - Q[i]) @ D[e]; r = (b[4] - a[4]) @ D[e]
                if r < -1e-10: dt = max(0, L) / -r; best = min(best, (dt, ('edge', i)), key=lambda x: x[0])
                elif L < 1e-7: best = min(best, (0, ('edge', i)), key=lambda x: x[0])
            for i in range(m):
                v = V[i]
                if D[v[0]][0] * D[v[1]][1] - D[v[0]][1] * D[v[1]][0] > -1e-7: continue
                for j in range(m):
                    e = V[j][1]
                    if j == i or (j + 1) % m == i or e in (v[0], v[1]): continue
                    gap = N[e] @ Q[i] - (c0[e] + sp[e] * t); r = N[e] @ v[4] - sp[e]
                    if r > -1e-10 or gap < -1e-6: continue
                    dt = max(0, gap) / -r
                    if dt >= best[0] - 1e-9: continue
                    p = Q[i] + v[4] * dt; qa, qb = Q[j] + V[j][4] * dt, Q[(j + 1) % m] + V[(j + 1) % m][4] * dt
                    if (p - qa) @ D[e] > -1e-6 and (qb - p) @ D[e] > -1e-6: best = (dt, ('split', i, j))
            if best[1] is None: break
            t += best[0]
            if best[1][0] == 'edge':
                i = best[1][1]; j = (i + 1) % m; p = (pos(V[i], t) + pos(V[j], t)) / 2; arc(V[i], p); arc(V[j], p); w = mk(V[i][0], V[j][1], p, t)
                if w[0] == w[1]: V = [x for k, x in enumerate(V) if k not in (i, j)]; continue
                V[i] = w; V.pop(j)
            else:
                _, i, j = best[1]; v = V[i]; p = pos(v, t); arc(v, p); e = V[j][1]
                go = lambda a, b: [V[k % m] for k in range(a, b if b >= a else b + m)]
                one = [mk(v[0], e, p, t)] + go(j + 1, i if i > j else i + m); two = [mk(e, v[1], p, t)] + go(i + 1, (j if j > i else j + m) + 1)
                todo.append((two, t)); V = one
    return arcs


def faces(R, pitch):
    """R: ring. pitch: degrees per edge, None = gable end. Returns [(edge index, shapely polygon in plan)]."""
    R = ccw(tidy(R)); n = len(R); p = list(pitch) if hasattr(pitch, '__len__') else [pitch] * n
    sp = arr([0 if q is None else 1 / math.tan(math.radians(q)) for q in p]); arcs = _run(R, sp)
    L = [LineString([R[i], R[(i + 1) % n]]) for i in range(n) if p[i] is not None] + [LineString(a) for a in arcs]
    G = shapely.unary_union(shapely.set_precision(shapely.unary_union(L), 1e-4)); out = []; P = list(shapely.get_parts(shapely.polygonize(shapely.get_parts(G))))
    for i in range(n):
        if p[i] is None: continue
        mid = Point((R[i] + R[(i + 1) % n]) / 2); best = min(P, key=lambda q: q.exterior.distance(mid), default=None)
        if best is not None and best.exterior.distance(mid) < 2e-3: out.append((i, best))
    return R, out
