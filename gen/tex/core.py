"""Height-field texture engine (torch, GPU). Everything is periodic over the tile, in metres, v up.
A material is a true height field first; normal, occlusion and dirt come from it, so they agree."""
import os, math, numpy as np, torch, cv2
cv2.setNumThreads(2); torch.set_grad_enabled(False)
dev = 'cuda'; N = 3072; OUTN = 1024
PH = os.path.expanduser('~/data/tex/ph'); OUT = os.path.expanduser('~/scratch/materials/out'); os.makedirs(OUT, exist_ok=True)
lin = lambda c: torch.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
srgb = lambda c: torch.where(c <= .0031308, c*12.92, 1.055*c.clamp(min=1e-8)**(1/2.4)-.055)
hexlin = lambda h: lin(torch.tensor([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], device=dev))
smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(((x-a)/(b-a)).clamp(0, 1))
lum = lambda c: c[0]*.2126+c[1]*.7152+c[2]*.0722

def gf(beta, lo, hi, seed, ax=1., ay=1., n=None):
    """periodic gaussian field, zero mean, unit variance; band lo..hi in cycles per tile; ax, ay stretch the spectrum"""
    n = n or N; g = torch.Generator(device=dev); g.manual_seed(seed)
    fy = torch.fft.fftfreq(n, 1/n, device=dev)[:, None]*ay; fx = torch.fft.rfftfreq(n, 1/n, device=dev)[None]*ax
    r = (fx*fx+fy*fy).sqrt(); a = torch.where((r >= lo) & (r <= hi), r.clamp(min=1e-3)**(-beta/2), torch.zeros_like(r))
    f = torch.fft.irfft2(torch.complex(torch.randn(r.shape, generator=g, device=dev), torch.randn(r.shape, generator=g, device=dev))*a, s=(n, n))
    return f/(f.std()+1e-9)

def blur(f, sig):  # periodic gaussian, sigma in pixels
    n = f.shape[-1]; fy = torch.fft.fftfreq(n, device=dev)[:, None]; fx = torch.fft.rfftfreq(n, device=dev)[None]
    return torch.fft.irfft2(torch.fft.rfft2(f)*torch.exp(-2*(math.pi*sig)**2*(fx*fx+fy*fy)), s=(n, n))

def grid(): 
    c = (torch.arange(N, device=dev)+.5)/N; return c[None].expand(N, N), c[:, None].expand(N, N)

def facets(cells, seed, sharp=14., cy=None):
    """broken planes: soft-blended random tilts over jittered cells. ~unit amplitude"""
    cy = cy or cells; g = torch.Generator(device=dev); g.manual_seed(seed)
    P = torch.rand(cy, cells, 5, generator=g, device=dev); x, y = grid(); X, Y = x*cells, y*cy; ix, iy = X.floor().long(), Y.floor().long()
    num = torch.zeros(N, N, device=dev); den = torch.zeros(N, N, device=dev)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            q = P[(iy+j) % cy, (ix+i) % cells]; dx = X-ix-i-q[..., 0]; dy = Y-iy-j-q[..., 1]
            w = torch.exp(-sharp*(dx*dx+dy*dy)); num += w*((q[..., 2]-.5)*3*dx+(q[..., 3]-.5)*3*dy+(q[..., 4]-.5)*1.4); den += w
    f = num/den; return (f-f.mean())/f.std()

def scan(name, W, kind='hgt', hp=None, rep=None, rot=False):
    """a scan map resampled to the tile. hp = high-pass length in metres (keeps detail smaller than that), unit variance"""
    p = [q for q in (f'{PH}/{name}/{kind}.{e}' for e in ('png', 'jpg')) if os.path.exists(q)][0]
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)[::-1].copy(); m = 65535 if im.dtype == np.uint16 else 255
    if im.ndim == 3 and kind in ('hgt', 'rgh', 'ao'): im = im[..., 0]
    if im.ndim == 3: im = im[..., 2::-1].copy()
    if rot: im = np.rot90(im).copy()
    t = torch.from_numpy(im.astype(np.float32)/m).to(dev); t = t[None] if t.ndim == 2 else t.permute(2, 0, 1)
    r = rep or 1; t = t.repeat(1, r, r) if r > 1 else t
    t = torch.nn.functional.interpolate(t[None], size=(N, N), mode='area' if t.shape[-1] > N else 'bicubic', align_corners=False)[0]
    if kind == 'col': return lin(t.clamp(0, 1))
    if kind == 'nor': return t*2-1
    t = t[0]
    if hp: t = t-blur(t, hp/W*N/3); t = (t-t.mean())/t.std()
    return t

def slopes(H, W): return (torch.roll(H, -1, 1)-torch.roll(H, 1, 1))/(2*W/N), (torch.roll(H, -1, 0)-torch.roll(H, 1, 0))/(2*W/N)

def occlusion(H, W, reach=.12, dirs=12, steps=11):
    n = 1536; h = torch.nn.functional.interpolate(H[None, None], size=(n, n), mode='area')[0, 0]; px = W/n; vis = torch.zeros_like(h)
    for d in range(dirs):
        a = 2*math.pi*(d+.5)/dirs; s = torch.zeros_like(h)
        for k in range(steps):
            r = max(1.2, reach/px*((k+1)/steps)**2); dx, dy = round(r*math.cos(a)), round(r*math.sin(a)); L = math.hypot(dx, dy)*px
            if L > 0: s = torch.maximum(s, (torch.roll(h, (-dy, -dx), (0, 1))-h)/L)
        vis += 1/(1+s*s)
    return torch.nn.functional.interpolate((vis/dirs)[None, None], size=(N, N), mode='bilinear', align_corners=False)[0, 0]

# ---------- layouts: lists of (x0, y0, w, h, share) in metres over a strip of T tiles
def wang_edges(T): return [0]*T if T == 1 else [0, 0, 1, 1]
def random_ashlar(W, H, T, U, hs, asp, seed, wmax=16):
    r = np.random.default_rng(seed); nx, ny = round(W/U), round(H/U); X = nx*T; occ = np.zeros((ny, X), bool); out = []; E = wang_edges(T)
    ph = np.array([p for _, p in hs], float); ph /= ph.sum(); hv = [h for h, _ in hs]
    for e in sorted(set(E)):
        y = 0
        while y < ny:
            h = int(r.choice(hv, p=ph)); h = ny-y if ny-y-h < min(hv) else h; w = int(np.clip(round(h*r.uniform(*asp)), 3, wmax)); l = int(r.integers(1, w-1)) if w > 3 else 1
            for t in range(T):
                if E[t] == e:
                    x = t*nx-l; out.append((x, y, w, h, (e, y))); occ[y:y+h, [(x+i) % X for i in range(w)]] = True
            y += h
    while not occ.all():
        y = int(np.argmin(occ.all(1))); row = occ[y]; x0 = int(np.argmin(row))
        if x0 == 0:
            while not row[(x0-1) % X]: x0 -= 1
        run = 0
        while run < wmax and not row[(x0+run) % X]: run += 1
        for _ in range(12):
            h = int(r.choice(hv, p=ph)); h = ny-y if ny-y-h < min(hv) else h; w = int(np.clip(round(h*r.uniform(*asp)), 2, wmax)); w = run if run-w < 2 else w
            c = [(x0+i) % X for i in range(w)]; free = min((ny-y) if not occ[y:, i].any() else int(np.argmax(occ[y:, i])) for i in c)
            if free-h == 1: h = free
            h = min(h, free)
            below = y > 0 and any(abs(((x0+w) % X)-((a+ww) % X)) == 0 and b < y <= b+hh for a, b, ww, hh, _ in out[-40:])
            if not below or w == run: break
        out.append((x0, y, w, h, None)); occ[y:y+h, c] = True
    return [(a*U, b*U, c*U, d*U, s) for a, b, c, d, s in out]
def coursed(W, H, T, hs, wr, seed):
    """courses of the given heights (sum = H); block length = random between wr times"""
    r = np.random.default_rng(seed); out = []; E = wang_edges(T); y = 0; L = W*T
    for k, h in enumerate(hs):
        cross = {e: (r.uniform(.3, .7)*wr[0], r.uniform(.3, .7)*wr[0]) for e in set(E)}
        for t in range(T): l, q = cross[E[t]]; out.append((t*W-l, y, l+q, h, (E[t], k)))
        for t in range(T):
            a = t*W+cross[E[t]][1]; b = (t+1)*W-cross[E[(t+1) % T]][0]; n = max(1, round((b-a)/((wr[0]+wr[1])/2))); c = np.cumsum(np.r_[0, r.uniform(wr[0], wr[1], n)]); c = a+c/c[-1]*(b-a)
            out += [(c[i], y, c[i+1]-c[i], h, None) for i in range(n)]
        y += h
    return out
def bonded(W, H, L, h, bond='running', off=.5):
    out = []; nc = round(H/h); nb = round(W/L)
    for c in range(nc):
        if bond == 'common' and c % 7 == 3: out += [(L*(i/2+.25)-L/2, c*h, L/2, h, None) for i in range(nb*2)]
        else: out += [(L*(i+(c*off) % 1)-L*((c*off) % 1 > 0), c*h, L, h, None) for i in range(nb)]
    return out

class Units:
    """rasterises one tile of a layout: id per pixel, distances to the unit's edges, per-unit random numbers"""
    def __init__(s, layout, W, T, t, seed, warp=0., warpf=5, jit=0.):
        x, y = grid(); px = W/N; s.W = W; wx, wy = gf(2.6, 1, warpf*4, seed+11)*warp, gf(2.6, 1, warpf*4, seed+12)*warp
        s.X = x*W+wx; s.Y = y*W+wy; lab = np.zeros((N, N), np.int32); rect = []; L = W*T; share = {}; s.edge = []
        for a, b, w, h, sh in layout:
            for k in (-1, 0, 1):
                x0 = a+k*L-t*W
                if x0+w <= 0 or x0 >= W: continue
                i = len(rect); rect.append((x0, x0+w, b, b+h)); share.setdefault(sh if sh is not None else ('n', a, b), []).append(i); s.edge.append(x0 < 0 or x0+w > W)
                lab[max(0, round(b/px)):round((b+h)/px), max(0, round(x0/px)):min(N, round((x0+w)/px))] = i
        lab = torch.from_numpy(lab).to(dev).long(); iy = (s.Y/px).floor().long() % N; ix = (s.X/px).floor().long() % N; s.id = lab[iy, ix]
        # warped points may wrap: compare against the unit in its own frame
        R = torch.tensor(np.array(rect), device=dev, dtype=torch.float32); q = R[s.id]; X = torch.where(s.X-q[..., 0] > W/2+q[..., 1]-q[..., 0], s.X-W, s.X); X = torch.where(q[..., 0]-X > W/2, X+W, X)
        Y = torch.where(s.Y >= W, s.Y-W, torch.where(s.Y < 0, s.Y+W, s.Y))
        s.dl, s.dr, s.db, s.dt = X-q[..., 0], q[..., 1]-X, Y-q[..., 2], q[..., 3]-Y; s.w, s.h = q[..., 1]-q[..., 0], q[..., 3]-q[..., 2]; s.n = len(rect); s.rect = R
        g = np.random.default_rng(seed*7+t*131); base = np.zeros((s.n, 24), np.float32)
        for key, ids in share.items():
            gg = np.random.default_rng(abs(hash((seed, key[0], round(float(key[1])*1000)))) % 2**32) if key[0] != 'n' else g
            v = gg.random(24)
            for i in ids: base[i] = v
        s.R = torch.from_numpy(base).to(dev); s.edge = torch.tensor(s.edge, device=dev)
    def r(s, k): return s.R[:, k][s.id]
    def dist(s, rad=.01):
        a, b = torch.minimum(s.dl, s.dr), torch.minimum(s.db, s.dt); q, p = (rad-a).clamp(min=0), (rad-b).clamp(min=0)
        return torch.where((q > 0) & (p > 0), rad-(q*q+p*p).sqrt(), torch.minimum(a, b))
    def patch(s, f, ks=(20, 21), flip=22):
        """the field f seen through a different window for every unit"""
        c = torch.arange(N, device=dev); o = (s.R[:, list(ks)]*N).long()[s.id]; fl = torch.where(s.r(flip) > .5, 1, -1)
        return f[..., (c[:, None]+o[..., 1]) % N, (c[None]*fl+o[..., 0]) % N]

def palette(U, pal, k=0, jit=.12, hue=.03):
    w = np.array([p[1] for p in pal], float); cw = torch.tensor(np.cumsum(w/w.sum()), device=dev, dtype=torch.float32); c = torch.stack([hexlin(p[0]) for p in pal])
    i = torch.searchsorted(cw, U.R[:, k].contiguous().clamp(0, .9999)); col = c[i]*torch.exp((U.R[:, k+1:k+2]-.5)*2*jit)
    j = (U.R[:, k+2:k+3]-.5)*2*hue; col = col*torch.cat([1+j, 1+j*.1, 1-j*1.3], 1); return col[U.id].permute(2, 0, 1)

def finish(name, layer, col, H, W, rough, albedo=None, var=None, ao=None, nor=None, relief=None, aomin=.0, dirt=.35, extra_rough=0., keepmean=False):
    """dirt in the hollows, match the mean albedo, downsample correctly, save a mip-ready float array"""
    A = occlusion(H, W) if ao is None else ao
    if dirt: col = col*(1-dirt*(1-A).clamp(0, 1)**1.2)[None]
    if albedo is not None and not keepmean: col = col*(torch.tensor(albedo, device=dev)/col.mean((1, 2)))[:, None, None]
    if nor is None: gx, gy = slopes(H, W); gx = gx.clamp(-3, 3); gy = gy.clamp(-3, 3)
    else: gx, gy = -nor[0]/nor[2].clamp(min=.2), -nor[1]/nor[2].clamp(min=.2)
    lo, hi = torch.quantile(H.flatten()[::37], torch.tensor([.002, .998], device=dev)); hn = ((H-lo)/(hi-lo+1e-9)).clamp(0, 1)
    z = 1/(1+gx*gx+gy*gy).sqrt(); stack = torch.cat([col.clamp(.004, .95), torch.stack([-gx*z, -gy*z, z, A.clamp(aomin, 1), (rough if torch.is_tensor(rough) else torch.full_like(H, rough)).clamp(.05, 1), hn, var if var is not None else torch.full_like(H, .5)])])
    d = torch.nn.functional.interpolate(stack[None], size=(OUTN, OUTN), mode='area')[0]
    np.save(f'{OUT}/{name}.{layer}.npy', d.half().cpu().numpy()); return dict(relief=float(hi-lo))

def preview(name, layers=(0,), sun=(-.55, .45, .7), scale=1, W=1., Hm=None, sunE=3.2, sky=(.75, .9, 1.15)):
    """quick relight with height-field shadows, so that I can judge without the engine"""
    ims = []
    for l in layers:
        d = torch.from_numpy(np.load(f'{OUT}/{name}.{l}.npy').astype(np.float32)).to(dev); n = torch.nn.functional.normalize(d[3:6], dim=0); s = torch.tensor(sun, device=dev); s = s/s.norm(); h = d[8]*(Hm or .02); sh = torch.ones_like(h); px = W/OUTN
        for k in range(1, 40):
            L = k*1.0; dx, dy = round(float(s[0]/s[:2].norm())*L), round(float(s[1]/s[:2].norm())*L); D = math.hypot(dx, dy)*px
            if D: sh = torch.minimum(sh, 1-((torch.roll(h, (-dy, -dx), (0, 1))-h-D*float(s[2]/s[:2].norm()))/(.0015+D*.05)).clamp(0, 1))
        c = d[:3]*((n*s[:, None, None]).sum(0).clamp(min=0)*sh*sunE*torch.tensor([1., .93, .82], device=dev)[:, None, None]+d[6]*torch.tensor(sky, device=dev)[:, None, None]*.8)
        c = c*.62; c = (c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); ims.append(srgb(c.clamp(0, 1)).permute(1, 2, 0).flip(0).cpu().numpy())
    return np.concatenate(ims, 1)
