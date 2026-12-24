"""Measure one building from OSM, lidar and the aerials.  $GEO geo/refs/dossier.py <slug> ... | --all | --group <name>
Writes data/refs/<slug>/{measure.json, measure.jpg, plan.jpg, aerial.jpg, lidar.ply}. Runs on the forge."""
import os, sys, json, math, glob, functools, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, laspy, rasterio, numba as nb
from rasterio.windows import from_bounds
from pyproj import Transformer
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
import shapely, shapely.geometry as sg, shapely.ops as so, shapely.affinity as sa
from frame import PROJ
from buildings import BUILDINGS, BY, EXTRA
from outline import outline as lidar_outline
D = os.path.expanduser("~/data"); REFS = f"{ROOT}/data/refs"
TF = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
COMP = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
comp = lambda az: COMP[int((az % 360) / 22.5 + 0.5) % 16]
r2 = lambda v: round(float(v), 2)

# ---------- footprints
@functools.lru_cache(1)
def osm():
    f = f"{REFS}/_cache/osm_buildings.json"
    if not os.path.exists(f):
        ids = {i for b in BUILDINGS for i in b["osm"]}; keep = {}
        for e in json.load(open(f"{ROOT}/data/raw/osm_core.json"))["elements"]:
            t = e.get("tags") or {}; k = e["type"][0] + str(e["id"])
            if k in ids or ((("building" in t) or ("building:part" in t)) and e["type"] != "node"): keep[k] = e
        os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(keep, open(f + ".tmp%d" % os.getpid(), "w")); os.replace(f + ".tmp%d" % os.getpid(), f)
    return json.load(open(f))
def ring(g): 
    x, y = TF.transform([p["lon"] for p in g], [p["lat"] for p in g]); return list(zip(x, y))
def poly(e):
    if e["type"] == "way": return sg.Polygon(ring(e["geometry"])).buffer(0)
    lines = {"outer": [], "inner": []}
    for m in e["members"]:
        if m.get("geometry") and m["type"] == "way": lines["inner" if m.get("role") == "inner" else "outer"].append(sg.LineString(ring(m["geometry"])))
    mk = lambda L: so.unary_union([p for p in so.polygonize(so.unary_union(L))]) if L else sg.Polygon()
    return mk(lines["outer"]).difference(mk(lines["inner"])).buffer(0)
def neighbours(P, own):
    out = []
    for k, e in osm().items():
        if k in own: continue
        try: q = poly(e)
        except Exception: continue
        if not q.is_empty and q.distance(P) < 25: out.append((k, (e.get("tags") or {}).get("name", ""), q))
    return out

# ---------- lidar
def load(bb):
    x0, y0, x1, y1 = bb; X = []
    for ix in range(int(x0 // 500), int(x1 // 500) + 1):
        for iy in range(int(y0 // 500), int(y1 // 500) + 1):
            f = f"{D}/lidar/t_{ix}_{iy}.laz"
            if not os.path.exists(f): continue
            p = laspy.read(f); x, y = np.asarray(p.x), np.asarray(p.y); m = (x > x0) & (x < x1) & (y > y0) & (y < y1)
            c = np.asarray(p.classification)[m]; ok = (c != 7) & (c != 18)
            X.append(np.c_[x[m], y[m], np.asarray(p.z)[m], c, np.asarray(p.return_number)[m], np.asarray(p.number_of_returns)[m], np.asarray(p.intensity)[m]][ok])
    return np.concatenate(X) if X else np.zeros((0, 7))
class Grid:
    def __init__(s, f, bb):
        with rasterio.open(f) as r:
            w = from_bounds(*bb, transform=r.transform).round_offsets().round_lengths(); s.a = r.read(1, window=w, boundless=True, fill_value=0); s.t = r.window_transform(w); s.r = r.res[0]
    def __call__(s, x, y):
        c, r = (np.asarray(x) - s.t.c) / s.r - 0.5, (s.t.f - np.asarray(y)) / s.r - 0.5
        return ndi.map_coordinates(s.a, [np.atleast_1d(r), np.atleast_1d(c)], order=1, mode="nearest")
@nb.njit(cache=True)
def grow(P, N, K, seeds, cosT, dT, minN):
    n = len(P); L = np.full(n, -1, np.int64); q = np.empty(n, np.int64); lab = 0
    for s in seeds:
        if L[s] != -1: continue
        nx, ny, nz = N[s]; d = nx * P[s, 0] + ny * P[s, 1] + nz * P[s, 2]; q[0] = s; h = 0; t = 1; L[s] = lab; nxt = 12
        while h < t:
            i = q[h]; h += 1
            for j in K[i]:
                if j >= n or L[j] != -1: continue
                if abs(nx * N[j, 0] + ny * N[j, 1] + nz * N[j, 2]) < cosT: continue
                if abs(nx * P[j, 0] + ny * P[j, 1] + nz * P[j, 2] - d) > dT: continue
                L[j] = lab; q[t] = j; t += 1
            if t >= nxt:
                m = np.zeros(3)
                for a in range(t): m += P[q[a]]
                m /= t; C = np.zeros((3, 3))
                for a in range(t):
                    v = P[q[a]] - m
                    for b in range(3):
                        for c in range(3): C[b, c] += v[b] * v[c]
                w, V = np.linalg.eigh(C); a0 = V[:, 0]
                if a0[2] < 0: a0 = -a0
                nx, ny, nz = a0[0], a0[1], a0[2]; d = nx * m[0] + ny * m[1] + nz * m[2]; nxt = int(t * 1.6) + 1
        if t < minN:
            for a in range(t): L[q[a]] = -2
        else: lab += 1
    return L, lab
def planes(P, minN=14):
    """Region growing on local normals. Returns label per point and a list of planes."""
    if len(P) < 30: return np.full(len(P), -1), []
    T = cKDTree(P); d, K = T.query(P, k=13, distance_upper_bound=1.7); K = K.astype(np.int64); n = len(P)
    idx = np.where(K >= n, np.arange(n)[:, None], K); Q = P[idx]; m = Q.mean(1, keepdims=True); C = np.einsum("nki,nkj->nij", Q - m, Q - m)
    w, V = np.linalg.eigh(C); N = V[:, :, 0]; N[N[:, 2] < 0] *= -1; cur = w[:, 0] / np.maximum(w.sum(1), 1e-9)
    L, nl = grow(P, N.copy(), K, np.argsort(cur), math.cos(math.radians(11)), 0.14, minN)
    # second chance for stray points close to a plane of a neighbour
    fit = []
    for l in range(nl):
        p = P[L == l]; c = p.mean(0); a = np.linalg.eigh(np.cov((p - c).T))[1][:, 0]; a = a if a[2] > 0 else -a; fit.append((a, a @ c))
    for _ in range(2):
        for i in np.where(L < 0)[0]:
            for j in idx[i][1:7]:
                if L[j] >= 0 and abs(fit[L[j]][0] @ P[i] - fit[L[j]][1]) < 0.12: L[i] = L[j]; break
    return L, fit
def cells_poly(xy, cell=0.5, close=1):
    x0, y0 = xy.min(0) - 2 * cell; i = ((xy - [x0, y0]) / cell).astype(int); g = np.zeros(i.max(0) + 4, bool); g[i[:, 0], i[:, 1]] = True
    g = ndi.binary_closing(np.pad(g, 2), iterations=close + 1)[2:-2, 2:-2] | g; g = ndi.binary_fill_holes(g) if g.sum() < 30 else g
    I = np.argwhere(g); b = shapely.box(x0 + I[:, 0] * cell, y0 + I[:, 1] * cell, x0 + (I[:, 0] + 1) * cell, y0 + (I[:, 1] + 1) * cell)
    return shapely.unary_union(b)

# ---------- measuring
def register(P0, pts, dtm):
    """Slide the OSM footprint (up to 3.5 m) to where the lidar shows solid roof."""
    bb = P0.buffer(8).bounds; c = 0.25; x0, y0 = bb[0], bb[1]; W, H = int((bb[2] - x0) / c) + 1, int((bb[3] - y0) / c) + 1
    h = pts[:, 2] - dtm(pts[:, 0], pts[:, 1]); s = (pts[:, 4] == pts[:, 5]) & (h > 2.5)
    i, j = ((pts[s, 0] - x0) / c).astype(int), ((pts[s, 1] - y0) / c).astype(int); ok = (i >= 0) & (i < W) & (j >= 0) & (j < H); M = np.zeros((H, W)); M[j[ok], i[ok]] = 1
    q = pts[shapely.contains_xy(P0, pts[:, 0], pts[:, 1])]; sp = 1 / math.sqrt(max(len(q) / P0.area, 0.3)); k = int(np.clip(1.7 * sp / c, 3, 8)); yy, xx = np.ogrid[-k:k + 1, -k:k + 1]; dk = xx * xx + yy * yy <= k * k + 1
    M = (ndi.distance_transform_edt(ndi.distance_transform_edt(M == 0) <= k) > k).astype(float)
    if M.sum() * c * c < 0.2 * P0.area: return 0.0, 0.0, r2(M.sum() * c * c / P0.area)
    from rasterio.features import rasterize; from rasterio.transform import Affine
    A = Affine(c, 0, x0, 0, c, y0); inn = rasterize([P0.buffer(-0.1)], (H, W), transform=A).astype(float); ring_ = rasterize([P0.buffer(1.6).difference(P0.buffer(0.3))], (H, W), transform=A).astype(float)
    best = (-9, 0, 0); R = int(3.5 / c)
    def score(dx, dy):
        m = np.roll(np.roll(M, -dy, 0), -dx, 1); return (m * inn).sum() / inn.sum() - 0.8 * (m * ring_).sum() / ring_.sum() - 0.004 * math.hypot(dx, dy)
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            v = score(dx, dy)
            if v > best[0]: best = (v, dx, dy)
    return best[1] * c, best[2] * c, r2((M * inn).sum() / inn.sum())
def rot_of(P):
    """Direction of the building's walls: length-weighted vote over edges, folded to 90 degrees. Then long axis from the box."""
    w, a = [], []
    for g in shapely.get_parts(P):
        c = np.array(g.exterior.coords); v = np.diff(c, axis=0); l = np.hypot(*v.T); w += list(l); a += list(np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 90)
    a, w = np.array(a), np.array(w); th = math.degrees(math.atan2((w * np.sin(np.radians(4 * a))).sum(), (w * np.cos(np.radians(4 * a))).sum()) / 4)
    near = np.abs((a - th + 45) % 90 - 45) < 6
    if near.any(): th = th + ((((a - th + 45) % 90 - 45) * w)[near].sum() / w[near].sum())
    q = sa.rotate(P, -th, origin=(0, 0)); x0, y0, x1, y1 = q.bounds
    if (y1 - y0) > (x1 - x0): th += 90
    th = (th + 90) % 180 - 90; q = sa.rotate(P, -th, origin=(0, 0)); x0, y0, x1, y1 = q.bounds
    return th, x1 - x0, y1 - y0
def segments(P, L, fit, g0):
    S = []
    for l, (a, d) in enumerate(fit):
        p = P[L == l]
        if len(p) < 10: continue
        sl = math.degrees(math.acos(min(1, a[2]))); az = math.degrees(math.atan2(a[0], a[1])) % 360
        if sl > 78: continue
        G = cells_poly(p[:, :2]); G = max(shapely.get_parts(G), key=lambda q: q.area) if G.geom_type == "MultiPolygon" and max(q.area for q in G.geoms) > 0.7 * G.area else G
        S.append(dict(kind="flat" if sl < 3.5 else "pitched", slope=r2(sl), faces=None if sl < 3.5 else comp(az), azimuth=None if sl < 3.5 else r2(az), z_low=r2(np.percentile(p[:, 2], 2)), z_high=r2(np.percentile(p[:, 2], 98)), z_mid=r2(np.median(p[:, 2])),
                      low=r2(np.percentile(p[:, 2], 2) - g0), high=r2(np.percentile(p[:, 2], 98) - g0), area=r2(G.area), n=int(len(p)), plane=[round(float(v), 4) for v in (*a, d)], _g=G))
    S.sort(key=lambda s: -s["area"])
    for i, s in enumerate(S): s["id"] = ("F" if s["kind"] == "flat" else "P") + str(i + 1)
    return S
def coords(G, nd=2): return [[[r2(x), r2(y)] for x, y in r.coords[:-1]] for g in shapely.get_parts(G) for r in [g.exterior, *g.interiors]]
def measure(slug, quiet=False):
    b = BY[slug]; O = osm(); own = [k for k in b["osm"] if k in O]; miss = [k for k in b["osm"] if k not in O]
    parts = [poly(O[k]) for k in own]; P0 = so.unary_union([p.buffer(0.05) for p in parts]).buffer(-0.05); out = f"{REFS}/{slug}"; os.makedirs(out, exist_ok=True)
    bb = tuple(np.array(P0.bounds) + [-26, -26, 26, 26]); pts = load(bb); dtm = Grid(f"{D}/world/dtm.tif", bb); dx, dy, cover = register(P0, pts, dtm)
    F = sa.translate(P0, dx, dy); parts = [sa.translate(p, dx, dy) for p in parts]; F = shapely.simplify(F, 0.08); th, LL, WW = rot_of(F); cx, cy = F.centroid.x, F.centroid.y
    others = neighbours(F, set(own)); g0 = float(np.median(dtm(*np.array(F.buffer(1.5).exterior.coords if F.geom_type == "Polygon" else sg.MultiPoint([p for g in F.geoms for p in g.buffer(1.5).exterior.coords]).convex_hull.exterior.coords).T)))
    # roof points: planar pieces that belong to this footprint (OSM may be metres off, so look 5 m around it)
    touch = so.unary_union([sa.translate(q, dx, dy) for _, _, q in others if q.distance(P0) < 3] or [sg.Polygon()]).difference(F.buffer(0.05))
    h = pts[:, 2] - g0; wide = shapely.contains_xy(F.buffer(5).difference(touch), pts[:, 0], pts[:, 1]) & (pts[:, 3] != 2) & (h > 1.8); R = pts[wide]; core = R[R[:, 4] == R[:, 5]]
    Lb, fit = planes(core[:, :3]); osmF = F; n_in = np.array([shapely.contains_xy(F, *core[Lb == l, :2].T).mean() if (Lb == l).any() else 0 for l in range(len(fit))]); good = np.where((n_in > 0.35) & np.array([a[2] > 0.2 for a, _ in fit] or [False]))[0] if fit else []
    ex = [sg.Polygon(e) for e in EXTRA.get(slug, [])]; sel = np.isin(Lb, good); src = "osm"
    if sel.sum() > 40 or ex:
        if sel.sum() > 40: d_, _ = cKDTree(core[sel, :2]).query(core[:, :2], distance_upper_bound=1.3); sel = sel | (np.isfinite(d_) & (core[:, 2] - g0 > 2.4))
        O2 = lidar_outline(core[sel, :2] if sel.sum() > 40 else np.array(ex[0].exterior.coords), th, ex, close=float(np.clip(1.9 / math.sqrt(max(len(core) / max(F.buffer(3).area, 1), 0.3)), 0.8, 1.7)), plan=F, low=pts[(pts[:, 2] - g0 < 1.6) & (pts[:, 2] - dtm(pts[:, 0], pts[:, 1]) < 1.6), :2])
        if O2 is not None and O2.intersection(F).area / F.area > 0.45: F = O2; src = "lidar 2020, squared"; LL, WW = rot_of(F)[1:] if abs((rot_of(F)[0] - th + 45) % 90 - 45) < 4 else (LL, WW); cx, cy = F.centroid.x, F.centroid.y
    # ground just outside the walls
    ringg = F.buffer(1.5, join_style="mitre"); Gs = np.array([[*g.exterior.interpolate(t).coords[0]] for g in shapely.get_parts(ringg) for t in np.arange(0, g.exterior.length, 1.0)]); gz = dtm(Gs[:, 0], Gs[:, 1])
    free = np.array([not any(q.contains(sg.Point(p)) for _, _, q in others) for p in Gs]); gz_ = gz[free] if free.any() else gz; g0 = float(np.median(gz_))
    keep = shapely.contains_xy(F.buffer(0.9), core[:, 0], core[:, 1]); core, Lb = core[keep], Lb[keep]; R = R[shapely.contains_xy(F.buffer(0.9), R[:, 0], R[:, 1])]
    S = segments(core[:, :3], np.where(np.isin(Lb, good), Lb, -1), fit, g0)
    # heights along every wall
    edges = []
    for gi, g in enumerate(shapely.get_parts(F)):
        for ri, rr in enumerate([g.exterior, *g.interiors]):
            c = np.array(rr.coords)
            if (shapely.is_ccw(rr) if ri == 0 else not shapely.is_ccw(rr)) is False: c = c[::-1]
            for i in range(len(c) - 1):
                a, e = c[i], c[i + 1]; v = e - a; l = float(np.hypot(*v))
                if l < 0.4: continue
                u = v / l; n = np.array([u[1], -u[0]]); q = core[:, :2] - a; t, s = q @ u, -(q @ n); m = (t > 0.1) & (t < l - 0.1) & (s > -0.6) & (s < 1.6); z = core[m, 2]; rl = Lb[m]; z = z[rl >= 0] if (rl >= 0).sum() > 4 else z
                q3 = pts[:, :2] - a; tt, ss = q3 @ u, -(q3 @ n); gm = dtm((a[0] + e[0]) / 2 + 1.2 * n[0], (a[1] + e[1]) / 2 + 1.2 * n[1])[0]; top_ = np.median(z) if len(z) > 4 else gm + 6; w_ = ss[(tt > 0.3) & (tt < l - 0.3) & (ss > -0.7) & (ss < 1.8) & (pts[:, 2] > gm + 1) & (pts[:, 2] < top_ - 0.8) & (pts[:, 3] != 2)]
                hh, he = np.histogram(w_, 25, (-0.7, 1.8)); hs = np.convolve(hh, [1, 1, 1], "same"); kk = int(hs.argmax()); inset = r2(np.median(w_[(w_ > he[max(kk - 1, 0)]) & (w_ < he[min(kk + 2, 25)])])) if len(w_) >= 8 and hs[kk] > 0.4 * len(w_) else None
                gd = dtm(np.array([a[0], (a[0] + e[0]) / 2, e[0]]) + 1.2 * n[0], np.array([a[1], (a[1] + e[1]) / 2, e[1]]) + 1.2 * n[1]); az = math.degrees(math.atan2(n[0], n[1])) % 360
                edges.append(dict(a=[r2(a[0]), r2(a[1])], b=[r2(e[0]), r2(e[1])], len=r2(l), faces=comp(az), azimuth=r2(az), ground=[r2(v) for v in gd], eave=r2(np.median(z)) if len(z) > 4 else None, eave_above_ground=r2(np.median(z) - gd[1]) if len(z) > 4 else None, wall_inset=inset))
    # small tall things: chimneys, finials, cupolas, masts, plant
    pk = []
    if len(core) > 50:
        T = cKDTree(core[:, :2]); rf = np.array([np.percentile(core[ix, 2], 40) if ix else 1e9 for ix in T.query_ball_point(R[:, :2], 3.0)]) if len(R) < 60000 else None
        if rf is not None:
            hi = R[R[:, 2] - rf > 1.3]
            if len(hi) > 1:
                lab = -np.ones(len(hi), int); TT = cKDTree(hi[:, :2]); k = 0
                for i in range(len(hi)):
                    if lab[i] >= 0: continue
                    st = [i]; lab[i] = k
                    while st:
                        for j in TT.query_ball_point(hi[st.pop(), :2], 1.0):
                            if lab[j] < 0: lab[j] = k; st.append(j)
                    k += 1
                for l in range(k):
                    q = hi[lab == l]
                    if len(q) >= 2: pk.append(dict(x=r2(q[:, 0].mean()), y=r2(q[:, 1].mean()), top=r2(q[:, 2].max()), above_ground=r2(q[:, 2].max() - g0), size=[r2(np.ptp(q[:, 0])), r2(np.ptp(q[:, 1]))], n=len(q)))
                pk.sort(key=lambda p: -p["top"])
    zt = np.sort(R[:, 2])[-3:].mean() if len(R) > 10 else None
    M = dict(slug=slug, name=b["name"], group=b["group"], importance=b["importance"], osm=own, osm_missing=miss, units="metres; x east, y north from McGraw Tower; z NAVD88", origin=[r2(cx), r2(cy), r2(g0)], rotation=r2(th), size=[r2(LL), r2(WW)], area=r2(F.area), area_osm=r2(osmF.area), perimeter=r2(F.length),
             osm_shift=[r2(dx), r2(dy)], lidar_cover=cover, footprint_source=src, footprint=coords(F), footprint_osm=coords(osmF), parts=[dict(osm=k, name=(O[k].get("tags") or {}).get("name"), levels=(O[k].get("tags") or {}).get("building:levels"), area=r2(p.area), footprint=coords(p)) for k, p in zip(own, parts)],
             ground=dict(median=r2(g0), min=r2(gz_.min()), max=r2(gz_.max()), n=r2(np.median(gz_[Gs[free, 1] > cy])) if free.any() else None, s=r2(np.median(gz_[Gs[free, 1] < cy])) if free.any() else None, e=r2(np.median(gz_[Gs[free, 0] > cx])) if free.any() else None, w=r2(np.median(gz_[Gs[free, 0] < cx])) if free.any() else None),
             top=r2(zt) if zt else None, top_above_ground=r2(zt - g0) if zt else None, edges=edges, roof=[{k: v for k, v in s.items() if k != "_g"} | dict(outline=coords(shapely.simplify(s["_g"], 0.45))[0]) for s in S if s["area"] > 3], peaks=pk[:40],
             neighbours=[dict(osm=k, name=n) for k, n, q in others])
    json.dump(M, open(out + "/measure.json", "w"), indent=1); return M, dict(F=F, pts=pts, R=R, core=core, Lb=Lb, S=S, dtm=dtm, th=th, g0=g0, others=others, bb=bb, parts=parts, osmF=osmF)
if __name__ == "__main__":
    import sheets
    a = sys.argv[1:]; sl = [b["slug"] for b in BUILDINGS] if "--all" in a else [b["slug"] for b in BUILDINGS if b["group"] in a] if "--group" in a else a
    osm()
    def job(s):
        try:
            M, X = measure(s); sheets.draw(M, X, f"{REFS}/{s}"); return f"{s:28s} {M['size'][0]:6.1f} x {M['size'][1]:5.1f} rot {M['rotation']:6.1f} area {M['area']:7.0f} ground {M['ground']['median']} top +{M['top_above_ground']} shift {M['osm_shift']} cover {M['lidar_cover']} planes {len(M['roof'])} {M['footprint_source']} osm {X['osmF'].area:.0f}"
        except Exception as e:
            import traceback; return f"{s} FAILED {e}\n" + traceback.format_exc()[-900:]
    with cf.ProcessPoolExecutor(min(12, len(sl))) as ex:
        for r in ex.map(job, sl): print(r, flush=True)
