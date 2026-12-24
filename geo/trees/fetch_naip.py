"""USDA NAIP aerials (public domain, 4 bands: R G B NIR) from the open Planetary Computer catalogue, mosaicked to the campus frame.
Ithaca was flown on 28 Oct 2021, 21 Oct 2022 and 18 Oct 2024, so the real autumn colour of every tree can be measured.
  python fetch_naip.py -> ~/scratch/forest/ortho/naip_<yyyymm>.tif at 0.5 m over AREA"""
import requests, numpy as np, rasterio, concurrent.futures as cf, sys
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.windows import from_bounds
from cfg import *
R = 0.5; x0, y0, x1, y1 = AREA; W, H = int((x1-x0)/R), int((y1-y0)/R)
bb = transform_bounds(PROJ, "EPSG:4326", x0-20, y0-20, x1+20, y1+20)
api = "https://planetarycomputer.microsoft.com/api"
F = requests.get(f"{api}/stac/v1/search", params=dict(collections="naip", bbox=",".join(map(str, bb)), limit=60), timeout=60).json()["features"]
tok = requests.get(f"{api}/sas/v1/token/naip", timeout=30).json()["token"]          # anonymous, public read token
G = {}
for f in F: G.setdefault(f["properties"]["datetime"][:7].replace("-", ""), []).append(f)
for k, v in sorted(G.items()): print(k, [f["id"][:22] for f in v], flush=True)
def one(k):
    D = np.zeros((4, H, W), np.uint8)
    for f in G[k]:
        with rasterio.open(f["assets"]["image"]["href"] + "?" + tok) as s:
            b = transform_bounds(PROJ, s.crs, x0-10, y0-10, x1+10, y1+10); w = from_bounds(*b, s.transform).intersection(rasterio.windows.Window(0, 0, s.width, s.height)).round_offsets().round_lengths()
            a = s.read(window=w); T = np.zeros_like(D)
            reproject(a, T, src_transform=s.window_transform(w), src_crs=s.crs, dst_transform=from_origin(x0, y1, R, R), dst_crs=PROJ, resampling=Resampling.cubic, src_nodata=0, dst_nodata=0)
            m = (T.max(0) > 0) & (D.max(0) == 0); D[:, m] = T[:, m]
    with rasterio.open(f"{ORT}/naip_{k}.tif", "w", driver="GTiff", width=W, height=H, count=4, dtype="uint8", crs=PROJ, transform=from_origin(x0, y1, R, R), compress="deflate", tiled=True, predictor=2) as o: o.write(D)
    return k, round(float((D.max(0) > 0).mean()), 3)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(one, sorted(G)): print("done", *r, flush=True)
print("NAIP_DONE")
