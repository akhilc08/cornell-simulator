"""Crop any campus raster for a look. crop.py <out.jpg> x0 y0 x1 y1 scale raster[:bands] [raster...]  (panels side by side)"""
import sys, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
o, x0, y0, x1, y1, px = sys.argv[1], *map(float, sys.argv[2:7]); out = []
for a in sys.argv[7:]:
    f, _, b = a.partition(":"); d = rasterio.open(f); W, H = int((x1-x0)*px), int((y1-y0)*px)
    b = [int(v) for v in b.split(",")] if b else ([1, 2, 3] if d.count >= 3 else [1])
    im = d.read(b, window=from_bounds(x0, y0, x1, y1, d.transform), out_shape=(len(b), H, W), boundless=True, fill_value=0, resampling=rasterio.enums.Resampling.cubic if d.dtypes[0] == "uint8" else rasterio.enums.Resampling.bilinear).astype(float)
    if d.dtypes[0] != "uint8": lo, hi = np.percentile(im, [1, 99]); im = np.clip((im-lo)/(hi-lo+1e-9), 0, 1)*255
    im = np.repeat(im, 3, 0) if len(b) == 1 else im[:3]
    out += [np.clip(im, 0, 255).astype("uint8").transpose(1, 2, 0)[..., ::-1], np.full((H, 6, 3), 255, "uint8")]
cv2.imwrite(o, np.hstack(out[:-1]), [cv2.IMWRITE_JPEG_QUALITY, 92])
