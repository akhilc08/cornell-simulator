"""Surface directions and outline of a statue read from its photographs by human surface models (Microsoft DAViD, MIT). Darkroom:
   ./py normals.py white      -> ~/scratch/bronze/<which>/n_<photo>.npz: N (camera frame: x right, y up, z towards the camera), fg
Windows have a fixed size on the statue (1.5, .85, .5 m), so folds, hands and faces are read at the scale the models know. Measuring only."""
import sys, os, glob, numpy as np, cv2, onnxruntime as ort
B = os.path.expanduser('~/scratch/bronze'); w = sys.argv[1]; D = os.path.expanduser(f'~/scratch/monuments/{w}/dense/images'); O = f'{B}/{w}'; os.makedirs(O, exist_ok=True); av = sys.argv; sys.argv = ['x', w, 'a', 'b']; import fit; sys.argv = av
E = ['CUDAExecutionProvider', 'CPUExecutionProvider']; so = ort.SessionOptions(); so.log_severity_level = 3; sn, sf = [ort.InferenceSession(f'{B}/dl/{m}-model-vitl16_384.onnx', so, providers=E) for m in ('normal', 'foreground-segmentation')]
BOX = dict(white=((-1.1, 1.0), (-.85, .85), (.12, 2.2)), ezra=((-1.0, 1.0), (-.95, .95), (.05, 3.0)))[w]; HEAD = dict(white=(.22, .12, 1.88), ezra=fit.CF_ALL['ezra'].get('head', (0, 0, 2.7)))[w]
def run(s, c):
    """Square window -> model -> same size."""
    m = c.shape[0]; q = cv2.resize(c, (512, 512), interpolation=cv2.INTER_AREA if m > 512 else cv2.INTER_CUBIC); o = np.squeeze(s.run(None, {s.get_inputs()[0].name: np.clip(q, 0, 255).astype('f4').transpose(2, 0, 1)[None] / 255})[0]); o = o.transpose(1, 2, 0) if o.ndim == 3 else o; return cv2.resize(o, (m, m), interpolation=cv2.INTER_AREA if m < 512 else cv2.INTER_CUBIC)
def tone(c): v = c.max(2)[c.shape[0] // 5:-c.shape[0] // 5, c.shape[1] // 5:-c.shape[1] // 5].mean() / 255; return np.clip(255 * (c / 255.) ** np.clip(np.log(.5) / np.log(np.clip(v, .05, .95)), .45, 1.5), 0, 255)
def guided(I, p, r, e): b = lambda a: cv2.blur(a, (2 * r + 1, 2 * r + 1)); mi, mp = b(I), b(p); a = (b(I * p) - mi * mp) / (b(I * I) - mi * mi + e); return np.clip(b(a) * I + b(mp - a * mi), 0, 1)
if __name__ == '__main__':
    V = fit.cams(w); sh = {}
    for f in sorted(glob.glob(f'{D}/*.jpg')):
        n = os.path.basename(f)[:4]
        if n not in V: continue
        im = cv2.imread(f); h, w_ = im.shape[:2]; R, t, _, _, fx, fy, cx, cy = V[n]; P = np.array([(x, y, z) for x in BOX[0] for y in BOX[1] for z in BOX[2]]) @ R.T + t; u, v = P[:, 0] / P[:, 2] * fx + cx, P[:, 1] / P[:, 2] * fy + cy; hd = R @ np.array(HEAD) + t; hu, hv = hd[0] / hd[2] * fx + cx, hd[1] / hd[2] * fy + cy; pm = fx / hd[2]; pad = int(1.2 * pm) + 8; I = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_REPLICATE); S, W = np.zeros((*I.shape[:2], 3), 'f4'), np.full((*I.shape[:2], 1), 1e-6, 'f4'); x0, x1, y0, y1 = max(u.min(), 0), min(u.max(), w_), max(v.min(), 0), min(v.max(), h)
        def add(cu, cv_, size, k):
            """A window is a picture of its own camera, turned towards the window's middle, so that the model's idea of 'towards me' is right."""
            s = max(int(size * pm), 48); d = np.array([(cu - cx) / fx, (cv_ - cy) / fy, 1.]); zf = 1 / np.linalg.norm(d); d *= zf; rx = np.cross([0, 1., 0], d); rx /= np.linalg.norm(rx); Q = np.stack([rx, np.cross(d, rx), d]); f2 = fx / zf; Kv = np.array([[f2, 0, s / 2 - .5], [0, f2, s / 2 - .5], [0, 0, 1]]); Kc = np.array([[fx, 0, cx - .5], [0, fy, cy - .5], [0, 0, 1]]); H = Kv @ Q @ np.linalg.inv(Kc)
            c = cv2.warpPerspective(im, H, (s, s), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); o = run(sn, tone(c)); o /= np.maximum(np.linalg.norm(o, axis=2, keepdims=True), 1e-5); o = (o * [1, -1, -1]) @ Q * [1, -1, -1]; q = np.linspace(-1, 1, s); q = np.clip(1.02 - abs(q), 0, .45) / .45; q = (q[:, None] * q[None]) * k; o = np.dstack([o * q[..., None], q]).astype('f4')
            u = np.linalg.inv(H) @ np.array([[0, s, 0, s], [0, 0, s, s], [1, 1, 1, 1.]]); u = u[:2] / u[2]; xa, xb = max(int(u[0].min()) - 1, 0), min(int(u[0].max()) + 2, w_); ya, yb = max(int(u[1].min()) - 1, 0), min(int(u[1].max()) + 2, h)
            if xb <= xa or yb <= ya: return
            T = np.array([[1, 0, -xa], [0, 1, -ya], [0, 0, 1.]]); o = cv2.warpPerspective(o, T @ np.linalg.inv(H), (xb - xa, yb - ya), flags=cv2.INTER_LINEAR); S[ya + pad:yb + pad, xa + pad:xb + pad] += o[..., :3]; W[ya + pad:yb + pad, xa + pad:xb + pad] += o[..., 3:]
        for size, k in ((1.5, .7), (.85, 1.), (.5, 1.)):
            st = size * pm * .48
            for cv_ in np.linspace(y0 + st * .8, y1 - st * .8, max(1, int(np.ceil((y1 - y0 - 1.6 * st) / st)) + 1)):
                for cu in np.linspace(x0 + st * .8, x1 - st * .8, max(1, int(np.ceil((x1 - x0 - 1.6 * st) / st)) + 1)): add(cu, cv_, size, k)
        for size, k in ((.62, 5.), (.75, 5.), (.52, 4.)): add(hu, hv, size, k)                                                     # the head, whole in its window
        N = (S / W)[pad:pad + h, pad:pad + w_]; M = np.zeros((h, w_), 'f4')
        def seg(cu, cv_, size): s = int(size * pm); a, b = int(cv_ - s / 2) + pad, int(cu - s / 2) + pad; J = cv2.copyMakeBorder(I, s, s, s, s, cv2.BORDER_REPLICATE); q = np.zeros(J.shape[:2], 'f4'); q[a + s:a + 2 * s, b + s:b + 2 * s] = run(sf, tone(J[a + s:a + 2 * s, b + s:b + 2 * s])); return q[s + pad:s + pad + h, s + pad:s + pad + w_], (a - pad, b - pad, s)
        M, _ = seg((u.min() + u.max()) / 2, (v.min() + v.max()) / 2, max(v.max() - v.min(), u.max() - u.min()) * 1.12 / pm); m2, (a, b, s) = seg(hu, hv + .22 * pm, 1.15); q = np.zeros((h, w_), 'f4'); yy, xx = np.mgrid[:h, :w_]; q = np.clip(1.5 - abs(xx - b - s / 2) / (s / 2) * 1.6, 0, 1) * np.clip(1.5 - abs(yy - a - s / 2) / (s / 2) * 1.6, 0, 1) * (M.max() > 0); M = M * (1 - q) + m2 * q; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype('f4') / 255; M = guided(g, M.astype('f4'), max(2, int(pm * .012)), 4e-4)
        np.savez_compressed(f'{O}/n_{n}.npz', N=N.astype('f2'), fg=M.astype('f2')); print(n, im.shape, 'px/m', round(pm), flush=True)
