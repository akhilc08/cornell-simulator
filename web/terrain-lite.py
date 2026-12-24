"""Coarse bare-earth grid for heightAt() before the ground track lands: gen/terrain-lite.bin from dtm.tif at 2 m."""
import numpy as np, rasterio, struct, os
r = rasterio.open(os.path.expanduser("~/data/world/dtm.tif")); a = r.read(1); f = 4
h, w = a.shape[0] // f, a.shape[1] // f
b = a[:h * f, :w * f].reshape(h, f, w, f).mean((1, 3)); z0 = float(b.min()); dz = float((b.max() - z0) / 65535)
out = os.path.expanduser("~/far-above/web/public/gen/terrain-lite.bin"); os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "wb") as o:
    o.write(b"FATL" + struct.pack("<HHfffff", w, h, r.bounds.left, r.bounds.top, f * r.res[0], z0, dz)); o.write(np.round((b - z0) / dz).astype("<u2").tobytes())
print(w, h, z0, dz, os.path.getsize(out))
