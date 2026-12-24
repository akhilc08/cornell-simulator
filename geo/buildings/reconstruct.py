"""Every building in CORE from footprint + survey to a model. $GEO geo/buildings/reconstruct.py [id ...]
-> ~/scratch/buildings/models.jsonl, one building per line (fields in docs/notes/buildings.md). With ids: only those, printed."""
import os, sys, json, math, numpy as np, concurrent.futures as cf, traceback
from shapely.geometry import Polygon, box, Point, LineString
from shapely import contains_xy
from shapely.affinity import translate
import model as M, prim
S = os.path.expanduser("~/scratch/buildings")
_P = {}
def store():
    if not _P:
        from points import Points, OUT
        import rasterio
        _P["P"] = Points(); [_P.__setitem__(k, np.load(f"{OUT}/{k}.npy", mmap_mode="r")) for k in ("hag", "rough", "nz")]
        with rasterio.open(os.path.expanduser("~/data/world/dtm.tif")) as s: _P["D"] = s.read(1)
    return _P
def gather(x0, y0, x1, y1):
    from points import X0, Y0, W, H
    q = store(); P = q["P"]; i0, i1 = max(0, int(x0-X0)), min(W-1, int(x1-X0)); j0, j1 = max(0, int(y0-Y0)), min(H-1, int(y1-Y0))
    if i1 < i0 or j1 < j0: ix = np.zeros(0, int)
    else: ix = np.concatenate([np.arange(P.start[j*W+i0], P.start[j*W+i1+1]) for j in range(j0, j1+1)])
    return np.asarray(P.xyz[ix], "f8"), np.asarray(P.att[ix]), q["hag"][ix], q["rough"][ix], q["nz"][ix]
def dtm(x, y):
    from frame import CORE
    D = store()["D"]; u = np.clip((np.asarray(x, float)-CORE[0])/.5-.5, 0, D.shape[1]-1.001); v = np.clip((CORE[3]-np.asarray(y, float))/.5-.5, 0, D.shape[0]-1.001); i = u.astype(int); j = v.astype(int); a = u-i; b = v-j
    return (D[j, i]*(1-a)+D[j, i+1]*a)*(1-b)+(D[j+1, i]*(1-a)+D[j+1, i+1]*a)*b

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

def chimneys(u, v, r, z, pts, parts):
    """lone points well above the roof, with nothing leafy around them"""
    out = []
    k = (r > .45) & (r < 4)
    for c in M.clusters(u, v, k, .5):
        w = np.ptp(u[c])+.2, np.ptp(v[c])+.2
        if max(w) > 2.2 or len(c) > 14: continue
        cu, cv = u[c].mean(), v[c].mean(); d = np.hypot(u-cu, v-cv); ring = (d > 1.4) & (d < 3.2)
        if (ring & k).sum() > 1: continue
        out.append([round(float(cu), 2), round(float(cv), 2), round(float(z[c].max()), 2), len(c)])
    return sorted(out, key=lambda c: -c[3])[:5]

def dormers(parts, u, v, z, r, smooth, F):
    """raised patches on a slope: position along the eave, width, front, ridge height, and whether its roof is a shed or a small gable"""
    out = []
    for pi, p in enumerate(parts):
        if p.t not in (2, 3, 4, 5, 6): continue
        zz = p.P[:, 0][None]*u[:, None]+p.P[:, 1][None]*v[:, None]+p.P[:, 2][None]; act = zz.argmin(1); inn = (u > p.r[0]-.2) & (u < p.r[1]+.2) & (v > p.r[2]-.2) & (v < p.r[3]+.2)
        for k in range(p.k):
            g = p.P[k]; s = math.hypot(g[0], g[1])
            if s < .2: continue
            ax = 1 if abs(g[1]) > abs(g[0]) else 0; o = 1-ax; sg = np.sign(g[ax]); A, B = (u, v) if o == 0 else (v, u)             # A along the eave, B across it
            e0 = p.r[2*ax] if sg > 0 else p.r[2*ax+1]; dep = (B-e0)*sg; q = inn & (act == k) & (r > .3) & (r < 3.6) & smooth
            for c in M.clusters(A, dep, q, .7):
                if len(c) < 5: continue
                a0, a1 = np.percentile(A[c], [3, 97]); d0, d1 = np.percentile(dep[c], [3, 97]); w = a1-a0+.35
                if w < .9 or d1-d0 < .5 or w > .92*(p.r[2*o+1]-p.r[2*o]) and w > 9: continue
                fillc = len(c)/max(1, (inn & (A > a0) & (A < a1) & (dep > d0) & (dep < d1)).sum())
                if fillc < .55: continue
                am = (a0+a1)/2; best = None
                L, m0, t = prim.lin(dep[c].copy(), z[c].copy(), 60, -.05, s*.8, 5); best = (L/len(c)+.004, "shed", m0, t)
                if w > 1.1: L, m1, t1 = prim.lin(-np.abs(A[c]-am), z[c].copy(), 60, .25, 2.4, 5); best = min(best, (L/len(c), "gable", m1, t1))
                if best[0] > .05: continue
                out.append(dict(part=pi, plane=k, a=[round(float(a0-.15), 2), round(float(a1+.15), 2)], d=[round(float(max(0, d0-.25)), 2), round(float(d1), 2)], kind=best[1], z=round(float(best[2]), 2), t=round(float(best[3]), 3), n=len(c), top=round(float(np.percentile(z[c], 95)), 2)))
    return out

def units(parts, u, v, z, r, F):
    """plant on flat roofs"""
    out = []; flat = np.zeros(len(u), bool)
    for p in parts:
        if p.t == 0 and not p.nodata: flat |= (u > p.r[0]+.3) & (u < p.r[1]-.3) & (v > p.r[2]+.3) & (v < p.r[3]-.3)
    for c in M.clusters(u, v, flat & (r > .45) & (r < 7), .8):
        if len(c) < 3: continue
        a0, a1 = np.percentile(u[c], [4, 96]); b0, b1 = np.percentile(v[c], [4, 96]); h = float(np.percentile(r[c], 80))
        if max(a1-a0, b1-b0) > 26: continue
        out.append([round(float(x), 2) for x in (a0-.2, a1+.2, b0-.2, b1+.2, h)]+[len(c)])
    return sorted(out, key=lambda c: -c[5])[:40]

def porches(F, u, v, hag, z, smooth, inside):
    """low roofs just outside the outline: porches and canopies the map left out"""
    out = []; b = F.bounds
    for ax, side in ((1, 0), (1, 1), (0, 0), (0, 1)):
        A, B = (u, v) if ax == 1 else (v, u); e = b[(ax if side == 0 else ax+2)]; d = (e-B) if side == 0 else (B-e); lo, hi = b[1-ax], b[3-ax]
        k = (d > .5) & (d < 3.6) & (A > lo-.3) & (A < hi+.3); q = k & smooth & (hag > 2.1) & (hag < 4.6)
        if q.sum() < 6: continue
        n = int(np.ceil(hi-lo)); h = np.clip((A-lo).astype(int), 0, n-1); c = np.bincount(h[q], minlength=n); t = np.bincount(h[k], minlength=n); on = (c >= 2) & (c > .4*t); i = 0
        while i < n:
            if not on[i]: i += 1; continue
            j = i
            while j+1 < n and (on[j+1] or (j+2 < n and on[j+2])): j += 1
            m = q & (h >= i) & (h <= j)
            if j-i+1 >= 2 and m.sum() >= 6:
                dep = float(np.percentile(d[m], 92))+.2; L, e0, g = prim.lin(d[m].copy(), z[m].copy(), 60, -.8, .1, 3)
                if L/m.sum() < .04 and dep > 1.1: out.append(dict(ax=ax, side=side, a=[round(float(np.percentile(A[m], 3)), 2), round(float(np.percentile(A[m], 97)), 2)], depth=round(min(dep, 3.6), 2), z=round(float(e0), 2), slope=round(float(g), 3), n=int(m.sum())))
            i = j+1
    return out

def roofer_faces(b, dx, dy, f, F, refit=None):
    """LoD 2.2 roof planes in the local frame, clipped to F"""
    out = []; C, S_ = math.cos(f[2]), math.sin(f[2])
    for ty, rings in b["surf"]:
        if ty != "RoofSurface": continue
        a = np.array(rings[0]); a = a-0; n = np.cross(a-a[0], np.roll(a, -1, 0)-a[0]).sum(0)
        if abs(n[2]) < 1e-6: continue
        u, v = M.to_local(a, f); A = np.stack([u, v, np.ones(len(u))], 1); P = np.linalg.lstsq(A, a[:, 2], rcond=None)[0]
        try: g = Polygon(list(zip(u, v)), [list(zip(*M.to_local(np.array(h), f))) for h in rings[1:]]).buffer(0)
        except Exception: continue
        for q in M.polys(g.intersection(F)):
            if q.area > .1: out.append([q, P, len(out)])
    return out

def run(b):
    try: return one(b)
    except Exception: return dict(id=b["id"], error=traceback.format_exc()[-600:])

def one(b):
    P0 = Polygon(b["poly"][0], b["poly"][1:]).buffer(0); P0 = max(M.polys(P0), key=lambda p: p.area); bx = P0.bounds
    X, att, hag, rough, nz = gather(bx[0]-6, bx[1]-6, bx[2]+6, bx[3]+6); last = att[:, 1] == att[:, 2]
    roofish = (hag > 1.8) & (rough < 16) & (att[:, 0] != 2) & last; grd = hag < .6
    dx, dy, gain = align(P0, X, roofish, grd); P1 = translate(P0, dx, dy); f, F, reg = M.frame(P1.simplify(.12)); F = F.buffer(0)
    if F.geom_type != "Polygon": F = max(M.polys(F), key=lambda p: p.area)
    u, v = M.to_local(X, f); z = X[:, 2]; ins = contains_xy(F.buffer(.15), u, v); smooth = (rough < 16) & last
    ring = np.array(F.exterior.coords[:-1]); W = M.to_world(ring, f); cen = np.array(F.centroid.coords[0]); out = ring+(ring-cen)/np.maximum(1e-3, np.linalg.norm(ring-cen, axis=1))[:, None]*.9; OW = M.to_world(out, f); gz = np.minimum(dtm(W[:, 0], W[:, 1]), dtm(OW[:, 0], OW[:, 1])+.6); og = dtm(OW[:, 0], OW[:, 1])
    zg = float(np.median(og)); area = F.area
    # is there a building at all? share of the outline covered by roof-like points against bare ground
    cells = lambda m: len(set(zip((u[m]/1.0).astype(int).tolist(), (v[m]/1.0).astype(int).tolist())))
    cr, cg, ca = cells(ins & roofish), cells(ins & (hag < .5) & (att[:, 0] == 2)), cells(ins)
    res = dict(id=b["id"], f=[round(f[0], 3), round(f[1], 3), round(f[2], 5)], F=[[[round(x, 3), round(y, 3)] for x, y in r.coords[:-1]] for r in [F.exterior, *F.interiors]], g=[round(float(x), 2) for x in og], zg=round(zg, 2), shift=[round(dx, 2), round(dy, 2), round(gain, 3)], area=round(area, 1), reg=round(reg, 2), cover=round(cr/max(1, area), 2), bare=round(cg/max(1, area), 2))
    k = ins & last & (hag > 1.6) & (rough < 24) & (att[:, 0] != 2)
    if k.sum() < .25*area: k = ins & last & (hag > 1.6) & (att[:, 0] != 2)
    U, V, Z = u[k], v[k], z[k]; n = len(Z); res["n"] = int(n)
    if n < 10 or (cr/max(1, area) < .18 and cg/max(1, area) > .3): res["src"] = "none"; return res
    # lines the plan offers for cutting it into rectangles
    lines = [[], []]
    for r in [F.exterior, *F.interiors]:
        q = np.array(r.coords)
        for a, c in zip(q, q[1:]):
            d = np.abs(c-a)
            if d.max() < .5: continue
            if d[0] < .12*d[1]: lines[0].append(((a[0]+c[0])/2, d[1]))
            elif d[1] < .12*d[0]: lines[1].append(((a[1]+c[1])/2, d[0]))
    L = []
    for q in lines:
        q.sort(); g = []
        for x, w in q:
            if g and x-g[-1][0] < .45: a = g[-1]; a[0] = (a[0]*a[1]+x*w)/(a[1]+w); a[1] += w
            else: g.append([x, w])
        L.append([a[0] for a in g])
    big = area > 450; wt = min(1.0, 420/n) if not big else min(1.0, 1400/n); B = F.bounds; parts = []
    M.split(F, U, V, Z, (B[0], B[2], B[1], B[3]), wt, L, 5 if not big else 8, .5 if not big else 1.0, parts, big)
    parts = M.pair_sheds(M.merge(F, U, V, Z, M.pair_sheds(parts), wt)); M.snap_levels(parts)
    for p in parts:                                # nothing measured here: borrow the neighbour's level
        if p.nodata:
            o = [(max(p.r[0]-q.r[1], q.r[0]-p.r[1], p.r[2]-q.r[3], q.r[2]-p.r[3]), q) for q in parts if not q.nodata]
            if o: q = min(o, key=lambda a: a[0])[1]; c = float(np.median(q.z(*( [(p.r[0]+p.r[1])/2], [(p.r[2]+p.r[3])/2])))) if q.t == 0 else float(np.min(q.P[:, 2]+q.P[:, 0]*q.r[0]+q.P[:, 1]*q.r[2])); c = min(max(c, zg+2.4), float(np.nanmax(Z))); p.P = np.array([[0, 0, c]]); p.k = 1; p.t = 0; p.nodata = False
    M.extend(parts, U, V, Z); faces = M.envelope(F, parts)
    if not faces: res["src"] = "none"; return res
    G = M.Graph(F, faces); mf = G.merged(); zz = M.height(mf, U, V); r = Z-zz; ok = np.isfinite(r)
    sm = rough[k] < 11
    def stats(r):
        r = r[np.isfinite(r)]; a = np.abs(r); q = a < .3
        if len(r) < 3: return [0., 9., 9., 9.]
        return [round(float(q.mean()), 3), round(float(np.sqrt((r[q]**2).mean())) if q.any() else 9, 3), round(float(np.median(a)), 3), round(float(np.percentile(a, 90)), 2)]
    sf = stats(r); sf.append(round(float((np.abs(np.nan_to_num(r[sm], nan=9)) < .25).mean()), 3) if sm.sum() > 4 else sf[0]); res["fit"] = sf; src = "fit"; use = mf
    q = _RF.get(b["id"])
    if q and q["surf"]:
        fr = roofer_faces(q, dx, dy, f, F.buffer(.6))
        if fr:
            rr = Z-M.height(fr, U, V); sr = stats(rr); sr.append(round(float((np.abs(np.nan_to_num(rr[sm], nan=9)) < .25).mean()), 3) if sm.sum() > 4 else sr[0]); res["roofer"] = sr
            if area > 160 and sr[4] > sf[4]+(.04 if area > 700 else .08): src = "roofer"
    res["src"] = src; res["parts"] = [dict(r=[round(x, 3) for x in p.r], dom=[round(x, 3) for x in p.dom], t=prim.NAMES[p.t], P=[[round(float(x), 5) for x in q] for q in p.P], L=round(p.L, 4), n=p.n) for p in parts]
    res["faces"] = [[[[[round(x, 3), round(y, 3)] for x, y in r.coords[:-1]] for r in [g.exterior, *g.interiors]], [round(float(x), 5) for x in P], int(pi)] for g, P, pi in use]
    a = ins & last & (att[:, 0] != 2) & (hag > 1.6); rr = z-M.height(mf, u, v); rr = np.where(np.isfinite(rr), rr, 0)
    res["dorm"] = dormers(parts, u[a], v[a], z[a], rr[a], rough[a] < 20, F); res["chim"] = chimneys(u[a], v[a], rr[a], z[a], None, parts); res["unit"] = units(parts, u[a], v[a], z[a], rr[a], F)
    o = ~ins & (hag > 1.5) & (att[:, 0] != 2); near = ~ins; res["porch"] = porches(F, u[near], v[near], hag[near], z[near], smooth[near] & (att[near, 0] != 2), None); return res

_RF = {}
def init():
    global _RF
    try: _RF.update(json.load(open(f"{S}/roofer.json")))
    except Exception: pass
if __name__ == "__main__":
    B = [b for b in json.load(open(f"{S}/footprints.json")) if b["core"]]
    if len(sys.argv) > 1:
        init()
        for b in B:
            if b["id"] in sys.argv[1:]: print(json.dumps(run(b), indent=None)[:6000])
        sys.exit()
    B.sort(key=lambda b: -b["area"]); R = []
    with cf.ProcessPoolExecutor(12, initializer=init) as ex: R = list(ex.map(run, B, chunksize=4))
    with open(f"{S}/models.jsonl", "w") as o: [o.write(json.dumps(r)+"\n") for r in R]
    e = [r for r in R if "error" in r]; print(len(R), "done", len(e), "errors", e[0]["error"] if e else ""); import collections; print(collections.Counter(r.get("src") for r in R))
    s = np.array([r["fit"] for r in R if "fit" in r]); a = np.array([r["area"] for r in R if "fit" in r]); q = np.array([r.get("roofer", [np.nan]*5) for r in R if "fit" in r], float)
    for lo, hi in ((0, 60), (60, 160), (160, 450), (450, 1500), (1500, 1e9)): k = (a >= lo) & (a < hi); print(f"area {lo}-{hi:.0f}: n {k.sum()}, within 30 cm: fit {np.median(s[k, 0]):.2f} (p10 {np.percentile(s[k, 0], 10):.2f}) roofer {np.nanmedian(q[k, 0]):.2f} (p10 {np.nanpercentile(q[k, 0], 10):.2f}); smooth points: fit {np.median(s[k, 4]):.2f} (p10 {np.percentile(s[k, 4], 10):.2f}) roofer {np.nanmedian(q[k, 4]):.2f} (p10 {np.nanpercentile(q[k, 4], 10):.2f}); median |dz| fit {np.median(s[k, 2]):.3f} roofer {np.nanmedian(q[k, 2]):.3f}")
    sh = np.array([r["shift"] for r in R if "shift" in r]); print("shift mean", sh[:, :2].mean(0), "moved", (np.hypot(sh[:, 0], sh[:, 1]) > 0).mean()); print("parts", collections.Counter(p["t"] for r in R for p in r.get("parts", []))); print("dormers", sum(len(r.get("dorm", [])) for r in R), "chimneys", sum(len(r.get("chim", [])) for r in R), "units", sum(len(r.get("unit", [])) for r in R), "porches", sum(len(r.get("porch", [])) for r in R))
