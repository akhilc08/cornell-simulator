"""Pull full-density 2020 USGS lidar from the public EPT bucket, reproject to the campus frame, one LAZ per 500 m tile."""
import json, sys, os, subprocess, concurrent.futures as cf
from pyproj import Transformer
from frame import PROJ, CORE
OUT = os.path.expanduser("~/data/lidar"); os.makedirs(OUT, exist_ok=True)
T = Transformer.from_crs(PROJ, "EPSG:3857", always_xy=True); S = 500
def job(ix, iy):
    f = f"{OUT}/t_{ix}_{iy}.laz"
    if os.path.exists(f): return f, "cached"
    x0, y0 = ix * S, iy * S
    P = [T.transform(x0 + a * S, y0 + b * S) for a in (0, 1) for b in (0, 1)]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    pipe = [{"type": "readers.ept", "filename": "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NY_FingerLakes_1_2020/ept.json", "bounds": f"([{min(xs)-3},{max(xs)+3}],[{min(ys)-3},{max(ys)+3}])", "threads": 6},
            {"type": "filters.reprojection", "in_srs": "EPSG:3857", "out_srs": PROJ},
            {"type": "filters.crop", "bounds": f"([{x0},{x0+S-0.0005}],[{y0},{y0+S-0.0005}])"},
            {"type": "writers.las", "filename": f + ".tmp.laz", "compression": "laszip", "scale_x": 0.001, "scale_y": 0.001, "scale_z": 0.001, "offset_x": 0, "offset_y": 0, "offset_z": 0, "minor_version": 4, "dataformat_id": 6}]
    r = subprocess.run([os.path.expanduser("~/opt/mamba/envs/geo/bin/pdal"), "pipeline", "--stdin"], input=json.dumps(pipe), text=True, capture_output=True)
    if r.returncode: return f, "ERR " + r.stderr[-300:]
    os.rename(f + ".tmp.laz", f); return f, f"{os.path.getsize(f)//1024} KB"
x0, y0, x1, y1 = [int(v) for v in CORE]
tiles = [(ix, iy) for ix in range(x0 // S, -(-x1 // S)) for iy in range(y0 // S, -(-y1 // S))]
print(len(tiles), "tiles", flush=True)
with cf.ThreadPoolExecutor(12) as ex:
    for f, s in ex.map(lambda t: job(*t), tiles): print(os.path.basename(f), s, flush=True)
print("LIDAR_DONE")
