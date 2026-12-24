"""Contact sheet: every tree beside the photograph that shows it best, both from the same camera. usage: contact.py <out.jpg> [--cols 3] [--h 420] <id>...
Left half the photograph (looking only, never shipped), right half our skeleton."""
import numpy as np, os, sys, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from views import Views; from quad import trees, S
from concurrent.futures import ProcessPoolExecutor
a = sys.argv[1:]; out = a.pop(0); cols = 3; HH = 420; ids = []
while a:
    x = a.pop(0)
    if x == '--cols': cols = int(a.pop(0))
    elif x == '--h': HH = int(a.pop(0))
    else: ids.append(x)
V = Views(); T = {t['id']: t for t in trees()}
def draw(i, P, par, rad, box, k, shape):
    SS = 2; o = np.full((shape[0] * SS, shape[1] * SS, 3), 235, np.uint8); o[:] = (250, 222, 185); uv, dep = V.project(i, P); uv = (uv - box) * k * SS; px = V.f(i) * k * SS / np.maximum(dep, 1); q = np.nonzero(par >= 0)[0]; q = q[np.argsort(-dep[q])]; t = 2 * rad[q] * px[q]; sh = 6; A = uv[par[q]]; B = uv[q]; ink = np.array([54., 60, 70])
    for j in range(len(q)):
        x, y = A[j], B[j]
        if not (-50 < x[0] < o.shape[1] + 50 and -50 < x[1] < o.shape[0] + 50): continue
        if t[j] < 1.2:
            al = max(t[j] / 1.2, .16); m = o[int(np.clip(y[1], 0, o.shape[0] - 1)), int(np.clip(y[0], 0, o.shape[1] - 1))].astype(float); cv2.line(o, tuple(int(v * 64) for v in x), tuple(int(v * 64) for v in y), tuple(int(v) for v in m * (1 - al) + ink * al), 1, cv2.LINE_AA, sh)
        else: cv2.line(o, tuple(int(v * 64) for v in x), tuple(int(v * 64) for v in y), tuple(int(v) for v in ink), max(1, int(round(t[j]))), cv2.LINE_AA, sh)
    return cv2.resize(o, shape[::-1], interpolation=cv2.INTER_AREA)
def one(n):
    t = T[n]; f = f'{S}sk/{n}.npz'; blank = np.full((HH, int(HH * 1.5), 3), 60, np.uint8)
    if not os.path.exists(f): return blank
    z = np.load(f, allow_pickle=True); P = z['P'].astype(float) + z['foot']; see = V.see(t['fx'], t['fy'], t['z'], t['h'], t['r'], reach=90, need=.7)
    if not see: see = V.see(t['fx'], t['fy'], t['z'], t['h'], t['r'], reach=110, need=.35)
    if not see: return blank
    i = max(see, key=lambda a: min(V.f(a[0]) / a[1], 45) * a[2] ** 2)[0]; im = V.image(i); H, W = im.shape[:2]; r = max(t['r'] * 1.2, t['h'] * .42); v = z['foot'][:2] - V.C[i][:2]; v /= np.linalg.norm(v); sd = np.array([-v[1], v[0]]); g, _ = V.project(i, np.array([[*(z['foot'][:2] + sd * q * r), z['foot'][2] + b] for q in (-1, 1) for b in (-1., t['h'] * 1.05)])); lo = np.floor(g.min(0)).astype(int); hi = np.ceil(g.max(0)).astype(int); M = 400; big = cv2.copyMakeBorder(im, M, M, M, M, cv2.BORDER_CONSTANT, value=(60, 60, 60)); c = big[max(0, lo[1] + M):hi[1] + M, max(0, lo[0] + M):hi[0] + M]; k = HH / max(c.shape[0], 1); c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); o = draw(i, P, z['par'], z['rad'], lo, k, c.shape[:2]); s = np.hstack([c, o]); w = int(HH * 1.75); s = s[:, :w] if s.shape[1] > w else np.pad(s, ((0, 0), (0, w - s.shape[1]), (0, 0)), constant_values=60)
    for q, (tx, y) in enumerate(((f"{n} {t['kind']} {t['dbh']}cm h{t['h']} b{t['base']:.1f}", 18), (f"#{i} {V.session(i)}", HH - 8))): cv2.putText(s, tx, (6, y), 0, .48, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(s, tx, (6, y), 0, .48, (255, 255, 255), 1, cv2.LINE_AA)
    return s
if __name__ == '__main__':
    with ProcessPoolExecutor(10) as ex: R = list(ex.map(one, ids))
    w = max(r.shape[1] for r in R); R = [np.pad(r, ((0, 6), (0, w - r.shape[1] + 6), (0, 0))) for r in R]
    while len(R) % cols: R.append(np.zeros_like(R[0]))
    cv2.imwrite(out, np.vstack([np.hstack(R[i:i + cols]) for i in range(0, len(R), cols)]), [1, 87]); print(out, len(ids), 'trees')
