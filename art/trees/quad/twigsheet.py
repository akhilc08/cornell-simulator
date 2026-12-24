"""Bare sprays of fine twigs for the winter crowns: twigs_alt (oak, elm, linden ...: shoots in turn) and twigs_opp (maple, ash, buckeye: in pairs). 1024 x 1024, 8 cells side by side in two rows of four,
each 0.40 m wide and 0.80 m long, the main shoot enters at the bottom middle and leaves at the top. Drawn here from scratch. rg = roundness across and along, b = buds and age, a = coverage (plain average in the mips, it is blended).
usage: twigsheet.py      writes PNG mips to ~/scratch/quadtrees/tex"""
import numpy as np, cv2, os, json
OUT = os.path.expanduser('~/scratch/quadtrees/tex/'); os.makedirs(OUT, exist_ok=True); W, H, SS = 256, 512, 4; PX = .80 / H          # metres per pixel
def shoots(rng, opp, dense):
    """list of (points, radius at start and end)"""
    L = []
    def go(p, a, l, r, lv):
        n = max(3, int(l / .028)); P = [p]; d = a; bud = []
        for k in range(n):
            d += rng.normal(0, .075) + (.09 * (1 if k % 2 else -1) if not opp else 0) + .05 * np.sin(-d) * (lv > 0); q_ = p + np.array([np.sin(d), np.cos(d)]) * l / n
            if abs(q_[0]) > .186 or q_[1] > .785: break          # nothing is cut off at the edge of its cell
            p = q_; P.append(p); bud.append(d)
        n = len(P) - 1
        if n < 1: return
        L.append((np.array(P), r, r * .52)); sg = 1 if rng.uniform() < .5 else -1
        if lv < 3:
            m = n * dense * (1. if lv else 1.15); t = np.sort(rng.uniform(.10, .97, int(m))) ** .85
            for q in t:
                k = min(n - 1, int(q * n)); sg = -sg; b = P[k] + (P[k + 1] - P[k]) * (q * n - k)
                for s in ((1, -1) if opp and rng.uniform() < .8 else (sg,)):
                    ll = l * rng.uniform(.16, .50) * (1.05 - .55 * abs(q - .45)) * (.8 if lv else 1); go(b, bud[k] + s * np.radians(rng.uniform(28, 58)), max(ll, .025), r * .66, lv + 1) if ll > .018 else None
    go(np.array([0., 0.]), rng.normal(0, .10), .74, .0021, 0); return L
def cell(rng, opp, dense):
    w, h = W * SS, H * SS; a = np.zeros((h, w), np.float32); nx = np.zeros((h, w), np.float32); b = np.zeros((h, w), np.float32); f = 1 / PX * SS; tot = 0
    for P, r0, r1 in shoots(rng, opp, dense):
        X = np.c_[w / 2 + P[:, 0] * f, P[:, 1] * f + 2]; rr = np.linspace(r0, r1, len(X)) * f
        for k in range(len(X) - 1):
            d = X[k + 1] - X[k]; l = np.hypot(*d); n = np.array([-d[1], d[0]]) / max(l, 1e-6); tot += l / f * (rr[k] + rr[k + 1]) / f
            for lo, hi, v in ((-1, -.35, .12), (-.35, .35, .5), (.35, 1, .88)):
                q = np.array([X[k] + n * rr[k] * lo, X[k] + n * rr[k] * hi, X[k + 1] + n * rr[k + 1] * hi, X[k + 1] + n * rr[k + 1] * lo]); q = (q * 16).astype(np.int32); cv2.fillConvexPoly(a, q, 1., cv2.LINE_8, 4); cv2.fillConvexPoly(nx, q, v if n[0] > 0 else 1 - v, cv2.LINE_8, 4)
            cv2.circle(a, tuple(X[k + 1].astype(int)), max(1, int(rr[k + 1])), 1., -1)
        e = X[-1]; cv2.ellipse(a, (int(e[0]), int(e[1])), (max(2, int(rr[-1] * 1.7)), max(3, int(rr[-1] * 2.6))), 0, 0, 360, 1., -1); cv2.ellipse(b, (int(e[0]), int(e[1])), (max(2, int(rr[-1] * 1.7)), max(3, int(rr[-1] * 2.6))), 0, 0, 360, 1., -1)
    edge = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1]) / (14 * SS), 1)[None]; a *= edge > .05
    B = lambda x: x.reshape(H, SS, W, SS).mean((1, 3)); al = B(a); m = np.maximum(al, 1e-4); nm = np.where(al > .003, B(np.where(a > 0, nx, 0)) / m, .5); return np.dstack([nm, np.full_like(nm, .5), B(np.where(a > 0, b, 0)) / m, al]), float((al).sum() * PX * PX)
for name, opp in (('alt', False), ('opp', True)):
    rng = np.random.default_rng(11 if opp else 7); T = np.zeros((1024, 1024, 4), np.float32); ar = []
    for k in range(8): c, s = cell(rng, opp, .62 if opp else .74); T[(k // 4) * H:(k // 4 + 1) * H, (k % 4) * W:(k % 4 + 1) * W] = c; ar.append(s)
    lv = 0; x = T; print(name, 'twig area per spray m2', np.mean(ar).round(4), 'cover %.3f' % T[..., 3].mean())
    json.dump(dict(area=round(float(np.mean(ar)), 5), w=.40, l=.80), open(f'{OUT}twigs_{name}.json', 'w'))
    while True:
        cv2.imwrite(f'{OUT}twigs_{name}_b.{lv}.png', np.clip(x[..., [2, 1, 0, 3]] * 255, 0, 255).round().astype(np.uint8)); n = x.shape[0] // 2; lv += 1
        if n < 1: break
        w = np.maximum(x[..., 3:], 1e-3); q = lambda z: z.reshape(n, 2, n, 2, -1).mean((1, 3)); x = np.dstack([q(x[..., :3] * w) / q(w), q(x[..., 3:])])
    v = T[::-1]; cv2.imwrite(f'{OUT}view_twigs_{name}.jpg', (255 - 215 * v[..., 3]).astype(np.uint8))
