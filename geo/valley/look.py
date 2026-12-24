"""Quick pictures of the valley rasters. python geo/valley/look.py s2 <season> <level> | naip <x0> <y0> <x1> <y1> [px] [season] | ras <tif> <x0 y0 x1 y1> <lo> <hi>"""
import sys, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
from grid import *
O = os.path.expanduser("~/scratch/valley/look"); os.makedirs(O, exist_ok=True)
def srgb(l): l = np.clip(l, 0, 1); return np.where(l < .0031308, l*12.92, 1.055*l**(1/2.4)-.055)
def save(n, a, w=1500):
    a = np.clip(a*255, 0, 255).astype("uint8"); s = w/max(a.shape[:2])
    if a.ndim == 3: a = a[..., ::-1]
    a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); cv2.imwrite(f"{O}/{n}.jpg", a, [1, 90]); print(f"{O}/{n}.jpg", a.shape)
k = sys.argv[1]
if k == "s2":
    se, l = sys.argv[2], sys.argv[3]; d = rasterio.open(f"{W}/s2_{se}_{l}.tif"); a = d.read()[:3].astype("float32")/10000; a = np.nan_to_num(a)
    if len(sys.argv) > 4:
        x0, y0, x1, y1 = map(float, sys.argv[4:8]); w = from_bounds(x0, y0, x1, y1, d.transform); a = np.nan_to_num(d.read(window=w)[:3].astype("float32")/10000)
    save(f"s2_{se}_{l}", srgb(np.moveaxis(a, 0, -1)*float(sys.argv[8] if len(sys.argv) > 8 else 3)))
if k == "naip":
    x0, y0, x1, y1 = map(float, sys.argv[2:6]); px = int(sys.argv[6]) if len(sys.argv) > 6 else 1400; se = sys.argv[7] if len(sys.argv) > 7 else "autumn"
    d = rasterio.open(f"{W}/naip_{se}.tif"); w = from_bounds(x0, y0, x1, y1, d.transform); a = d.read(window=w)[:3]; save(f"naip_{se}_{int(x0)}_{int(y0)}", np.moveaxis(a, 0, -1)/255, px)
if k == "ras":
    f = sys.argv[2]; x0, y0, x1, y1 = map(float, sys.argv[3:7]); lo, hi = map(float, sys.argv[7:9]); d = rasterio.open(os.path.expanduser(f)); w = from_bounds(x0, y0, x1, y1, d.transform)
    a = d.read(1, window=w, boundless=True).astype("float32"); save("ras_"+os.path.basename(f)[:-4], (a-lo)/(hi-lo))
