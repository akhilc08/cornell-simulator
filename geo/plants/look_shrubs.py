"""Low plants in the lidar over an aerial. look_shrubs.py x0 y0 x1 y1 out.jpg [ortho]"""
import sys, os, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
x0, y0, x1, y1 = map(float, sys.argv[1:5]); out = sys.argv[5]; ortho = sys.argv[6] if len(sys.argv) > 6 else "2012"; H = os.path.expanduser("~"); K = max(4, int(1500/(x1-x0)))
P = []
for ix in range(int(x0//500), int(x1//500)+1):
    for iy in range(int(y0//500), int(y1//500)+1):
        f = f"{H}/scratch/forest/out/veg/{ix}_{iy}.npy"
        if os.path.exists(f): P.append(np.load(f))
P = np.concatenate(P); P = P[(P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)]
with rasterio.open(f"{H}/data/ortho/{ortho}.tif") as f: a = f.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, f.transform), out_shape=(3, int((y1-y0)*K), int((x1-x0)*K)), resampling=rasterio.enums.Resampling.cubic).transpose(1, 2, 0)[..., ::-1].copy()
b = a.copy(); h = P[:, 3]; s = P[:, 4]; low = (h > .35) & (h < 3.2)
for q, hh, ss in zip(P[low], h[low], s[low]):
    u, v = int((q[0]-x0)*K), int((y1-q[1])*K); c = (0, int(80*hh), 255) if ss > 0 else (255, 200, 0); cv2.circle(b, (u, v), max(1, K//5), c, -1)
g = 20 if x1-x0 > 120 else 10
for im in (a, b):
    for q in np.arange(np.ceil(x0/g)*g, x1, g): cv2.putText(im, f"{q:.0f}", (int((q-x0)*K), 12), 0, .4, (255, 255, 255), 1)
    for q in np.arange(np.ceil(y0/g)*g, y1, g): cv2.putText(im, f"{q:.0f}", (2, int((y1-q)*K)), 0, .4, (255, 255, 255), 1)
cv2.imwrite(out, np.hstack([a, b]) if (x1-x0) < 1.3*(y1-y0) else np.vstack([a, b]), [1, 86]); print(len(P), low.sum(), (low & (s > 0)).sum())
