"""Winter twig ends: 8 little branch systems (4 alternate, 4 opposite) with buds, drawn as lines. twig_a: normal xy, bud, coverage. 1024 x 512, one column of 128 px each, stalk at v = 0.
A sprig is drawn on a ribbon that turns to the camera, half as wide as it is long."""
import os, numpy as np, cv2
OUT = os.path.expanduser('~/scratch/trees/tex/'); W, H, S = 128, 512, 4; rng = np.random.default_rng(5); im = np.zeros((H * S, W * 8 * S, 4), np.float32)
def line(col, p, q, r0, r1, bud=0.):
    """p, q in cell units: x -0.25..0.25, y 0..1 (one unit = length of the sprig)"""
    k = H * S; a = np.array([(p[0] + .125) * k + col * W * S, p[1] * k]); b = np.array([(q[0] + .125) * k + col * W * S, q[1] * k]); r0 *= k; r1 *= k; m = max(r0, r1) + 2; x0, x1 = int(max(min(a[0], b[0]) - m, col * W * S + 6)), int(min(max(a[0], b[0]) + m, (col + 1) * W * S - 6)); y0, y1 = int(max(min(a[1], b[1]) - m, 0)), int(min(max(a[1], b[1]) + m, H * S - 6))
    if x1 <= x0 or y1 <= y0: return
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = b - a; l = max(np.hypot(*d), 1e-3); t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / l ** 2, 0, 1); nx, ny = X - a[0] - t * d[0], Y - a[1] - t * d[1]; dist = np.hypot(nx, ny); r = r0 + (r1 - r0) * t; g = dist < r; c = im[y0:y1, x0:x1]; c[g] = np.stack([nx / r * .5 + .5, ny / r * .5 + .5, np.full_like(nx, bud), np.ones_like(nx)], -1)[g]
def shoot(col, p, a, L, r, opp, depth):
    n = max(3, int(L / .055)); p = np.array(p, float); sg = rng.choice([-1, 1]); q = p
    for i in range(n):
        a += rng.normal(0, .06) + (0 if opp else sg * .10 * (1 if i % 2 else -1)); a += -a * .03; q = p + np.array([np.sin(a), np.cos(a)]) * L / n; f = 1 - .55 * i / n; line(col, p, q, r * f, r * (1 - .55 * (i + 1) / n)); p = q
        if i < n - 1:
            for s in ((-1, 1) if opp else ((-1) ** i * sg,)):
                if depth and rng.uniform() < (.62 if opp else .80): l = L * rng.uniform(.16, .42) * (1.1 - i / n); shoot(col, p, a + s * rng.uniform(.6, .95), l, r * .62, opp, depth - 1) if l > .05 else None
                e = p + np.array([np.sin(a + s * .55), np.cos(a + s * .55)]) * r * 3.4; line(col, p, e, r * 1.25, r * .5, 1.)
    line(col, p, p + np.array([np.sin(a), np.cos(a)]) * r * 5, r * 1.5, r * .5, 1.)
for c in range(8): shoot(c, (0, 0), rng.normal(0, .05), .93, .0050, c > 3, 2)
im = im[::1]; x = im.reshape(H, S, W * 8, S, 4); a = x[..., 3:].sum((1, 3)); y = np.dstack([x[..., :3].__mul__(x[..., 3:]).sum((1, 3)) / np.maximum(a, 1e-6), a / S ** 2]); k = 0; print('area of a sprig / length^2:', [round(float(y[:, i * W:(i + 1) * W, 3].sum() / H ** 2), 4) for i in range(8)])
while True:
    z = y.copy(); m = z[..., 3] < .004; z[m, :3] = [.5, .5, 0]; cv2.imwrite(f'{OUT}twig_b.{k}.png', (np.clip(z[..., [2, 1, 0, 3]], 0, 1) * 255).round().astype(np.uint8)); k += 1
    if min(y.shape[:2]) < 2: break
    h, w = y.shape[0] // 2, y.shape[1] // 2; q = np.maximum(y[..., 3:], 1e-5); c = (y[..., :3] * q).reshape(h, 2, w, 2, 3).sum((1, 3)) / q.reshape(h, 2, w, 2, 1).sum((1, 3)); y = np.dstack([c, y[..., 3].reshape(h, 2, w, 2).mean((1, 3))])
