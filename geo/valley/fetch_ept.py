"""Lidar beyond CORE, straight from the public EPT to rasters (no point files kept).
  L0  2 m cells from points about 0.85 m apart; L1  8 m cells from points about 3.4 m apart.
Writes dsm (highest return), dtm (mean ground return), p75/density of vegetation, first-return intensity.
  python geo/valley/fetch_ept.py L0|L1 [procs]"""
import sys, os, json, time, numpy as np, concurrent.futures as cf, rasterio
from pyproj import Transformer
from grid import *
URL = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NY_FingerLakes_1_2020/ept.json"
CFG = {"L0": dict(tile=512, res=1.2), "L1": dict(tile=2048, res=5.0)}
def job(a):
    import pdal
    l, tx, ty = a; x0, y0, x1, y1, R = LEVELS[l]; c = CFG[l]; S = c["tile"]; f = f"{W}/ept_{l}/{tx}_{ty}.npz"
    if os.path.exists(f): return a, -1
    T = Transformer.from_crs(PROJ, "EPSG:3857", always_xy=True); ax, ay = x0+tx*S, y0+ty*S
    P = [T.transform(ax+i*S, ay+j*S) for i in (0, 1) for j in (0, 1)]; xs, ys = [p[0] for p in P], [p[1] for p in P]
    pipe = [{"type": "readers.ept", "filename": URL, "resolution": c["res"], "bounds": f"([{min(xs)-2},{max(xs)+2}],[{min(ys)-2},{max(ys)+2}])", "threads": 4},
            {"type": "filters.reprojection", "in_srs": "EPSG:3857", "out_srs": PROJ}]
    for k in range(5):
        try: q = pdal.Pipeline(json.dumps(pipe)); q.execute(); v = q.arrays[0]; break
        except Exception as e:
            err = str(e)[:200]; time.sleep(2+3*k); v = None
    n = int(round(S/R))
    if v is None:
        if "no points" not in err.lower(): return a, err
        v = np.zeros(0, dtype=[(k, "f8") for k in ("X", "Y", "Z", "Classification", "ReturnNumber", "NumberOfReturns", "Intensity")])
    x, y, z, cl = v["X"], v["Y"], v["Z"], v["Classification"]
    i = np.floor((x-ax)/R).astype(int); j = np.floor((ay+S-y)/R).astype(int); ok = (i >= 0)&(i < n)&(j >= 0)&(j < n)&(cl != 7)&(cl != 18)
    k = (j*n+i)[ok]; z = z[ok]; g = cl[ok] == 2; rn = v["ReturnNumber"][ok]; it = v["Intensity"][ok].astype(float); N = n*n
    dsm = np.full(N, -1e9); np.maximum.at(dsm, k, z)
    gn = np.bincount(k[g], minlength=N); gz = np.bincount(k[g], z[g], N); tn = np.bincount(k, minlength=N)
    f1 = rn == 1; inn = np.bincount(k[f1], minlength=N); ins = np.bincount(k[f1], it[f1], N)
    s = lambda b: b.reshape(n, n).astype("float32")
    np.savez(f, dsm=s(dsm), gz=s(gz), gn=s(gn), tn=s(tn), ins=s(ins), inn=s(inn)); return a, len(z)
def main(l, procs):
    os.makedirs(f"{W}/ept_{l}", exist_ok=True); x0, y0, x1, y1, R = LEVELS[l]; S = CFG[l]["tile"]; nx, ny = int((x1-x0)/S), int((y1-y0)/S); n = int(S/R)
    J = [(l, i, j) for j in range(ny) for i in range(nx)]; t = time.time(); tot = 0
    with cf.ProcessPoolExecutor(procs) as ex:
        for q, (a, m) in enumerate(ex.map(job, J)):
            if isinstance(m, str): print("ERR", a, m, flush=True)
            else: tot += max(m, 0)
            if q % 40 == 0: print(q, "/", len(J), f"{tot/1e6:.0f}M points {time.time()-t:.0f}s", flush=True)
    H, Wd = ny*n, nx*n; A = {k: np.zeros((H, Wd), "float32") for k in ("dsm", "gz", "gn", "tn", "ins", "inn")}
    for (_, i, j) in J:
        try: d = np.load(f"{W}/ept_{l}/{i}_{j}.npz")
        except Exception: continue
        r = H-(j+1)*n
        for k in A: A[k][r:r+n, i*n:(i+1)*n] = d[k]
    np.savez(f"{W}/ept_{l}.npz", **A); print("EPT_DONE", l, f"{tot/1e6:.0f}M points, cells hit {float((A['tn']>0).mean()):.3f}, ground hit {float((A['gn']>0).mean()):.3f}, {time.time()-t:.0f}s")
main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10)
