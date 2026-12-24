"""Terrain mesh tiles, three levels, shared border vertices.  $GP geo/ground/mesh.py [x0 y0 x1 y1]  (default all of CORE; "fine" = level 0 only, when only outlines changed)
Greedy refinement: constrained Delaunay, add the worst point of every triangle that misses the height model by more than the tolerance, repeat.
Reads ~/scratch/ground2/{z.npy, cls.npy} (0.25 m) and, when present, lines.pkl (edges of surfaces, kerbs, walls). Writes gen/terrain/<L>/<ix>_<iy>.glb and index.json"""
import os, sys, json, time, pickle, numpy as np, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numba as nb
O = os.path.expanduser("~/scratch/ground2"); OUT = os.path.expanduser("~/far-above/web/public/gen/terrain"); X0, Y0, X1, Y1 = -1500, -1500, 2000, 1500; R = 0.25
LV = [dict(id=0, size=125, nx=28, ny=24, px=.25, error=.04, step=1), dict(id=1, size=250, nx=14, ny=12, px=.5, error=.15, step=2), dict(id=2, size=500, nx=7, ny=6, px=1., error=.45, step=4)]
U = 125/16384
WT = np.ones(256); WT[[4, 7, 22, 0]] = .35; WT[[2, 3, 5, 6, 26]] = .6; WT[23] = .08   # how much a height error matters, by class: woods, rock and water least, under buildings hardly
@nb.njit(cache=True)
def samp(z, x, y):
    """bilinear between cell centres; x, y in metres"""
    H, W = z.shape; o = np.empty(len(x), np.float64)
    for k in range(len(x)):
        fx = min(max((x[k]+1500.)/.25-.5, 0.), W-1.001); fy = min(max((1500.-y[k])/.25-.5, 0.), H-1.001); i = int(fx); j = int(fy); u = fx-i; v = fy-j
        o[k] = (z[j, i]*(1-u)+z[j, i+1]*u)*(1-v)+(z[j+1, i]*(1-u)+z[j+1, i+1]*u)*v
    return o
@nb.njit(cache=True)
def worst(P, Z, T, zs, cs, x0, y1, r):
    """Z: height per triangle corner (n, 3)"""
    """for every triangle the sample with the largest distance to it (vertical error times cos of the ground slope)"""
    n = len(T); H, W = zs.shape; E = np.zeros(n); X = np.zeros(n); Y = np.zeros(n)
    for t in range(n):
        a, b, c = T[t]; ax, ay, bx, by, cx, cy = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; d = (bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if d <= 1e-9: continue
        i0 = max(int(np.ceil((min(ax, bx, cx)-x0)/r-.5)), 0); i1 = min(int(np.floor((max(ax, bx, cx)-x0)/r-.5)), W-1); j0 = max(int(np.ceil((y1-max(ay, by, cy))/r-.5)), 0); j1 = min(int(np.floor((y1-min(ay, by, cy))/r-.5)), H-1); e = 0.
        for j in range(j0, j1+1):
            y = y1-(j+.5)*r
            for i in range(i0, i1+1):
                x = x0+(i+.5)*r; u = ((x-ax)*(cy-ay)-(cx-ax)*(y-ay))/d; v = ((bx-ax)*(y-ay)-(x-ax)*(by-ay))/d
                if u < 0 or v < 0 or u+v > 1: continue
                q = abs(Z[t, 0]+u*(Z[t, 1]-Z[t, 0])+v*(Z[t, 2]-Z[t, 0])-zs[j, i])*cs[j, i]
                if q > e: e = q; X[t] = x; Y[t] = y
        E[t] = e
    return E, X, Y
def dp(t, z, tol, mx):
    """Douglas-Peucker on a height profile, plus a largest spacing"""
    keep = {0, len(t)-1}; st = [(0, len(t)-1)]
    while st:
        a, b = st.pop()
        if b-a < 2: continue
        l = z[a]+(z[b]-z[a])*(t[a+1:b]-t[a])/(t[b]-t[a]); d = np.abs(l-z[a+1:b]); k = int(d.argmax())
        if d[k] > tol: k += a+1
        elif t[b]-t[a] > mx: k = (a+b)//2
        else: continue
        keep.add(k); st += [(a, k), (k, b)]
    return sorted(keep)
Z = C = GX = GY = LINES = SP = ZR = RD = None
def corner(V, T, road):
    """height of every triangle corner, road.npy decides which level a triangle belongs to (road: bool per triangle)"""
    a = samp(Z, V[:, 0], V[:, 1])[T]
    if ZR is None or not road.any(): return a
    b = samp(ZR, V[:, 0], V[:, 1])[T]; return np.where(road[:, None], b, a)
def onroad(c): return np.isin(C[np.clip(((Y1-c[:, 1])/R).astype(int), 0, C.shape[0]-1), np.clip(((c[:, 0]-X0)/R).astype(int), 0, C.shape[1]-1)], (11, 12))
NC = None
def init():
    global Z, C, GX, GY, NC, ZR
    ZR = np.load(O+"/zr.npy", mmap_mode="r") if os.path.exists(O+"/zr.npy") else None
    NC = np.load(O+"/natural.npy", mmap_mode="r") if os.path.exists(O+"/natural.npy") else np.load(O+"/cls.npy", mmap_mode="r")
    Z = np.load(O+"/z.npy", mmap_mode="r"); C = np.load(O+"/cls.npy", mmap_mode="r"); GX = np.load(O+"/gx.npy", mmap_mode="r"); GY = np.load(O+"/gy.npy", mmap_mode="r")
snap = lambda v, u: np.round(np.asarray(v)/u)*u
BL = {}
def blockfile(ix, iy):
    """outlines of one 250 m block, hard surfaces and buildings: (polygon, class)"""
    k = (ix, iy)
    if k not in BL:
        f = f"{O}/surf/{ix}_{iy}.pkl"
        if len(BL) > 6: BL.clear()
        if os.path.exists(f): D = pickle.load(open(f, "rb")); BL[k] = [(p, c) for p, c in D["hard"]]+[(p, 23) for p in getattr(D["bld"], "geoms", [D["bld"]]) if not p.is_empty]
        else: BL[k] = []
    return BL[k]
def crossings(axis, fixed, a):
    """where outlines on either side meet this 125 m stretch of tile border"""
    from shapely.geometry import LineString, box
    q = []; lo = -1500
    for side in (-.01, .01):
        cx, cy = (a+62.5, fixed+side*100) if axis == "x" else (fixed+side*100, a+62.5); ix, iy = int((cx+1500)//250), int((cy+1500)//250)
        if not (0 <= ix < 14 and 0 <= iy < 12): continue
        l = LineString([(a-.01, fixed+side), (a+125.01, fixed+side)] if axis == "x" else [(fixed+side, a-.01), (fixed+side, a+125.01)]); bx = l.buffer(.5)
        for p, c in blockfile(ix, iy):
            if not p.intersects(bx): continue
            g = p.boundary.intersection(l)
            for t in getattr(g, "geoms", [g]):
                if not t.is_empty: q += [(v[0] if axis == "x" else v[1])-a for v in t.coords]
    return np.array(q)
def border(axis, fixed, a):
    """vertices along one 125 m stretch of tile border: axis 'x' runs east at north=fixed, 'y' runs north at east=fixed. The same for every tile and level."""
    t = np.arange(0, 125.01, .25); f = np.full_like(t, fixed); x, y = (a+t, f) if axis == "x" else (f, a+t); z = samp(Z, x, y); k = dp(t, z, .03, 12.); u = 2*U; q = list(snap(t[k], u)); q[-1] = 125.
    X = np.unique(snap(np.clip(crossings(axis, fixed, a), 0, 125), u)); keep = []
    for v in X:
        if v > .06 and v < 124.94 and (not keep or v-keep[-1] > .045): keep.append(v)
    keep = np.array(keep); q = [v for v in q if v in (0., 125.) or not len(keep) or np.abs(keep-v).min() > .12]; return np.unique(np.r_[q, keep])
def lines_of(x0, y0, x1, y1, b):
    """outlines inside the tile as points and segments; ends on the border snap to the shared border vertices b"""
    import shapely; from shapely.geometry import box, LineString, MultiLineString; from shapely.ops import unary_union
    bx = box(x0, y0, x1, y1); H = [(p, c) for p, c in blockfile(int((x0+1500)//250), int((y0+1500)//250)) if p.intersects(bx)]
    if not H: return None
    q = [(p.intersection(bx), c) for p, c in H]; q = [(g, c) for p, c in q for g in getattr(p, "geoms", [p]) if g.geom_type == "Polygon" and g.area > 1e-3]
    if not q: return None
    L = unary_union([g.boundary for g, _ in q]); L = shapely.set_precision(L.simplify(.012), U*2); L = unary_union(L); P, S, ix = [], [], {}
    def add(v):
        v = np.array(v, float); on = [abs(v[0]-x0) < .02, abs(v[0]-x1) < .02, abs(v[1]-y0) < .02, abs(v[1]-y1) < .02]
        if any(on): m = b[np.abs(b-v).max(1).argmin()]; v = m if np.abs(m-v).max() < .2 else v
        k = (round(v[0]/U), round(v[1]/U))
        if k not in ix: ix[k] = len(P); P.append(v)
        return ix[k]
    for l in getattr(L, "geoms", [L]):
        c = np.array(l.coords)
        # long straight pieces get points in between so that the edge follows the ground
        for v, w in zip(c[:-1], c[1:]):
            onb = any(abs(v[k]-e) < .02 and abs(w[k]-e) < .02 for k, e in ((0, x0), (0, x1), (1, y0), (1, y1)))
            if onb: continue
            # wherever the ground bends too: a stretch that spans a hollow stands over the lawn beside it as a dark step
            n = max(1, int(np.ceil(np.linalg.norm(w-v)/.25))); f = np.arange(n+1)/n; r = v+(w-v)*f[:, None]; k = dp(f*np.linalg.norm(w-v), samp(Z, r[:, 0], r[:, 1]), .012, 4.); m = [add(np.round(r[t]/U)*U) for t in k]; S += [(i, j) for i, j in zip(m[:-1], m[1:]) if i != j]
    return np.array(P).reshape(-1, 2), np.array(S, int).reshape(-1, 2), q
def frames(V, T, q, cls):
    """class of every triangle from the outlines, and metres along and across its walk. Returns class, uv per corner, frame key"""
    import shapely; from shapely import STRtree; c = V[T].mean(1); pt = shapely.points(c); sf = cls.copy(); uv = V[T].copy(); key = np.zeros(len(T), int); t = STRtree([g for g, _ in q]); a, b = t.query(pt, "within"); own = np.full(len(T), -1); own[a[::-1]] = b[::-1]; m = own >= 0; sf[m] = np.array([k for _, k in q])[own[m]]
    global SP
    if SP is None: SP = [s for s in pickle.load(open(O+"/shared.pkl", "rb"))["S"]]; SP.append(STRtree([s["poly"] for s in SP]))
    S, st = SP[:-1], SP[-1]; h = np.nonzero(m & np.isin(sf, HARD))[0]
    if len(h):
        i, j = st.query(pt[h], "intersects"); best = {}
        for i_, j_ in zip(h[i], j):
            s = S[j_]; d = np.abs(s["mid"]-c[i_]).max(1).min(); w = (s["cls"] != sf[i_])*10+(s["kind"] == "crossing")*5+shapely.distance(shapely.linestrings(s["mid"]), pt[i_])/max(s["w"], .5)
            if i_ not in best or w < best[i_][0]: best[i_] = (w, j_)
        by = {}
        for i_, (w, j_) in best.items(): by.setdefault(j_, []).append(i_)
        for j_, r in by.items(): r = np.array(r); uv[r] = along(S[j_]["mid"], S[j_]["s"], V[T[r]].reshape(-1, 2)).reshape(-1, 3, 2); key[r] = j_+1
        for k in np.unique(own[[i_ for i_ in h if i_ not in best]]) if len(best) < len(h) else []:
            r = np.array([i_ for i_ in h if own[i_] == k and i_ not in best]); g = q[k][0].minimum_rotated_rectangle; e = np.array(g.exterior.coords) if g.geom_type == "Polygon" else np.array([[0, 0], [1, 0], [1, 1.]]); d = np.diff(e[:3], axis=0); d = d[np.linalg.norm(d, axis=1).argmax()]; d /= np.linalg.norm(d)+1e-9; o = V[T[r]]-e[0]; uv[r] = np.stack([-o[..., 0]*d[1]+o[..., 1]*d[0], o @ d], -1); key[r] = 100000+k
    return sf, uv, key
@nb.njit(cache=True)
def _along(m, s, P):
    o = np.empty((len(P), 2)); n = len(m)
    for i in range(len(P)):
        best = 1e18
        for k in range(n-1):
            ax, ay = m[k]; dx, dy = m[k+1, 0]-ax, m[k+1, 1]-ay; l2 = dx*dx+dy*dy+1e-12; t = ((P[i, 0]-ax)*dx+(P[i, 1]-ay)*dy)/l2; u = t if (k == 0 and t < 0) or (k == n-2 and t > 1) else min(max(t, 0.), 1.); x, y = P[i, 0]-ax-u*dx, P[i, 1]-ay-u*dy; d = x*x+y*y
            if d < best: l = np.sqrt(l2); best = d; o[i, 0] = -(x*dy-y*dx)/l if d > 1e-12 else 0.; o[i, 1] = s[k]+u*l
    return o
def along(m, s, P): return _along(np.asarray(m, float), np.asarray(s, float), np.asarray(P, float))
HARD = [8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 27]
def build(L, ix, iy):
    import triangle as tr, glb
    l = LV[L]; S = l["size"]; x0 = X0+ix*S; y0 = Y0+iy*S; x1, y1 = x0+S, y0+S; u = 2*U if L == 2 else U; s = l["step"]; r = R*s; tol = l["error"]
    j0, i0 = int((Y1-y1)/R), int((x0-X0)/R); n = int(S/R); zs = np.asarray(Z[j0:j0+n, i0:i0+n]); gx, gy = np.asarray(GX[j0:j0+n, i0:i0+n]), np.asarray(GY[j0:j0+n, i0:i0+n])
    if L == 0 and ZR is not None: zs = np.where(np.isin(C[j0:j0+n, i0:i0+n], (11, 12)), np.asarray(ZR[j0:j0+n, i0:i0+n]), zs)
    if s > 1: m = n//s; zs = zs.reshape(m, s, m, s).mean((1, 3)); gx = gx.reshape(m, s, m, s).mean((1, 3)); gy = gy.reshape(m, s, m, s).mean((1, 3))
    zs = zs.astype(np.float64); sl2 = gx.astype(np.float64)**2+gy.astype(np.float64)**2; cs = WT[np.asarray(C[j0:j0+n, i0:i0+n])[s//2::s, s//2::s]]/np.sqrt(1+sl2)*np.where(sl2 > .4, .5, 1.); B = []
    for k in range(S//125):
        for y in (y0, y1): t = border("x", y, x0+125*k); B.append(np.stack([x0+125*k+t, np.full_like(t, y)], 1))
        for x in (x0, x1): t = border("y", x, y0+125*k); B.append(np.stack([np.full_like(t, x), y0+125*k+t], 1))
    b = np.unique(np.concatenate(B), axis=0); ang = np.where(b[:, 1] == y0, b[:, 0]-x0, np.where(b[:, 0] == x1, S+b[:, 1]-y0, np.where(b[:, 1] == y1, 3*S-(b[:, 0]-x0), 4*S-(b[:, 1]-y0)))); b = b[np.argsort(ang, kind="stable")]; nb_ = len(b); seg = np.stack([np.arange(nb_), (np.arange(nb_)+1) % nb_], 1)
    P = b; q = None; ov = S/2; g = np.arange(S/8, S, S/4); G = snap(np.stack(np.meshgrid(x0+g, y0+g), -1).reshape(-1, 2), u)
    if L == 0:
        o = lines_of(x0, y0, x1, y1, b)
        if o is not None:
            LP, LS, q = o; K = {(round(v[0]/U), round(v[1]/U)): i for i, v in enumerate(P)}; mp = []; ex = []
            for v in LP:
                k = (round(v[0]/U), round(v[1]/U))
                if k not in K: K[k] = nb_+len(ex); ex.append(v)
                mp.append(K[k])
            mp = np.array(mp); P = np.concatenate([P, np.array(ex).reshape(-1, 2)]); e = mp[LS]; e = e[e[:, 0] != e[:, 1]]; bs = set(map(tuple, np.sort(seg, 1))); e = np.array([v for v in np.unique(np.sort(e, 1), axis=0) if tuple(v) not in bs], int).reshape(-1, 2); seg = np.concatenate([seg, e])
            G = G[[np.abs(P-v).max(1).min() > .5 for v in G]]
    P = np.concatenate([P, G]); fixed = len(P)
    for it in range(40):
        try: t = tr.triangulate(dict(vertices=P-[x0+ov, y0+ov], segments=seg), "pQ")
        except RuntimeError:   # two outlines run over each other within a hair somewhere: a grain of noise far below what is stored lets it through
            i = np.arange(nb_, len(P)); J = np.random.default_rng(it).normal(0, 2e-5, (len(i), 2)); Q_ = P.copy(); Q_[i] += J; t = tr.triangulate(dict(vertices=Q_-[x0+ov, y0+ov], segments=seg), "pQ")
        V = t["vertices"]+[x0+ov, y0+ov]; T = t["triangles"]
        if len(V) > len(P): P = np.concatenate([P, V[len(P):]])  # crossing segments: triangle put a point there, keep it
        e, x, y = worst(V, corner(V, T, onroad(V[T].mean(1)) if L == 0 else np.zeros(len(T), bool)), T, zs, cs, x0, y1, r); bad = e > tol
        if not bad.any(): break
        N = snap(np.stack([x[bad], y[bad]], 1), u); N = N[np.argsort(-e[bad])]; key = np.unique(np.floor(N/(r*1.01)).astype(np.int64), axis=0, return_index=True)[1]; N = N[np.sort(key)]
        N = N[(N[:, 0] > x0+.1) & (N[:, 0] < x1-.1) & (N[:, 1] > y0+.1) & (N[:, 1] < y1-.1)]
        if len(N): from scipy.spatial import cKDTree; N = N[cKDTree(V).query(N)[0] > (.11 if L == 0 else .2)]
        if not len(N): break
        P = np.concatenate([P, N])
    z = np.round(samp(Z, V[:, 0], V[:, 1])/(2*U))*(2*U); nx, ny = -samp(GX, V[:, 0], V[:, 1]), -samp(GY, V[:, 0], V[:, 1]); nn = np.stack([nx, ny, np.ones_like(nx)], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]
    T = T.astype(np.int64); p, w = V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]; a = p[:, 0]*w[:, 1]-p[:, 1]*w[:, 0]; T[a < 0] = T[a < 0][:, ::-1]; T = T[np.abs(a) > 1e-7]
    pos = np.column_stack([V, z]); c = V[T].mean(1); chk = corner(V, T, onroad(c) if L == 0 else np.zeros(len(T), bool)); err = float(worst(V, chk, T, zs, cs, x0, y1, r)[0].max()); T0_ = T; sf = NC[np.clip(((Y1-c[:, 1])/R).astype(int), 0, C.shape[0]-1), np.clip(((c[:, 0]-X0)/R).astype(int), 0, C.shape[1]-1)].astype(np.uint8) if L == 0 else None
    if L == 0: sf, uv, fk = frames(V, T, q or [], sf)
    # skirt
    ed = {}; onb = (V[:, 0] == x0) | (V[:, 0] == x1) | (V[:, 1] == y0) | (V[:, 1] == y1); same = lambda p, w: (V[p, 0] == V[w, 0] and V[p, 0] in (x0, x1)) or (V[p, 1] == V[w, 1] and V[p, 1] in (y0, y1))
    for ti in np.nonzero(onb[T].sum(1) >= 2)[0]:
        t = T[ti]
        for k, (p, w) in enumerate(((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))):
            if onb[p] and onb[w] and same(p, w): ed[(p, w)] = (ti, k)
    e = np.array(list(ed)); et = np.array([v[0] for v in ed.values()]); k0 = len(pos); lo = pos.copy(); lo[:, 2] -= .6; pos = np.concatenate([pos, lo]); nn = np.concatenate([nn, nn])
    sk = np.concatenate([np.stack([e[:, 1], e[:, 0], e[:, 0]+k0], 1), np.stack([e[:, 1], e[:, 0]+k0, e[:, 1]+k0], 1)]); nt = len(T); T2 = np.concatenate([T, sk]); M = dict(name="ground", pos=pos, idx=T2, nor=nn)
    if L == 0:  # one class and one walk per triangle: split vertices between them
        ek = np.array([v[1] for v in ed.values()]); ua, ub = uv[et, ek], uv[et, (ek+1) % 3]; uv = np.concatenate([uv, np.stack([ub, ua, ua], 1), np.stack([ub, ua, ub], 1)]); sf = np.concatenate([sf, sf[et], sf[et]]); fk = np.concatenate([fk, fk[et], fk[et]])
        cor = np.column_stack([T2.ravel(), np.repeat(sf, 3), np.repeat(fk, 3)]); uq, first, inv = np.unique(cor, axis=0, return_index=True, return_inverse=True); vi = uq[:, 0]; UV = uv.reshape(-1, 2)[first]; UV = np.where((uq[:, 2] == 0)[:, None], pos[vi, :2]-[x0+ov, y0+ov], UV); ps = pos[vi].copy(); rd = np.isin(uq[:, 1], (11, 12))
        if ZR is not None and rd.any(): low = vi[rd] >= k0; ps[rd, 2] = np.round(samp(ZR, ps[rd, 0], ps[rd, 1])/(2*U))*(2*U)-low*.6
        M.update(pos=ps, nor=nn[vi], idx=inv.reshape(-1, 3), _SURF=uq[:, 1].astype(np.uint8), TEXCOORD_0=UV.astype(np.float32))
    d = f"{OUT}/{L}"; os.makedirs(d, exist_ok=True); zc = round(float((pos[:, 2].min()+pos[:, 2].max())/2)); f = f"{d}/{ix}_{iy}.glb"; by = glb.write(f+".tmp", [M], (x0+ov, y0+ov, zc), unit=u); os.replace(f+".tmp", f)
    return f"{L}/{ix}_{iy}", [round(float(pos[:k0, 2].min()), 2), round(float(pos[:k0, 2].max()), 2), int(len(M["idx"])), by], it, err
def job(a):
    try: return build(*a)
    except Exception as ex: import traceback; return "ERR", a, traceback.format_exc()[-600:]
if __name__ == "__main__":
    t0 = time.time(); fine = "fine" in sys.argv; sys.argv = [a for a in sys.argv if a != "fine"]; q = [float(v) for v in sys.argv[1:5]] if len(sys.argv) > 4 else [X0, Y0, X1, Y1]
    J = [(l["id"], i, j) for l in (LV[:1] if fine else LV[::-1]) for j in range(l["ny"]) for i in range(l["nx"]) if X0+(i+1)*l["size"] > q[0] and X0+i*l["size"] < q[2] and Y0+(j+1)*l["size"] > q[1] and Y0+j*l["size"] < q[3]]
    f = OUT+"/index.json"; I = json.load(open(f)) if os.path.exists(f) and len(sys.argv) > 4 else dict(tiles={}); I.update(version=1, origin=[X0, Y0], levels=[{k: v for k, v in l.items() if k != "step"} for l in LV]); st = {}
    init(); samp(np.zeros((4, 4), np.float32), np.zeros(1), np.zeros(1))
    with cf.ProcessPoolExecutor(12, initializer=init) as ex:
        for r in ex.map(job, J, chunksize=2):
            if r[0] == "ERR":
                bad = st.setdefault("ERR", []); bad.append(r[1]); print(*r, flush=True) if len(bad) < 3 else None; continue
            I["tiles"][r[0]] = r[1]; s = st.setdefault(r[0][0], []); s.append((r[1][2], r[1][3], r[2], r[3]))
    os.makedirs(OUT, exist_ok=True); json.dump(I, open(f+".tmp", "w"), separators=(",", ":")); os.replace(f+".tmp", f)
    if "ERR" in st: print(len(st["ERR"]), "tiles failed", st.pop("ERR")[:12])
    for k, v in sorted(st.items()): v = np.array(v); print("level", k, len(v), "tiles, triangles mean %d max %d sum %.2fM, %.1f MB, rounds max %d, error max %.3f" % (v[:, 0].mean(), v[:, 0].max(), v[:, 0].sum()/1e6, v[:, 1].sum()/1e6, v[:, 2].max(), v[:, 3].max()))
    print("%.0f s" % (time.time()-t0))
