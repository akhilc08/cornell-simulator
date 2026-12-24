"""Lidar for the roofs outside CORE: thinned public EPT, only points within 7 m of a mapped building are kept.
  nohup $GEO geo/buildings/fetch_valley.py &   -> ~/scratch/buildings/valley/v_<ix>_<iy>.npz (xyz f4 with local offset, att u1: class, return, returns)"""
import os, sys, json, math, numpy as np, concurrent.futures as cf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import PROJ
S = os.path.expanduser("~/scratch/buildings"); OUT = f"{S}/valley"; T = 500; RES = float(sys.argv[1]) if len(sys.argv) > 1 else 0.6
def job(a):
    import pdal, rasterio.features, rasterio.transform as rt
    from pyproj import Transformer
    from shapely.geometry import Polygon
    (ix, iy), polys = a; f = f"{OUT}/v_{ix}_{iy}.npz"
    if os.path.exists(f): return ix, iy, "cached"
    tr = Transformer.from_crs(PROJ, "EPSG:3857", always_xy=True); x0, y0 = ix*T, iy*T
    m = rasterio.features.rasterize([(Polygon(p).buffer(7), 1) for p in polys], (T+20, T+20), transform=rt.from_origin(x0-10, y0+T+10, 1, 1), dtype="u1")
    j, i = np.nonzero(m); bx = (x0-10+i.min(), y0+T+10-j.max()-1, x0-10+i.max()+1, y0+T+10-j.min())
    P = [tr.transform(bx[a], bx[b]) for a in (0, 2) for b in (1, 3)]; xs, ys = zip(*P)
    pipe = [{"type": "readers.ept", "filename": "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NY_FingerLakes_1_2020/ept.json", "bounds": f"([{min(xs)-2},{max(xs)+2}],[{min(ys)-2},{max(ys)+2}])", "resolution": RES, "threads": 4}, {"type": "filters.reprojection", "in_srs": "EPSG:3857", "out_srs": PROJ}]
    for k in range(3):
        try: q = pdal.Pipeline(json.dumps(pipe)); q.execute(); A = q.arrays[0]; break
        except Exception as e: err = str(e)[:200]
    else: return ix, iy, "ERR " + err
    i = (A["X"]-x0+10).astype(int); j = (y0+T+10-A["Y"]).astype(int); ok = (i >= 0) & (i < T+20) & (j >= 0) & (j < T+20); A = A[ok]; ok = m[j[ok], i[ok]] > 0; A = A[ok]; A = A[(A["Classification"] != 7) & (A["Classification"] != 18)]
    np.savez(f + ".tmp.npz", xyz=np.stack([A["X"], A["Y"], A["Z"]], 1).astype("f4"), att=np.stack([A["Classification"], A["ReturnNumber"], A["NumberOfReturns"]], 1).astype("u1")); os.rename(f + ".tmp.npz", f)
    return ix, iy, f"{len(polys)} buildings {len(A)} points {len(A)/max(1, m.sum()):.1f}/m2"
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); G = {}
    for b in json.load(open(f"{S}/footprints.json")):
        if not b["core"]: G.setdefault((math.floor(b["c"][0]/T), math.floor(b["c"][1]/T)), []).append(b["poly"][0])
    print(len(G), "tiles", sum(len(v) for v in G.values()), "buildings", flush=True)
    with cf.ProcessPoolExecutor(10) as ex:
        for n, r in enumerate(ex.map(job, sorted(G.items(), key=lambda a: -len(a[1])))):
            if n % 20 == 0 or "ERR" in r[2]: print(n, *r, flush=True)
    print("VALLEY_DONE")
