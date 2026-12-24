"""Clean building models: the shape of every automatic building, ready to be dressed. Format in docs/notes/buildings.md.
  from bmodel import load, index, world, roof_h, tris
  for m in load(): ...            every building in CORE          load(['w545748177'])  only these          load(tile='-2_1')  one 250 m tile
On the forge the files are ~/data/buildings/{index.json, core.jsonl, core/<id>.json}."""
import os, json, math, numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from shapely import contains_xy
ROOT = os.environ.get("FA_BUILDINGS", os.path.expanduser("~/data/buildings"))

def index(): return json.load(open(f"{ROOT}/index.json"))
def load(ids=None, tile=None):
    if ids is not None:
        for i in ids: yield json.load(open(f"{ROOT}/core/{i}.json"))
        return
    for l in open(f"{ROOT}/core.jsonl"):
        m = json.loads(l)
        if tile is None or m["tile"] == tile: yield m
def world(m, uv, h=None):
    """local (u, v[, height]) -> campus metres"""
    p = np.asarray(uv, float); C, S = math.cos(m["rot"]), math.sin(m["rot"]); o = m["origin"]; x = o[0]+C*p[..., 0]-S*p[..., 1]; y = o[1]+S*p[..., 0]+C*p[..., 1]
    return np.stack([x, y], -1) if h is None else np.stack([x, y, o[2]+np.asarray(h, float)], -1)
def local(m, xy):
    p = np.asarray(xy, float); C, S = math.cos(m["rot"]), math.sin(m["rot"]); x, y = p[..., 0]-m["origin"][0], p[..., 1]-m["origin"][1]; return np.stack([C*x+S*y, -S*x+C*y], -1)
def roof_h(m, u, v):
    """height of the roof above the origin, nan outside"""
    u, v = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(v, float)); z = np.full(len(u), np.nan)
    for f in m["roof"]:
        k = contains_xy(Polygon(f["poly"], f.get("holes") or []).buffer(.01), u, v); a, b, c = f["plane"]; h = a*u+b*v+c; z[k] = np.fmax(z[k], h[k])
    return z
def tri2d(rings):
    import mapbox_earcut as ec
    P = [np.array(r, float) for r in rings if len(r) > 2]; A = np.concatenate(P); return A, ec.triangulate_float64(A, np.cumsum([len(p) for p in P]).astype("u4")).reshape(-1, 3)
def tris(m, sink=.6):
    """plain massing in campus metres: (triangles n x 3 x 3, kind n: 0 wall, 1 roof). Enough for previews, bakes and far levels."""
    T, K = [], []
    for f in m["roof"]:
        A, t = tri2d([f["poly"], *(f.get("holes") or [])]); a, b, c = f["plane"]; W = world(m, A, A@[a, b]+c)[t]; n = np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]); W[n[:, 2] < 0] = W[n[:, 2] < 0][:, ::-1]; T.append(W); K += [1]*len(W)
    for w in m["walls"]:
        a, b = np.array(w["a"]), np.array(w["b"]); P = np.array(w["poly"], float).copy(); L = max(1e-6, w["len"])
        if w["kind"] == "outer": P[:w["nb"], 1] -= sink
        A, t = tri2d([P]); uv = a+(b-a)*(A[:, :1]/L); W = world(m, uv, A[:, 1])[t]; n = np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]); o = world(m, np.array(w["n"]))-world(m, np.zeros(2)); s = (n[:, :2]@o) < 0; W[s] = W[s][:, ::-1]; T.append(W); K += [0]*len(W)
    return (np.concatenate(T), np.array(K)) if T else (np.zeros((0, 3, 3)), np.zeros(0, int))

# --- building the clean model from a roof partition ------------------------------------------------------------------------------------------
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [q for p in getattr(g, "geoms", []) for q in polys(p)]
def tidy(P, eps=.03):
    """drop points that lie on the line between their neighbours, keep steps"""
    out = []
    for p in P:
        if out and abs(out[-1][0]-p[0]) < .015 and abs(out[-1][1]-p[1]) < .02: continue
        out.append([float(p[0]), float(p[1])])
    i = 1
    while i < len(out)-1:
        (x0, y0), (x1, y1), (x2, y2) = out[i-1], out[i], out[i+1]; L = math.hypot(x2-x0, y2-y0)
        if L < 1e-6 or abs((x1-x0)*(y2-y0)-(y1-y0)*(x2-x0))/L < eps: out.pop(i); i = max(1, i-1)
        else: i += 1
    return out
def profile(a, b, faces):
    """roof height along a -> b as [[s, h], ...]"""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b-a))); ln = LineString([a, b]); S = []
    for g, P in faces:
        q = ln.intersection(g)
        for s in (getattr(q, "geoms", None) or [q]):
            if s.geom_type != "LineString" or s.length < .01: continue
            c = np.array(s.coords); t = ((c-a)@(b-a))/L; h = c@np.array(P[:2])+P[2]; i, j = t.argmin(), t.argmax(); S.append((float(t[i]), float(h[i]), float(t[j]), float(h[j])))
    if not S: return []
    S.sort(); out = []; x = 0.
    for t0, h0, t1, h1 in S:
        if t1 <= x+.01: continue
        if t0 < x: h0 += (h1-h0)*(x-t0)/max(1e-6, t1-t0); t0 = x
        out += [[t0, h0], [t1, h1]]; x = t1
    out[0][0] = 0.; out[-1][0] = L; return tidy(out)
def walls(F, faces, graph, overhang, ground, step=.15):
    """visible wall pieces as polygons in (s, h), s from the left end seen from outside"""
    out = []; W = polys(F.buffer(-overhang, join_style=2, mitre_limit=3)) if overhang > .01 else [F]; W = [w for w in W if w.area > 1.5] or [F]; inner = [(g, P) for g, P, _ in faces]
    for w in W:
        for r in [w.exterior, *w.interiors]:
            c = np.array(r.coords)
            if r.is_ccw != (r.equals(w.exterior)): c = c[::-1]                       # building on the left of a -> b
            for a, b in zip(c, c[1:]):
                L = float(np.hypot(*(b-a)))
                if L < .12: continue
                d = (b-a)/L; n = np.array([d[1], -d[0]]); q = .03 if overhang < .03 else 0.; top = profile(a-n*q, b-n*q, inner)
                if not top: continue
                s = np.linspace(0, L, max(2, int(L/3)+1)); g = ground(a+d*s[:, None]+n*.35); bot = tidy([[x, float(h)] for x, h in zip(s, g)], .06); bot = [[x, min(h, min(p[1] for p in top)-.2)] for x, h in bot]
                out.append(dict(a=a, b=b, n=n, len=L, kind="outer", bot=bot, top=top))
    # walls that rise from a lower roof
    E = {}
    for (a, b), (l, r) in graph.E.items():
        if l is None or r is None: continue
        i, j = graph.cid[l], graph.cid[r]
        if i == j: continue
        z = lambda k, p: graph.faces[k][0]*p[0]+graph.faces[k][1]*p[1]+graph.faces[k][2]
        d0, d1 = z(i, a)-z(j, a), z(i, b)-z(j, b)
        if max(abs(d0), abs(d1)) < step: continue
        hi, lo, p, q = (i, j, a, b) if d0+d1 > 0 else (j, i, b, a)                    # higher roof on the left of p -> q
        E.setdefault((hi, lo), []).append((np.array(p), np.array(q)))
    for (hi, lo), L in E.items():
        z = lambda k, p: graph.faces[k][0]*p[0]+graph.faces[k][1]*p[1]+graph.faces[k][2]; L = list(L); ch = True
        while ch:                                                                   # join pieces that continue each other
            ch = False
            for x in range(len(L)):
                for y in range(len(L)):
                    if x == y or np.hypot(*(L[x][1]-L[y][0])) > .02: continue
                    d, e = L[x][1]-L[x][0], L[y][1]-L[y][0]
                    if abs(d[0]*e[1]-d[1]*e[0]) < .03*np.hypot(*d)*np.hypot(*e) and d@e > 0: L[x] = (L[x][0], L[y][1]); L.pop(y); ch = True; break
                if ch: break
        for a, b in L:
            w = float(np.hypot(*(b-a)))
            if w < .1: continue
            d = (b-a)/w; h = [z(hi, a), z(hi, b)]; g = [min(z(lo, a), h[0]), min(z(lo, b), h[1])]
            if max(h[0]-g[0], h[1]-g[1]) < step: continue
            out.append(dict(a=a, b=b, n=np.array([d[1], -d[0]]), len=w, kind="step", bot=[[0, g[0]], [w, g[1]]], top=[[0, h[0]], [w, h[1]]]))
    R = []
    for w in out:
        P = w["bot"]+[p for p in w["top"][::-1]]; r3 = lambda x: round(float(x), 3)
        R.append(dict(a=[r3(x) for x in w["a"]], b=[r3(x) for x in w["b"]], n=[round(float(x), 4) for x in w["n"]], len=r3(w["len"]), kind=w["kind"], nb=len(w["bot"]), poly=[[r3(s), r3(h)] for s, h in P], eave=r3(min(w["top"][0][1], w["top"][-1][1])), top=r3(max(p[1] for p in w["top"])), low=r3(min(p[1] for p in w["bot"]))))
    return R
def edges(graph):
    """every roof edge once: [ua, va, ha, ub, vb, hb, kind, face, other]"""
    out = []; F = graph.faces; z = lambda k, p: F[k][0]*p[0]+F[k][1]*p[1]+F[k][2]
    def free(k, a, b):                                                              # face k on the left of a -> b, nothing (or something lower) on the right
        g = np.array(F[k][:2]); s = np.hypot(*g)
        if s < .035: return "flat"
        d = np.array(b)-np.array(a); d = d/np.hypot(*d); n = np.array([d[1], -d[0]]); c = (g@n)/s                      # climbing outwards?
        return "eave" if c < -.8 else "top" if c > .8 else "rake"
    for (a, b), (l, r) in graph.E.items():
        i = graph.cid[l] if l is not None else None; j = graph.cid[r] if r is not None else None
        if i == j: continue
        if j is None: out.append((a, z(i, a), b, z(i, b), free(i, a, b), i, None)); continue
        if i is None: out.append((b, z(j, b), a, z(j, a), free(j, b, a), j, None)); continue
        d0, d1 = z(i, a)-z(j, a), z(i, b)-z(j, b)
        if max(abs(d0), abs(d1)) < .12:
            d = np.array(b)-np.array(a); d = d/np.hypot(*d); n = np.array([-d[1], d[0]]); fall = lambda k, s: -(np.array(F[k][:2])@(n*s)); convex = fall(i, 1)+fall(j, -1) > .02; h0, h1 = z(i, a), z(i, b); lev = abs(h0-h1) < .06*math.dist(a, b)+.02
            if abs(fall(i, 1)+fall(j, -1)) <= .02: continue
            out.append((a, h0, b, h1, ("ridge" if lev else "hip") if convex else "valley", i, j))
        elif d0+d1 > 0: out.append((a, z(i, a), b, z(i, b), free(i, a, b), i, j)); out.append((a, z(j, a), b, z(j, b), "abut", j, i))
        else: out.append((b, z(j, b), a, z(j, a), free(j, b, a), j, i)); out.append((b, z(i, b), a, z(i, a), "abut", i, j))
    # join pieces in line
    ch = True; out = [list(e) for e in out]
    while ch:
        ch = False; at = {}
        for k, e in enumerate(out): at.setdefault((e[4], e[5], e[6], tuple(np.round(e[0], 2))), []).append(k)
        for k, e in enumerate(out):
            for q in at.get((e[4], e[5], e[6], tuple(np.round(e[2], 2))), []):
                if q == k: continue
                o = out[q]; d, g = np.subtract(e[2], e[0]), np.subtract(o[2], o[0])
                if abs(d[0]*g[1]-d[1]*g[0]) < .02*np.hypot(*d)*np.hypot(*g) and d@g > 0 and abs(e[3]-o[1]) < .03: e[2], e[3] = o[2], o[3]; out.pop(q); ch = True; break
            if ch: break
    return [[round(float(x), 3) for x in (*a, ha, *b, hb)]+[kind, i, j] for a, ha, b, hb, kind, i, j in out if math.dist(a, b) > .05]
