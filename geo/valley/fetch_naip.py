"""USDA NAIP (public domain) for L0 at 1 m, R G B NIR as uint8, from the Planetary Computer mirror (free anonymous token).
Autumn: the 2022-10-21 flight, with 2024-10-03 filling the strip west of x = -6.7 km. Summer: 2021-08-24 / 2022-07-15.
  python geo/valley/fetch_naip.py autumn|summer"""
import os
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="6", GDAL_HTTP_RETRY_DELAY="2", GDAL_CACHEMAX="4096", GDAL_NUM_THREADS="4", VSI_CACHE="TRUE", CPL_VSIL_CURL_CHUNK_SIZE="4194304")
import sys, json, urllib.request, concurrent.futures as cf, numpy as np, rasterio
from rasterio.vrt import WarpedVRT
from rasterio.warp import Resampling
from grid import *
UA = {"User-Agent": "campus-world-builder/1.0"}
def js(u, d=None):
    r = urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers={"Content-Type": "application/json", **UA}); return json.load(urllib.request.urlopen(r, timeout=60))
PREF = {"autumn": ["2022-10-21", "2024-10-18", "2024-10-03", "2021-10-28"], "summer": ["2021-08-24", "2022-07-15"]}
def main(se):
    items = []
    for y in sorted({d[:4] for d in PREF[se]}):
        for f in js("https://planetarycomputer.microsoft.com/api/stac/v1/search", {"collections": ["naip"], "bbox": [-76.60, 42.39, -76.42, 42.52], "datetime": f"{y}-01-01T00:00:00Z/{y}-12-31T23:59:59Z", "limit": 80})["features"]:
            d = f["properties"]["datetime"][:10]
            if d in PREF[se]: items.append((PREF[se].index(d), d, f["id"], f["assets"]["image"]["href"]))
    items.sort(); tok = js("https://planetarycomputer.microsoft.com/api/sas/v1/token/naip")["token"]
    p = profile("L0", 1.0, count=4, dtype="uint8"); H, W_ = p["height"], p["width"]; out = np.zeros((4, H, W_), "uint8"); src = np.zeros((H, W_), "uint8")
    S = 2048
    def one(it):
        k, d, i, u = it; got = 0
        with rasterio.Env(), rasterio.open(f"/vsicurl/{u}?{tok}") as s:
            res = []
            with WarpedVRT(s, crs=PROJ, transform=p["transform"], width=W_, height=H, resampling=Resampling.average, src_nodata=0, nodata=0) as v:
                for r in range(0, H, S):
                    for c in range(0, W_, S):
                        a = v.read(window=((r, min(H, r+S)), (c, min(W_, c+S))))
                        if a.any(): res.append((r, c, a))
        return it, res
    for pri in range(len(PREF[se])):
        with cf.ThreadPoolExecutor(6) as ex:
            for it, res in ex.map(one, [t for t in items if t[0] == pri]):
                n = 0
                for r, c, a in res:
                    s = (slice(r, r+a.shape[1]), slice(c, c+a.shape[2])); m = (a[:3].min(0) > 0) & (src[s] == 0)
                    for b in range(4): out[b][s][m] = a[b][m]
                    src[s][m] = pri+1; n += int(m.sum())
                print(it[1], it[2], n, flush=True)
        if (src > 0).all(): break
    with rasterio.open(f"{W}/naip_{se}.tif", "w", **p) as o: o.write(out)
    with rasterio.open(f"{W}/naip_{se}_src.tif", "w", **profile("L0", 1.0, dtype="uint8")) as o: o.write(src, 1)
    print("missing", float((src == 0).mean()), "NAIP_DONE", se)
main(sys.argv[1])
