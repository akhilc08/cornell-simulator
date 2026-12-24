"""Footprint + lidar -> roof blocks, faces, dormers, chimneys, roof plant and porches for every building.
  $GEO geo/buildings/roofs.py core [id ...]     -> ~/scratch/buildings/models.jsonl       (with ids: only those, into models_sel.jsonl; PATCH=1 also into the full file)
  $GEO geo/buildings/roofs.py valley            -> ~/scratch/buildings/models_valley.jsonl
One line per building: id, f = frame [x, y, angle], F = outline in that frame, g = ground heights round it, zg, parts, faces, dorm, chim, unit, porch, fit."""
import os, sys, json, math, time, numpy as np, concurrent.futures as cf, traceback, collections
from shapely.geometry import Polygon, box, Point, MultiPolygon, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import contains_xy, distance, points as shp_points
from shapely.affinity import translate, affine_transform
import model as M, prim, blocks as BL
S = os.path.expanduser("~/scratch/buildings"); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import CORE
_P = {}
def core_store():
    if "P" not in _P:
        from points import Points, OUT
        import rasterio
        _P["P"] = Points(); [_P.__setitem__(k, np.load(f"{OUT}/{k}.npy", mmap_mode="r")) for k in ("hag", "rough", "nz")]
        with rasterio.open(os.path.expanduser("~/data/world/dtm.tif")) as s: _P["D"] = s.read(1)
    return _P
def dtm(x, y):
    D = core_store()["D"]; u = np.clip((np.asarray(x, float)-CORE[0])/.5-.5, 0, D.shape[1]-1.001); v = np.clip((CORE[3]-np.asarray(y, float))/.5-.5, 0, D.shape[0]-1.001); i = u.astype(int); j = v.astype(int); a = u-i; b = v-j
    return (D[j, i]*(1-a)+D[j, i+1]*a)*(1-b)+(D[j+1, i]*(1-a)+D[j+1, i+1]*a)*b
def gather_core(x0, y0, x1, y1):
    """xyz, class, return (2 the only one: hard surface, 1 last of several, 0 first or middle), height above ground, roughness (cm)"""
    from points import X0, Y0, W, H
    q = core_store(); P = q["P"]; i0, i1 = max(0, int(x0-X0)), min(W-1, int(x1-X0)); j0, j1 = max(0, int(y0-Y0)), min(H-1, int(y1-Y0))
    if i1 < i0 or j1 < j0: ix = np.zeros(0, int)
    else: ix = np.concatenate([np.arange(P.start[j*W+i0], P.start[j*W+i1+1]) for j in range(j0, j1+1)])
    a = np.asarray(P.att[ix]); return np.asarray(P.xyz[ix], "f8"), a[:, 0], np.where(a[:, 2] == 1, 2, (a[:, 1] == a[:, 2]).astype(int)), q["hag"][ix], q["rough"][ix]

def align(poly, X, roof, grd):
    """slide the outline onto the roof points (maps drawn from leaning aerials are off by up to 2 m)"""
    b = poly.buffer(3); r = roof & contains_xy(b, X[:, 0], X[:, 1]); g = grd & contains_xy(b, X[:, 0], X[:, 1])
    if r.sum() < 20: return 0., 0., 0.
    R, G = X[r][:, :2], X[g][:, :2]
    if len(R) > 1500: R = R[::len(R)//1500+1]
    if len(G) > 1500: G = G[::len(G)//1500+1]
    wr, wg = r.sum()/len(R), g.sum()/max(1, len(G)); T = np.arange(-1.75, 1.76, .25); s = np.zeros((len(T), len(T)))
    for i, dx in enumerate(T):
        for j, dy in enumerate(T): s[i, j] = wr*contains_xy(poly, R[:, 0]-dx, R[:, 1]-dy).sum()-wg*contains_xy(poly, G[:, 0]-dx, G[:, 1]-dy).sum()
    n = r.sum(); s -= n*.012*(np.hypot(*np.meshgrid(T, T, indexing="ij"))); m = s.max(); c = len(T)//2
    if m-s[c, c] < .012*n: return 0., 0., 0.
    k = s >= m-.004*n; X_, Y_ = np.meshgrid(T, T, indexing="ij"); return float(X_[k].mean()), float(Y_[k].mean()), float((m-s[c, c])/n)

def thin(q, w=.42): return q.buffer(-w, join_style=2).area < .12*q.area
def dirs(c):
    """directions of an outline's edges, folded to 0..90 degrees: main one, second one, share of the second, and for every edge which it follows"""
    c = np.asarray(c, float); d = np.roll(c, -1, 0)-c; L = np.hypot(*d.T); a = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90; k = L > 1.1
    if not k.any(): return None
    x = np.arange(90); h = lambda m: sum(l*np.exp(-.5*(((x-b+45) % 90-45)/3.)**2) for l, b in zip(L[m], a[m])); near = lambda b, t=9: np.abs((a-b+45) % 90-45) < t
    p1 = int(np.argmax(h(k))); r = k & ~near(p1)
    if not r.any(): return p1, None, 0., np.zeros(len(c), int), L
    p2 = int(np.argmax(h(r))); w = np.where(near(p1), 0, np.where(near(p2), 1, 2)); return p1, p2, float(L[k & near(p2) & ~near(p1)].sum()/L[k].sum()), w, L
def wings(P, depth=2):
    """an outline whose wings stand at odd angles, cut where the direction changes"""
    from shapely.ops import split
    P = P.simplify(.15)
    if depth == 0 or P.area < 60 or len(P.interiors): return [P]
    c = np.array(P.exterior.coords[:-1]); c = c if P.exterior.is_ccw else c[::-1]; q = dirs(c)
    if q is None or q[1] is None or q[2] < .2 or abs((q[0]-q[1]+45) % 90-45) < 8: return [P]
    n = len(c); w, L = q[3], q[4]; pure = lambda idx: max(sum(L[i] for i in idx if w[i] == k) for k in (0, 1)) if len(idx) else 0.; tot = L.sum(); base = pure(range(n))/tot; best = None; mid = [Point(*((c[i]+c[(i+1) % n])/2)) for i in range(n)]; cuts = []; rx = []
    for i in range(n):
        a, b, e = c[i-1], c[i], c[(i+1) % n]
        if (b[0]-a[0])*(e[1]-b[1])-(b[1]-a[1])*(e[0]-b[0]) < -.02: rx.append(i); cuts += [(b, (b-a)/max(1e-6, np.hypot(*(b-a)))), (b, (b-e)/max(1e-6, np.hypot(*(b-e))))]
    S = [LineString([b-d*.02, b+d*200]) for b, d in cuts]+[LineString([c[i]+(c[i]-c[j])*.001, c[j]+(c[j]-c[i])*.001]) for i in rx for j in rx if i < j]
    for s in S:
        try: G = [g for g in split(P, s).geoms if g.area > .5]
        except Exception: continue
        if len(G) < 2: continue
        G.sort(key=lambda g: -g.area); A = G[0]; R = unary_union(G[1:])
        if R.geom_type != "Polygon" or R.area < 16: continue
        ins = [i for i in range(n) if A.distance(mid[i]) < .03]; oth = [i for i in range(n) if i not in ins]; v = (pure(ins)+pure(oth))/tot-.004*A.intersection(R).length
        if best is None or v > best[0]: best = (v, A, R)
    if best is None or best[0] < base+.12: return [P]
    return wings(best[1], depth-1)+wings(best[2], depth-1)
def strips(F, parts):
    """slivers left between a roof block and an outline that does not quite match it: the outline gives way to the block's edge"""
    for w in (.62, .42):
        mg = M.Graph(F, M.envelope(F, parts), sliver=.5).merged(); cut = []
        for g, P, i in mg:
            core = g.buffer(-w, join_style=2).buffer(w+.02, join_style=2)
            for q in M.polys(g.difference(core)):
                if q.area < .25 or q.area > 22 or q.length < 2.4 or q.exterior.intersection(F.exterior.buffer(.02)).length < .34*q.length: continue
                c = q.representative_point(); z = P[0]*c.x+P[1]*c.y+P[2]; nb = [(o[0].buffer(.04).intersection(q.exterior).length, o[1]) for o in mg if o[0] is not g and o[0].distance(q) < .04]
                up = max(nb, key=lambda a: a[0])[1] if nb else None
                if up is not None and up[0]*c.x+up[1]*c.y+up[2]-z > (.9 if w > .5 else .15): cut.append(q)
        if not cut: continue
        Q = F.difference(unary_union(cut).buffer(.015, join_style=2)).buffer(-.12, join_style=2).buffer(.12, join_style=2)
        if Q.is_empty: continue
        Q = max(M.polys(Q), key=lambda p: p.area)
        if Q.area > .72*F.area: F = Q
    return F
def part(b): return M.Part(b.r, b.t, b.P, b.k, 0, 0)
def visible(B, i, u, v):
    """where block i is the roof you see, and how far it stands above the others"""
    z = np.where((u >= B[i].r[0]) & (u <= B[i].r[1]) & (v >= B[i].r[2]) & (v <= B[i].r[3]), B[i].z(u, v), -1e9); o = np.full(len(u), -1e9); h = np.full(len(u), -1)
    for j, b in enumerate(B):
        if j == i: continue
        q = np.where((u >= b.r[0]) & (u <= b.r[1]) & (v >= b.r[2]) & (v <= b.r[3]), b.z(u, v), -1e9); k = q > o; o[k] = q[k]; h[k] = j
    return (z > o) & (z > -1e8), z-o, h

def sort_out(B, F, zg, dorm=()):
    """which blocks are the house, which are dormers on it, plant on a flat roof, or porches beside it"""
    x0, y0, x1, y1 = F.buffer(5).bounds; s = .25 if F.area < 500 else .5; gu, gv = np.meshgrid(np.arange(x0, x1, s)+s/2, np.arange(y0, y1, s)+s/2); gu, gv = gu.ravel(), gv.ravel(); inF = contains_xy(F, gu, gv); kind = ["block"]*len(B); info = [None]*len(B)
    for i in np.argsort([b.area for b in B]):
        b = B[i]; vis, up, host = visible([q for q in B], i, gu, gv)
        if not vis.any(): kind[i] = "hidden"; continue
        a = vis.sum()*s*s; out = (vis & ~inF).sum()/vis.sum(); hs = host[vis & inF]; hs = hs[hs >= 0]; z = b.z(gu[vis], gv[vis])
        if out > .6:
            w = min(b.r[1]-b.r[0], b.r[3]-b.r[2]); kind[i] = "porch" if np.median(z)-zg < 4.6 and w < 4.2 else "extra" if a > 5 else "drop"; continue
        if len(hs) == 0: continue
        h = int(np.bincount(hs).argmax())
        if kind[h] != "block": continue
        cov = (host[vis] == h).mean() if i not in dorm else 1.; H = B[h]; du = np.median(gu[vis]); dv = np.median(gv[vis])
        if cov < .75: continue
        act = np.argmin([p[0]*du+p[1]*dv+p[2] for p in H.P[:H.k]]); g = H.P[act][:2]; sl = float(np.hypot(*g)); rise = float(np.median(up[vis & (host == h)]))
        if sl > .3 and a < (22 if i not in dorm else 45) and rise < 3.4:
            ax = int(abs(g[1]) > abs(g[0])); sg = float(np.sign(g[ax])); U, V = gu[vis], gv[vis]; A, D = (U, V) if ax else (V, U); front = D.min() if sg > 0 else D.max(); eave = H.r[2*ax] if sg > 0 else H.r[2*ax+1]; w = np.ptp(A)+s; wh = H.r[2*(1-ax)+1]-H.r[2*(1-ax)]; inset = (front-eave)*sg
            if i in dorm and inset > -.45 and w < .93*wh or w < .8*wh and w < 9 and inset > .35 and not (b.t in (2, 6) and b.ridge == 1-ax and w > 3.2): kind[i] = "dormer"; info[i] = (h, ax, sg, float(A.min()-s/2), float(A.max()+s/2), float(front-sg*s/2), float((D.max()-D.min())+s)); continue
        if sl < .05 and b.t in (0, 1) and .5 < rise < 6 and a < min(160, .3*F.area):
            e = np.array([gu[vis].min()-F.bounds[0], F.bounds[2]-gu[vis].max(), gv[vis].min()-F.bounds[1], F.bounds[3]-gv[vis].max()])
            if a < 60 or e.min() > 1.2: kind[i] = "plant"; info[i] = (h, float(gu[vis].min()-s/2), float(gu[vis].max()+s/2), float(gv[vis].min()-s/2), float(gv[vis].max()+s/2), rise)
    return kind, info

def snap(B):
    """neighbouring levels, eaves and ridges that nearly agree are made to agree; a wing's ridge that just tops the main roof is lowered to it"""
    fl = sorted([b for b in B if b.t == 0], key=lambda b: b.P[0, 2]); g = []
    for b in fl:
        if g and b.P[0, 2]-g[-1][0].P[0, 2] < .2: g[-1].append(b)
        else: g.append([b])
    for q in g:
        z = sum(b.P[0, 2]*b.area for b in q)/sum(b.area for b in q)
        for b in q: b.P[0, 2] = z
    def rz(b): return float(b.z((b.r[0]+b.r[1])/2 if b.m or b.ridge == 0 else (b.P[1, 2]-b.P[0, 2])/(b.P[0, 0]-b.P[1, 0]), (b.r[2]+b.r[3])/2 if b.m or b.ridge == 1 else (b.P[1, 2]-b.P[0, 2])/(b.P[0, 1]-b.P[1, 1]))[0])
    R = [b for b in B if b.t in (2, 3, 4)]
    for b in sorted(R, key=lambda b: b.area):
        for a in R:
            if a is b or a.area < b.area: continue
            if min(a.r[1], b.r[1])-max(a.r[0], b.r[0]) < -.3 or min(a.r[3], b.r[3])-max(a.r[2], b.r[2]) < -.3: continue
            d = rz(a)-rz(b)
            if 1e-3 < abs(d) < .3: b.P[:b.k, 2] += d; break

def meet(B, U, V, Z):
    """a wing whose inner end stops inside a bigger roof runs on until its ridge disappears in it (no little back gables sticking out)"""
    for i, b in enumerate(B):
        ax = b.ridge
        if ax is None or b.t not in (2, 4, 6): continue
        o = 1-ax; mid = (b.r[2*o]+b.r[2*o+1])/2
        if b.t in (2, 6) and not b.m: g = b.P; mid = float((g[1, 2]-g[0, 2])/(g[0, o]-g[1, o])) if abs(g[0, o]-g[1, o]) > .05 else mid
        for end in (0, 1):
            x = b.r[2*ax+end]; q = [0, 0]; q[ax] = x+(-.05 if end else .05); q[o] = mid; zr = float(b.z(*q)[0])
            for a in B:
                if a is b or a.t == 0 or not (a.r[2*o]-.1 < mid < a.r[2*o+1]+.1) or not (a.r[2*ax]-.35 < x < a.r[2*ax+1]+.35): continue
                far = a.r[2*ax+1] if end else a.r[2*ax]; n = max(2, int(abs(far-x)/.1)); t = np.linspace(x, far, n); h = a.z(*((t, np.full(n, mid)) if ax == 0 else (np.full(n, mid), t))); k = np.flatnonzero(h >= zr-.02)
                if h[0] > zr-.02 or not len(k): continue
                b.r[2*ax+end] = t[k[0]]+(.15 if end else -.15); break

def chimneys(u, v, r, z, nice, old):
    """a few points standing well above the roof with nothing leafy round them. A chimney has to clear the ridge near it, a branch does not"""
    out = []; k = (r > .4) & (r < 3.6); up = r > .4; s = z-r
    for c in M.clusters(u, v, k, .55):
        w = np.ptp(u[c]), np.ptp(v[c])
        if max(w) > 1.7 or len(c) > 16 or len(c) < 2: continue
        cu, cv = u[c].mean(), v[c].mean(); d = np.hypot(u-cu, v-cv); ring = (d > 1.25) & (d < 3.)
        if (ring & up).sum() > .06*max(12, ring.sum()) or ring.sum() < 8: continue
        near = d < 3.2; crest = np.percentile(s[near], 98); tp = np.percentile(z[c], 92)
        if not crest-.25 < tp < crest+2.4: continue
        h = float(np.percentile(r[c], 90)); out.append([round(float(cu), 2), round(float(cv), 2), round(float(np.percentile(z[c], 92)), 2), len(c), round(max(w), 2), h])
    out = [c for c in out if c[3] >= 3 or c[5] > .7]; out.sort(key=lambda c: -(min(c[3], 6)+min(c[5], 1.6))); return [c[:4] for c in out[:3 if old else 2]]

def run(b):
    t = time.time()
    try:
        if b["core"]: r = one(b)
        else:
            import valley_points as VP
            r = one(b, VP.gather, VP.ground)
        r["t"] = round(time.time()-t, 2); return r
    except Exception: return dict(id=b["id"], error=traceback.format_exc()[-900:])

def fit(F, u, v, z, zg, cl, last, only, hag, rough, oth):
    """blocks for one outline in its own axes -> (blocks, what each is, details, fitter)"""
    area = F.area; ins = contains_xy(F.buffer(.15), u, v); near = contains_xy(F.buffer(4.5), u, v)
    big = area > 420; D = F.buffer(4.2, join_style=2)
    if oth is not None and not oth.is_empty: D = D.difference(oth.buffer(.6)).union(F)
    inD = contains_xy(D, u, v); a = near & inD & last & (hag > 1.6) & (cl != 2) & ~((rough > 23) & ~ins & ~only); w = np.where(only, np.where(rough < 30, 1., .7), np.where(rough < 12, .8, np.where(rough < 18, .45, np.where(rough < 26, .2, .07)))); edge_ = ~contains_xy(F.buffer(-.4), u, v) & ins; w = np.where(edge_, w*.55, w); w = np.where(~ins, w*.8, w); hi = (z-zg > 4.6) & ~contains_xy(F.buffer(1.5), u, v); w = np.where(hi, w*.3, w)
    I = np.flatnonzero(a); cap = 1500 if not big else 4500; rg = np.random.default_rng(2)
    if len(I) > cap: I = I[rg.permutation(len(I))[:cap]]
    J = np.flatnonzero(near & inD & (hag < .5)); wj = min(1., 5*D.area/max(1, len(J))/5)
    if len(J) > 700: wj *= len(J)/700/(1 if not big else 3); J = J[rg.permutation(len(J))[:700]]
    c = .5 if area < 260 else 1. if area < 2500 else 2.; x0, y0, x1, y1 = D.bounds; gu, gv = np.meshgrid(np.arange(x0, x1, c)+c/2, np.arange(y0, y1, c)+c/2); gu, gv = gu.ravel(), gv.ravel(); gi = contains_xy(F, gu, gv); go = contains_xy(D, gu, gv) & ~contains_xy(F.buffer(.3), gu, gv); wc = c*c/.25*(1 if not big else .35)
    UU = np.concatenate([u[I], u[J], gu[gi], gu[go]]); VV = np.concatenate([v[I], v[J], gv[gi], gv[go]]); ZZ = np.concatenate([z[I], z[J], np.zeros(gi.sum()+go.sum())]); WW = np.concatenate([w[I], np.full(len(J), min(wj, 2.)), np.full(gi.sum()+go.sum(), wc)]); KK = np.concatenate([np.zeros(len(I)), np.ones(len(J)), np.full(gi.sum(), 2), np.full(go.sum(), 3)])
    L = BL.outline_lines(F); ft = BL.Fitter(UU, VV, ZZ, WW, KK, L, maxb=12 if not big else 22, minw=1.4 if not big else 2.6, step=1. if not big else 2.5 if area < 1500 else 4.); B = ft.run()
    if not B: return [], [], [], ft
    kind, info = sort_out(B, F, zg, ft.dorm); main = [q for q, t in zip(B, kind) if t in ("block", "extra")]
    if not main: i = max(range(len(B)), key=lambda i: B[i].area); kind[i] = "block"; main = [B[i]]
    snap(main); meet(main, u, v, z); return B, kind, info, ft

def one(b, gather=None, ground=None, keep=False):
    gather = gather or gather_core; ground = ground or dtm
    P0 = Polygon(b["poly"][0], b["poly"][1:]).buffer(0); P0 = max(M.polys(P0), key=lambda p: p.area); bx = P0.bounds; X, cl, ret, hag, rough = gather(bx[0]-7, bx[1]-7, bx[2]+7, bx[3]+7); last = ret > 0; only = ret == 2
    roofish = (hag > 1.8) & (only | (rough < 14)) & (cl != 2) & last; grd = hag < .6; dx, dy, gain = align(P0, X, roofish, grd) if len(X) else (0., 0., 0.); P1 = translate(P0, dx, dy); f, F, reg = M.frame(P1.simplify(.12)); F = max(M.polys(F.buffer(0)), key=lambda p: p.area)
    F = BL.rectify(F) if reg > .8 else F; area = F.area; u, v = M.to_local(X, f) if len(X) else (np.zeros(0), np.zeros(0)); z = X[:, 2]
    def edge(F):
        ring = np.array(F.exterior.coords[:-1]); c = np.array(F.centroid.coords[0]); o = ring+(ring-c)/np.maximum(1e-3, np.linalg.norm(ring-c, axis=1))[:, None]*.9; W = M.to_world(o, f); return ground(W[:, 0], W[:, 1])
    og = edge(F); zg = float(np.median(og)); ins = contains_xy(F.buffer(.15), u, v); near = contains_xy(F.buffer(4.5), u, v)
    cells = lambda m: len(set(zip((u[m]/1.).astype(int).tolist(), (v[m]/1.).astype(int).tolist()))); cr, cg = cells(ins & roofish), cells(ins & (hag < .5) & (cl == 2))
    res = dict(id=b["id"], f=[round(f[0], 3), round(f[1], 3), round(f[2], 5)], g=[round(float(x), 2) for x in og], zg=round(zg, 2), shift=[round(dx, 2), round(dy, 2), round(gain, 3)], area=round(area, 1), reg=round(reg, 2), cover=round(cr/max(1, area), 2), bare=round(cg/max(1, area), 2))
    rr = lambda q: [[[round(float(x), 3), round(float(y), 3)] for x, y in r.coords[:-1]] for r in [q.exterior, *q.interiors]]; res["F"] = rr(F)
    k = ins & last & (hag > 1.6) & (only | (rough < 24)) & (cl != 2)
    if k.sum() < 10 or (cr/max(1, area) < .18 and cg/max(1, area) > .3): res["src"] = "none"; res["n"] = int(k.sum()); return res
    piece = wings(P1); wing = len(piece) > 1; oth = _P.get("others", lambda *a: None)(b, f, dx, dy); B, kind, info, main, allB = [], [], [], [], []
    if not wing:
        B, kind, info, ft = fit(F, u, v, z, zg, cl, last, only, hag, rough, oth); main = [part(q) for q, t in zip(B, kind) if t in ("block", "extra")]
    else:                                                              # every wing in its own axes, then all together in the main ones
        main, B, kind, info, ft = [], [], [], [], None
        for Q in piece:
            fi, Fi, _ = M.frame(Q); Fi = max(M.polys(BL.rectify(Fi).buffer(0)), key=lambda p: p.area); ui, vi = M.to_local(X, fi); rest = unary_union([Polygon(np.stack(M.to_local(np.array(o.exterior.coords), fi), 1)) for o in piece if o is not Q]); oi = _P.get("others", lambda *a: None)(b, fi, dx, dy); r_ = fit(Fi, ui, vi, z, zg, cl, last, only, hag, rough, oi if rest.is_empty else rest if oi is None else oi.union(rest)); t0 = fi[2]-f[2]
            for q, t in zip(r_[0], r_[1]):
                if t != "block": continue
                g = box(q.r[0], q.r[2], q.r[1], q.r[3]).intersection(Fi.buffer(2.5, join_style=2)); T_ = lambda c: np.stack(M.to_local(M.to_world(np.array(c), fi), f), 1); g2 = Polygon(T_(g.exterior.coords)) if g.geom_type == "Polygon" else None
                if g2 is None or g2.is_empty: continue
                e = np.stack(M.to_local(M.to_world(np.array([[0, 0], [1, 0], [0, 1.]]), fi), f), 1); J = np.stack([e[1]-e[0], e[2]-e[0]]); p = []       # plane in the main axes
                for P_ in q.P[:q.k]: ab = np.linalg.solve(J, P_[:2]); p.append([*ab, P_[2]-ab@e[0]])
                m_ = M.Part((g2.bounds[0], g2.bounds[2], g2.bounds[1], g2.bounds[3]), q.t, p, q.k, 0, 0); m_.poly = g2; m_.turn = t0; m_.own = [float(x) for x in q.r]; m_.at = e[0].tolist(); main.append(m_)
    if not main and not B: res["src"] = "none"; res["n"] = int(k.sum()); return res
    if not main: main = [part(max(B, key=lambda q: q.area))]
    # outline: what the blocks cover, plus measured additions
    ex = [box(q.r[0], q.r[2], q.r[1], q.r[3]) for q, t in zip(B, kind) if t == "extra"]; F2 = F
    if ex: F2 = unary_union([F, *[e.difference(oth.buffer(.4)) if oth is not None else e for e in ex]]).buffer(.05, join_style=2).buffer(-.05, join_style=2); F2 = max(M.polys(F2), key=lambda p: p.area)
    un = unary_union([getattr(q, "poly", None) or box(q.r[0], q.r[2], q.r[1], q.r[3]) for q in main]).buffer(.45, join_style=2); gone = F2.difference(un)
    for q in M.polys(gone):                                       # mapped, but bare ground in the survey
        if q.area > 3 and contains_xy(q, u[grd], v[grd]).sum() > 1.2*q.area: F2 = F2.difference(q.buffer(.02, join_style=2))
    F2 = max(M.polys(F2.buffer(0)), key=lambda p: p.area); F = F2; res["F"] = rr(F); res["g"] = [round(float(x), 2) for x in edge(F)]; res["area"] = round(F.area, 1)
    parts = main
    for p in parts: p.dom = tuple(p.r)
    F = strips(F, parts); res["F"] = rr(F); res["g"] = [round(float(x), 2) for x in edge(F)]; res["area"] = round(F.area, 1)
    faces = M.envelope(F, parts); G = M.Graph(F, faces, sliver=.5); mf = G.merged(); U, V, Z = u[k], v[k], z[k]; sm = only[k] & contains_xy(F.buffer(-.4), U, V); zz = M.height(mf, U, V)
    # dormers count as roof for the score
    dorm = []
    for q, t, i in zip(B, kind, info):
        if t != "dormer": continue
        h, ax, sg, a0, a1, fr, dep = i; am = (a0+a1)/2; kd = "gable" if q.t in (2, 4) and q.ridge == ax else "hip" if q.t in (3, 4) else "shed" if q.t in (1, 0) else "gable"; cu, cv = (am, fr+sg*.05) if ax else (fr+sg*.05, am); H = B[h]; hb = float(H.z(cu, cv)[0]); top_ = float(q.z(*( (am, fr+sg*min(dep, 1.)) if ax else (fr+sg*min(dep, 1.), am)))[0]); ev = float(q.z(*((a0+.1, fr+sg*.2) if ax else (fr+sg*.2, a0+.1)))[0])
        dorm.append(dict(at=[round(cu, 2), round(cv, 2)], out=[0, -sg] if ax else [-sg, 0], w=round(a1-a0, 2), depth=round(dep, 2), kind=kd, base=round(hb, 2), eave=round(max(hb+.4, min(ev, top_)), 2), top=round(max(top_, hb+.7), 2))); m = (U >= q.r[0]) & (U <= q.r[1]) & (V >= q.r[2]) & (V <= q.r[3]); zz[m] = np.fmax(zz[m], q.z(U[m], V[m]))
    unit = []
    for q, t, i in zip(B, kind, info):
        if t == "plant": h, a0, a1, b0, b1, rise = i; unit.append([round(x, 2) for x in (a0, a1, b0, b1, rise)]); m = (U >= q.r[0]) & (U <= q.r[1]) & (V >= q.r[2]) & (V <= q.r[3]); zz[m] = np.fmax(zz[m], q.z(U[m], V[m]))
    r = Z-zz
    def stats(r):
        r = r[np.isfinite(r)]; a = np.abs(r); q = a < .3
        if len(r) < 3: return [0., 9., 9., 9.]
        return [round(float(q.mean()), 3), round(float(np.sqrt((r[q]**2).mean())) if q.any() else 9, 3), round(float(np.median(a)), 3), round(float(np.percentile(a, 90)), 2)]
    sf = stats(r); sf.append(round(float((np.abs(np.nan_to_num(r[sm], nan=9)) < .25).mean()), 3) if sm.sum() > 4 else sf[0]); res["fit"] = sf; res["src"] = "fit"; res["n"] = int(k.sum()); use = mf; q = _RF.get(b["id"])
    if q and q["surf"] and area > 300:
        fr = roofer_faces(q, dx, dy, f, F.buffer(.6))
        if fr:
            rq = Z-M.height(fr, U, V); sr = stats(rq); sr.append(round(float((np.abs(np.nan_to_num(rq[sm], nan=9)) < .25).mean()), 3) if sm.sum() > 4 else sr[0]); res["roofer"] = sr
            if sr[4] > sf[4]+(.05 if area > 700 else .1) and sr[4] > .72 and len(fr) < 10+area/45: res["src"] = "roofer"; use = [(g, P, 0) for g, P, _ in fr]; dorm = []; unit = []
    res["parts"] = [dict(r=[round(float(x), 3) for x in q.r], dom=[round(float(x), 3) for x in q.r], t=prim.NAMES[q.t], **(dict(turn=round(q.turn, 5), own=[round(x, 3) for x in q.own], at=[round(x, 3) for x in q.at], poly=[[round(x, 3), round(y, 3)] for x, y in list(q.poly.exterior.coords)[:-1]]) if hasattr(q, "turn") else {}), P=[[round(float(x), 5) for x in p] for p in q.P[:q.k]]) for q in main]; res["faces"] = [[rr(g), [round(float(x), 5) for x in P], int(pi)] for g, P, pi in use]; res["dorm"] = dorm; res["unit"] = unit
    a = ins & (cl != 2) & (hag > 1.6); q = M.height(use, u, v); old = (b.get("parcel") or {}).get("year") or 1900
    for B_, t in zip(B, kind):
        if t in ("dormer", "plant"): m = (u >= B_.r[0]) & (u <= B_.r[1]) & (v >= B_.r[2]) & (v <= B_.r[3]); q[m] = np.fmax(q[m], B_.z(u[m], v[m]))
    rs = np.where(np.isfinite(z-q), z-q, 0); res["chim"] = chimneys(u[a], v[a], rs[a], z[a], None, old < 1960) if area < 900 else []; res["porch"] = []
    for q, t in zip(B, kind):
        if t != "porch": continue
        c = np.array([(q.r[0]+q.r[1])/2, (q.r[2]+q.r[3])/2]); e = [F.bounds[0]-q.r[0], q.r[1]-F.bounds[2], F.bounds[1]-q.r[2], q.r[3]-F.bounds[3]]; cand = [(distance(F, Point(*(c+np.array(n)*-1.*(q.r[1]-q.r[0] if n[0] else q.r[3]-q.r[2])*.75))), n) for n in ([-1, 0], [1, 0], [0, -1], [0, 1])]; n = min(cand, key=lambda x: x[0])[1]; rc = list(q.r)
        # reach in to the wall
        for s in range(12):
            h = [rc[1] if n[0] < 0 else rc[0] if n[0] > 0 else c[0], rc[3] if n[1] < 0 else rc[2] if n[1] > 0 else c[1]]
            if F.buffer(-.1).contains(Point(*h)): break
            if n[0]: rc[1 if n[0] < 0 else 0] -= n[0]*.15
            else: rc[3 if n[1] < 0 else 2] -= n[1]*.15
        inn = [(rc[1] if n[0] < 0 else rc[0]) if n[0] else c[0], (rc[3] if n[1] < 0 else rc[2]) if n[1] else c[1]]; outp = [(rc[0] if n[0] < 0 else rc[1]) if n[0] else c[0], (rc[2] if n[1] < 0 else rc[3]) if n[1] else c[1]]; hi_, lo_ = float(q.z(*inn)[0]), float(q.z(*outp)[0]); res["porch"].append(dict(rect=[round(float(x), 2) for x in rc], out=n, high=round(max(hi_, lo_), 2), low=round(min(hi_, lo_), 2), t=prim.NAMES[q.t]))
    if keep: res["_"] = (B, kind, info, ft, u, v, z, rough, ins, F)
    return res

def roofer_faces(b, dx, dy, f, F):
    """planes from 3DGI roofer in the local frame, clipped to F"""
    out = []
    for ty, rings in b["surf"]:
        if ty != "RoofSurface": continue
        a = np.array(rings[0]); n = np.cross(a-a[0], np.roll(a, -1, 0)-a[0]).sum(0)
        if abs(n[2]) < 1e-6: continue
        u, v = M.to_local(a, f); A = np.stack([u, v, np.ones(len(u))], 1); P = np.linalg.lstsq(A, a[:, 2], rcond=None)[0]
        try: g = Polygon(list(zip(u, v)), [list(zip(*M.to_local(np.array(h), f))) for h in rings[1:]]).buffer(0)
        except Exception: continue
        for q in M.polys(g.intersection(F)):
            if q.area > .1: out.append([q, P, len(out)])
    return out
_RF = {}
def init(fp=None):
    try: _RF.update(json.load(open(f"{S}/roofer.json")))
    except Exception: pass
    B = [b for b in json.load(open(f"{S}/footprints.json"))]; Q = [Polygon(b["poly"][0]) for b in B]; tr = STRtree(Q); ids = [b["id"] for b in B]
    def others(b, f, dx, dy):
        P = Polygon(b["poly"][0]); q = [Q[i] for i in tr.query(P.buffer(8)) if ids[i] != b["id"]]
        if not q: return None
        C, S_ = math.cos(f[2]), math.sin(f[2]); return affine_transform(translate(unary_union(q), dx, dy), [C, S_, -S_, C, -f[0]*C-f[1]*S_, f[0]*S_-f[1]*C])
    _P["others"] = others
def report(R):
    e = [r for r in R if "error" in r]; print(len(R), "done", len(e), "errors", e[0]["error"] if e else ""); print(collections.Counter(r.get("src") for r in R)); s = np.array([r["fit"] for r in R if "fit" in r]); a = np.array([r["area"] for r in R if "fit" in r]); q = np.array([r.get("roofer", [np.nan]*5) for r in R if "fit" in r], float); u = np.array([max(r["fit"][4], r["roofer"][4]) if r["src"] == "roofer" else r["fit"][4] for r in R if "fit" in r])
    for lo, hi in ((0, 60), (60, 160), (160, 450), (450, 1500), (1500, 1e9)):
        k = (a >= lo) & (a < hi)
        if k.any(): print(f"area {lo}-{hi:.0f}: n {k.sum()}, single returns within 25 cm: fit {np.median(s[k, 4]):.3f} (p10 {np.percentile(s[k, 4], 10):.2f}, p3 {np.percentile(s[k, 4], 3):.2f}) roofer {np.nanmedian(q[k, 4]):.2f} used {np.median(u[k]):.3f} (p10 {np.percentile(u[k], 10):.2f}); median |dz| {np.median(s[k, 2]):.3f}")
    print("parts", collections.Counter(p["t"] for r in R for p in r.get("parts", []))); print({k: sum(len(r.get(k, [])) for r in R) for k in ("dorm", "chim", "unit", "porch")}, "seconds", sum(r.get("t", 0) for r in R), "slowest", sorted([(r.get("t", 0), r["id"]) for r in R])[-3:])
if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "core"; core = what == "core"; B = [b for b in json.load(open(f"{S}/footprints.json")) if b["core"] == core]; ids = sys.argv[2:]
    if ids and ids[0].startswith("n="): n = int(ids[0][2:]); B = [B[i] for i in np.random.default_rng(9).permutation(len(B))[:n]]
    elif ids and ids[0] == "wings": B = [b for b in B if len(wings(max(M.polys(Polygon(b["poly"][0], b["poly"][1:]).buffer(0)), key=lambda p: p.area))) > 1]
    elif ids: B = [b for b in B if b["id"] in ids]
    B.sort(key=(lambda b: -b["area"]) if core or ids else (lambda b: (round(math.hypot((b["c"][0]//500+.5)*500, (b["c"][1]//500+.5)*500)), b["c"][0]//500, b["c"][1]//500, -b["area"])))
    if os.environ.get("REVERSE"): B.reverse()                       # a second machine can work from the other end
    out = f"{S}/models{'' if core else '_valley'}{'_sel' if ids else ''}.jsonl"; R = []; t0 = time.time()
    with cf.ProcessPoolExecutor(int(os.environ.get("JOBS", 12)), initializer=init) as ex, open(out+".part", "w") as o:      # the .part file can be read while the run goes on
        for r in ex.map(run, B, chunksize=2 if core or ids else 12):
            R.append(r); o.write(json.dumps(r)+"\n")
            if len(R) % 1000 == 0: o.flush(); print(len(R), "of", len(B), round(time.time()-t0), "s", flush=True)
    os.replace(out+".part", out)
    report(R)
    if os.environ.get("PATCH"):                                    # PATCH=1: put the selected ones into the full file
        f = f"{S}/models{'' if core else '_valley'}.jsonl"; N = {r["id"]: r for r in R if "error" not in r}; L = [json.loads(l) for l in open(f)]; L = [N.pop(r["id"], r) for r in L]+list(N.values()); open(f+".tmp", "w").writelines(json.dumps(r)+"\n" for r in L); os.replace(f+".tmp", f); print("patched", f)
