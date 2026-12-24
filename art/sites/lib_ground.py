"""Cuts the ground of one place out of the shared grids. Runs where the ground is (the main forge):  $GEO art/sites/lib_ground.py <slug> x0 y0 x1 y1
-> ~/scratch/sites/<slug>.npz: z (0.5 m, the terrain as drawn), cls (0.25 m), g1 (the 1 m grid the browser has), alb (mean colour from the aerial where the tiles exist)"""
import json, math, os, sys, zlib
import numpy as np, rasterio
from rasterio.windows import from_bounds
slug = sys.argv[1]; x0, y0, x1, y1 = (float(v) for v in sys.argv[2:6]); H = os.path.expanduser('~'); D = f'{H}/data/world/ground'; G = f'{H}/far-above/web/public/gen/ground'; p = 14
x0, y0, x1, y1 = math.floor(x0) - p, math.floor(y0) - p, math.ceil(x1) + p, math.ceil(y1) + p
def win(f):
    with rasterio.open(f) as d: return d.read(1, window=from_bounds(x0, y0, x1, y1, d.transform)), abs(d.transform.a)
z, r = win(f'{D}/terrain.tif'); c, cr = win(f'{D}/surface.tif')
i = json.load(open(f'{G}/height.json')); b = np.frombuffer(zlib.decompress(open(f"{G}/{i['file']}", 'rb').read()), np.uint8); n = i['w'] * i['h']; zz = (b[:n].astype(np.uint16) | (b[n:2 * n].astype(np.uint16) << 8)).reshape(i['h'], i['w']); d = ((zz >> 1) ^ (0 - (zz & 1)).astype(np.uint16)).astype(np.uint16)
q = np.cumsum(np.cumsum(d, 1, dtype=np.uint16), 0, dtype=np.uint16); g = i['zMin'] + q * i['zStep']; s = i['step']; a, e = int(round((x0 - i['x0']) / s)), int(round((i['y1'] - y1) / s)); g1 = g[e:e + int((y1 - y0) / s) + 1, a:a + int((x1 - x0) / s) + 1][::-1]
os.makedirs(f'{H}/scratch/sites', exist_ok=True); np.savez_compressed(f'{H}/scratch/sites/{slug}.npz', z=z.astype(np.float32), x0=x0, y1=y1, r=r, cls=c, cr=cr, g1=g1.astype(np.float32), gx0=x0, gy0=y0)
Z = z[int((y1 - (y0 + y1) / 2) / r), int(((x0 + x1) / 2 - x0) / r)]; print(slug, 'ground', z.shape, 'middle %.2f, 1 m grid says %.2f' % (Z, g1[int((y1 - y0) / 2), int((x1 - x0) / 2)]), os.path.getsize(f'{H}/scratch/sites/{slug}.npz') // 1024, 'KB')
