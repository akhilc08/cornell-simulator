"""Every shrub and hedge the lidar saw, as simple measured mounds. Runs on the forge: $GEO geo/plants/shrubs.py [--look x0 y0 x1 y1 out.jpg]
Low returns (0.3 to 3.3 m) that are not under a tall crown, not a wall, car, table or conifer skirt, checked against near infrared in four leaf-off aerials.
Each connected mass is covered with mounds (centre, half sizes, height, turn). Long straight ones become hedge pieces.
Writes gen/plants/shrubs.bin + shrubs.json and ~/scratch/grass/shrubs.npz."""
import json, os, sys, glob, numpy as np, rasterio, cv2, laspy
from rasterio.windows import from_bounds
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+"/.."); from frame import CORE
H = os.path.expanduser("~"); R = .5; x0, y0, x1, y1 = CORE; W, HH = int((x1-x0)/R), int((y1-y0)/R)
def ras(path, bands=1, res=R, method="average"):
    with rasterio.open(path) as f: return f.read(bands, window=from_bounds(x0, y0, x1, y1, f.transform), out_shape=((len(bands),) if isinstance(bands, list) else ())+(int((y1-y0)/res), int((x1-x0)/res)), resampling=getattr(rasterio.enums.Resampling, method), boundless=True, fill_value=0)
C = H+"/scratch/grass/shrub_cache.npz"
def prep():
    print("rasters", flush=True); cls = ras(H+"/data/world/ground/surface.tif", method="nearest"); P = []
    for f in sorted(glob.glob(H+"/scratch/forest/out/veg/*.npy")):
        ix, iy = map(int, os.path.basename(f)[:-4].split("_"))
        if ix*500 >= x1 or iy*500 >= y1 or ix*500+500 <= x0 or iy*500+500 <= y0: continue
        q = np.load(f)[:, [0, 1, 2, 3, 4, 7, 8]]; P.append(q)
    P = np.concatenate(P); P = P[(P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)]
    k = ((y1-P[:, 1])/R).astype(int)*W+((P[:, 0]-x0)/R).astype(int); h = P[:, 3]; top = np.zeros(W*HH, "f4"); np.maximum.at(top, k, h)
    low = (h > .3) & (h < 3.3); L = P[low]; k = k[low]
    nd_ = []; lu = []
    for y in ("2015", "2018", "2023"):
        a = ras(f"{H}/data/ortho/{y}.tif", [1, 2, 3, 4]).astype("f4"); ok = a.sum(0) > 10; v = (a[3]-a[0])/np.maximum(a[3]+a[0], 1); l = a[:3].mean(0); v[~ok] = np.nan; l[~ok] = np.nan; nd_.append(v/np.nanmedian(v[cls == 1])); lu.append(l/np.nanmedian(l[cls == 1])); print(y, "lawn ndvi", np.nanmedian(v[cls == 1]), flush=True)
    np.savez(C, cls=cls, top=top.reshape(HH, W), L=L.astype("f8"), k=k, ndvi=np.nanmedian(np.stack(nd_), 0).astype("f4"), lum=np.nanmedian(np.stack(lu), 0).astype("f4"))
if not os.path.exists(C) or "--fresh" in sys.argv: prep()
Z = np.load(C); cls, top, P, k, ndvi, lum = (Z[q] for q in ("cls", "top", "L", "k", "ndvi", "lum")); bld = cls == 23; h = P[:, 3]; print("low returns", len(P), flush=True)
n = np.bincount(k, minlength=W*HH).reshape(HH, W).astype("f4"); lh = np.zeros(W*HH, "f4"); np.maximum.at(lh, k, h); lh = lh.reshape(HH, W)
sc = (np.bincount(k, P[:, 4], minlength=W*HH)/np.maximum(np.bincount(k, minlength=W*HH), 1)).reshape(HH, W)
# tall crowns above, conifer skirts, building walls
tall = nd.maximum_filter(top, 3) > 4.2
J = json.load(open(H+"/far-above/web/public/gen/trees/trees.json")); B = np.fromfile(H+"/far-above/web/public/gen/trees/trees.bin", "u1").reshape(-1, J["stride"]); F = J["fields"]
def fld(q): t, o = F[q]; w = {"uint16": 2, "uint8": 1, "int8": 1}[t]; return np.frombuffer(B[:, o:o+w].tobytes(), {"uint16": "<u2", "uint8": "u1", "int8": "i1"}[t]).astype("f4")
tx, ty, tr, th = fld("x")*.1+J["origin"][0], fld("y")*.1+J["origin"][1], fld("r")*.06, fld("h")*.2; ev = (fld("flags").astype(int) & 2) > 0
base = fld("base")*.1; fw = (fld("flags").astype(int) & 8) > 0
skirt = np.zeros((HH, W), "u1"); trunk = np.zeros((HH, W), "u1"); wood = np.zeros((HH, W), "f4")
for a, b, r, t, e, bs, w in zip(tx, ty, tr, th, ev, base, fw):
    u, v = int((a-x0)/R), int((y1-b)/R)
    if not (-9 < u < W+9 and -9 < v < HH+9): continue
    if t < 4.6 or bs < 2.1 or (e and bs < 3): cv2.circle(skirt, (u, v), int((r+.75)/R+.5), 1, -1)   # drawn as a tree already, or its own low branches
    elif t > 3: cv2.circle(trunk, (u, v), 1, 1, -1)
    if w: cv2.circle(wood, (u, v), int((r+1)/R+.5), 1, -1)
woods = nd.uniform_filter(np.maximum(wood, (cls == 4).astype("f4")), 25) > .45
dw = nd.distance_transform_edt(~bld)*R
hard = np.isin(cls, (9, 10, 11, 12, 13, 14, 15, 17, 18, 22, 24, 25, 27)); tall = nd.maximum_filter(top, 3) > 4.2
gr = np.nan_to_num(ndvi)
# Thickness of what was hit: spread of the returns across their own local direction. A wall is a thin line, a hedge is not.
from scipy.spatial import cKDTree
T = cKDTree(P[:, :2]); d, q = T.query(P[:, :2], k=10, distance_upper_bound=1.6, workers=12); ok = np.isfinite(d); q = np.where(ok, q, 0); w = ok[..., None].astype("f8"); D = P[q, :2]; mu = (D*w).sum(1, keepdims=True)/w.sum(1, keepdims=True); D = (D-mu)*w; cov = np.einsum("nki,nkj->nij", D, D)/w.sum(1)[..., None]; ev_ = np.linalg.eigvalsh(cov); thin = np.sqrt(np.maximum(ev_[:, 0], 0)); thk = (np.bincount(k, thin, minlength=W*HH)/np.maximum(np.bincount(k, minlength=W*HH), 1)).reshape(HH, W)
occ = (n >= 1) & ~bld & (skirt == 0) & (trunk == 0) & ~woods
occ &= ~(tall & (nd.uniform_filter(n, 3)*9 < 6))                     # under trees only dense low growth counts
occ &= ~((sc < -.15) & (gr < .55))                                  # smooth hard things that are not green: cars, tables, plinths
occ &= ~nd.binary_erosion(hard, iterations=1)                       # nothing grows in the middle of paving
occ &= thk > .19
# Evergreen beds: dark and bright in infrared in three leafless aerials, and something low was hit there. Thin lidar is enough then.
wl = np.nan_to_num(lum, nan=1.); evg = nd.median_filter(((gr > 1.45) & (wl < .82)).astype("u1"), 3) > 0
evg &= ~bld & (skirt == 0) & ~woods & ~nd.binary_erosion(hard, iterations=1) & (nd.uniform_filter((n > 0).astype("f4"), 5)*25 >= 3) & ~(nd.maximum_filter(top, 3) > 4.2)
occ |= evg; print("evergreen bed cells", int(evg.sum()), flush=True)
occ = nd.binary_closing(occ, np.ones((3, 3)), iterations=1) & ~bld & (skirt == 0) & ~nd.binary_erosion(hard, iterations=1)
occ = nd.binary_opening(occ, np.ones((2, 2)))
lab, N = nd.label(occ, np.ones((3, 3))); ids = np.arange(N+1); area = nd.sum(occ, lab, ids)*R*R; pts = nd.sum(n, lab, ids); dt = nd.distance_transform_edt(np.pad(occ, 1))[1:-1, 1:-1]*R; thick = nd.maximum(dt, lab, ids); mean_dw = nd.minimum(dw, lab, ids)
m1 = lambda a: nd.sum(a*n, lab, ids)/np.maximum(pts, 1); ndc, scc, thc, hm = m1(gr), m1(sc), m1(thk), m1(lh); den = pts/np.maximum(area, .1)
evs = nd.mean(evg.astype('f4'), lab, ids)
good = (area >= 1.) & (pts >= 5) & (thick >= .5) & ((den > 2.) | ((evs > .5) & (den > .8))) & (ndc > .35) & ~((scc < -.2) & (ndc < 1.2)) & ((hm < 2.75) | ((ndc > 1.6) & (den > 2.3))) & (thc > .24); good[0] = False; print("masses", N, "kept", good.sum(), flush=True)
hf = cv2.dilate(lh, np.ones((3, 3), "u1")); hf = cv2.GaussianBlur(hf, (3, 3), 0)
EV = 1.5; OUT = []; sl = nd.find_objects(lab); rng = np.random.default_rng(3)
for c in np.where(good)[0]:
    s = sl[c-1]; m = lab[s] == c; ys, xs = np.where(m); X = x0+(s[1].start+xs+.5)*R; Y = y1-(s[0].start+ys+.5)*R; hh = hf[s][m]; g = float(np.nanmean(np.nan_to_num(ndvi[s])[m])); l = float(np.nanmean(np.nan_to_num(lum[s], nan=1)[m])); lh_ = np.percentile(lh[s][m][lh[s][m] > 0], 85); ever = g > EV
    q = np.stack([X, Y], 1).astype("f4"); (cx, cy), (w, d), ang = cv2.minAreaRect(q); w += R; d += R
    if w < d: w, d, ang = d, w, ang+90
    fill = m.sum()*R*R/(w*d); spread = np.std(lh[s][m][lh[s][m] > 0]); dwall = float(mean_dw[c])
    if w > 2.6 and w/d > 2.4 and fill > .62 and d < 3.2:            # hedge
        nseg = max(1, round(w/1.6)); L = w/nseg; a = np.radians(ang)
        for t in range(nseg):
            o = (t+.5)*L-w/2; px, py = cx+np.cos(a)*o, cy+np.sin(a)*o; near = np.hypot(X-px, Y-py) < max(1., L*.7)
            if near.sum() < 1: continue
            OUT.append((px, py, L/2*1.06, max(d*.46, .3), float(np.clip(np.percentile(hh[near], 70), .4, 3.)), a, 1, ever, c, g, dwall, area[c]))
    else:
        rest = m.copy(); D = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]*R; it = 0
        while rest.any() and it < 400:
            it += 1; v = np.where(rest, D, -1); jj, ii = np.unravel_index(v.argmax(), v.shape); r = float(np.clip(D[jj, ii]+.15, .5, 1.6))
            yy, xx = np.ogrid[:m.shape[0], :m.shape[1]]; disc = (yy-jj)**2+(xx-ii)**2 <= (r/R)**2; b = disc & m; hv = hf[s][b]
            gain = (disc & rest).sum()*R*R/(np.pi*r*r); rest &= ~((yy-jj)**2+(xx-ii)**2 <= (max(r*.95, .7)/R)**2)
            if gain < .38 and it > 1: continue
            OUT.append((x0+(s[1].start+ii+.5)*R+rng.uniform(-.12, .12), y1-(s[0].start+jj+.5)*R+rng.uniform(-.12, .12), r*rng.uniform(.95, 1.15), r*rng.uniform(.9, 1.1), float(np.clip(np.percentile(hv, 75), .35, 3.2)), rng.uniform(0, np.pi), 0, ever, c, g, dwall, area[c]))
S = np.array(OUT, "f8"); print("mounds", len(S), "hedge pieces", int((S[:, 6] == 1).sum()), "evergreen", int(S[:, 7].sum()), "near walls", int((S[:, 10] < 3).sum()), flush=True)
np.savez_compressed(H+"/scratch/grass/shrubs.npz", S=S)
# Kinds. One mass is mostly one kind, as gardeners plant.
KIND = ["yew", "boxwood", "rhododendron", "juniper", "burning_bush", "forsythia", "viburnum", "hydrangea", "spirea", "lilac"]
K = np.zeros(len(S), int)
for c in np.unique(S[:, 8]):
    m = S[:, 8] == c; r = np.random.default_rng(int(c)*7+1); hm = np.median(S[m, 4]); ev = S[m, 7].mean() > .5; hed = S[m, 6].mean() > .5; near = S[m, 10].min() < 3; big = S[m, 11].max() > 18
    if hed and (ev or hm < 1.3): w = dict(yew=.55, boxwood=.45) if hm < 1.3 else dict(yew=1.)
    elif hed: w = dict(forsythia=.3, burning_bush=.3, viburnum=.4)
    elif ev: w = dict(yew=.5, juniper=.35, boxwood=.15) if hm < .95 else dict(yew=.62, rhododendron=.38) if near else dict(yew=.55, juniper=.2, rhododendron=.25)
    else: w = dict(spirea=.45, hydrangea=.35, boxwood=.1, viburnum=.1) if hm < 1.15 else dict(viburnum=.35, burning_bush=.27, forsythia=.23, lilac=.15) if hm < 2.3 else dict(viburnum=.4, lilac=.3, forsythia=.3)
    k = r.choice(list(w), p=np.array(list(w.values()))/sum(w.values())); K[m] = KIND.index(k)
    if big and not hed: o = r.random(m.sum()) < .18; K[np.where(m)[0][o]] = KIND.index(r.choice(list(w), p=np.array(list(w.values()))/sum(w.values())))
hand = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand.json")
if os.path.exists(hand):                                            # corrections and additions from photographs
    J2 = json.load(open(hand)); drop = np.zeros(len(S), bool)
    for q in J2.get("clear", []): drop |= (S[:, 0] > q[0]) & (S[:, 1] > q[1]) & (S[:, 0] < q[2]) & (S[:, 1] < q[3])
    S, K = S[~drop], K[~drop]; add = []; kk = []
    for q in J2.get("set", []): m = (S[:, 0] > q["box"][0]) & (S[:, 1] > q["box"][1]) & (S[:, 0] < q["box"][2]) & (S[:, 1] < q["box"][3]); K[m] = KIND.index(q["kind"]); S[m, 7] = q["kind"] in ("yew", "boxwood", "juniper", "rhododendron")
    for q in J2.get("add", []): add.append((q["x"], q["y"], q.get("a", .7), q.get("b", q.get("a", .7)), q["h"], np.radians(q.get("yaw", 0)), 1 if q.get("hedge") else 0, 1, 1e6+len(add), 2, 1, 1)); kk.append(KIND.index(q["kind"]))
    for q in J2.get("hedges", []):                                  # a line of points: laid in pieces
        P2 = np.array(q["line"], "f8")
        for u, v in zip(P2[:-1], P2[1:]):
            L = np.hypot(*(v-u)); m = max(1, round(L/1.5)); a = np.arctan2(v[1]-u[1], v[0]-u[0])
            for t in range(m): c = u+(v-u)*(t+.5)/m; add.append((c[0], c[1], L/m/2*1.05, q["w"]/2, q["h"], a, 1, 1, 2e6+len(add), 2, 1, 1)); kk.append(KIND.index(q["kind"]))
    if add: S = np.concatenate([S, np.array(add, "f8")]); K = np.concatenate([K, kk]).astype(int)
    print("by hand: cleared", int(drop.sum()), "added", len(add))
with rasterio.open(H+"/data/world/ground/terrain.tif") as f: tz = f.read(1); tt = f.transform
z = tz[((S[:, 1]-tt.f)/tt.e).astype(int).clip(0, tz.shape[0]-1), ((S[:, 0]-tt.c)/tt.a).astype(int).clip(0, tz.shape[1]-1)]
D = np.zeros(len(S), np.dtype([("x", "<u2"), ("y", "<u2"), ("z", "<u2"), ("a", "u1"), ("b", "u1"), ("h", "u1"), ("yaw", "u1"), ("kind", "u1"), ("flags", "u1"), ("seed", "u1"), ("mass", "u1"), ("pad", "<u2")]))
D["x"] = np.round((S[:, 0]-x0)*10); D["y"] = np.round((S[:, 1]-y0)*10); D["z"] = np.round((z-100)*100); D["a"] = np.clip(np.round(S[:, 2]*50), 1, 255); D["b"] = np.clip(np.round(S[:, 3]*50), 1, 255); D["h"] = np.clip(np.round(S[:, 4]*50), 1, 255)
D["yaw"] = np.round((S[:, 5] % np.pi)/np.pi*256).astype(int) % 256; D["kind"] = K; D["flags"] = S[:, 6].astype(int)+2*S[:, 7].astype(int)+4*(S[:, 10] < 3); D["seed"] = np.random.default_rng(1).integers(0, 256, len(S)); D["mass"] = (S[:, 8]*37 % 251).astype(int)
O = H+"/far-above/web/public/gen/plants"; import zlib; b = zlib.compress(D.tobytes(), 9); open(O+"/shrubs.bin.z", "wb").write(b)
json.dump(dict(version=1, file="shrubs.bin.z", count=len(D), stride=16, kinds=KIND, fields=dict(x="u16 0.1 m east of -1500", y="u16 0.1 m north of -1500", z="u16 0.01 m above 100, ground", a="u8 0.02 m half length", b="u8 0.02 m half width", h="u8 0.02 m height", yaw="u8 /256 of 180 degrees anticlockwise from east", kind="u8", flags="u8 1 hedge piece, 2 evergreen, 4 near a wall", seed="u8", mass="u8 same for one group")), open(O+"/shrubs.json", "w"))
print("wrote", len(D), round(len(b)/1e3), "kB", {KIND[i]: int((K == i).sum()) for i in range(len(KIND))})
