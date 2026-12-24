"""Grids for everything beyond CORE. All in the campus frame (geo/frame.py): x east, y north, metres.
Three nested levels, each a north-up raster whose row 0 is the north edge:
  L0  2 m   12.288 km square   lidar canopy, NAIP colour
  L1  8 m   32.768 km square   lidar canopy, Sentinel-2 colour
  L2  32 m  131.072 km square  3DEP ground, Sentinel-2 colour"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import PROJ, CORE, LAT0, LON0          # noqa
W = os.path.expanduser("~/data/valley"); os.makedirs(W, exist_ok=True)
GEN = os.path.expanduser("~/far-above/web/public/gen")
R_EARTH = 6371008.8
# name: (xmin, ymin, xmax, ymax, metres per pixel)
LEVELS = {
    "L0": (-8192.0, -5120.0, 4096.0, 7168.0, 2.0),
    "L1": (-18432.0, -12288.0, 14336.0, 20480.0, 8.0),
    "L2": (-67584.0, -57344.0, 63488.0, 73728.0, 32.0),
}
def size(l):
    x0, y0, x1, y1, r = LEVELS[l]; return int(round((x1-x0)/r)), int(round((y1-y0)/r))
def transform(l, r=None):
    from rasterio.transform import from_origin
    x0, y0, x1, y1, rr = LEVELS[l]; r = r or rr; return from_origin(x0, y1, r, r)
def profile(l, r=None, count=1, dtype="float32"):
    x0, y0, x1, y1, rr = LEVELS[l]; r = r or rr
    return dict(driver="GTiff", width=int(round((x1-x0)/r)), height=int(round((y1-y0)/r)), count=count, dtype=dtype, crs=PROJ,
                transform=transform(l, r), compress="deflate", tiled=True, predictor=3 if dtype == "float32" else 2, BIGTIFF="IF_SAFER")
