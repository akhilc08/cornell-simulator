"""State aerial survey tiles (public), reprojected to the campus frame.
  python fetch_ortho.py 2023 | 2023_cir | 2021 ... -> ~/scratch/forest/ortho/<name>.tif at 0.25 m over AREA."""
import sys, io, math, time, numpy as np, requests, rasterio, concurrent.futures as cf
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
from PIL import Image
from pyproj import Transformer
from cfg import *
name = sys.argv[1]; Z = int(sys.argv[2]) if len(sys.argv) > 2 else 19; R = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
base = f"https://orthos.its.ny.gov/arcgis/rest/services/wms/{name}/MapServer/tile"
T = Transformer.from_crs(PROJ, "EPSG:3857", always_xy=True); x0, y0, x1, y1 = AREA
P = [T.transform(x, y) for x in np.linspace(x0, x1, 9) for y in np.linspace(y0, y1, 9)]
res = 156543.03392804097 / 2**Z; O = 20037508.342789244
c0 = int((min(p[0] for p in P) + O) / res / 256); c1 = int((max(p[0] for p in P) + O) / res / 256)
r0 = int((O - max(p[1] for p in P)) / res / 256); r1 = int((O - min(p[1] for p in P)) / res / 256)
print(name, "zoom", Z, "tiles", (c1-c0+1)*(r1-r0+1), "ground res", round(res*math.cos(math.radians(LAT0)), 3), flush=True)
M = np.zeros((3, (r1-r0+1)*256, (c1-c0+1)*256), np.uint8); S_ = requests.Session(); miss = 0
S_.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=24))
def get(rc):
    r, c = rc
    for k in range(5):
        try:
            q = S_.get(f"{base}/{Z}/{r}/{c}", timeout=30, headers={"User-Agent": "campus-world-builder/1.0"})
            if q.status_code == 404: return rc, None
            if q.ok: return rc, np.asarray(Image.open(io.BytesIO(q.content)).convert("RGB"))
        except Exception: pass
        time.sleep(1 + k)
    return rc, None
t = time.time()
with cf.ThreadPoolExecutor(20) as ex:
    for i, ((r, c), a) in enumerate(ex.map(get, [(r, c) for r in range(r0, r1+1) for c in range(c0, c1+1)])):
        if a is None: miss += 1; continue
        y, x = (r-r0)*256, (c-c0)*256; M[:, y:y+256, x:x+256] = a.transpose(2, 0, 1)
        if i % 1000 == 0: print(i, round(time.time()-t), "s", flush=True)
W, H = int((x1-x0)/R), int((y1-y0)/R); D = np.zeros((3, H, W), np.uint8)
reproject(M, D, src_transform=from_origin(c0*256*res-O, O-r0*256*res, res, res), src_crs="EPSG:3857", dst_transform=from_origin(x0, y1, R, R), dst_crs=PROJ, resampling=Resampling.lanczos if R < 0.3 else Resampling.average, num_threads=8)
with rasterio.open(f"{ORT}/{name}.tif", "w", driver="GTiff", width=W, height=H, count=3, dtype="uint8", crs=PROJ, transform=from_origin(x0, y1, R, R), compress="deflate", tiled=True, predictor=2) as o: o.write(D)
print("ORTHO_DONE", name, "missing", miss, D.mean((1, 2)))
