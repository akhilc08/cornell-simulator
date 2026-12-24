"""Bark sheets from CC0 scans (ambientCG, Poly Haven). bark_<kind>_a: albedo + height, bark_<kind>_b: normal xy, roughness, occlusion. 1024 x 1024.
usage: bark.py [kind...]"""
import sys, os, cv2, numpy as np
CC = os.path.expanduser('~/scratch/trees/cc0/'); OUT = os.path.expanduser('~/scratch/trees/tex/'); os.makedirs(OUT, exist_ok=True); N = 1024
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
# kind: scan, mean albedo, how much of the scan's own hue to keep, contrast, normal strength, roughness
B = dict(
    oak=('Bark001', (.135, .125, .108), .5, 1.0, 1.1, .92), maple=('Bark014', (.150, .132, .112), .30, .9, 1.15, .93), redmaple=('Bark007', (.165, .155, .138), .35, .8, 1., .9), elm=('Bark002', (.125, .110, .090), .5, 1., 1.2, .93),
    plane=('Bark009', (.36, .335, .245), .9, 1.0, .8, .8), apple=('Bark006', (.130, .118, .102), .35, .8, 1., .9), locust=('bark_willow_02', (.125, .108, .088), .5, .9, 1.1, .9), spruce=('bark_platanus', (.115, .088, .068), .6, .9, 1.1, .92),
    hemlock=('Bark014', (.105, .080, .064), .5, .8, 1.1, .93), whitepine=('Bark004', (.120, .102, .088), .6, .9, 1.1, .93), blackpine=('pine_bark', (.165, .118, .088), .6, .9, 1.1, .92), ridge=('Bark012', (.130, .118, .100), .35, .8, 1., .93),
    cherry=('sakura_bark', (.105, .070, .056), .6, 1., .9, .6), smooth=('Bark010', (.215, .205, .185), .25, .8, .7, .82), cedar=('chinese_cedar_bark', (.125, .088, .062), .7, .9, 1., .93), ginkgo=('tree_bark_03', (.150, .138, .115), .2, .7, 1., .93))
def load(d, n, g=False):
    for e in ('jpg', 'png'):
        if os.path.exists(f'{d}{n}.{e}'):
            im = cv2.imread(f'{d}{n}.{e}', cv2.IMREAD_UNCHANGED); im = im.astype(np.float32) / (65535. if im.dtype == np.uint16 else 255.); im = im[..., 0] if g and im.ndim > 2 else im; return cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA)
def wrapblur(x, s): p = int(s * 3); y = np.pad(x, ((p, p), (p, p)) + ((0, 0),) * (x.ndim - 2), 'wrap'); return cv2.GaussianBlur(y, (0, 0), s)[p:-p, p:-p]
def mips(name, x, enc):
    k = 0
    while True:
        y = enc(x); cv2.imwrite(f'{OUT}{name}.{k}.png', (np.clip(y[..., [2, 1, 0, 3]], 0, 1) * 255).round().astype(np.uint8)); n = x.shape[0] // 2; k += 1
        if n < 1: return
        x = x.reshape(n, 2, n, 2, -1).mean((1, 3))
def make(k):
    s, target, hue, con, ns, ro = B[k]; d = f'{CC}{s}/'; c = lin(load(d, 'color')[..., 2::-1]); n = load(d, 'normalgl')[..., 2::-1] * 2 - 1; h = load(d, 'displacement', True); r = load(d, 'roughness', True); ao = load(d, 'ambientocclusion', True)
    L = c @ np.array([.3, .59, .11]); low = wrapblur(L.astype(np.float32), 160); L2 = L / low ** .75; L2 /= L2.mean(); q = c / np.maximum(L, 1e-4)[..., None]; q = (q / q.mean((0, 1))) ** hue; a = np.array(target) * q * (np.clip(L2, .12, 3.5) ** con)[..., None]; a *= np.array(target) / a.mean((0, 1))
    h = (h - np.percentile(h, 1)) / max(np.percentile(h, 99) - np.percentile(h, 1), 1e-3); h = np.clip(h, 0, 1); cav = np.clip(1 - (wrapblur(h, 14) - h) * 1.6, .25, 1) * np.clip(1 - (wrapblur(h, 4) - h) * 1.5, .4, 1); ao = cav if ao is None else np.minimum(ao, cav * .5 + .5) * .5 + cav * .5
    xy = n[..., :2] * ns; r = np.clip(ro + (r - r.mean()) * .5, .3, 1); mips(f'bark_{k}_a', np.dstack([a, h]).astype(np.float32)[::-1], lambda x: np.dstack([srgb(np.clip(x[..., :3], 0, 1)), x[..., 3]])); mips(f'bark_{k}_b', np.dstack([xy, r, ao]).astype(np.float32)[::-1], lambda x: np.dstack([x[..., :2] * .5 + .5, x[..., 2:]])); print(k, a.mean((0, 1)).round(3), flush=True)
def birch():
    r = np.random.default_rng(4); n = wrapblur(r.normal(size=(N, N)).astype(np.float32), 90); n /= n.std(); f = wrapblur(r.normal(size=(N, N)).astype(np.float32), 3); f = cv2.blur(np.tile(f, (1, 3)), (61, 1))[:, N:2 * N]; f /= f.std(); dark = np.zeros((N, N), np.float32); h = np.ones((N, N), np.float32)
    for i in range(420): y, x, w, t = r.integers(N), r.integers(N), int(r.uniform(12, 70)), int(r.integers(1, 4)); [cv2.ellipse(dark, (x + dx, y), (w, t), r.uniform(-4, 4), 0, 360, float(r.uniform(.5, .95)), -1) for dx in (-N, 0, N)]
    for i in range(7):
        y, x = r.integers(N), r.integers(N)
        for dx in (-N, 0, N): cv2.ellipse(dark, (x + dx, y), (int(r.uniform(40, 110)), int(r.uniform(14, 40))), r.uniform(-8, 8), 0, 360, 1., -1)
    peel = np.clip(n * .5 + f * .12 - .55, 0, 1) * 1.6; dark = np.maximum(wrapblur(dark, 1.2), 0); d = np.clip(dark + np.where(n < -1.7, .8, 0) * wrapblur(r.uniform(size=(N, N)).astype(np.float32), 2), 0, 1); base = np.array([.56, .53, .47]) * (1 + .05 * f[..., None] + .05 * n[..., None]); tan = np.array([.46, .33, .22]); a = base * (1 - np.clip(peel, 0, 1)[..., None] * .8) + tan * np.clip(peel, 0, 1)[..., None] * .8; a = a * (1 - d[..., None]) + np.array([.035, .030, .027]) * d[..., None]; h = np.clip(.7 - .5 * d - .15 * peel, 0, 1).astype(np.float32); gy, gx = np.gradient(wrapblur(h, 1.)); xy = np.dstack([-gx, gy]) * 6
    mips('bark_birch_a', np.dstack([a, h]).astype(np.float32)[::-1], lambda x: np.dstack([srgb(np.clip(x[..., :3], 0, 1)), x[..., 3]])); mips('bark_birch_b', np.dstack([np.clip(xy, -.9, .9), .62 + .3 * d, 1 - .5 * d]).astype(np.float32)[::-1], lambda x: np.dstack([x[..., :2] * .5 + .5, x[..., 2:]])); print('birch', a.mean((0, 1)).round(3))
for k in sys.argv[1:] or [*B, 'birch']: birch() if k == 'birch' else make(k)
