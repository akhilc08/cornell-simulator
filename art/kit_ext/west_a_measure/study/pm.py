"""Photo measuring. pm.py job.json   (runs on the second machine)
job: { photo, points: [[px, py, x, y, z], ...] local metres, f: optional start, k1: fit it?, out: name,
       walls: [[name, x0, y0, x1, y1, z0, z1, ppm], ...]  wall from left end to right end seen from outside -> a straightened picture with a metre grid (u from the left end, z)
       cam: print the --at string for tools/hero }"""
import json, sys, os, math, numpy as np, cv2
from scipy.optimize import least_squares
J = json.load(open(sys.argv[1])); out = os.path.expanduser('~/scratch/west-a'); im = cv2.imread(os.path.expanduser(J['photo'])); H, W = im.shape[:2]; P = np.array(J['points'], float); uv, X = P[:, :2], P[:, 2:5]; w = P[:, 5] if P.shape[1] > 5 else np.ones(len(P)); cx, cy = J.get('pp', [W / 2, H / 2])
def rodr(r): return cv2.Rodrigues(np.asarray(r, float))[0]
def proj(q, X):
    R, C, f, k = rodr(q[:3]), q[3:6], math.exp(q[6]), q[7]; Y = (X - C) @ R.T; z = np.maximum(Y[:, 2], 1e-3); p = Y[:, :2] / z[:, None]; r2 = (p ** 2).sum(1); return p * (1 + k * r2)[:, None] * f + [cx, cy], Y[:, 2]
def res(q, fk): q = q.copy(); q[7] = q[7] if fk else 0; p, z = proj(q, X); return np.r_[((p - uv) * w[:, None]).ravel(), np.where(z < .5, 500., 0), 30 * q[7] if fk else 0]
best = None; F = [J['f']] if J.get('f') else [W * k for k in (.6, .8, 1., 1.25, 1.6, 2.2, 3.2)]
for f in F:
    K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1.]])
    for flag in (cv2.SOLVEPNP_EPNP, cv2.SOLVEPNP_SQPNP):
        try: ok, r, t = cv2.solvePnP(X.astype(np.float64), uv.astype(np.float64), K, None, flags=flag)
        except cv2.error: continue
        if not ok: continue
        C = -rodr(r).T @ t.ravel(); s = least_squares(res, np.r_[r.ravel(), C, math.log(f), 0], args=(bool(J.get('k1')),), loss='soft_l1', f_scale=4., max_nfev=400)
        if best is None or s.cost < best.cost: best = s
q = best.x; p, z = proj(q, X); e = np.linalg.norm(p - uv, axis=1); R, C, f = rodr(q[:3]), q[3:6], math.exp(q[6]); print(f"camera at {C.round(2)} f {f:.0f} px ({f / W:.2f} of width; fov vertical {2 * math.degrees(math.atan(H / 2 / f)):.1f}) k1 {q[7]:.3f}; error median {np.median(e):.1f} px, worst {e.max():.1f}")
for (a, b), (x, y, zz), ee, pp in zip(uv, X, e, p): print(f'   {a:.0f},{b:.0f}  ({x:.2f} {y:.2f} {zz:.2f})  off {ee:.1f} px  -> {pp[0]:.0f},{pp[1]:.0f}')
fw = R[2]; T = C + fw * 30; roll = math.degrees(math.atan2(R[0][2], -R[1][2])) if abs(R[1][2]) > 1e-6 else 0; print(f"--at {C[0]:.2f},{C[1]:.2f},{C[2]:.2f},{T[0]:.2f},{T[1]:.2f},{T[2]:.2f},{2 * math.degrees(math.atan(H / 2 / f)):.2f}   roll {roll:.2f} deg, size {W}x{H}")
np.savez(f"{out}/cam_{J['out']}.npz", q=q, cx=cx, cy=cy, W=W, H=H)
for n, x0, y0, x1, y1, z0, z1, ppm in J.get('walls', []):
    L = math.hypot(x1 - x0, y1 - y0); nx, ny = int(L * ppm), int((z1 - z0) * ppm); U, V = np.meshgrid((np.arange(nx) + .5) / ppm, z1 - (np.arange(ny) + .5) / ppm); d = np.array([(x1 - x0) / L, (y1 - y0) / L]); Q = np.stack([x0 + d[0] * U, y0 + d[1] * U, V], -1).reshape(-1, 3); p, zz = proj(q, Q); m = p.reshape(ny, nx, 2).astype('f4'); m[zz.reshape(ny, nx) < .5] = -1
    a = cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderValue=(60, 60, 60))
    for g in np.arange(math.ceil(0), L + 1e-6, 1): x = int(g * ppm); big = round(g) % 5 == 0; cv2.line(a, (x, 0), (x, ny), (0, 255, 255) if big else (190, 190, 190), 1, cv2.LINE_AA) if big else [cv2.line(a, (x, y), (x, y + 3), (255, 255, 255), 1) for y in range(0, ny, 14)]; cv2.putText(a, f'{g:.0f}', (x + 2, 11), 0, .38, (0, 255, 255), 1, cv2.LINE_AA)
    for g in np.arange(math.ceil(z0), z1 + 1e-6, 1): y = int((z1 - g) * ppm); big = round(g) % 5 == 0; cv2.line(a, (0, y), (nx, y), (0, 255, 255), 1, cv2.LINE_AA) if big else [cv2.line(a, (x, y), (x + 3, y), (255, 255, 255), 1) for x in range(0, nx, 14)]; cv2.putText(a, f'{g:.0f}', (2, y - 2), 0, .38, (0, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(f"{out}/pm_{J['out']}_{n}.jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(f"pm_{J['out']}_{n}.jpg", a.shape)
