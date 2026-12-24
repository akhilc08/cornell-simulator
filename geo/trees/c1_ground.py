"""Census step 1: bare earth over AREA at 0.5 m (same recipe as geo/raster.py), building mask from OSM."""
import json, numpy as np, laspy, rasterio, concurrent.futures as cf
from rasterio.transform import from_origin
from rasterio.features import rasterize
from scipy import ndimage as ndi
from pyproj import Transformer
from shapely.geometry import Polygon
from shapely.ops import transform as stx
from cfg import *
R = 0.5; x0, y0, x1, y1 = AREA; W, H = int((x1-x0)/R), int((y1-y0)/R)
PROF = dict(driver="GTiff", width=W, height=H, count=1, dtype="float32", crs=PROJ, transform=from_origin(x0, y1, R, R), compress="deflate", predictor=3, tiled=True)
def tile(t):
    f = lidar_tile(*t)
    if not os.path.exists(f) or os.path.getsize(f) < 5000: return None
    p = laspy.read(f); c = np.asarray(p.classification); g = c == 2; x, y, z = np.asarray(p.x)[g], np.asarray(p.y)[g], np.asarray(p.z)[g]
    i = ((x-x0)/R).astype(int).clip(0, W-1); j = ((y1-y)/R).astype(int).clip(0, H-1)
    if len(i) == 0: return None
    a, b = i.min(), j.min(); w, h = i.max()-a+1, j.max()-b+1; k = (j-b)*w+(i-a)
    return a, b, np.bincount(k, z, w*h).reshape(h, w), np.bincount(k, minlength=w*h).reshape(h, w)
def buildings():
    T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); out = []
    seen = set()
    for n in ("osm_core", "osm_wide"):
        for e in json.load(open(f"{HOME}/far-above/data/raw/{n}.json"))["elements"]:
            if "building" not in e.get("tags", {}) or (e["type"], e["id"]) in seen: continue
            seen.add((e["type"], e["id"])); gs = [e["geometry"]] if "geometry" in e else [m["geometry"] for m in e.get("members", []) if m.get("role") == "outer" and "geometry" in m]
            for g in gs:
                if len(g) >= 4:
                    q = Polygon([T.transform(v["lon"], v["lat"]) for v in g if v]); q = q if q.is_valid else q.buffer(0)
                    if q.area > 6: out.append(q)
    return out
def paved():
    """OSM roads (1), parking (2) and footpaths (3) as polygons."""
    from shapely.geometry import LineString
    T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); out = []; seen = set()
    WD = dict(motorway=7, trunk=6, primary=5.2, secondary=4.8, tertiary=4.4, residential=3.8, unclassified=3.6, service=2.6, living_street=3, track=1.6, footway=1.1, path=.9, steps=1.2, pedestrian=2.2, cycleway=1.3)
    for n in ("osm_core", "osm_wide"):
        for e in json.load(open(f"{HOME}/far-above/data/raw/{n}.json"))["elements"]:
            t = e.get("tags", {})
            if e["type"] != "way" or e["id"] in seen or "geometry" not in e: continue
            h = t.get("highway"); p = [T.transform(v["lon"], v["lat"]) for v in e["geometry"] if v]
            if t.get("amenity") == "parking" and len(p) > 3 and t.get("parking") != "underground": q = Polygon(p).buffer(0); out.append((q, 2)) if q.area > 5 else None; seen.add(e["id"])
            elif h in WD and len(p) > 1 and not t.get("tunnel"): out.append((LineString(p).buffer(WD[h]), 3 if h in ("footway", "path", "steps", "pedestrian", "cycleway") else 1)); seen.add(e["id"])
    return sorted(out, key=lambda a: {3: 0, 2: 1, 1: 2}[a[1]])
if __name__ == "__main__":
    S_, N = np.zeros((H, W)), np.zeros((H, W))
    with cf.ProcessPoolExecutor(12) as ex:
        for r in ex.map(tile, tiles()):
            if r is None: continue
            a, b, s, n = r; h, w = s.shape; S_[b:b+h, a:a+w] += s; N[b:b+h, a:a+w] += n
    gm = N > 0; d = np.where(gm, S_/np.maximum(N, 1), 0); idx = ndi.distance_transform_edt(~gm, return_distances=False, return_indices=True); d = d[tuple(idx)]
    gap = ndi.distance_transform_edt(~gm); w = np.clip(gap/4, 0, 1); den = ndi.gaussian_filter(gm.astype("f4"), 6); num = ndi.gaussian_filter(np.where(gm, d, 0).astype("f4"), 6)
    d = d*(1-w)+np.where(den > 1e-4, num/np.maximum(den, 1e-4), d)*w
    with rasterio.open(f"{OUT}/dtm.tif", "w", **PROF) as o: o.write(d.astype("f4"), 1)
    with rasterio.open(f"{OUT}/gcnt.tif", "w", **{**PROF, "dtype": "uint8", "predictor": 2}) as o: o.write(N.clip(0, 255).astype("uint8"), 1)
    P = paved()
    pv = rasterize(P, (H, W), transform=PROF["transform"], dtype="uint8") if P else np.zeros((H, W), "uint8")
    with rasterio.open(f"{OUT}/paved.tif", "w", **{**PROF, "dtype": "uint8", "predictor": 2}) as o: o.write(pv, 1)
    B = buildings(); m = rasterize([(b, 1) for b in B], (H, W), transform=PROF["transform"], dtype="uint8")
    with rasterio.open(f"{OUT}/bld.tif", "w", **{**PROF, "dtype": "uint8", "predictor": 2}) as o: o.write(m, 1)
    with rasterio.open(f"{WORLD}/dtm.tif") as s: ref = s.read(1)
    jj, ii = int((y1-1500)/R), int((-1500-x0)/R); sub = d[jj:jj+ref.shape[0], ii:ii+ref.shape[1]]
    print("ground cells", gm.mean().round(3), "buildings", len(B), "elev", d.min().round(1), d.max().round(1), "diff to lead's dtm", np.abs(sub-ref).mean().round(3), np.percentile(np.abs(sub-ref), 99.9).round(2)); print("C1_DONE")
