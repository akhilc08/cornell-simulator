"""Lidar -> the solid and leafy world that the light bake traces. Writes ~/scratch/light/world/*.npy.
Arrays are [south][east] (row 0 = north edge), so rows run along scene +Z and columns along scene +X.
  T   ground height 0.5 m        B  top of whatever solid stands there (-1e4 none)     A  underside of it (ground if it stands on the ground)
  bid building index 0.5 m       crown [48][Z][X][2] extinction per metre * 200, leaf and bare, 1 m cells, height above ground
  ref 2 m reference surface that the runtime uses for height above ground     cover: evergreen share 1 m"""
import os, sys, glob, json, numpy as np, laspy, rasterio, cv2, concurrent.futures as cf
from rasterio import features
from scipy import ndimage as ndi
from shapely.geometry import Polygon, LineString
sys.path.insert(0, os.path.expanduser("~/far-above/geo")); from frame import PROJ, CORE
from pyproj import Transformer
OUT = os.path.expanduser("~/scratch/light/world"); os.makedirs(OUT, exist_ok=True)
x0, y0, x1, y1 = CORE; R = 0.5; W, H = int((x1-x0)/R), int((y1-y0)/R); W1, H1, NL = W//2, H//2, 48
rd = lambda n: rasterio.open(os.path.expanduser(f"~/data/world/{n}.tif")).read(1)

def osm():
    f = os.path.expanduser("~/far-above/data/raw/osm_core.json"); els = json.load(open(f))["elements"]
    tr = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
    def line(g): a = np.array([(p["lon"], p["lat"]) for p in g]); return np.stack(tr.transform(a[:, 0], a[:, 1]), 1)
    B, br = [], []
    for e in els:
        t = e.get("tags", {})
        if e["type"] == "way" and t.get("bridge") not in (None, "no") and "highway" in t and "geometry" in e: br.append((line(e["geometry"]), t))
        if "building" not in t and "building:part" not in t: continue
        if e["type"] == "way" and len(e.get("geometry", [])) > 3: B.append(([line(e["geometry"])], [], t, e["id"]))
        elif e["type"] == "relation":
            o, i = [], []
            for role, dst in (("outer", o), ("inner", i)):
                segs = [line(m["geometry"]) for m in e.get("members", []) if m.get("role") == role and m.get("geometry")]
                while segs:      # join open ways into rings
                    c = segs.pop(0)
                    while np.hypot(*(c[0]-c[-1])) > .05:
                        for k, s in enumerate(segs):
                            if np.hypot(*(s[0]-c[-1])) < .05: c = np.vstack([c, s[1:]]); segs.pop(k); break
                            if np.hypot(*(s[-1]-c[-1])) < .05: c = np.vstack([c, s[::-1][1:]]); segs.pop(k); break
                        else: break
                    if len(c) > 3: dst.append(c)
            if o: B.append((o, i, t, -e["id"]))
    return B, br

def pts(f):
    p = laspy.read(f); c = np.asarray(p.classification); ok = ~np.isin(c, (7, 18))
    x, y, z = np.asarray(p.x)[ok], np.asarray(p.y)[ok], np.asarray(p.z)[ok]; c = c[ok]; nr = np.asarray(p.number_of_returns)[ok]
    i, j = ((x-x0)/R).astype(np.int32), ((y1-y)/R).astype(np.int32); m = (i >= 0)&(i < W)&(j >= 0)&(j < H)
    return i[m], j[m], z[m].astype(np.float32), c[m], nr[m]

if __name__ == "__main__":
    T = rd("dtm").astype(np.float32); T = np.where(True, cv2.GaussianBlur(T, (0, 0), 1.2), T)
    bl, br = osm(); bid = np.zeros((H, W), np.int32); names = [None]
    shp = []
    for o, inn, t, i in bl:
        for r in o:
            p = Polygon(r, [q for q in inn if len(o) == 1]).buffer(0)
            if p.area < 6: continue
            names.append({"id": i, "name": t.get("name"), "building": t.get("building", "part"), "area": round(p.area), "c": [round(v, 1) for v in p.centroid.coords[0]]}); shp.append((p, len(names)-1))
    tf = rasterio.transform.from_origin(x0, y1, R, R); shp.sort(key=lambda s: -s[0].area)
    bid = features.rasterize(shp, (H, W), transform=tf, fill=0, dtype="int32")
    with cf.ProcessPoolExecutor(12) as ex: P = [np.concatenate(v) for v in zip(*ex.map(pts, sorted(glob.glob(os.path.expanduser("~/data/lidar/t_*.laz")))))]
    i, j, z, c, nr = P; g = T[j, i]; k = j*np.int64(W)+i
    # roofs: single returns are hard surfaces, leaves and twigs split the pulse
    s = (nr == 1)&(bid[j, i] > 0)&(z-g > 1.5); roof = np.full(W*H, -1e4, np.float32); np.maximum.at(roof, k[s], z[s]); roof = roof.reshape(H, W)
    has = roof > -1e3; idx = ndi.distance_transform_edt(~has, return_distances=False, return_indices=True); rf = roof[tuple(idx)]
    med = cv2.medianBlur(rf, 5); big = cv2.medianBlur(med, 5); rf = np.where(np.abs(rf-med) > 0.8, med, rf)
    # trees overhanging a roof: compare with the 30th percentile in a 7 m window of the same building
    lo = ndi.percentile_filter(big[::2, ::2], 25, size=9); lo = cv2.resize(lo, (W, H), interpolation=cv2.INTER_NEAREST)
    multi = np.zeros(W*H, np.int32); np.add.at(multi, k[(nr > 1)&(z-g > 2)], 1); tot = np.bincount(k, minlength=W*H)
    leafy = ndi.uniform_filter(multi.reshape(H, W).astype(np.float32), 7)/np.maximum(ndi.uniform_filter(tot.reshape(H, W).astype(np.float32), 7), .05)
    rf = np.where((leafy > .45)&(rf > lo+2), lo, rf)
    hb = np.where(bid > 0, rf-T, 0); n = len(names); mh = ndi.median(hb, bid, np.arange(n)); mh[0] = 0
    solid = (bid > 0)&(hb > 1.6)&(mh[bid] > 2); B = np.where(solid, rf, -1e4).astype(np.float32); A = np.where(solid, T-5, 1e4).astype(np.float32); bid[~solid] = 0
    # bridges: points classed as deck, else the top surface along the mapped way
    d = c == 17; deck = np.full(W*H, -1e4, np.float32); np.maximum.at(deck, k[d], z[d]); deck = deck.reshape(H, W); dsm = rd("dsm").astype(np.float32); bm = np.zeros((H, W), np.uint8)
    for l, t in br:
        w = {"primary": 11, "secondary": 10, "tertiary": 9, "residential": 8, "service": 5, "unclassified": 7}.get(t["highway"], 3.0)
        features.rasterize([(LineString(l).buffer(w/2, cap_style=2), 1)], out=bm, transform=tf)
    dh = deck > -1e3; near = ndi.distance_transform_edt(~dh, return_distances=False, return_indices=True); dist = np.hypot(near[0]-np.arange(H)[:, None], near[1]-np.arange(W)[None])
    top = np.where(dist < 8, deck[tuple(near)], cv2.erode(dsm, np.ones((5, 5)))); isb = (bm > 0)&(top-T > 1.5)&(~solid)
    B[isb] = top[isb]; A[isb] = top[isb]-1.1; bid[isb] = -1
    # crowns: extinction from how many pulses stop in each metre of height (Beer-Lambert), 3 m window
    dw, wi = ndi.distance_transform_edt(B < -1e3, return_indices=True); wt = B[tuple(wi)]; nearwall = (dw[j, i]*R < 1.6)&(z < wt[j, i]+1.2)&(B[j, i] < -1e3)   # returns from walls are not leaves
    v = (c != 2)&(c != 17)&~nearwall&(z-g > 1.2)&(z-g < NL)&((B[j, i] < -1e3)|(z > B[j, i]+1.5)); iv, jv, hv = i[v]//2, j[v]//2, (z-g)[v].astype(np.int32)
    N = np.zeros(NL*H1*W1, np.uint16); np.add.at(N, hv.astype(np.int64)*H1*W1+jv.astype(np.int64)*W1+iv, 1); N = N.reshape(NL, H1, W1).astype(np.float32)
    lowr = np.bincount((j[~v]//2).astype(np.int64)*W1+i[~v]//2, minlength=H1*W1).reshape(H1, W1).astype(np.float32)
    Ns = np.stack([cv2.boxFilter(N[l], -1, (3, 3), normalize=False) for l in range(NL)]); below = np.cumsum(Ns, 0)-Ns+cv2.boxFilter(lowr, -1, (3, 3), normalize=False)
    pad = -np.log(np.clip(1-Ns/np.maximum(Ns+below, 1), .06, 1)); own = np.minimum(np.stack([cv2.boxFilter(N[l], -1, (3, 3)) for l in range(NL)])*3, 1)
    occ = np.stack([cv2.GaussianBlur(np.minimum(N[l], 3), (0, 0), .8) for l in range(NL)]); occ = ndi.gaussian_filter1d(occ, .8, axis=0); env = np.clip(occ/.25, 0, 1)
    pad = ndi.gaussian_filter1d(pad*own, .7, axis=0); np.save(OUT+"/pad_dbg.npy", pad.sum(0).astype(np.float32))
    nir = {}                                     # evergreen: still green in the leaf-off picture and hard for the laser to get through
    with rasterio.open(os.path.expanduser("~/data/ortho/2023.tif")) as o: a = o.read(out_shape=(o.count, H1, W1), resampling=rasterio.enums.Resampling.average).astype(np.float32)
    nd = (a[3]-a[0])/np.maximum(a[3]+a[0], 1); depth = (env > .3).sum(0); thru = cv2.blur(lowr, (5, 5))/np.maximum(cv2.blur(lowr+N.sum(0), (5, 5)), .1)
    ever = np.clip((nd-.12)/.15, 0, 1)*np.clip((.42-thru)/.15, 0, 1)*(depth > 3); ever = cv2.GaussianBlur(ever.astype(np.float32), (0, 0), 1.5)
    prof = np.sqrt(np.maximum(pad, 0))*env+.25*env; want = 2.4*np.clip(depth/7., .25, 1.15); leaf = prof*(want/np.maximum(prof.sum(0), .3)); leaf = np.minimum(leaf, .55)*(env > .02)
    bare = np.minimum(pad*.55, .16); bare = bare*(1-ever)+leaf*1.15*ever; leaf = leaf*(1-ever)+leaf*1.15*ever
    cr = np.stack([np.clip(leaf*200, 0, 255), np.clip(bare*200, 0, 255)], -1).astype(np.uint8); cr[..., 1] = np.minimum(cr[..., 1], cr[..., 0])
    ref = cv2.GaussianBlur(T, (0, 0), 3)[1::4, 1::4]*.25+cv2.GaussianBlur(T, (0, 0), 3)[2::4, 2::4]*.75
    ref = cv2.resize(cv2.GaussianBlur(T, (0, 0), 3), (W//4, H//4), interpolation=cv2.INTER_AREA)
    for q, a in (("T", T), ("B", B), ("A", A), ("bid", bid), ("crown", cr), ("ref", ref.astype(np.float32)), ("ever", ever.astype(np.float32)), ("ndvi", nd.astype(np.float32)), ("rgbs", a[:3].astype(np.uint8))): np.save(f"{OUT}/{q}.npy", a)
    json.dump(names, open(OUT+"/buildings.json", "w"))
    print("buildings", n-1, "solid m2", solid.sum()*R*R, "bridge m2", isb.sum()*R*R, "crown cover", float((cr[..., 0].max(0) > 10).mean()), "evergreen of crowns", float(ever[depth > 3].mean()), "vertical tau leaf/bare", float(cr[..., 0].sum(0)[depth > 6].mean()/200), float(cr[..., 1].sum(0)[(depth > 6)&(ever < .1)].mean()/200))
