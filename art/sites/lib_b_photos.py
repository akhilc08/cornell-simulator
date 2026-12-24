"""Find the 2010 Arts Quad photographs that show a piece of ground best, and cut that piece out. Runs on the darkroom only; for looking, never for shipping.
  lib_b_photos.py <out.jpg> x y [--r 2.5] [--n 12] [--z dz] [--cols 4] [--w 640]     a point in campus metres, radius of the cut in metres
Each cut is labelled with the photo number, how many pixels a metre has there, the distance and where the camera stood."""
import sys, os, argparse, numpy as np, cv2
sys.path.insert(0, os.path.expanduser('~/far-above/photo'))
from bundle import load, names, Q
from align_lidar import swap, DTM
p = argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('x', type=float); p.add_argument('y', type=float); p.add_argument('--r', type=float, default=2.5); p.add_argument('--n', type=int, default=12); p.add_argument('--z', type=float, default=0.); p.add_argument('--cols', type=int, default=4); p.add_argument('--w', type=int, default=640); p.add_argument('--far', type=float, default=45); p.add_argument('--only'); p.add_argument('--full', action='store_true'); a = p.parse_args()
d = load('iba'); w = np.load(f'{Q}/world_iba.npz'); s, R, t = float(w['s']), w['R'], w['t']; C = s * swap(d['C']) @ R.T + t; N = names(); have = set(os.listdir(f'{Q}/img')); dtm = DTM(); z = float(dtm([a.x], [a.y])[0]) + a.z
def back(X): return (np.asarray(X, float) - t) @ R / s
def unswap(X): return np.stack([X[..., 0], X[..., 2], -X[..., 1]], -1)
G = unswap(back(np.array([[a.x, a.y, z]])))[0]; V = np.einsum('nij,j->ni', d['R'], G) + d['t']; ok = d['ok'] & (V[:, 2] < 0); q = -V[:, :2] / np.minimum(V[:, 2:], -1e-6); r2 = (q ** 2).sum(1); m = (1 + d['k1'] * r2 + d['k2'] * r2 ** 2); q = q * (d['f'] * m)[:, None]; D = np.linalg.norm(C - [a.x, a.y, z], axis=1); rows = []
only = {int(v) for v in a.only.split(',')} if a.only else None
for i in np.nonzero(ok & (D < a.far) & (r2 < 1.2))[0]:
    if N[i] not in have or (only and i not in only): continue
    f = d['f'][i]; W = 3200
    if abs(q[i, 0]) > .95 * f * .75 or abs(q[i, 1]) > .95 * f * .75: continue
    rows.append((f / D[i] * max(.12, (C[i, 2] - z) / D[i]) ** .5, i))
rows.sort(reverse=True); out = []; used = []
for sc, i in rows:
    if len(out) >= a.n: break
    if any(np.linalg.norm(C[i] - C[j]) < .8 for j in used) and not only: continue
    im = cv2.imread(f'{Q}/img/{N[i]}')
    if im is None: continue
    H, W = im.shape[:2]; px, py = W / 2 + q[i, 0], H / 2 - q[i, 1]; k = a.r * d['f'][i] / D[i]
    if not (0 < px < W and 0 < py < H): continue
    used.append(i); el = max(.2, (C[i, 2] - z) / D[i]); hx, hy = k, max(k * .55, k * el)
    if a.full: c = im
    else: c = im[max(0, int(py - hy)):int(py + hy), max(0, int(px - hx)):int(px + hx)]
    if min(c.shape[:2]) < 20: continue
    c = cv2.resize(c, (a.w, int(a.w * c.shape[0] / c.shape[1])), interpolation=cv2.INTER_AREA if c.shape[1] > a.w else cv2.INTER_CUBIC); c = c[:int(a.w * .8)]; v = C[i] - [a.x, a.y, z]; az = (90 - np.degrees(np.arctan2(v[1], v[0]))) % 360
    cv2.putText(c, f'{i} {d["f"][i] / D[i]:.0f}px/m {D[i]:.1f}m from {["N", "NE", "E", "SE", "S", "SW", "W", "NW"][int(((az + 22.5) % 360) // 45)]} ({C[i, 0]:.0f},{C[i, 1]:.0f})', (6, 16), 0, .5, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(c, f'{i} {d["f"][i] / D[i]:.0f}px/m {D[i]:.1f}m from {["N", "NE", "E", "SE", "S", "SW", "W", "NW"][int(((az + 22.5) % 360) // 45)]} ({C[i, 0]:.0f},{C[i, 1]:.0f})', (6, 16), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); out.append(c)
if not out: sys.exit('no photograph shows it')
h = max(c.shape[0] for c in out); out = [cv2.copyMakeBorder(c, 0, h - c.shape[0] + 6, 0, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for c in out]; n = a.cols; out += [np.full_like(out[0], 255)] * (-len(out) % n); cv2.imwrite(a.out, np.vstack([np.hstack(out[k:k + n]) for k in range(0, len(out), n)]), [1, 88]); print(len(rows), 'photographs see it; shown', len(used))
