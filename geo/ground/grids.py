"""Pack the whole-campus height and surface grids for the browser.  grids.py [terrain.tif surface.tif]
height.bin.z  uint16, 1 m, nodes; surface.bin.z  uint8 class, 0.5 m, cells. Row 0 is the north edge. zlib over left/up predicted bytes."""
import os, sys, json, zlib, numpy as np, rasterio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm import CORE
from scipy import ndimage as ndi
G = os.path.expanduser("~/far-above/web/public/gen/ground"); W = os.path.expanduser("~/data/world/ground"); os.makedirs(G, exist_ok=True)
x0, y0, x1, y1 = CORE
def pred(a):  # up then left difference, modulo the type
    d = a.copy(); d[1:] -= a[:-1]; e = d.copy(); e[:, 1:] -= d[:, :-1]; return e
def height(z, r, step=1.0, zs=0.01):
    """z: cell-centred raster at r metres, row 0 north -> node grid"""
    w, h = int((x1-x0)/step)+1, int((y1-y0)/step)+1; X = x0+np.arange(w)*step; Y = y1-np.arange(h)*step
    jj, ii = np.meshgrid((y1-Y)/r-0.5, (X-x0)/r-0.5, indexing="ij"); g = ndi.map_coordinates(z, [jj, ii], order=1, mode="nearest")
    z0 = float(np.floor(g.min())-1); q = np.round((g-z0)/zs).astype(np.uint16); e = pred(q); s = e.astype(np.int16)
    zz = ((s.astype(np.int32) << 1) ^ (s.astype(np.int32) >> 15)).astype(np.uint16)  # zigzag so small steps have a zero high byte
    b = zlib.compress((zz & 255).astype(np.uint8).tobytes()+(zz >> 8).astype(np.uint8).tobytes(), 9); open(G+"/height.bin.z", "wb").write(b)
    json.dump(dict(version=1, file="height.bin.z", x0=x0, y1=y1, step=step, w=w, h=h, zMin=z0, zStep=zs, type="uint16", encoding="zlib(lo plane, hi plane) of zigzag(left(up difference))"), open(G+"/height.json", "w"), indent=1)
    print("height", w, h, len(b)//1024, "KB", g.min(), g.max())
def surface(c, step=0.5):
    e = pred(c.astype(np.uint8)); b = zlib.compress(e.tobytes(), 9); b2 = zlib.compress(c.astype(np.uint8).tobytes(), 9); raw = len(b2) < len(b)
    open(G+"/surface.bin.z", "wb").write(b2 if raw else b); h, w = c.shape
    json.dump(dict(version=1, file="surface.bin.z", x0=x0, y1=y1, step=step, w=w, h=h, type="uint8", encoding="zlib" if raw else "zlib of left(up difference)", classes="classes.json"), open(G+"/surface.json", "w"), indent=1)
    print("surface", w, h, min(len(b), len(b2))//1024, "KB", "raw" if raw else "pred")
if __name__ == "__main__":
    a = sys.argv[1:] or [W+"/terrain.tif", W+"/surface.tif"]; d = rasterio.open(a[0]); height(d.read(1).astype(np.float64), d.res[0])
    d = rasterio.open(a[1]); c = d.read(1); k = int(round(0.5/d.res[0]))
    surface(c[k//2::k, k//2::k] if k > 1 else c)
