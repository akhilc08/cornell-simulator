"""Lidar for the 1 km ring around CORE, same recipe as geo/fetch_lidar.py. One LAZ per 500 m tile."""
import json, os, subprocess, concurrent.futures as cf
from pyproj import Transformer
from cfg import *
T = Transformer.from_crs(PROJ, "EPSG:3857", always_xy=True); S_ = TILE
def job(t):
    ix, iy = t; f = lidar_tile(ix, iy)
    if os.path.exists(f): return f, "cached"
    x0, y0 = ix * S_, iy * S_
    P = [T.transform(x0 + a * S_, y0 + b * S_) for a in (0, 1) for b in (0, 1)]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    pipe = [{"type": "readers.ept", "filename": "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NY_FingerLakes_1_2020/ept.json", "bounds": f"([{min(xs)-3},{max(xs)+3}],[{min(ys)-3},{max(ys)+3}])", "threads": 6},
            {"type": "filters.reprojection", "in_srs": "EPSG:3857", "out_srs": PROJ},
            {"type": "filters.crop", "bounds": f"([{x0},{x0+S_-0.0005}],[{y0},{y0+S_-0.0005}])"},
            {"type": "writers.las", "filename": f + ".tmp.laz", "compression": "laszip", "scale_x": 0.001, "scale_y": 0.001, "scale_z": 0.001, "offset_x": 0, "offset_y": 0, "offset_z": 0, "minor_version": 4, "dataformat_id": 6}]
    r = subprocess.run([f"{HOME}/opt/mamba/envs/geo/bin/pdal", "pipeline", "--stdin"], input=json.dumps(pipe), text=True, capture_output=True)
    if r.returncode: return f, "ERR " + r.stderr[-300:]
    os.rename(f + ".tmp.laz", f); return f, f"{os.path.getsize(f)//1024} KB"
with cf.ThreadPoolExecutor(12) as ex:
    for f, s in ex.map(job, tiles()): print(os.path.basename(f), s, flush=True)
print("RING_DONE")
