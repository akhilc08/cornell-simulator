"""Paths and extents shared by the tree census scripts."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import PROJ, CORE, LAT0, LON0            # noqa: F401
HOME = os.path.expanduser("~")
S = f"{HOME}/scratch/forest"                        # all scratch for this track
RAW = f"{S}/raw"; LID = f"{S}/lidar"; ORT = f"{S}/ortho"; OUT = f"{S}/out"; PIC = f"{S}/pic"
for d in (RAW, LID, ORT, OUT, PIC): os.makedirs(d, exist_ok=True)
GEN = f"{HOME}/far-above/web/public/gen"
WORLD = f"{HOME}/data/world"
AREA = (-2500, -2500, 3000, 2500)                   # census area: CORE plus 1 km, metres
TILE = 500
def tiles():
    x0, y0, x1, y1 = AREA
    return [(ix, iy) for ix in range(x0 // TILE, x1 // TILE) for iy in range(y0 // TILE, y1 // TILE)]
def lidar_tile(ix, iy):
    """CORE tiles were fetched by the lead into ~/data/lidar, the ring is ours."""
    a = f"{HOME}/data/lidar/t_{ix}_{iy}.laz"; b = f"{LID}/t_{ix}_{iy}.laz"
    return a if os.path.exists(a) else b
