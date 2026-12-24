"""Draw a skeleton over the photographs of its tree. usage: overlay.py <id> <skeleton.npz> <photo,photo,..> [min weight] [width]"""
import numpy as np, os, sys, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from views import Views
OUT = os.path.expanduser('~/scratch/quadtrees/ev'); name = sys.argv[1]; z = np.load(sys.argv[2]); wmin = float(sys.argv[4]) if len(sys.argv) > 4 else 6; P, par, w = z['P'], z['par'], z['w']; V = Views(); T, z0, h, r = z['T'], float(z['z0']), float(z['h']), float(z['r'])
for i in map(int, sys.argv[3].split(',')):
    im = V.image(i); H, W = im.shape[:2]; uv, dep = V.project(i, P); v = T - V.C[i][:2]; v /= np.linalg.norm(v); sd = np.array([-v[1], v[0]]); g, _ = V.project(i, np.array([[*(T + sd * a * r * 1.1), z0 + b] for a in (-1, 1) for b in (-1., h * 1.04)])); a = np.clip(g.min(0), 0, [W, H]).astype(int); b = np.clip(g.max(0), 0, [W, H]).astype(int); k = 1500 / max(b - a); c = cv2.resize(im[a[1]:b[1], a[0]:b[0]], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); o = c.copy(); uv = (uv - a) * k
    for q in np.nonzero((par >= 0) & (w >= wmin) & (dep > 1))[0]:
        p = par[q]; t = min(1, np.log2(w[q] / wmin + 1) / 6); cv2.line(o, tuple(int(x) for x in uv[q]), tuple(int(x) for x in uv[p]), (int(255 * (1 - t)), 255 if t < .5 else int(510 * (1 - t)), int(255 * t)), 1 + int(3 * t), cv2.LINE_AA)
    cv2.imwrite(f'{OUT}/{name}_over_{i}.jpg', np.hstack([c, o]) if c.shape[1] < 1000 else np.vstack([o]), [1, 88]); print(i, o.shape)
