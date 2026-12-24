"""gen/nav/top.bin: height of the tallest thing in every 4 m cell of the core, so that flights can clear roofs and crowns.
Run on the forge: $GEO web/nav.py
Format: 'FTOP', u16 w, u16 h, f32 x west, f32 z of the north edge (scene, = -north), f32 cell, f32 y0, f32 step, then u16 rows from north to south."""
import os, struct, sys, numpy as np, rasterio
sys.path.insert(0, os.path.expanduser("~/far-above/geo"))
from scipy.ndimage import percentile_filter
W = os.path.expanduser("~/data/world/")
with rasterio.open(W + "dsm.tif") as d: top, T, nd = d.read(1), d.transform, d.nodata
with rasterio.open(W + "dtm.tif") as d: low = d.read(1); assert d.transform == T, "grids differ"
res = T.a; k = int(round(4 / res)); print("dsm", top.shape, "res", res, "west", T.c, "north", T.f, "nodata", nd)
bad = ~np.isfinite(top) | (top < 50) | (top > 700); top = np.where(bad, low, top)
# Birds, wires and stray returns: single tall pixels do not count.
top = np.maximum(np.minimum(top, percentile_filter(top, 78, 5) + 1.0), low)
h, w = top.shape[0] // k, top.shape[1] // k; cell = top[:h * k, :w * k].reshape(h, k, w, k).max((1, 3))
y0, step = float(np.floor(cell.min())), 0.02; q = np.clip(np.round((cell - y0) / step), 0, 65535).astype("<u2")
o = os.path.expanduser("~/far-above/web/public/gen/nav"); os.makedirs(o, exist_ok=True)
with open(o + "/top.bin.tmp", "wb") as f: f.write(struct.pack("<4sHHfffff", b"FTOP", w, h, T.c, -T.f, 4.0, y0, step)); f.write(q.tobytes())
os.replace(o + "/top.bin.tmp", o + "/top.bin")
at = lambda e, n: cell[int((T.f - n) / 4), int((e - T.c) / 4)]
print("cells", w, h, "tower", at(0, 0), "quad", at(60, 170), "MB", os.path.getsize(o + "/top.bin") / 1e6)
