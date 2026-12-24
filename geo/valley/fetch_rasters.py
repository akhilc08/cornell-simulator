"""3DEP 1/3 arc-second ground, Sentinel-2 L2A seasons and ESA WorldCover, warped to the valley grids. All public, no login.
  python geo/valley/fetch_rasters.py dem|s2|cover|list"""
import os
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2", VSI_CACHE="TRUE", GDAL_CACHEMAX="2048", GDAL_NUM_THREADS="4", AWS_NO_SIGN_REQUEST="YES")
import sys, json, urllib.request, concurrent.futures as cf, numpy as np, rasterio, math
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.vrt import WarpedVRT
from grid import *
UA = {"User-Agent": "campus-world-builder/1.0"}
def warp(url, l, band=1, r=None, rs=Resampling.bilinear, nodata=None):
    p = profile(l, r)
    with rasterio.Env(), rasterio.open(url) as s:
        with WarpedVRT(s, crs=PROJ, transform=p["transform"], width=p["width"], height=p["height"], resampling=rs, nodata=nodata if nodata is not None else s.nodata, dtype="float32") as v:
            return v.read(band)
def dem():
    lat0, lat1, lon0, lon1 = 41, 43, -78, -75
    tiles = [f"n{la+1:02d}w{abs(lo):03d}" for la in range(lat0, lat1+1) for lo in range(lon0, lon1+1)]
    url = lambda t: f"/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/{t}/USGS_13_{t}.tif"
    for l, rs in (("L0", Resampling.cubic), ("L1", Resampling.average), ("L2", Resampling.average)):
        r = 4.0 if l == "L0" else None; p = profile(l, r); out = np.full((p["height"], p["width"]), np.nan, "float32")
        def one(t):
            try: return t, warp(url(t), l, r=r, rs=rs)
            except Exception as e: return t, str(e)[:120]
        with cf.ThreadPoolExecutor(8) as ex:
            for t, a in ex.map(one, tiles):
                if isinstance(a, str): print(l, t, a); continue
                ok = np.isfinite(a) & (a > -400) & (a < 3000); m = ok & ~np.isfinite(out); out[m] = a[m]; print(l, t, f"{ok.mean():.3f}")
        with rasterio.open(f"{W}/dem13_{l}.tif", "w", **p) as o: o.write(out, 1)
        print(l, "missing", float((~np.isfinite(out)).mean()), "range", np.nanmin(out), np.nanmax(out), flush=True)
SCENES = {  # season: list of scene dates to median or first-valid
    "autumn": ["S2B_{t}_20221022_0_L2A"], "autumn24": ["S2A_{t}_20241019_0_L2A"], "summer": ["S2B_{t}_20240815_0_L2A"],
    "spring": ["S2B_{t}_20230510_0_L2A"], "bare": ["S2A_{t}_20210405_1_L2A"], "snow": ["S2A_{t}_20210204_1_L2A"],
}
TILES = ["18TUN", "18TUM", "18TVN", "18TVM", "17TQH", "17TQG", "17TPH"]
def s2url(sid, b):
    _, t, d, *_ = sid.split("_"); z, la, sq = t[:2], t[2], t[3:]
    return f"/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{int(z)}/{la}/{sq}/{d[:4]}/{int(d[4:6])}/{sid}/{b}.tif"
def s2(which):
    jobs = []
    for se in which:
        for l, r in (("L0", 8.0), ("L1", 8.0), ("L2", 32.0)):
            for b in ("B02", "B03", "B04", "B08", "SCL"): jobs.append((se, l, r, b))
    def one(j):
        se, l, r, b = j; p = profile(l, r); out = np.full((p["height"], p["width"]), np.nan, "float32"); got = []
        for sid in SCENES[se]:
            for t in TILES:
                if not np.isnan(out).any(): break
                try: a = warp(s2url(sid.format(t=t), b), l, r=r, rs=Resampling.nearest if b == "SCL" else (Resampling.average if l == "L2" else Resampling.cubic), nodata=0)
                except Exception as e: continue
                m = (a > 0) & np.isnan(out); out[m] = a[m]; got.append(t)
        return j, out, got
    acc = {}
    with cf.ThreadPoolExecutor(12) as ex:
        for (se, l, r, b), a, got in ex.map(one, jobs):
            acc[(se, l, b)] = a; print(se, l, b, got, f"missing {np.isnan(a).mean():.3f}", f"median {np.nanmedian(a):.0f}", flush=True)
            if all((se, l, k) in acc for k in ("B02", "B03", "B04", "B08", "SCL")):
                p = profile(l, r, count=5)
                with rasterio.open(f"{W}/s2_{se}_{l}.tif", "w", **p) as o:
                    for i, k in enumerate(("B04", "B03", "B02", "B08", "SCL")): o.write(acc.pop((se, l, k)), i+1)
                print("wrote", se, l, flush=True)
def cover():
    for l, r in (("L0", 8.0), ("L1", 8.0), ("L2", 32.0)):
        p = profile(l, r); out = np.zeros((p["height"], p["width"]), "float32")
        for t in ("N42W078", "N42W075", "N39W078", "N39W075"):
            try: a = warp(f"/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif", l, r=r, rs=Resampling.mode if l == "L2" else Resampling.nearest, nodata=0)
            except Exception as e: print(t, str(e)[:100]); continue
            m = (out == 0) & (a > 0); out[m] = a[m]
        with rasterio.open(f"{W}/cover_{l}.tif", "w", **profile(l, r, dtype="uint8")) as o: o.write(out.astype("uint8"), 1)
        print(l, dict(zip(*[v.tolist() for v in np.unique(out, return_counts=True)])), flush=True)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "dem": dem()
    if c == "s2": s2(sys.argv[2:] or list(SCENES))
    if c == "cover": cover()
