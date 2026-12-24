"""Plan picture of the class map (and optionally an aerial) with a grid, to pick test spots. look_map.py x0 y0 x1 y1 out.jpg [ortho name]"""
import sys, os, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
x0, y0, x1, y1 = map(float, sys.argv[1:5]); out = sys.argv[5]; ortho = sys.argv[6] if len(sys.argv) > 6 else None
D = os.path.expanduser("~/data/world/ground/")
P = {0:(200,0,200),1:(90,170,60),2:(150,180,70),3:(210,200,90),4:(60,90,50),5:(200,90,160),6:(150,110,70),7:(120,120,120),8:(210,200,180),9:(235,230,220),10:(120,120,130),11:(80,80,85),12:(100,100,110),13:(190,90,70),14:(110,130,160),15:(170,170,170),16:(20,200,120),17:(200,60,40),18:(60,140,160),19:(220,150,90),20:(250,230,170),21:(60,220,60),22:(50,90,200),23:(30,30,30),24:(255,120,0),25:(160,120,60),26:(180,160,60),27:(200,190,200)}
with rasterio.open(D+"surface.tif") as f:
    w = from_bounds(x0, y0, x1, y1, f.transform); c = f.read(1, window=w)
s = max(1, int(round(c.shape[1] / 1500))); c = c[::s, ::s]; im = np.zeros((*c.shape, 3), np.uint8)
for k, v in P.items(): im[c == k] = v[::-1]
if ortho:
    with rasterio.open(os.path.expanduser(f"~/data/ortho/{ortho}.tif")) as f:
        a = f.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, f.transform), out_shape=(3, *c.shape)).transpose(1, 2, 0)[..., ::-1]
    im = np.hstack([im, a]) if c.shape[1] < c.shape[0]*1.3 else np.vstack([im, a])
H, W = c.shape; g = 50 if x1 - x0 > 250 else 10
for q in np.arange(np.ceil(x0/g)*g, x1, g):
    u = int((q-x0)/(x1-x0)*W); cv2.line(im, (u, 0), (u, H), (0, 0, 0) if q % (g*2) else (0, 0, 255), 1); cv2.putText(im, f"{q:.0f}", (u+2, 12), 0, .4, (255, 255, 255), 1)
for q in np.arange(np.ceil(y0/g)*g, y1, g):
    v = int((y1-q)/(y1-y0)*H); cv2.line(im, (0, v), (W, v), (0, 0, 0) if q % (g*2) else (0, 0, 255), 1); cv2.putText(im, f"{q:.0f}", (2, v-2), 0, .4, (255, 255, 255), 1)
cv2.imwrite(out, im, [1, 88]); u, n = np.unique(c, return_counts=True); print({int(a): round(float(b)/c.size, 3) for a, b in zip(u, n)}, im.shape)
