"""Height-field texture engine (torch on the GPU). See docs/notes/materials.md.

A material is a true height field first, in metres. Normal, occlusion, dirt and roughness are derived from it, so they agree.
Every field is N x N, periodic over the tile, row 0 is v = 0 (bottom), column 0 is u = 0.
A recipe returns a Mat; build.py turns it into mip chains and pictures."""
import os, math, zlib
import numpy as np, torch, cv2

cv2.setNumThreads(2); torch.set_grad_enabled(False)
dev = 'cuda'
N = int(os.environ.get('TEXN', 3072))
PH = os.path.expanduser('~/data/tex/ph')
F = torch.nn.functional

# ---------------------------------------------------------------- small helpers
lin = lambda c: torch.where(c <= .04045, c / 12.92, ((c.clamp(min=0) + .055) / 1.055) ** 2.4)
srgb = lambda c: torch.where(c <= .0031308, c * 12.92, 1.055 * c.clamp(min=1e-8) ** (1 / 2.4) - .055)
def rgb(*v):
    """linear colour from sRGB 0..255 or '#rrggbb'"""
    if len(v) == 1: h = v[0].lstrip('#'); v = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return lin(torch.tensor([x / 255 for x in v], device=dev, dtype=torch.float32))
def ss(a, b, x): t = ((x - a) / (b - a)).clamp(0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def full(v): return torch.full((N, N), float(v), device=dev)
def lum(c): return c[0] * .2126 + c[1] * .7152 + c[2] * .0722
def norm01(f, lo=.01, hi=.99):
    q = torch.quantile(f.flatten()[::97], torch.tensor([lo, hi], device=dev)); return ((f - q[0]) / (q[1] - q[0] + 1e-9)).clamp(0, 1)
def unitv(f): return (f - f.mean()) / (f.std() + 1e-9)
def smin(a, b, k):
    """smooth minimum, k in the same unit as a"""
    h = (.5 + .5 * (b - a) / k).clamp(0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def seed_of(*a): return zlib.crc32(repr(a).encode())

def resize(t, n):
    """CHW or BCHW to n x n, box average when shrinking"""
    q = t if t.ndim == 4 else t[None]; q = F.interpolate(q, size=(n, n), mode='area') if q.shape[-1] >= n else F.interpolate(q, size=(n, n), mode='bicubic', align_corners=False); return q if t.ndim == 4 else q[0]

def grid():
    c = (torch.arange(N, device=dev) + .5) / N; return c[None].expand(N, N), c[:, None].expand(N, N)

def noise(W, lmax, lmin, beta=2.2, seed=0, ax=1., ay=1.):
    """periodic gaussian field, zero mean, unit variance. lmax, lmin: longest and shortest wavelength in metres. beta: slope of the spectrum
    (2 cloudy, 3 smooth, 1 busy, 0 white). ax, ay > 1 squeeze the pattern along x or y, so ay=6 gives horizontal streaks."""
    g = torch.Generator(device=dev); g.manual_seed(seed % 2 ** 31); lo, hi = W / lmax, W / lmin
    fy = torch.fft.fftfreq(N, 1 / N, device=dev)[:, None] / ay; fx = torch.fft.rfftfreq(N, 1 / N, device=dev)[None] / ax
    r = (fx * fx + fy * fy).sqrt(); a = torch.where((r >= lo * .999) & (r <= hi), r.clamp(min=1e-3) ** (-beta / 2), torch.zeros_like(r)); a[0, 0] = 0
    f = torch.fft.irfft2(torch.complex(torch.randn(r.shape, generator=g, device=dev), torch.randn(r.shape, generator=g, device=dev)) * a, s=(N, N))
    return f / (f.std() + 1e-9)

def blur(f, m, W, my=None):
    """periodic gaussian blur, sigma in metres (my: another sigma along v)"""
    sx = m / W * N; sy = (m if my is None else my) / W * N
    fy = torch.fft.fftfreq(N, device=dev)[:, None]; fx = torch.fft.rfftfreq(N, device=dev)[None]
    return torch.fft.irfft2(torch.fft.rfft2(f) * torch.exp(-2 * math.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2)), s=(N, N))

def runs(mask, W, length, seed=0, wander=.004):
    """water marks: the mask dragged downwards over about `length` metres, broken into streaks"""
    k = torch.arange(N, device=dev) / N * W; ker = torch.exp(-k / length); ker = ker / ker.sum()
    g = mask * (.3 + ss(-.2, 1.4, noise(W, .25, .006, 1.2, seed + 5)))
    f = torch.fft.irfft(torch.fft.rfft(g, dim=0) * torch.fft.rfft(ker.flip(0).roll(1))[:, None], n=N, dim=0)
    s = ss(-.6, 1.3, noise(W, .2, .008, 1.4, seed, ay=1 / 14)); return warp(f * s, noise(W, .4, .05, 2.4, seed + 9) * wander, None, W)

def warp(f, dx, dy, W):
    """sample f at (x + dx, y + dy), metres, bilinear and periodic. f may be CHW"""
    x, y = grid(); X = x * N - .5 + (0 if dx is None else dx / W * N); Y = y * N - .5 + (0 if dy is None else dy / W * N)
    x0, y0 = X.floor(), Y.floor(); fx, fy = X - x0, Y - y0; x0, y0 = x0.long() % N, y0.long() % N; x1, y1 = (x0 + 1) % N, (y0 + 1) % N
    return (f[..., y0, x0] * (1 - fx) + f[..., y0, x1] * fx) * (1 - fy) + (f[..., y1, x0] * (1 - fx) + f[..., y1, x1] * fx) * fy

def cells(W, size, seed, jitter=1., ay=1., warpf=None):
    """voronoi over jittered cells of about `size` metres (ay > 1: flatter cells). -> d1, d2 (metres), random numbers (3, N, N) of the nearest cell, offset to it"""
    cx = max(1, round(W / size)); cy = max(1, round(W / size * ay)); g = torch.Generator(device=dev); g.manual_seed(seed % 2 ** 31)
    P = torch.rand(cy, cx, 5, generator=g, device=dev); x, y = grid(); X, Y = x * cx, y * cy
    if warpf is not None: X = X + warpf[0] / W * cx; Y = Y + warpf[1] / W * cy
    ix, iy = X.floor().long(), Y.floor().long(); d1 = full(9.); d2 = full(9.); best = torch.zeros(3, N, N, device=dev); off = torch.zeros(2, N, N, device=dev)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            q = P[(iy + j) % cy, (ix + i) % cx]; dx = (ix + i + .5 + (q[..., 0] - .5) * jitter - X) * W / cx; dy = (iy + j + .5 + (q[..., 1] - .5) * jitter - Y) * W / cy
            d = (dx * dx + dy * dy).sqrt(); near = d < d1; d2 = torch.where(near, d1, torch.minimum(d2, d)); best = torch.where(near[None], q[..., 2:].permute(2, 0, 1), best)
            off = torch.where(near[None], torch.stack([dx, dy]), off); d1 = torch.minimum(d1, d)
    return d1, d2, best, off

def facets(W, size, seed, sharp=14., ay=1.):
    """broken planes: random tilts over jittered cells, softly joined. unit variance"""
    cx = max(1, round(W / size)); cy = max(1, round(W / size * ay)); g = torch.Generator(device=dev); g.manual_seed(seed % 2 ** 31)
    P = torch.rand(cy, cx, 5, generator=g, device=dev); x, y = grid(); X, Y = x * cx, y * cy; ix, iy = X.floor().long(), Y.floor().long(); num = full(0); den = full(0)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            q = P[(iy + j) % cy, (ix + i) % cx]; dx = X - ix - i - q[..., 0]; dy = Y - iy - j - q[..., 1]; w = torch.exp(-sharp * (dx * dx + dy * dy))
            num += w * ((q[..., 2] - .5) * 3 * dx + (q[..., 3] - .5) * 3 * dy + (q[..., 4] - .5) * 1.4); den += w
    return unitv(num / den)

# ---------------------------------------------------------------- photographs of real surfaces (Poly Haven, CC0)
_size = {}
def scan_size(name):
    """real width of the scan in metres"""
    if not _size:
        for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scans.tsv')):
            n, w = l.split()[:2]; _size[n] = float(w)
    return _size[name]

def scan(name, W, kind='hgt', hp=None, real=None, rot=0, flip=False, shift=(0, 0)):
    """a scan map laid over the tile, repeated a whole number of times so that it stays seamless and close to its real size.
    hgt: unit variance unless hp is None; hp keeps only detail finer than that many metres. col: linear rgb. rgh, ao: 0..1"""
    p = [q for q in (f'{PH}/{name}/{kind}.{e}' for e in ('png', 'jpg')) if os.path.exists(q)][0]
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)[::-1].copy(); m = 65535 if im.dtype == np.uint16 else 255
    if im.ndim == 3: im = im[..., 0] if kind in ('hgt', 'rgh', 'ao') else im[..., 2::-1].copy()
    if rot: im = np.rot90(im, rot).copy()
    if flip: im = im[:, ::-1].copy()
    r = max(1, round(W / (real or scan_size(name)))); t = torch.from_numpy(im.astype(np.float32) / m).to(dev); t = t[None] if t.ndim == 2 else t.permute(2, 0, 1)
    if kind == 'col': t = lin(t.clamp(0, 1))
    n = N // r; t = resize(t, n).repeat(1, r, r)
    if t.shape[-1] != N: t = F.interpolate(t[None], size=(N, N), mode='bilinear', align_corners=False)[0]
    if shift != (0, 0): t = t.roll((round(shift[1] / W * N), round(shift[0] / W * N)), (1, 2))
    if kind == 'nor': return t * 2 - 1
    if kind == 'col': return t if hp is None else t / torch.stack([blur(c, hp / 3, W) for c in t]).clamp(min=1e-3)
    t = t[0]
    if kind == 'hgt': t = unitv(t if hp is None else t - blur(t, hp / 3, W))
    return t

# ---------------------------------------------------------------- layouts: (x0, y0, w, h, key) in metres on a strip of T tiles. key: same key = same stone (shared edges)
def kept(f):
    """layouts take seconds: keep them on disk, keyed by the arguments and the code"""
    import functools, inspect, json
    @functools.wraps(f)
    def g(*a, **k):
        d = os.path.expanduser('~/scratch/textures/lay'); os.makedirs(d, exist_ok=True); p = f'{d}/{f.__name__}-{seed_of(a, sorted(k.items()), inspect.getsource(f)):08x}.json'
        if not os.path.exists(p):
            with open(f'{p}.{os.getpid()}', 'w') as o: json.dump(f(*a, **k), o)
            os.replace(f'{p}.{os.getpid()}', p)
        with open(p) as o: return [(x, y, w, h, None if q is None else tuple(q)) for x, y, w, h, q in json.load(o)]
    return g

def ends(T): return [0] * T if T == 1 else [0, 0, 1, 1][:T]
@kept
def random_ashlar(W, H, T, U, hs, asp, seed, wmax=16, wmin=2, vmax=2.2):
    """broken-range ashlar on a grid of U metres: hs = [(height in units, share)], asp = length / height range. v = 0 is a full bed joint.
    Tiles 0..3 have left/right edges of kind 00 01 11 10, so any row can be built from them without a repeat.
    Every stone is the best of many tries: no upright joint runs past more than about vmax stones, and beds join up with the neighbours."""
    r = np.random.default_rng(seed); nx, ny = round(W / U), round(H / U); X = nx * T; own = np.full((ny, X), -1); out = []; E = ends(T); hv = np.array([h for h, _ in hs]); ph = np.array([p for _, p in hs], float); ph /= ph.sum(); hm = float((hv * ph).sum()); lim = vmax * hm; cum = np.cumsum(ph) - 1e-9
    def put(x, y, w, h, key): own[y:y + h, [(x + i) % X for i in range(w)]] = len(out); out.append((x, y, w, h, key))
    def joint(x, y):   # length of the upright joint at x that ends at height y
        n = 0
        while y - 1 - n >= 0 and own[y - 1 - n, (x - 1) % X] != own[y - 1 - n, x % X] and own[y - 1 - n, (x - 1) % X] >= 0 and own[y - 1 - n, x % X] >= 0: n += 1
        return n
    for e in sorted(set(E)):
        y = 0; last = None
        while y < ny:
            h = int(r.choice(hv, p=ph)); h = ny - y if ny - y - h < min(hv) else h; w = int(np.clip(round(h * r.uniform(*asp)), max(5, wmin), wmax)); best = None
            for l in r.permutation(np.arange(2, w - 1)):
                d = 9 if last is None else min(abs(l - last[0]), abs(w - l - last[1])); best = (d, l) if best is None or d > best[0] else best
            l = int(best[1]); last = (l, w - l)
            for t in range(T):
                if E[t] == e: put(t * nx - l, y, w, h, (e, y))
            y += h
    lasth = 0
    while (own < 0).any():
        y = int(np.argmax((own < 0).any(1))); row = own[y] >= 0; x0 = int(np.argmin(row))
        if x0 == 0:
            while not row[(x0 - 1) % X]: x0 -= 1
        run = 0
        while run < 5 * wmax and not row[(x0 + run) % X]: run += 1
        fr = np.array([(ny - y) if (own[y:, (x0 + i) % X] < 0).all() else int(np.argmax(own[y:, (x0 + i) % X] >= 0)) for i in range(run)]); L = own[y, (x0 - 1) % X]; Rr = own[y, (x0 + run) % X]; tops = [out[o][1] + out[o][3] - y for o in (L, Rr) if o >= 0]; j0 = joint(x0, y); best = None
        for _ in range(70):
            w = int(np.clip(round(hv[np.searchsorted(cum, r.random())] * r.uniform(*asp)), wmin, wmax)); w = run if (run - w < wmin or r.random() < .1) and run <= wmax * 1.25 else w
            if w > run: continue
            free = int(fr[:w].min()); h = int(hv[np.searchsorted(cum, r.random())]) if r.random() < .75 or not tops else int(r.choice(tops))
            if h > max(hv) or h < 1: continue
            h = min(h, free); h = free if 0 < free - h < min(hv) else h; a = w / h; bad = r.random() * .9
            if h < min(hv): bad += 6
            if h > max(hv): bad += 3 * (h - max(hv))
            bad += 2.5 * max(0, asp[0] - a) + 1.2 * max(0, a - asp[1])
            bad += 2.2 * max(0, (j0 + h - lim) / hm) if not (tops and h == tops[0] and j0 == 0) else 0
            j1 = joint(x0 + w, y); bad += 1.6 * (j1 > 0) + 2.2 * max(0, (j1 + h - lim) / hm)
            if tops: bad -= (1.8 if run < 2.2 * wmin else .35) * (h in tops) + (.5 if w == run and h == tops[-1] else 0)   # close narrow gaps level with the neighbour, or they grow into pillars
            bad += .5 * (y > 0 and h == lasth)
            if 0 < run - w < max(wmin, 3): bad += 4
            elif 0 < run - w < 2 * wmin: bad += 1.1
            if best is None or bad < best[0]: best = (bad, w, h)
        if best is None: best = (0, min(run, wmax), max(1, min(int(fr[:min(run, wmax)].min()), int(max(hv)))))
        put(x0, y, best[1], best[2], None); lasth = best[2]
    return [(a * U, b * U, c * U, d * U, s) for a, b, c, d, s in out]

def coursed(W, H, T, hs, wr, seed, shift=.28):
    """full courses of the given heights (sum = H); block length random between the two numbers of wr (one pair, or one per course)"""
    r = np.random.default_rng(seed); out = []; E = ends(T); y = 0; wr = [wr] * len(hs) if not isinstance(wr[0], (tuple, list)) else wr; prev = {e: .5 for e in set(E)}
    for k, h in enumerate(hs):
        a, b = wr[k]; cross = {}
        for e in set(E):
            f = (prev[e] + r.uniform(shift, 1 - shift)) % 1; f = min(max(f, .2), .8); prev[e] = f; L = r.uniform(a, b); cross[e] = (L * f, L * (1 - f))
        for t in range(T): l, q = cross[E[t]]; out.append((t * W - l, y, l + q, h, (E[t], k)))
        for t in range(T):
            p = t * W + cross[E[t]][1]; q = (t + 1) * W - cross[E[(t + 1) % T]][0]; n = max(1, round((q - p) / ((a + b) / 2))); best = None
            for _ in range(30):
                c = np.cumsum(np.r_[0, r.uniform(a, b, n)]); c = p + c / c[-1] * (q - p); low = [o[0] for o in out if o[1] < y - 1e-6 and o[1] > y - 1.5 * max(hs)]
                gap = min((abs(((v - l + W * T / 2) % (W * T)) - W * T / 2) for v in c for l in low), default=9)
                if best is None or gap > best[0]: best = (gap, c)
                if gap > .2 * a: break
            c = best[1]; out += [(c[i], y, c[i + 1] - c[i], h, None) for i in range(n)]
        y += h
    return out

def bonded(W, H, L, h, bond='running', off=.5, T=1):
    """regular units: running (off = shift per course), common (every 6th course headers), flemish, stack"""
    out = []; nc = round(H / h); nb = round(W / L) * T
    for c in range(nc):
        if bond == 'common' and c % 6 == 2: out += [(L * (i / 2 + .25), c * h, L / 2, h, None) for i in range(nb * 2)]
        elif bond == 'flemish': q = L * 1.5; n = round(W * T / q); s = (c % 2) * q / 2; out += [(i * q + s, c * h, L, h, None) for i in range(n)] + [(i * q + L + s, c * h, L / 2, h, None) for i in range(n)]
        elif bond == 'stack': out += [(L * i, c * h, L, h, None) for i in range(nb)]
        else: out += [(L * (i + (c * off) % 1), c * h, L, h, None) for i in range(nb)]
    return out

class Units:
    """One tile of a layout, per pixel: which stone (id), distances to its four edges in metres, random numbers of the stone.
    warp: how far edges wander (metres); the wander is periodic and the same for all variants, so shared stones match."""
    K = 48
    def __init__(s, layout, W, T=1, t=0, seed=0, warp=0., wl=(.5, .03), beta=2.2):
        x, y = grid(); px = W / N; s.W, s.seed = W, seed; rect = []; L = W * T; lab = np.full((N, N), -1, np.int32); keys = []
        s.X = x * W + (noise(W, wl[0], wl[1], beta, seed + 11) * warp if warp else 0); s.Y = y * W + (noise(W, wl[0], wl[1], beta, seed + 12) * warp if warp else 0)
        for k0, (a, b, w, h, key) in enumerate(layout):
            for k in (-1, 0, 1):
                x0 = a + k * L - t * W
                if x0 + w <= 1e-6 or x0 >= W - 1e-6: continue
                i = len(rect); rect.append((x0, x0 + w, b, b + h)); keys.append(('e',) + tuple(key) if key is not None else ('n', k0))
                lab[max(0, round(b / px)):round((b + h) / px), max(0, round(x0 / px)):min(N, round((x0 + w) / px))] = i
        assert lab.min() >= 0, 'layout has holes'
        lab = torch.from_numpy(lab).to(dev).long(); ix = (s.X / px).floor().long(); ix = ix.clamp(0, N - 1) if T > 1 else ix % N     # beyond the edge of a variant lies the same stone, not its far side
        s.id = lab[(s.Y / px).floor().long() % N, ix]; s.n = len(rect); s.rect = np.array(rect); s.keys = keys
        R = torch.tensor(s.rect, device=dev, dtype=torch.float32); q = R[s.id]; X = s.X; X = torch.where(X > q[..., 1] + .3 * W, X - W, X); X = torch.where(X < q[..., 0] - .3 * W, X + W, X)
        Y = s.Y; Y = torch.where(Y > q[..., 3] + .3 * W, Y - W, Y); Y = torch.where(Y < q[..., 2] - .3 * W, Y + W, Y)
        s.dl, s.dr, s.db, s.dt = X - q[..., 0], q[..., 1] - X, Y - q[..., 2], q[..., 3] - Y; s.w, s.h = q[..., 1] - q[..., 0], q[..., 3] - q[..., 2]
        s.base = np.stack([np.random.default_rng(seed_of(seed, k)).random(s.K) for k in keys]).astype(np.float32); s.R = torch.from_numpy(s.base).to(dev)
    def r(s, k): return s.R[:, k][s.id]
    def rng(s, i, salt=0): return np.random.default_rng(seed_of(s.seed, s.keys[i], salt))
    def per(s, a): return torch.as_tensor(np.asarray(a, np.float32), device=dev)[s.id]
    def dist(s, rad=.01, r2=None):
        """distance to the nearest edge, corners rounded by rad (metres)"""
        a, b = torch.minimum(s.dl, s.dr), torch.minimum(s.db, s.dt); q, p = (rad - a).clamp(min=0), (rad - b).clamp(min=0)
        return torch.where((q > 0) & (p > 0), rad - (q * q + p * p).sqrt(), torch.minimum(a, b))
    def window(s, f, k=40, flipx=True, flipy=False):
        """the field f seen through another window for every stone: same picture, different place, sometimes mirrored"""
        c = torch.arange(N, device=dev); o = (s.R[:, [k, k + 1]] * N).long()[s.id]; fx = torch.where(s.r(k + 2) > .5, 1, -1) if flipx else 1; fy = torch.where(s.r(k + 3) > .5, 1, -1) if flipy else 1
        return f[..., (c[:, None] * fy + o[..., 1]) % N, (c[None] * fx + o[..., 0]) % N]
    def layout(s): return s.rect

def palette(U, pal, k=0, jit=.12, hue=.03):
    """pal = [(colour, share)]. One colour per stone with a little spread in lightness (jit) and warmth (hue)"""
    w = np.array([p[1] for p in pal], float); cw = torch.tensor(np.cumsum(w / w.sum()), device=dev, dtype=torch.float32); c = torch.stack([rgb(p[0]) if isinstance(p[0], str) else torch.tensor(p[0], device=dev) for p in pal])
    i = torch.searchsorted(cw, U.R[:, k].contiguous().clamp(0, .9999)); col = c[i] * torch.exp((U.R[:, k + 1:k + 2] - .5) * 2 * jit)
    j = (U.R[:, k + 2:k + 3] - .5) * 2 * hue; col = col * torch.cat([1 + j, 1 + j * .1, 1 - j * 1.3], 1); return col[U.id].permute(2, 0, 1)

# ---------------------------------------------------------------- broken stone
def rockface(U, P=.04, seed=0, scar=(.05, .15), wide=(.08, .28), density=9., face=(3, .5), beds=(.012, .05), bed=.5, ragged=.006, tilt=.12, jit=.35, edge=.02, micro=None, grain=.0006, flat=.0):
    """Pitched, quarry-faced stone. Every stone sticks out by about P metres; the mason knocked flakes off along its edges. Each flake leaves a hollow scar,
    and the surface is the lowest of all the scars, so hollows meet in sharp ridges, as in real split stone. Bedding breaks it into ragged horizontal ledges.
    scar: how far flakes run in from the edge; wide: their width; density: flakes per metre of edge; face: number and depth share of shallow hollows on the face;
    beds: ledge thickness range, bed: 0 massive .. 1 strongly layered. -> height above the arris plane (metres), 0 at the edges"""
    W = U.W; n = U.n; rows = []
    for i in range(n):
        g = U.rng(i, 1); x0, x1, y0, y1 = U.rect[i]; w, h = x1 - x0, y1 - y0; p = P * np.exp(g.normal(0, jit)) * min(1, (min(w, h) / .16) ** .7); S = []
        for e, ln, dp in ((0, w, h), (1, w, h), (2, h, w), (3, h, w)):
            m = max(1, int(round(ln * density * (1 if e < 2 else .7) * g.uniform(.6, 1.3)))); pos = (np.arange(m) + g.uniform(.1, .9, m)) / m * ln
            for c in pos:
                L = min(np.exp(g.uniform(np.log(scar[0]), np.log(scar[1]))), .62 * dp); A = np.exp(g.uniform(np.log(wide[0]), np.log(wide[1]))) * .5
                S.append((e, c, L, A, g.uniform(-.06, .22) * p, g.uniform(1.15, 2.1)))
        for _ in range(int(g.integers(1, face[0] + 1)) if face[0] else 0):
            S.append((4, g.uniform(.1, .9) * w, g.uniform(.16, .5), g.uniform(.1, .9) * h, p * (1 - face[1] * g.uniform(.15, 1)), 2.))
        g.shuffle(S); rows.append((S, p, g.normal(0, tilt) * .6, g.normal(0, tilt) - tilt * .3))
    Kx = max(len(r[0]) for r in rows); A = np.zeros((n, Kx, 6), np.float32); A[..., 0] = 9
    for i, r in enumerate(rows): A[i, :len(r[0])] = np.array(r[0], np.float32)
    A = torch.from_numpy(A).to(dev); p = U.per([r[1] for r in rows]); tx, ty = U.per([r[2] for r in rows]), U.per([r[3] for r in rows])
    # ragged ridges, longer along the bedding than across it
    wx = noise(W, .16, .006, 1.7, seed + 1, ax=1.6) * ragged * 1.6; wy = noise(W, .12, .004, 1.5, seed + 2, ax=2.2) * ragged
    wx, wy = U.window(wx, 36), U.window(wy, 32)
    xl, xr, yb, yt = U.dl + wx, U.dr - wx, U.db + wy, U.dt - wy
    # bedding: inside a ledge the break line is the same for all heights, so the face goes back in steps
    if bed > 0:
        th = U.per([np.exp(U.rng(i, 2).uniform(np.log(beds[0]), np.log(beds[1]))) for i in range(n)]); yy = U.db / th + U.window(noise(W, .6, .02, 2.4, seed + 3, ax=2.5), 28) * .35 + U.r(27) * 9; l = yy.floor(); fr = yy - l
        jump = torch.frac(torch.sin(l * 127.1 + U.r(26) * 311.7) * 43758.5453).abs(); step = (jump - .5); yc = (l + .5 - yy) * th
        q = ss(.02, .16, fr) * (1 - ss(.9, 1., fr)); bk = bed * U.per([U.rng(i, 3).uniform(.35, 1.) for i in range(n)]); yb2, yt2 = yb + yc * bk, yt - yc * bk
        # every ledge breaks along its own line
        o = (l.long() * 977 + U.id * 131) % N; c = torch.arange(N, device=dev); nl = noise(W, .22, .008, 1.5, seed + 4); br = nl[o, c[None].expand(N, N)]
    else: yb2, yt2, step, br, q, bk = yb, yt, full(0), full(0), full(1), full(0)
    H = p * (1 + tx * (U.dl / U.w - .5) * 2 + ty * (U.db / U.h - .5) * 2)
    H = H + p * bk * (step * .22 + br * .10)
    d = [yb2, yt2, xl, xr]; along = [U.dl + wx, U.dl + wx, U.db + wy, U.db + wy]
    for k in range(Kx):
        q6 = A[:, k][U.id]; e, c, L, a, z, pw = q6.unbind(-1); u = torch.where(e < .5, d[0], torch.where(e < 1.5, d[1], torch.where(e < 2.5, d[2], d[3]))).clamp(min=0); v = torch.where(e < 1.5, along[0], along[2]) - c
        S = z + (p - z * .5) * ((u / L.clamp(min=1e-3)) ** pw + (v / a.clamp(min=1e-3)) ** 2 * .9)
        dx, dy = U.dl + wx - c, U.db + wy - a; bowl = z + (dx * dx * .55 + dy * dy) / (2 * L.clamp(min=1e-3))
        S = torch.where(e > 8, 9., torch.where(e > 3.5, bowl, S)); H = torch.minimum(H, S)
    # the arris itself: the whole edge is worked back to the joint plane
    de = torch.minimum(torch.minimum(U.dl, U.dr), torch.minimum(U.db, U.dt)); E = edge * (1 + .6 * U.window(noise(W, .15, .01, 1.8, seed + 6), 24)).clamp(min=.25)
    H = smin(H, p * 1.15 * (de.clamp(min=0) / E) ** .8, .003); H = H.clamp(min=0) if flat == 0 else mix(H.clamp(min=0), p * .35, flat)
    gx, gy = slopes(blur(H, .002, W), W); calm = 1 / (1 + 1.5 * (gx * gx + gy * gy))   # grain fades on steep breaks, where it would only sparkle
    m = scan(micro or 'rock_face_03', W, hp=.05); H = H + (U.window(m, 40) * .0007 + noise(W, .03, .0025, 1.2, seed + 7) * grain) * ss(0, .01, de) * calm
    return H, p, q, bk

def scars(U, H, P, seed, per_m=5., deep=(.02, .07), wide=(.05, .17), sides=.35, top=.25, ragged=.0016, start=(0, .25), power=(1.2, 2.2)):
    """flakes knocked off along the edges, mostly the lower one: each leaves a hollow that runs in from the joint and ends in a sharp ridge.
    P: height of the face where it is cut (metres), deep: how far a hollow runs in, wide: its width, sides, top: how many there are compared with the lower edge"""
    rows = []
    for i in range(U.n):
        g = U.rng(i, 11); x0, x1, y0, y1 = U.rect[i]; w, h = x1 - x0, y1 - y0; S = []
        for e, ln, dp, q in ((0, w, h, 1.), (1, w, h, top), (2, h, w, sides), (3, h, w, sides)):
            for _ in range(int(g.poisson(ln * per_m * q))): S.append((e, g.uniform(-.02, ln + .02), min(math.exp(g.uniform(*np.log(deep))), .55 * dp), math.exp(g.uniform(*np.log(wide))) / 2, g.uniform(*start), g.uniform(*power)))
        rows.append(S)
    K = max(1, max(len(r) for r in rows)); A = np.zeros((U.n, K, 6), np.float32); A[..., 0] = 9
    for i, r in enumerate(rows):
        if r: A[i, :len(r)] = np.array(r, np.float32)
    A = torch.from_numpy(A).to(dev); W = U.W; wx, wy = (U.window(noise(W, .14, .010, 2.2, seed + k, ax=1 / 1.8) * ragged * f, 36 - 4 * k) for k, f in ((0, 1.6), (1, 1.)))
    x, xr, y, yt = U.dl + wx, U.dr - wx, U.db + wy, U.dt - wy
    for k in range(K):
        e, c, L, a, z, pw = A[:, k][U.id].unbind(-1); u = torch.where(e < .5, y, torch.where(e < 1.5, yt, torch.where(e < 2.5, x, xr))).clamp(min=0); v = torch.where(e < 1.5, x, y) - c
        H = torch.where(e > 8, H, torch.minimum(H, P * (z + (1 - z * .5) * ((u / L.clamp(min=1e-3)) ** pw + (v / a.clamp(min=1e-3)) ** 2))))
    return H

# ---------------------------------------------------------------- from height to maps
def slopes(H, W): return (torch.roll(H, -1, 1) - torch.roll(H, 1, 1)) / (2 * W / N), (torch.roll(H, -1, 0) - torch.roll(H, 1, 0)) / (2 * W / N)

def occlusion(H, W, reach=.12, dirs=16, steps=12):
    """cosine-weighted sky visibility of the height field"""
    n = min(N, 1536); h = F.interpolate(H[None, None], size=(n, n), mode='area')[0, 0]; px = W / n; vis = torch.zeros_like(h)
    for d in range(dirs):
        a = 2 * math.pi * (d + .5) / dirs; s = torch.zeros_like(h); seen = set()
        for k in range(steps):
            r = max(1., reach / px * ((k + 1) / steps) ** 2); dx, dy = round(r * math.cos(a)), round(r * math.sin(a))
            if (dx, dy) in seen or (dx == 0 and dy == 0): continue
            seen.add((dx, dy)); s = torch.maximum(s, (torch.roll(h, (-dy, -dx), (0, 1)) - h) / (math.hypot(dx, dy) * px))
        vis += 1 / (1 + s * s)
    return F.interpolate((vis / dirs)[None, None], size=(N, N), mode='bilinear', align_corners=False)[0, 0]

def shrink(f, W, sizes=(.003, .008), t=(.0004, .0008)):
    """takes away small bumps and keeps clean breaks: detail below t (same unit as f) goes, larger detail stays"""
    for r, k in zip(sizes, t): b = blur(f, r, W); d = f - b; f = b + torch.sign(d) * (d.abs() - k).clamp(min=0) * (1 + k / d.abs().clamp(min=k))
    return f
def cavity(H, W, r):
    """above (+) or below (-) the surroundings within r metres, in units of r"""
    return (H - blur(H, r, W)) / r

class Mat:
    """What a recipe returns. col: linear rgb (3, N, N). H: metres. rough: number or field. ao, nor: only when they do not come from H."""
    def __init__(s, W, col, H, rough=.85, ao=None, nor=None, reach=.12, dirt=.3, dirt_col=None, units=None, nscale=1., lock=False, range=None):
        s.W, s.col, s.H, s.rough, s.ao, s.nor, s.reach, s.dirt, s.units, s.nscale, s.lock, s.range = W, col, H, rough, ao, nor, reach, dirt, units, nscale, lock, range   # range: (lowest, highest) for the height map, the same for all variants
        s.dirt_col = dirt_col

def mips(m, albedo=None, size=1024):
    """-> list of (color_srgb + share, normal xy, orh) per level, float CHW arrays 0..1, and facts. Averages are taken in linear light and on unit normals; roughness grows with the lost normal length."""
    W = m.W; H = m.H if torch.is_tensor(m.H) else full(m.H); A = occlusion(H, W, m.reach) if m.ao is None else m.ao; col = m.col.clone()
    if m.dirt:
        k = m.dirt * (1 - A).clamp(0, 1) ** 1.1; col = col * (1 - k)[None] if m.dirt_col is None else mix(col, m.dirt_col[:, None, None], k[None])
    if albedo is not None and not m.lock: col = col * (torch.tensor(albedo, device=dev) / col.mean((1, 2)))[:, None, None]
    if m.nor is None: gx, gy = slopes(H, W)
    else: gx, gy = -m.nor[0] / m.nor[2].clamp(min=.2), -m.nor[1] / m.nor[2].clamp(min=.2)
    gx, gy = (gx * m.nscale).clamp(-4, 4), (gy * m.nscale).clamp(-4, 4); z = 1 / (1 + gx * gx + gy * gy).sqrt()
    lo, hi = torch.tensor(m.range, device=dev) if m.range else torch.quantile(H.flatten()[::37], torch.tensor([.003, .997], device=dev)); hn = ((H - lo) / (hi - lo + 1e-9)).clamp(0, 1); R = m.rough if torch.is_tensor(m.rough) else full(m.rough)
    sh = m.units.r(23) * .96 + .04 if m.units is not None else torch.zeros_like(H); st = torch.cat([col.clamp(.003, .95), torch.stack([-gx * z, -gy * z, z, A.clamp(0, 1), R.clamp(.04, 1), hn, sh])]); out = []; n = size
    while n >= 1:
        d = F.interpolate(st[None], size=(n, n), mode='area')[0]; L = d[3:6].norm(dim=0).clamp(.3, 1); nn = d[3:6] / L; a2 = d[7] ** 4; r = (a2 + (1 - L) * .55).clamp(0, 1) ** .25 if n < 512 else d[7]
        out.append((torch.cat([srgb(d[:3]), d[9:10]]).clamp(0, 1).cpu().numpy(), (nn[:2] * .5 + .5).clamp(0, 1).cpu().numpy(), torch.stack([d[6], r, d[8]]).clamp(0, 1).cpu().numpy())); n //= 2
    return out, dict(relief=round(float(hi - lo), 5), mean=[round(float(v), 4) for v in col.mean((1, 2))], rough=round(float(R.mean()), 3), ao=round(float(A.mean()), 3))

def relight(c, n, orh, W, relief, sun=(-.55, .5, .67), sunE=3.1, sky=(.62, .78, 1.), ev=.42, warm=(1., .93, .82)):
    """quick picture in sun with height-field shadows. c srgb, n xy, orh as from mips(), row 0 = bottom; returns an upright picture 0..1.
    The picture may be wider than high: W is its width in metres."""
    c, n, orh = (torch.as_tensor(v, device=dev, dtype=torch.float32) for v in (c, n, orh)); q = c.shape[-1]; xy = n[:2] * 2 - 1; N3 = torch.cat([xy, (1 - (xy ** 2).sum(0)).clamp(min=.01).sqrt()[None]]); s = torch.tensor(sun, device=dev); s = s / s.norm(); h = orh[2] * relief; sh = torch.ones_like(h); px = W / q; flat = float(s[:2].norm())
    for k in range(1, 48):
        dx, dy = round(float(s[0]) / flat * k), round(float(s[1]) / flat * k); D = math.hypot(dx, dy) * px
        if D and D * float(s[2]) / flat < relief: sh = torch.minimum(sh, 1 - ((torch.roll(h, (-dy, -dx), (0, 1)) - h - D * float(s[2]) / flat) / (.0016 + D * .05)).clamp(0, 1))
    up = .5 + .5 * N3[1]; E = (N3 * s[:, None, None]).sum(0).clamp(min=0) * sh * sunE * torch.tensor(warm, device=dev)[:, None, None] + orh[0] * (.35 + .65 * up) * torch.tensor(sky, device=dev)[:, None, None] * 1.1
    v = lin(c[:3]) * E * ev; v = (v * (2.51 * v + .03)) / (v * (2.43 * v + .59) + .14); return srgb(v.clamp(0, 1)).flip(1).permute(1, 2, 0).cpu().numpy()

# ---------------------------------------------------------------- large joint-free surfaces from small windows into a scan
def bilinear(f, X, Y):
    """periodic lookup of f (CHW or HW) at pixel positions"""
    n = f.shape[-1]; x0, y0 = X.floor(), Y.floor(); a, b = X - x0, Y - y0; x0, y0 = x0.long() % n, y0.long() % n; x1, y1 = (x0 + 1) % n, (y0 + 1) % n
    return (f[..., y0, x0] * (1 - a) + f[..., y0, x1] * a) * (1 - b) + (f[..., y1, x0] * (1 - a) + f[..., y1, x1] * a) * b
def bomb(fields, Wf, W, size, pts, seed, ay=1., sharp=1., scale=1., spread=False, wob=.0, flipy=True):
    """covers a tile of W metres with patches of about `size` metres cut from scans that are Wf metres wide, around the points pts (metres), mirrored at random, softly joined.
    spread=True keeps the contrast where patches overlap (for detail that averages to zero). fields: list of HW or CHW -> list"""
    cx = max(2, round(W / size)); cy = max(2, round(W / size * ay)); r = np.random.default_rng(seed); order = r.permutation(len(pts)); P = np.zeros((cy, cx, 7), np.float32)
    for k in range(cx * cy): j, i = divmod(k, cx); p = pts[order[k % len(pts)]]; P[j, i] = (p[0], p[1], r.random() < .5, flipy and r.random() < .5, r.uniform(.25, .75), r.uniform(.25, .75), 0)
    P = torch.from_numpy(P).to(dev); x, y = grid(); X = x * W; Y = y * W
    if wob: X = X + wob * noise(W, size, size / 12, 2., seed + 1); Y = Y + wob * noise(W, size, size / 12, 2., seed + 2)
    gx, gy = W / cx, W / cy; ix, iy = (X / gx).floor().long(), (Y / gy).floor().long(); den = full(1e-6); d2 = full(1e-6); out = [torch.zeros_like(f[..., :1, :1]).expand(*f.shape[:-2], N, N).clone() for f in fields]
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            q = P[(iy + j) % cy, (ix + i) % cx]; dx = X - (ix + i + q[..., 4]) * gx; dy = Y - (iy + j + q[..., 5]) * gy; w = torch.exp(-((dx / gx) ** 2 + (dy / gy) ** 2) * 5. * sharp); sx = torch.where(q[..., 2] > .5, -1., 1.); sy = torch.where(q[..., 3] > .5, -1., 1.); den += w; d2 += w * w; n = fields[0].shape[-1]
            U = (q[..., 0] + dx * sx * scale) / Wf * n - .5; V = (q[..., 1] + dy * sy * scale) / Wf * n - .5
            for o, f in zip(out, fields): o += w * bilinear(f, U, V)
    return [o / (d2.sqrt() if spread else den) for o in out]
