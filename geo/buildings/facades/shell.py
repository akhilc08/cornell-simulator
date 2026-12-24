"""Measured roof -> blocks. A block is one connected roof with its own outline. Its walls stand back under the eaves, its roof runs on under
the eaves of a higher neighbour. All in the building's own axes (u, v), z absolute.

  B = blocks(row, over)      row: one line of models.jsonl; over(kind, slope, height) -> overhang in metres
  B[i].edges  roof outline, counter-clockwise: a, b, za, zb, kind (eave, rake, top, flat), nb (None outside, 'low', 'high'), o (overhang)
  B[i].walls  a, b, L, n (outward), top [(s, z)...], base (z at both ends), nb, kind, on (block index it stands on, or None = ground)
  B[i].faces  [(polygon, (a, b, c))]  roof surfaces, including the bits that run on under a neighbour"""
import math, os, sys, numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [q for p in getattr(g, "geoms", []) for q in polys(p)]
def to_world(P, f): P = np.asarray(P, float); C, S = math.cos(f[2]), math.sin(f[2]); return np.stack([f[0]+C*P[..., 0]-S*P[..., 1], f[1]+S*P[..., 0]+C*P[..., 1]], -1)
def to_local(x, y, f): C, S = math.cos(f[2]), math.sin(f[2]); x, y = x-f[0], y-f[1]; return C*x+S*y, -S*x+C*y

STEP = .32        # a jump in the roof larger than this is a wall

class Edge:
    __slots__ = ("a", "b", "za", "zb", "kind", "nb", "o", "face", "other", "ext", "dz", "data")
    def __init__(s, **k): [setattr(s, q, k.get(q)) for q in s.__slots__]
    @property
    def L(s): return math.dist(s.a, s.b)
    @property
    def t(s): L = max(1e-9, s.L); return ((s.b[0]-s.a[0])/L, (s.b[1]-s.a[1])/L)
    @property
    def n(s): t = s.t; return (t[1], -t[0])                    # outward: the block lies on the left

class Wall:
    __slots__ = ("a", "b", "L", "n", "top", "g", "nb", "kind", "on", "block", "i", "edge", "az", "low", "data", "cover", "gi", "op")
    def __init__(s, **k): [setattr(s, q, k.get(q)) for q in s.__slots__]
    def at(s, d, out=0.): t = ((s.b[0]-s.a[0])/s.L, (s.b[1]-s.a[1])/s.L); return (s.a[0]+t[0]*d+s.n[0]*out, s.a[1]+t[1]*d+s.n[1]*out)
    def ztop(s, d): return float(np.interp(d, [p[0] for p in s.top], [p[1] for p in s.top]))
    def zlow(s): return min(p[1] for p in s.top)
    def gz(s, d): return s.g[0]+(s.g[1]-s.g[0])*d/s.L
    def ground(s, a, b): return max(s.gz(a), s.gz(b)) if s.on is None else -1e9
    def clear(s, a, b, z0, z1, m=.12):
        """nothing built in front of this piece of wall: cover = [(s0, s1, top, block, bottom)]"""
        return z0 > s.ground(a, b)+m and not any(c[1] > a+.02 and c[0] < b-.02 and z0 < c[2]+m and z1 > (c[4] if len(c) > 4 else -1e9)-.04 for c in s.cover)

class Block:
    __slots__ = ("faces", "poly", "rings", "edges", "walls", "area", "flat", "eave", "ridge", "i", "g", "wpoly", "slope", "tag", "b", "bb", "steps")

def zof(P, p): return P[0]*p[0]+P[1]*p[1]+P[2]

def tidy(es):
    """join straight runs that carry the same tag, drop crumbs"""
    ch = True
    while ch and len(es) > 3:
        ch = False
        for i in range(len(es)):
            a, b = es[i-1], es[i]
            ta, tb = a.t, b.t; cr = ta[0]*tb[1]-ta[1]*tb[0]; dt = ta[0]*tb[0]+ta[1]*tb[1]
            if dt > .9 and abs(cr) < .03 and a.nb == b.nb and a.other == b.other and a.kind == b.kind and (a.face == b.face or abs(a.zb-b.za) < .08 and abs((a.zb-a.za)/max(.1, a.L)-(b.zb-b.za)/max(.1, b.L)) < .03):
                a.b, a.zb = b.b, b.zb; a.other = a.other if a.L > b.L else b.other; es.pop(i); ch = True; break
            if b.L < .06 and len(es) > 4:                                  # crumb: move its neighbour over it
                c = es[(i+1) % len(es)]; c.a, c.za = b.a, b.za; es.pop(i); ch = True; break
    return es

def offset(es, d):
    """ring moved inwards by d[i] per edge; returns for every edge its new ends (or None if it folds up)"""
    n = len(es); out = [[None, None] for _ in es]
    for i in range(n):
        e, f = es[i-1], es[i]; te, tf, ne, nf = e.t, f.t, e.n, f.n; v = f.a; cr = te[0]*tf[1]-te[1]*tf[0]
        p = (v[0]-ne[0]*d[i-1], v[1]-ne[1]*d[i-1]); q = (v[0]-nf[0]*d[i], v[1]-nf[1]*d[i])
        if abs(cr) < .12:
            if abs(d[i-1]-d[i]) < .02: m = ((p[0]+q[0])/2, (p[1]+q[1])/2); p = q = m
            out[i-1][1] = p; out[i][0] = q; continue
        s = ((q[0]-p[0])*tf[1]-(q[1]-p[1])*tf[0])/cr; w = (p[0]+te[0]*s, p[1]+te[1]*s)
        if math.dist(w, v) > 4*max(abs(d[i-1]), abs(d[i]), .02)+.05: out[i-1][1] = p; out[i][0] = q; continue
        out[i-1][1] = w; out[i][0] = w
    return out

def ring_poly(W):
    p = []
    for a, b in W:
        for q in (a, b):
            if not p or math.dist(p[-1], q) > 1e-4: p.append(q)
    if len(p) > 2 and math.dist(p[0], p[-1]) < 1e-4: p.pop()
    return p

def kind_of(P, n):
    g = math.hypot(P[0], P[1])
    if g < .07: return "flat"
    c = (P[0]*n[0]+P[1]*n[1])/g                                     # uphill against outward
    return "eave" if c < -.75 else "top" if c > .75 else "rake"

def join(faces):
    """which faces belong to one continuous roof"""
    n = len(faces); par = list(range(n)); G = [g for g, _ in faces]; tr = STRtree(G)
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(n):
        h = G[i].buffer(.035)
        for j in tr.query(h):
            if j <= i: continue
            c = h.intersection(G[j].boundary); L = c.length
            if L < .12: continue
            q = [x for x in (c.geoms if hasattr(c, "geoms") else [c]) if x.length > .02]; p = [x.interpolate(t, True) for x in q for t in (.05, .35, .65, .95)]; w = [x.length for x in q for _ in range(4)]
            d = [abs(zof(faces[i][1], (k.x, k.y))-zof(faces[j][1], (k.x, k.y))) for k in p]
            if sum(w) > 0 and sum(a for a, k in zip(w, d) if k < STEP)/sum(w) > .45: par[find(i)] = find(j)
    g = {}
    for i in range(n): g.setdefault(find(i), []).append(i)
    return list(g.values())

def edges_of(ring, hole, B, faces, mine, block, near):
    """ring with the block on its left, cut wherever the face inside or the neighbour outside changes"""
    p = [(float(x), float(y)) for x, y in ring.coords[:-1]]; p = p if ring.is_ccw != hole else p[::-1]; es = []; V = np.array([v for j in near for r in [faces[j][0].exterior, *faces[j][0].interiors] for v in r.coords[:-1]])
    for a, b in zip(p, p[1:]+p[:1]):
        L = math.dist(a, b)
        if L < 1e-3: continue
        t = ((b[0]-a[0])/L, (b[1]-a[1])/L); n = (t[1], -t[0]); s = (V[:, 0]-a[0])*t[0]+(V[:, 1]-a[1])*t[1]; d = np.abs((V[:, 0]-a[0])*n[0]+(V[:, 1]-a[1])*n[1]); c = sorted(s[(d < .07) & (s > .08) & (s < L-.08)]); S = [0.]
        for x in c:
            if x-S[-1] > .08: S.append(float(x))
        S.append(L)
        for s0, s1 in zip(S, S[1:]):
            m = (s0+s1)/2; q0, q1 = (a[0]+t[0]*s0, a[1]+t[1]*s0), (a[0]+t[0]*s1, a[1]+t[1]*s1); i = Point(a[0]+t[0]*m-n[0]*.06, a[1]+t[1]*m-n[1]*.06); o = Point(a[0]+t[0]*m+n[0]*.06, a[1]+t[1]*m+n[1]*.06)
            k = min(mine, key=lambda j: faces[j][0].distance(i)); P = faces[k][1]; za, zb = zof(P, q0), zof(P, q1); h = [j for j in near if block[j] != B and faces[j][0].distance(o) < .03]; e = Edge(a=q0, b=q1, za=za, zb=zb, face=k, other=None, nb=None, dz=0)
            if h: j = h[0]; e.other = block[j]; e.dz = (zof(faces[j][1], q0)+zof(faces[j][1], q1))/2-(za+zb)/2; e.nb = "high" if e.dz > 0 else "low"
            e.kind = kind_of(P, e.n); es.append(e)
    return tidy(es)

def blocks(r, over, ground=None):
    f = r["f"]; F = Polygon(r["F"][0], r["F"][1:]).buffer(0); faces = [(q, np.array(P, float)) for g, P, pi in r["faces"] for q in polys(Polygon(g[0], g[1:]).buffer(0)) if q.area > .02]
    grp = []; 
    for ids in join(faces):                                              # a group that only touches at a point is two blocks
        U = unary_union([faces[i][0].buffer(.02, join_style=2) for i in ids]).buffer(-.02, join_style=2).buffer(0); Q = [q for q in polys(U) if q.area > .15]
        for q in Q: grp.append((q, [i for i in ids if q.buffer(.03).contains(faces[i][0].representative_point())]))
    grp = [g for g in grp if g[1]]; grp.sort(key=lambda g: -g[0].area); block = {i: k for k, g in enumerate(grp) for i in g[1]}; allf = [i for i in range(len(faces)) if i in block]; tr = STRtree([faces[i][0] for i in allf]); out = []
    for k, (U, ids) in enumerate(grp):
        B = Block(); B.i = k; B.walls = []; B.tag = ""; B.faces = [faces[i] for i in ids]; B.poly = U.simplify(.03); near = [allf[j] for j in tr.query(U.buffer(.1))]
        if B.poly.geom_type != "Polygon": B.poly = U
        B.rings = [q for q in (edges_of(c, h > 0, k, faces, ids, block, near) for h, c in enumerate([B.poly.exterior, *B.poly.interiors])) if len(q) >= 3]
        B.edges = [e for es in B.rings for e in es]; B.area = U.area; B.bb = U.bounds
        for e in B.edges: e.face = ids.index(e.face)
        ar = sum(g.area for g, _ in B.faces); B.flat = sum(g.area for g, P in B.faces if math.hypot(P[0], P[1]) < .07)/ar > .6; B.slope = sum(g.area*math.hypot(P[0], P[1]) for g, P in B.faces)/ar
        ev = [(e.L, min(e.za, e.zb)) for e in B.edges if e.kind in ("eave", "flat")] or [(e.L, min(e.za, e.zb)) for e in B.edges]
        ev.sort(key=lambda q: q[1]); c = np.cumsum([q[0] for q in ev]); B.eave = ev[int(np.searchsorted(c, c[-1]*.5))][1]; B.ridge = max(max(e.za, e.zb) for e in B.edges)
        for g, P in B.faces: B.ridge = max(B.ridge, max(zof(P, p) for p in g.exterior.coords))
        out.append(B)
    # overhangs first, so that a low roof knows how far to run on under its neighbour
    for B in out:
        for e in B.edges:
            sl = 0 if e.kind == "flat" else math.hypot(*B.faces[e.face][1][:2]); e.o = 0. if e.nb == "high" else float(over(B, e, sl)); e.ext = 0.
    for B in out:
        for e in B.edges:
            if e.nb == "high" and e.other is not None:
                T = out[e.other]; m = ((e.a[0]+e.b[0])/2, (e.a[1]+e.b[1])/2); c = [q for q in T.edges if q.other == B.i] or T.edges
                q = min(c, key=lambda q: Point(m).distance(LineString([q.a, q.b]))); e.ext = q.o+.04
    for B in out: walls(B, out, f, ground); B.steps = inner_steps(B)
    # a wall that reaches the outer edge goes down to the ground, whatever leans on it: a low neighbour's wall stands back under its eaves and would leave a slit
    rim = F.exterior
    for B in out:
        for w in B.walls:
            if w.on is None or ground is None or min(rim.distance(Point(w.a)), rim.distance(Point(w.b))) > .6: continue
            q = to_world([w.at(min(.15, w.L/2), .8), w.at(max(w.L-.15, w.L/2), .8)], f); w.on = None; w.g = [float(x) for x in ground(q[:, 0], q[:, 1])]
    return out

def inner_steps(B):
    """upright gaps between faces of one roof: [(a, b, low a, low b, high a, high b)] seen from the low side, left to right"""
    F = B.faces; out = []
    for i in range(len(F)):
        for j in range(i+1, len(F)):
            gi, gj = F[i][0], F[j][0]
            if gi.distance(gj) > .03: continue
            c = gi.buffer(.03).intersection(gj.boundary)
            for q in (c.geoms if hasattr(c, "geoms") else [c]):
                if q.geom_type != "LineString" or q.length < .06: continue
                p = list(q.coords)
                for a, b in zip(p, p[1:]):
                    L = math.dist(a, b)
                    if L < .05: continue
                    da, db = zof(F[i][1], a)-zof(F[j][1], a), zof(F[i][1], b)-zof(F[j][1], b)
                    if max(abs(da), abs(db)) < .05: continue
                    cut = [(a, b, da, db)]
                    if da*db < 0 and min(abs(da), abs(db)) > .02: t = da/(da-db); m = (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t); cut = [(a, m, da, 0), (m, b, 0, db)]
                    for a_, b_, d0, d1 in cut:
                        hi, lo = (i, j) if d0+d1 > 0 else (j, i); n = ((b_[1]-a_[1]), -(b_[0]-a_[0])); l = math.hypot(*n)
                        if l < .04: continue
                        m = ((a_[0]+b_[0])/2+n[0]/l*.06, (a_[1]+b_[1])/2+n[1]/l*.06)
                        if F[hi][0].distance(Point(m)) < F[lo][0].distance(Point(m)): a_, b_ = b_, a_
                        out.append((a_, b_, *(zof(F[k][1], q) for k in (lo, hi) for q in (a_, b_))))
    return out

def walls(B, all_, f, ground):
    pls = []
    for es in B.rings:
        for sc in (1, .6, .3, 0):
            d = [(-e.ext if e.nb == "high" else e.o*sc) for e in es]; W = offset(es, d); p = ring_poly(W); P = Polygon(p) if len(p) > 2 else Polygon()
            keep = all((W[i][1][0]-W[i][0][0])*e.t[0]+(W[i][1][1]-W[i][0][1])*e.t[1] > -.02 for i, e in enumerate(es))
            if P.is_valid and P.area > .3 and keep: break
        for e in es:
            if e.nb != "high": e.o *= sc
        pls.append(P)
        for i, e in enumerate(es):
            a, b = W[i]; L = math.dist(a, b); e.data = (a, b)
            if e.nb == "high":
                n = e.n; q = [e.a, e.b, (e.b[0]+n[0]*e.ext, e.b[1]+n[1]*e.ext), (e.a[0]+n[0]*e.ext, e.a[1]+n[1]*e.ext)]; P_ = Polygon(q)
                if e.ext > .01 and P_.area > .005: B.faces.append((P_ if P_.exterior.is_ccw else Polygon(q[::-1]), plane_at(B, e)))
                continue
            if L < .04: continue
            w = Wall(a=a, b=b, L=L, n=e.n, nb=e.nb, kind=e.kind, on=e.other if e.nb == "low" else None, block=B.i, edge=e); w.top = profile(B, a, b, L, e)
            if e.nb == "low" and e.other is not None:
                N = all_[e.other]; z = []
                for s in np.linspace(.02, .98, 7):
                    p = (a[0]+(b[0]-a[0])*s+e.n[0]*(e.o+.03), a[1]+(b[1]-a[1])*s+e.n[1]*(e.o+.03)); q = [zof(P, p) for g, P in N.faces if g.distance(Point(p)) < .06]
                    if q: z.append(max(q))
                w.low = (min(z), max(z)) if z else (min(e.za, e.zb)-1, min(e.za, e.zb)-1); w.g = [w.low[0], w.low[0]]
            elif ground is not None:
                p = to_world([w.at(.15, .8), w.at(L-.15, .8)], f); w.g = [float(x) for x in ground(p[:, 0], p[:, 1])]
            else: w.g = [0., 0.]
            w.az = math.degrees(math.atan2(e.n[1], e.n[0])+f[2]) % 360; w.data = {}; w.op = []; w.cover = [(0., L, w.low[1], w.on)] if w.on is not None else []; B.walls.append(w)
    B.wpoly = pls[0]; join_walls(B)
    for i, w in enumerate(B.walls): w.i = i
    g = [x for w in B.walls if w.nb is None for x in w.g]; B.g = float(np.median(g)) if g else (min(w.low[0] for w in B.walls if w.low) if any(w.low for w in B.walls) else 0.)

def join_walls(B):
    """walls that carry on in one line become one wall, whatever stands in front of them; cover = [(s0, s1, height of the low roof there)]"""
    W = B.walls; i = 0
    while i < len(W) and len(W) > 1:
        a, b = W[i], W[(i+1) % len(W)]
        if a is b: break
        ta, tb = ((a.b[0]-a.a[0])/a.L, (a.b[1]-a.a[1])/a.L), ((b.b[0]-b.a[0])/b.L, (b.b[1]-b.a[1])/b.L)
        pts = (a.data or {}).get("pts", [])+[a.b]+(b.data or {}).get("pts", []); C = max(1e-9, math.dist(a.a, b.b)); bow = max(abs((b.b[0]-a.a[0])*(p[1]-a.a[1])-(b.b[1]-a.a[1])*(p[0]-a.a[0]))/C for p in pts)
        if math.dist(a.b, b.a) < .03 and ta[0]*tb[0]+ta[1]*tb[1] > .999 and bow < .05:
            L = a.L; q = a if a.L >= b.L else b; top = a.top+[(s+L, z) for s, z in b.top]; T = [top[0]]
            for p in top[1:]: T.append(p) if p[0]-T[-1][0] > .01 or abs(p[1]-T[-1][1]) > .05 else None
            g = [a.g[0] if a.on is None else b.g[0], b.g[1] if b.on is None else a.g[1]]; on = a.on if a.on is not None and b.on is not None else None; low = a.low if a.low and b.low and on is not None else None
            if a.on is not None and b.on is not None: g = [min(a.g+b.g)]*2; low = (min(a.low[0], b.low[0]), max(a.low[1], b.low[1]))
            w = Wall(a=a.a, b=b.b, L=math.dist(a.a, b.b), n=q.n, nb=q.nb if on is not None else None, kind=q.kind, on=on, block=B.i, edge=q.edge, az=q.az, low=low, data={"pts": pts}, op=[]); w.top = T; w.g = g; w.cover = a.cover+[(s0+L, s1+L, z, o) for s0, s1, z, o in b.cover]
            W[i] = w; W.remove(b); i = max(0, i-1); continue
        i += 1

def plane_at(B, e):
    m = ((e.a[0]+e.b[0])/2-e.n[0]*.05, (e.a[1]+e.b[1])/2-e.n[1]*.05); return min(B.faces, key=lambda q: (q[0].distance(Point(m)), abs(zof(q[1], m)-(e.za+e.zb)/2)))[1]

def profile(B, a, b, L, e):
    """height of the roof surface along a wall line, read a hand's breadth inside it so that faces beyond the wall do not count"""
    n = e.n; T = []
    for inn in (.08, .02, -.02):
        ln = LineString([(a[0]-n[0]*inn, a[1]-n[1]*inn), (b[0]-n[0]*inn, b[1]-n[1]*inn)])
        for g, P in B.faces:
            if g.distance(ln) > .001: continue
            c = ln.intersection(g)
            for q in ([c] if c.geom_type == "LineString" else [x for x in getattr(c, "geoms", []) if x.geom_type == "LineString"]):
                if q.length < .05: continue
                s0, s1 = sorted((ln.project(Point(q.coords[0])), ln.project(Point(q.coords[-1])))); at = lambda s: (a[0]+(b[0]-a[0])*s/L, a[1]+(b[1]-a[1])*s/L); T.append((s0, s1, zof(P, at(s0)), zof(P, at(s1))))
        if sum(t[1]-t[0] for t in T) > .7*L: break
        T = []
    if not T: return [(0., (e.za+e.zb)/2), (L, (e.za+e.zb)/2)]
    T.sort(); wide = [t for t in T if t[1]-t[0] > .3] or T; mid = float(np.median([z for t in wide for z in t[2:]])); T = [t for t in T if t[1]-t[0] > .3 or max(abs(t[2]-mid), abs(t[3]-mid)) < 1.5] or T            # splinters with a wild height
    pts = []
    for s0, s1, z0, z1 in T:
        for s, z in ((s0, z0), (s1, z1)):
            if pts and s-pts[-1][0] < .03: pts[-1] = (pts[-1][0], (pts[-1][1]+z)/2 if abs(pts[-1][1]-z) < .35 else max(pts[-1][1], z)); continue
            pts.append((s, z))
    if len(pts) < 2: return [(0., pts[0][1]), (L, pts[0][1])]
    k0, k1 = (pts[1][1]-pts[0][1])/max(.05, pts[1][0]-pts[0][0]), (pts[-1][1]-pts[-2][1])/max(.05, pts[-1][0]-pts[-2][0]); pts[0] = (0., pts[0][1]-k0*pts[0][0] if pts[0][0] < .6 else pts[0][1]); pts[-1] = (L, pts[-1][1]+k1*(L-pts[-1][0]) if L-pts[-1][0] < .6 else pts[-1][1]); out = [pts[0]]
    for i in range(1, len(pts)-1):                                   # drop points on straight runs
        p, q, r = out[-1], pts[i], pts[i+1]
        if q[0]-p[0] < .02: continue
        if abs(p[1]+(r[1]-p[1])*(q[0]-p[0])/max(1e-6, r[0]-p[0])-q[1]) > .015: out.append(q)
    out.append(pts[-1]); return out
