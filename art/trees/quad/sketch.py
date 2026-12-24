"""The bare skeleton drawn from the camera of a photograph, beside it. usage: sketch.py <id> <photo,photo..> [width]"""
import numpy as np, os, sys, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from views import Views
SK = os.path.expanduser('~/scratch/quadtrees/sk'); name = sys.argv[1]; z = np.load(f'{SK}/{name}.npz'); P, par, rad, foot, h, r = z['P'].astype(float) + z['foot'], z['par'], z['rad'], z['foot'], float(z['h']), float(z['r']); V = Views(); WD = int(sys.argv[3]) if len(sys.argv) > 3 else 1400
for i in map(int, sys.argv[2].split(',')):
    im = V.image(i); H, W = im.shape[:2]; v = foot[:2] - V.C[i][:2]; v /= np.linalg.norm(v); sd = np.array([-v[1], v[0]]); g, _ = V.project(i, np.array([[*(foot[:2] + sd * a * r * 1.15), foot[2] + b] for a in (-1, 1) for b in (-1., h * 1.06)])); a = np.clip(g.min(0), 0, [W, H]).astype(int); b = np.clip(g.max(0), 0, [W, H]).astype(int); k = WD / max(b - a); c = cv2.resize(im[a[1]:b[1], a[0]:b[0]], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    SS = 2; uv, dep = V.project(i, P); uv = (uv - a) * k * SS; px = V.f(i) * k * SS / np.maximum(dep, 1); o = np.full((c.shape[0] * SS, c.shape[1] * SS, 3), 235, np.uint8); o[:] = (250, 215, 170); hz = V.project(i, np.r_[foot, 0][None, :3])[0][0]; yy = int((hz[1] - a[1]) * k * SS); o[max(0, yy - 40):] = (245, 240, 238)
    q = np.nonzero(par >= 0)[0]; q = q[np.argsort(-dep[q])]; sh = 6
    for j in q:
        p = par[j]; t = 2 * rad[j] * px[j]; A = uv[p]; B = uv[j]
        if t < 1.0: # thinner than a pixel: lighter
            al = max(t, .12); x0, y0 = (A * 1).astype(int); x1, y1 = (B * 1).astype(int); m = o[np.clip((y0 + y1) // 2, 0, o.shape[0] - 1), np.clip((x0 + x1) // 2, 0, o.shape[1] - 1)].astype(float); col = m * (1 - al) + np.array([60, 66, 76]) * al
            cv2.line(o, tuple(int(x * 64) for x in A), tuple(int(x * 64) for x in B), tuple(int(x) for x in col), 1, cv2.LINE_AA, sh)
        else:
            d = B - A; n = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6); ra = rad[p] * px[p] if rad[p] < rad[j] * 1.4 else t / 2; rb = t / 2; col = (52, 58, 66) if t < 6 else (58, 66, 76); quad = np.array([A + n * ra, A - n * ra, B - n * rb, B + n * rb]); cv2.fillConvexPoly(o, (quad * 64).astype(np.int32), col, cv2.LINE_AA, sh); cv2.circle(o, tuple(int(x * 64) for x in B), max(1, int(rb * 64)), col, -1, cv2.LINE_AA, sh)
    o = cv2.resize(o, c.shape[1::-1], interpolation=cv2.INTER_AREA)
    for g_, t in ((c, 'REAL PHOTO'), (o, 'OUR SKELETON')): cv2.rectangle(g_, (8, 8), (250, 46), (20, 20, 20), -1); cv2.putText(g_, t, (18, 36), 0, .85, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.imwrite(f'{SK}/{name}_sketch_{i}.jpg', np.hstack([c, o]), [1, 88]); print(i, c.shape)
