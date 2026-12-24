"""Aerial and lidar height, side by side with a metre grid, for one place.  look_site.py name x y half [2012|2018|2023|2007]"""
import sys, os, numpy as np, rasterio
from rasterio.windows import from_bounds
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
nm, x, y, h = sys.argv[1], *map(float, sys.argv[2:5]); yr = sys.argv[5] if len(sys.argv) > 5 else "2012"; H = os.path.expanduser("~"); B = (x-h, y-h, x+h, y+h)
def rd(p, bands=None):
    with rasterio.open(p) as r: return r.read(bands, window=from_bounds(*B, r.transform), boundless=True, fill_value=0) if bands else r.read(1, window=from_bounds(*B, r.transform), boundless=True, fill_value=0)
a = rd(f"{H}/data/ortho/{yr}.tif", [1, 2, 3]).transpose(1, 2, 0); s, t = rd(f"{H}/data/world/dsm.tif"), rd(f"{H}/data/world/dtm.tif"); e = (B[0], B[2], B[1], B[3])
fig, ax = plt.subplots(1, 2, figsize=(24, 12)); ax[0].imshow(a, extent=e, interpolation="nearest"); q = ax[1].imshow(s, extent=e, cmap="turbo", interpolation="nearest", vmin=np.percentile(t, 1)-.5, vmax=np.percentile(t, 1)+max(4, min(18, np.percentile(s, 97)-np.percentile(t, 1)))); plt.colorbar(q, ax=ax[1], fraction=.04)
st = [1, 2, 5, 10, 20, 50][np.searchsorted([12, 24, 60, 120, 240], h)]
for k in ax: k.set_xticks(np.arange(np.ceil(B[0]/st)*st, B[2], st)); k.set_yticks(np.arange(np.ceil(B[1]/st)*st, B[3], st)); k.grid(alpha=.35, lw=.6); k.tick_params(labelsize=7); k.set_xlim(B[0], B[2]); k.set_ylim(B[1], B[3])
plt.tight_layout(); plt.savefig(f"{H}/scratch/monuments/site_{nm}.jpg", dpi=66); print(nm, "ground", round(float(np.median(t)), 2))
