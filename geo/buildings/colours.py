"""True roof colours from the aerials: display values -> surface reflectance (fitted against Sentinel-2 on uniform ground), then the slope's sunlight is divided out.
  $GEO geo/buildings/colours.py core|valley      -> ~/data/buildings/colours.json / colours_valley.json
  {id: {roof: [r,g,b] linear albedo of the slopes, mat, flat: [r,g,b] of flat parts, flat_mat, n, conf}}"""
import os, sys, json, math, numpy as np, rasterio, concurrent.futures as cf, collections
from rasterio.windows import from_bounds
from shapely.geometry import Polygon
from shapely import contains_xy
import model as M
S = os.path.expanduser("~/scratch/buildings"); V = os.path.expanduser("~/data/valley/"); O = os.path.expanduser("~/data/ortho/"); OUT = os.path.expanduser("~/data/buildings")
SRC = dict(core=(O+"2023.tif", V+"s2_bare_L0.tif", "models.jsonl"), valley=(V+"naip_autumn.tif", V+"s2_autumn_L0.tif", "models_valley.jsonl"))
def calibrate(img, s2):
    """one rising curve per channel: display value 0..1 -> reflectance"""
    from scipy import ndimage as ndi
    r, q = rasterio.open(img), rasterio.open(s2); b0, b1 = r.bounds, q.bounds; x0, y0, x1, y1 = [math.ceil(v/8)*8 for v in (max(b0.left, b1.left), max(b0.bottom, b1.bottom))]+[math.floor(v/8)*8 for v in (min(b0.right, b1.right), min(b0.top, b1.top))]; k = int(round(8/r.res[0]))
    n = r.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, r.transform)).astype("f4")/255; h, w = n.shape[1]//k, n.shape[2]//k; n = n[:, :h*k, :w*k].reshape(3, h, k, w, k); mu, sd = n.mean((2, 4)), n.std((2, 4)); s = q.read([1, 2, 3], window=from_bounds(x0, y1-h*8, x0+w*8, y1, q.transform))[:, :h, :w]/1e4; good = np.isfinite(s).all(0); s = np.nan_to_num(s)
    rg = ndi.maximum_filter(s.max(0), 3)-ndi.minimum_filter(s.max(0), 3); f = good & (sd.max(0) < .06) & (rg < .025+.25*s.max(0)) & (mu.min(0) > .02); out = []
    for c in range(3):
        p, v = mu[c][f], s[c][f]; e = np.r_[np.linspace(.02, .74, 19), .78, .82, .86, .9, 1.]; X, Y, W = [], [], []
        for a, b in zip(e, e[1:]):
            m = (p >= a) & (p < b)
            if m.sum() >= 8: X.append(float(p[m].mean())); Y.append(float(np.median(v[m]))); W.append(min(400, int(m.sum())))
        Y = np.array(Y); W = np.array(W, float); i = 0                              # pool adjacent violators: never falling
        L = [[y, w_, 1] for y, w_ in zip(Y, W)]; j = 0
        while j < len(L)-1:
            if L[j][0] > L[j+1][0]: a, b = L[j], L.pop(j+1); L[j] = [(a[0]*a[1]+b[0]*b[1])/(a[1]+b[1]), a[1]+b[1], a[2]+b[2]]; j = max(0, j-1)
            else: j += 1
        Y = [v_ for y, _, n_ in L for v_ in [y]*n_]; X = [0.]+X+[1.]; Y = [0.]+Y+[max(.86, Y[-1]+.02)]; out.append((X, Y))
    return out, int(f.sum())
_I = {}
def init(what, cal, K=None, img=None):
    _I["K"] = K or {}; img = img or SRC[what][0]; r = rasterio.open(img); _I["r"] = r; _I["cal"] = cal; _I["t"] = r.transform; _I["res"] = r.res[0]; _I["b"] = r.bounds
def faces(m):
    """(with _I['K'] = {id: [kx, ky]}: a leaning picture, roofs are shifted by that much per metre of height) per roof face: mean reflectance (rgb), normal in campus axes, pixel count, spread"""
    f = m["f"]; res = _I["res"]; F = Polygon(m["F"][0]); b = F.bounds; kv = _I.get("K", {}).get(m["id"], (0, 0)); C = M.to_world(np.array([[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]]), f); pad = 3+12*max(abs(kv[0]), abs(kv[1])); x0, y0, x1, y1 = C[:, 0].min()-pad, C[:, 1].min()-pad, C[:, 0].max()+pad, C[:, 1].max()+pad; B = _I["b"]
    if x0 < B.left or y0 < B.bottom or x1 > B.right or y1 > B.top: return []
    a = _I["r"].read([1, 2, 3, 4 if _I["r"].count > 3 else 1], window=from_bounds(x0, y0, x1, y1, _I["t"]), boundless=True, fill_value=0).astype("f4")/255; h, w = a.shape[1:]; X = x0+(np.arange(w)+.5)*res; Y = y1-(np.arange(h)+.5)*res; X, Y = np.meshgrid(X, Y); u, v = M.to_local(np.stack([X.ravel(), Y.ravel()], 1), f); out = []; tot = F.area
    for g, P, pi in m.get("faces", []):
        q = Polygon(g[0], g[1:])
        for e in (.9, .6, .35):
            z = q.buffer(-e)
            if z.area > max(3., .22*q.area): break
        if z.is_empty or z.area < 2.: continue
        if kv[0] or kv[1]: c = z.centroid; h = P[0]*c.x+P[1]*c.y+P[2]-m["zg"]; du = kv[0]*math.cos(f[2])+kv[1]*math.sin(f[2]); dv = -kv[0]*math.sin(f[2])+kv[1]*math.cos(f[2]); k = contains_xy(z, u-du*h, v-dv*h)
        else: k = contains_xy(z, u, v)
        if k.sum() < 4: continue
        p = np.stack([np.interp(a[c].ravel()[k], *_I["cal"][c]) for c in range(3)], 1); ir = a[3].ravel()[k]; rd = a[0].ravel()[k]; L = p.mean(1); s = np.argsort(L); t = p[s[int(.3*len(s)):max(int(.3*len(s))+1, int(.85*len(s)))]]; n = np.array([-P[0], -P[1], 1.]); n /= np.linalg.norm(n); cs, sn = math.cos(f[2]), math.sin(f[2]); nw = [n[0]*cs-n[1]*sn, n[0]*sn+n[1]*cs, n[2]]; ndvi = float(np.median((ir-rd)/(ir+rd+1e-3)))
        out.append([t.mean(0).tolist(), nw, int(k.sum()), float(L.std()/max(.01, L.mean())), ndvi, float(q.area)])
    return out
def job(L): return [(m["id"], faces(m)) for m in L]
def sun_fit(R):
    """sun direction and share of skylight that make opposite slopes of one roof the same colour"""
    P = []
    for i, f in R:
        f = [x for x in f if x[4] < .25 and x[2] > 8]
        for a in range(len(f)):
            for b in range(a+1, len(f)):
                na, nb = np.array(f[a][1]), np.array(f[b][1])
                if na[2] < .97 and nb[2] < .97 and na[:2]@nb[:2] < -.02 and abs(na[2]-nb[2]) < .06: P.append((np.mean(f[a][0]), na, np.mean(f[b][0]), nb))
    A = np.array([p[0] for p in P]); NA = np.array([p[1] for p in P]); B = np.array([p[2] for p in P]); NB = np.array([p[3] for p in P]); best = None; ok = (A > .012) & (B > .012); A, B, NA, NB = A[ok], B[ok], NA[ok], NB[ok]; r = np.log(A/B)
    for az in range(90, 271, 6):
        for el in range(24, 67, 4):
            s = np.array([math.sin(math.radians(az))*math.cos(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el))])
            for sky in (.08, .13, .2, .3, .45):
                sh = lambda N: (np.maximum(0, N@s)+sky*(1+N[:, 2])/2)/(s[2]+sky); e = np.median(np.abs(r-np.log(sh(NA)/sh(NB))))
                if best is None or e < best[0]: best = (float(e), az, el, sky, s.tolist())
    print("pairs", len(A), "mismatch before", round(float(np.median(np.abs(r))), 3), "after", best[:4]); return best
def material(c, flat):
    L = float(np.dot(c, [.2126, .7152, .0722])); s = (max(c)-min(c))/max(.02, max(c))
    if flat: return "roof_membrane" if L < .13 or L > .33 else "roof_gravel"
    return "standing_seam" if L > .36 or (s > .45 and (c[1] > c[0]*1.05 or c[2] > c[0]*1.1) and L > .05) else "asphalt_shingle"
if __name__ == "__main__":
    what = sys.argv[1]; img, s2, src = SRC[what]; cal, n = calibrate(img, s2); print("calibrated on", n, "patches", [[(round(x, 2), round(y, 3)) for x, y in zip(*c)][::3] for c in cal]); src = f"{S}/{src}"; R = list({r["id"]: r for q in (src+".part", src+".2", src) if os.path.exists(q) for r in map(json.loads, [l for l in open(q) if l.endswith("}\n")])}.values()); R = [r for r in R if r.get("faces")]; ch = [R[i:i+60] for i in range(0, len(R), 60)]
    with cf.ProcessPoolExecutor(int(os.environ.get('JOBS', 10)), initializer=init, initargs=(what, cal)) as ex: Q = [q for c in ex.map(job, ch) for q in c]
    b = sun_fit(Q); s, sky = np.array(b[4]), b[3]; out = {}
    for i, f in Q:
        for flat in (False, True):
            g = [x for x in f if (x[1][2] > .995) == flat]
            if not g: continue
            w = []; c = []
            for col, nw, n, sp, nd, ar in g:
                sh = (max(0, float(np.dot(nw, s)))+sky*(1+nw[2])/2)/(s[2]+sky)
                if sh < .3: continue
                c.append(np.array(col)/sh); w.append(ar*sh*sh/(1+2*sp)*(.08 if nd > .22 else 1.))            # leaves over the roof count for little
            if not w: continue
            w = np.array(w); c = np.array(c); o = np.argsort(c.mean(1)); cw = np.cumsum(w[o])/w.sum(); m = c[o[np.searchsorted(cw, .5)]]; near = np.abs(np.log((c.mean(1)+.01)/(m.mean()+.01))) < .45; col = (c[near]*w[near][:, None]).sum(0)/w[near].sum(); col = np.clip(col, .022, .82); d = out.setdefault(i, {}); d["flat" if flat else "roof"] = [round(float(x), 4) for x in col]; d["flat_mat" if flat else "mat"] = material(col, flat); d["conf"] = round(min(1., float(w.sum())/40), 2)
    json.dump(out, open(f"{OUT}/colours{'' if what == 'core' else '_valley'}.json", "w")); a = np.array([o["roof"] for o in out.values() if "roof" in o]); q = np.array([o["flat"] for o in out.values() if "flat" in o]); print(len(out), "buildings; slopes p10/50/90", np.percentile(a, [10, 50, 90], 0).round(3).tolist(), "flat", np.percentile(q, [10, 50, 90], 0).round(3).tolist() if len(q) else ""); print(collections.Counter(o.get("mat") for o in out.values()), collections.Counter(o.get("flat_mat") for o in out.values()))
