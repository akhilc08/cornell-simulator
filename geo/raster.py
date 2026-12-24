"""Lidar tiles -> aligned rasters in the campus frame.
  dtm.tif  bare earth, dsm.tif highest return, inten.tif mean ground/first-return intensity, bldg.tif share of building-class points."""
import os, glob, sys, json, numpy as np, laspy, rasterio, concurrent.futures as cf
from rasterio.transform import from_origin
from scipy import ndimage as ndi
from frame import PROJ, CORE
R = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
IN = os.path.expanduser("~/data/lidar"); OUT = os.path.expanduser("~/data/world"); os.makedirs(OUT, exist_ok=True)
x0, y0, x1, y1 = CORE; W, H = int((x1-x0)/R), int((y1-y0)/R)
def tile(f):
    p = laspy.read(f); x, y, z = np.asarray(p.x), np.asarray(p.y), np.asarray(p.z); c = np.asarray(p.classification); rn = np.asarray(p.return_number)
    i = ((x-x0)/R).astype(int); j = ((y1-y)/R).astype(int); ok = (i >= 0)&(i < W)&(j >= 0)&(j < H)&(c != 7)&(c != 18)
    i, j, z, c, rn, it = i[ok], j[ok], z[ok], c[ok], rn[ok], np.asarray(p.intensity)[ok].astype(float)
    if len(i) == 0: return None
    a, b = i.min(), j.min(); w, h = i.max()-a+1, j.max()-b+1; k = (j-b)*w+(i-a); n = w*h
    dsm = np.full(n, -1e9); np.maximum.at(dsm, k, z)
    g = c == 2; gs = np.bincount(k[g], z[g], n); gn = np.bincount(k[g], minlength=n)
    f1 = rn == 1; its = np.bincount(k[f1], it[f1], n); itn = np.bincount(k[f1], minlength=n)
    bn = np.bincount(k[c == 6], minlength=n); tn = np.bincount(k, minlength=n)
    return a, b, w, h, dsm, gs, gn, its, itn, bn, tn, dict(zip(*[v.tolist() for v in np.unique(c, return_counts=True)]))
if __name__ == "__main__":
    A = {k: np.zeros((H, W)) for k in ("gs", "gn", "its", "itn", "bn", "tn")}; D = np.full((H, W), -1e9); C = {}
    with cf.ProcessPoolExecutor(16) as ex:
        for r in ex.map(tile, sorted(glob.glob(IN+"/t_*.laz"))):
            if r is None: continue
            a, b, w, h, dsm, *rest, cc = r; s = (slice(b, b+h), slice(a, a+w)); D[s] = np.maximum(D[s], dsm.reshape(h, w))
            for k, v in zip(("gs", "gn", "its", "itn", "bn", "tn"), rest): A[k][s] += v.reshape(h, w)
            for k, v in cc.items(): C[k] = C.get(k, 0)+v
    def fill(v, m):
        idx = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); return v[tuple(idx)]
    gm = A["gn"] > 0; dtm = fill(np.where(gm, A["gs"]/np.maximum(A["gn"], 1), 0), gm)
    # inside wide gaps (buildings, water) blend towards a smooth interpolation instead of nearest-neighbour steps
    gap = ndi.distance_transform_edt(~gm); w = np.clip(gap/4, 0, 1); num, den = ndi.gaussian_filter(np.where(gm, dtm, 0), 6), ndi.gaussian_filter(gm.astype(float), 6)
    sm = np.where(den > 1e-4, num/np.maximum(den, 1e-4), dtm); dtm = dtm*(1-w)+sm*w
    dm = D > -1e8; dsm = np.maximum(fill(np.where(dm, D, 0), dm), dtm); inten = fill(A["its"]/np.maximum(A["itn"], 1), A["itn"] > 0)
    prof = dict(driver="GTiff", width=W, height=H, count=1, dtype="float32", crs=PROJ, transform=from_origin(x0, y1, R, R), compress="deflate", predictor=3, tiled=True)
    for n, v in (("dtm", dtm), ("dsm", dsm), ("inten", inten), ("bldg", A["bn"]/np.maximum(A["tn"], 1))):
        with rasterio.open(f"{OUT}/{n}.tif", "w", **prof) as o: o.write(v.astype("float32"), 1)
    tot = sum(C.values()); area = (x1-x0)*(y1-y0)
    print(f"{tot/1e6:.0f}M points, {tot/area:.1f} per m2; classes", C, "elev", round(dtm.min(), 1), round(dtm.max(), 1))
    j, i = int((y1-0)/R), int((0-x0)/R); print("tower: ground", round(float(dtm[j, i]), 2), "top", round(float(dsm[j-8:j+8, i-8:i+8].max()), 2))
