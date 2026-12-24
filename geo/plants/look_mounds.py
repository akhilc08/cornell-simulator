"""Shrub mounds over an aerial. look_mounds.py x0 y0 x1 y1 out.jpg [ortho]"""
import sys, os, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
x0, y0, x1, y1 = map(float, sys.argv[1:5]); out = sys.argv[5]; ortho = sys.argv[6] if len(sys.argv) > 6 else "2012"; H = os.path.expanduser("~"); K = max(4, int(1500/(x1-x0)))
S = np.load(H+"/scratch/grass/shrubs.npz")["S"]
with rasterio.open(f"{H}/data/ortho/{ortho}.tif") as f: a = f.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, f.transform), out_shape=(3, int((y1-y0)*K), int((x1-x0)*K)), resampling=rasterio.enums.Resampling.cubic).transpose(1, 2, 0)[..., ::-1].copy()
b = a.copy(); q = S[(S[:, 0] > x0) & (S[:, 0] < x1) & (S[:, 1] > y0) & (S[:, 1] < y1)]
for s in q:
    c = (int((s[0]-x0)*K), int((y1-s[1])*K)); col = (80, 255, 80) if s[7] else (60, 170, 255)
    if s[6]: p = cv2.boxPoints((c, (s[2]*2*K, s[3]*2*K), -np.degrees(s[5]))); cv2.polylines(b, [p.astype(int)], True, col, 2)
    else: cv2.ellipse(b, c, (int(s[2]*K), int(s[3]*K)), -np.degrees(s[5]), 0, 360, col, 2)
    cv2.putText(b, f"{s[4]:.1f}", (c[0]-8, c[1]+4), 0, .35, (255, 255, 255), 1)
g = 20 if x1-x0 > 120 else 10
for t in np.arange(np.ceil(x0/g)*g, x1, g): cv2.putText(b, f"{t:.0f}", (int((t-x0)*K), 12), 0, .4, (255, 255, 255), 1)
for t in np.arange(np.ceil(y0/g)*g, y1, g): cv2.putText(b, f"{t:.0f}", (2, int((y1-t)*K)), 0, .4, (255, 255, 255), 1)
cv2.imwrite(out, np.hstack([a, b]) if (x1-x0) < 1.3*(y1-y0) else np.vstack([a, b]), [1, 86]); print(len(q))
