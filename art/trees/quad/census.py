"""What each source says about every tree of the quad: trunk in the 2010 photographs, returns in the 2020 lidar, inventory. Finds the true foot of each trunk (inventory points are up to
1.5 m off) and writes ~/scratch/quadtrees/census.json. usage: census.py"""
import numpy as np, os, sys, json, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from views import Views
from concurrent.futures import ProcessPoolExecutor
S = os.path.expanduser('~/scratch/quadtrees/'); TL = json.load(open(S + 'list.json')); X = np.load(S + 'lidar.npz')['X']; V = Views()
def one(t):
    x, y, z0, h, r, dbh = t['x'], t['y'], t['z'], t['h'], t['r'], t['dbh'] / 100; d = np.hypot(X[:, 0] - x, X[:, 1] - y); hh = X[:, 2] - z0; veg = X[:, 6] != 2; o = dict(i=t['i'])
    # lidar: crown and lower trunk
    o['crown'] = int(((d < r) & (hh > max(2, .35 * h)) & (hh < h + 1.5)).sum()); q = X[(d < 1.8) & (hh > .5) & (hh < min(3.2, max(1.6, t['base']))) & veg]
    if len(q) >= 2:
        c = np.median(q[:, :2], 0); k = q[np.hypot(*(q[:, :2] - c).T) < max(.45, dbh)]; o['lt'] = [round(float(v), 2) for v in np.median(k[:, :2], 0)] if len(k) >= 2 else None; o['ln'] = int(len(k))
    # photographs: darkness of a post of the trunk's width at every spot near by, 0.5 to 2 m up, against what stands beside it
    see = [a for a in V.see(x, y, z0, max(h, 3), max(r, 1.), reach=60, need=.05) if V.f(a[0]) / a[1] > 14]; pts = np.array([[x, y, z0 + .6], [x, y, z0 + 1.8]]); use = []
    for i, dist, inn, az in see:
        uv, dep = V.project(i, pts); w, H = V.wh[i]
        if (dep > 1).all() and (uv[:, 0] > 60).all() and (uv[:, 0] < w - 60).all() and (uv[:, 1] > 8).all() and (uv[:, 1] < H - 8).all(): use.append((i, dist, az))
    if len(use) > 24: rng = np.random.default_rng(1); use = [use[k] for k in rng.permutation(len(use))[:24]]
    o['photos'] = len(use); g = np.arange(-1.6, 1.61, .1); gx, gy = np.meshgrid(g, g); acc = np.zeros(gx.shape); n = 0
    for i, dist, az in use:
        im = V.image(i); b = cv2.GaussianBlur(im[:, :, 0].astype(np.float32), (0, 0), 1.); ppm = V.f(i) / dist; hw = max(dbh / 2 * ppm, 1.2); prof = []
        G = np.stack([gx.ravel() + x, gy.ravel() + y], 1); s = np.zeros(len(G)); 
        for z in (.7, 1.0, 1.3, 1.6):
            uv, _ = V.project(i, np.c_[G, np.full(len(G), z0 + z)]); f = lambda du: cv2.remap(b, (uv[:, 0] + du).astype(np.float32)[None], uv[:, 1].astype(np.float32)[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0]
            inn = np.min([255 - f(k * hw) for k in (-.6, 0, .6)], 0); out = .5 * ((255 - f(-hw - .22 * ppm - 1)) + (255 - f(hw + .22 * ppm + 1))); s += np.clip((inn - out) / 255, -.5, .5)
        acc += s.reshape(gx.shape) / 4; n += 1
    if n >= 2:
        acc /= n; pen = acc - .035 * np.hypot(gx, gy); j = np.unravel_index(pen.argmax(), pen.shape); o['pt'] = [round(float(x + gx[j]), 2), round(float(y + gy[j]), 2)]; o['ps'] = round(float(acc[j]), 3); o['pbg'] = round(float(np.percentile(acc, 90)), 3)
    return o
if __name__ == '__main__':
    with ProcessPoolExecutor(12) as ex: R = list(ex.map(one, TL, chunksize=4))
    for t, o in zip(TL, R): t.update(o)
    json.dump(TL, open(S + 'census.json', 'w'), indent=0)
    for t in sorted(TL, key=lambda t: -t['dbh']):
        print(f"{t['i']:6d} {t['x']:6.1f} {t['y']:6.1f} h{t['h']:5.1f} r{t['r']:5.2f} {t['dbh']:4d}cm {t['sp'][:12]:12s} inv{t['flags'] & 1} crown{t['crown']:5d} | lidar foot {str(t.get('lt')):16s} n{t.get('ln', 0):3d} | photos {t['photos']:3d} foot {str(t.get('pt')):16s} s {t.get('ps', 0):.2f} bg {t.get('pbg', 0):.2f}")
