"""Valley data for the browser, gen/valley/*. Everything is north up, row 0 = north, campus metres.
  python geo/valley/export.py heights | canopy | colour | far | seasons | mesh | index | all
heights  g0 4 m, g1 16 m, g2 64 m ground: 16 bit code = (z - 80) / 0.05, zigzag of the left/up difference, low bytes then high bytes, deflate. Ground under water is the bed.
canopy   c/<col>_<row>.webp  1024 m tiles, 2 m texels, height above ground of trees (and of buildings outside the town job's area) in 0.2 m steps; c1.webp 8 m, c2.webp 32 m
colour   a/<col>_<row>.ktx2  1024 m tiles at 1 m, late October albedo, sRGB; far: a1.ktx2 8 m, a2.ktx2 32 m; k0.ktx2 4 m, k1.ktx2 16 m: r evergreen, g built or paved, b water
seasons  s.ktx2 array of 12 (2048 px): L1 then L2, each spring tree, spring ground, summer tree, summer ground, leafless tree, leafless ground
mesh     mesh.bin.z  the hull: a graded grid that lies on the ground and over every tree top. The shader looks for the real surface below it."""
import sys, json, zlib, subprocess, shutil, time, numpy as np, rasterio, cv2, concurrent.futures as cf
from numba import njit, prange
from scipy import ndimage as ndi
from PIL import Image
from grid import *
Image.MAX_IMAGE_PIXELS = None
OUT = f"{GEN}/valley"; TMP = os.path.expanduser("~/scratch/valley/tmp"); KTX = os.path.expanduser("~/opt/ktx/bin/ktx")
for d in (OUT, f"{OUT}/a", f"{OUT}/c", TMP): os.makedirs(d, exist_ok=True)
t0 = time.time(); log = lambda *a: print(f"{time.time()-t0:5.0f}s", *a, flush=True)
def rd(n, b=1): return rasterio.open(f"{W}/{n}.tif").read(b)
def box(a, k): h, w = a.shape; return a.reshape(h//k, k, w//k, k).mean((1, 3))
Z0, ZS = 80.0, 0.05
TREES = (-2500, -2500, 3000, 2500)            # inside this rectangle the forest job draws every tree and the town job every house
def inset(big, l_big, small, l_small, ramp=0):
    """small (already at big's cell size) laid into big, blended over `ramp` cells at its edge."""
    r = (LEVELS[l_big][2]-LEVELS[l_big][0])/big.shape[1]; i = int(round((LEVELS[l_small][0]-LEVELS[l_big][0])/r)); j = int(round((LEVELS[l_big][3]-LEVELS[l_small][3])/r)); n = small.shape[0]; w = np.ones((n, n), "float32")
    if ramp: e = np.minimum(np.arange(n), np.arange(n)[::-1]); q = np.clip(np.minimum.outer(e, e)/ramp, 0, 1); w = np.minimum(np.clip(e/ramp, 0, 1)[None], np.clip(e/ramp, 0, 1)[:, None]).astype("float32")
    big[j:j+n, i:i+n] = small*w+big[j:j+n, i:i+n]*(1-w); return big
def grounds():
    lv = {}
    for l in ("L0", "L1"): lv[l] = rasterio.open(os.path.expanduser(f"~/data/world/water/level_{l}.tif")).read(1)
    g0 = rd("ground_L0"); c = rd("chm_L0"); g0 = np.where(c > 2, cv2.GaussianBlur(g0, (0, 0), 1.5), g0); w = np.isfinite(lv["L0"]); g0 = np.where(w, np.minimum(g0, lv["L0"]-2.0), np.maximum(g0, 0)); g0 = box(g0, 2)
    g1 = rd("ground_L1"); w = np.isfinite(lv["L1"]); g1 = np.where(w, np.minimum(g1, lv["L1"]-2.0), g1); g1 = box(g1, 2); g1 = inset(g1, "L1", box(g0, 4), "L0", 12); g2 = box(rd("ground_L2"), 2); g2 = inset(g2, "L2", box(g1, 4), "L1", 6)
    return g0.astype("float32"), g1.astype("float32"), g2.astype("float32")
def put16(name, a):
    q = np.clip(np.round((a-Z0)/ZS), 0, 65535).astype("int32"); d = q.copy(); d[:, 1:] -= q[:, :-1]; d[1:, 1:] = q[1:, 1:]-q[1:, :-1]-q[:-1, 1:]+q[:-1, :-1]; d[1:, 0] = q[1:, 0]-q[:-1, 0]
    z = ((d << 1) ^ (d >> 31)) & 65535; b = np.concatenate([(z & 255).astype("uint8").ravel(), (z >> 8).astype("uint8").ravel()]); open(f"{OUT}/{name}.bin.z", "wb").write(zlib.compress(b.tobytes(), 9)); log(name, a.shape, os.path.getsize(f"{OUT}/{name}.bin.z")//1024, "KB", a.min(), a.max())
def heights():
    for n, a in zip(("g0", "g1", "g2"), grounds()): np.save(f"{TMP}/{n}.npy", a); put16(n, a)
def canopies():
    c = rd("can_L0"); b = rd("bldh_L0"); x0, y0, x1, y1, r = LEVELS["L0"]; core = np.zeros(c.shape, bool); core[int((y1-TREES[3])/r):int((y1-TREES[1])/r), int((TREES[0]-x0)/r):int((TREES[2]-x0)/r)] = True
    c = np.maximum(c, np.where(b > 2, b, 0)); c[c < .8] = 0
    k = np.where(rd("cover_L1") == 0, 0, 1); c1 = rd("chm_L1")*.88; c1 = inset(c1, "L1", box(c, 4), "L0", 24); cov = rd("cover_L2"); c2 = cv2.GaussianBlur(np.where(cov == 10, 17., 0).astype("float32"), (0, 0), .7); c2 = inset(c2, "L2", box(c1, 4), "L1", 12); return c.astype("float32"), c1.astype("float32"), c2.astype("float32")
def wp(a, f, q=2): Image.fromarray(np.clip(np.round(a*5/q)*q, 0, 255).astype("uint8")).convert("RGB").save(f, lossless=True, quality=70, method=4)      # steps of 0.4 m: finer ones are noise and cost a third more
def canopy():
    C = canopies(); [np.save(f"{TMP}/c{i}.npy", a) for i, a in enumerate(C)]; jobs = []
    for r in range(12):
        for q in range(12):
            a = C[0][r*512:r*512+512, q*512:q*512+512]; f = f"{OUT}/c/{q}_{r}.webp"
            if a.max() < .8: os.path.exists(f) and os.remove(f); continue
            jobs.append((a, f))
    jobs += [(C[1], f"{OUT}/c1.webp"), (C[2], f"{OUT}/c2.webp")]
    with cf.ThreadPoolExecutor(12) as ex: list(ex.map(lambda t: wp(*t), jobs))
    log("canopy", len(jobs), "files", sum(os.path.getsize(f) for _, f in jobs)//1024, "KB")
def ktx(files, out, fmt="R8G8B8_SRGB", enc="--encode basis-lz --clevel 2 --qlevel 200", extra=""):
    r = subprocess.run(f"{KTX} create --format {fmt} --assign-tf {'srgb' if 'SRGB' in fmt else 'linear'} --generate-mipmap {enc} {extra} {' '.join(files)} {out}", shell=True, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-500:]; return os.path.getsize(out)
def skip():
    """m.webp: how high above the ground anything stands within one cell around a cell (12 m, 32 m, 128 m), so that rays can cross open space in long steps. Three pictures side by side."""
    o = []
    for i, l in enumerate(("L0", "L1", "L2")):
        c = np.load(f"{TMP}/c{i}.npy"); g = np.load(f"{TMP}/g{i}.npy"); n = c.shape[0]; k = n//1024; g = cv2.resize(g, (n, n), interpolation=cv2.INTER_LINEAR); r = lambda a: a[:1024*k, :1024*k].reshape(1024, k, 1024, k)
        if n % 1024: a = cv2.resize(np.arange(n, dtype="float32")[None], (1024, 1), interpolation=cv2.INTER_NEAREST)
        t = r(g+c).max((1, 3)); lo = r(g).min((1, 3)); t = cv2.dilate(t, np.ones((3, 3))); lo = cv2.erode(lo, np.ones((3, 3))) if i else lo; o.append(np.clip(np.ceil(np.maximum(t-lo, 0)+.2)*5, 0, 255).astype("uint8")); log("skip", l, k, np.percentile(o[-1]/5, [5, 50, 95]))
    Image.fromarray(np.hstack(o)).convert("RGB").save(f"{OUT}/m.webp", lossless=True, quality=70, method=4); log("m.webp", os.path.getsize(f"{OUT}/m.webp")//1024, "KB")
def colour():
    a = np.moveaxis(rasterio.open(f"{W}/alb_L0.tif").read(), 0, -1); lv = np.isfinite(rasterio.open(os.path.expanduser("~/data/world/water/level_L0.tif")).read(1)); jobs = []
    for r in range(12):
        for q in range(12):
            f = f"{OUT}/a/{q}_{r}.ktx2"
            if lv[r*512:r*512+512, q*512:q*512+512].mean() > .985: os.path.exists(f) and os.remove(f); continue
            jobs.append((r, q, f))
    def one(t):
        r, q, f = t; p = f"{TMP}/a_{q}_{r}.png"; cv2.imwrite(p, a[r*1024:r*1024+1024, q*1024:q*1024+1024, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); n = ktx([p], f, extra="--threads 1"); os.remove(p); return n
    with cf.ThreadPoolExecutor(12) as ex: s = list(ex.map(one, jobs))
    log("colour", len(s), "tiles", sum(s)//1024, "KB")
def png(n, a): cv2.imwrite(f"{TMP}/{n}.png", a[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); return f"{TMP}/{n}.png"
def rgb(n): return np.moveaxis(rasterio.open(f"{W}/{n}.tif").read(), 0, -1)
def far():
    log("a12", ktx([png("a1", rgb("alb_L1")), png("a2", rgb("alb_L2"))], f"{OUT}/a12.ktx2", extra="--layers 2")//1024, "KB")
    k = rgb("kinds_L1"); k = cv2.resize(k, (2048, 2048), interpolation=cv2.INTER_AREA); u = "--encode uastc --uastc-quality 1 --uastc-rdo --uastc-rdo-l 1.5 --zstd 18"
    log("k0", ktx([png("k0", rgb("kinds_L0"))], f"{OUT}/k0.ktx2", "R8G8B8_UNORM", u)//1024, "KB"); log("k1", ktx([png("k1", k)], f"{OUT}/k1.ktx2", "R8G8B8_UNORM", u)//1024, "KB")
def seasons():
    F = [png(f"s_{l}_{s}_{n}", rgb(f"sea_{s}_{n}_{l}")) for l in ("L1", "L2") for s in ("spring", "summer", "bare") for n in ("tree", "ground")]; log("seasons", ktx(F, f"{OUT}/s.ktx2", extra="--layers 12")//1024, "KB")
# --------------------------------------------------------------------------------------------------------------- mesh
def drop(x, y): d2 = x*x+y*y; d = np.sqrt(d2); t = np.clip((d-2400)/1800, 0, 1); return d2/14.9e6*t*t*(3-2*t)
def rdist(x0, y0, x1, y1, R=CORE):
    dx = np.maximum(np.maximum(R[0]-x1, x0-R[2]), 0); dy = np.maximum(np.maximum(R[1]-y1, y0-R[3]), 0); return np.hypot(dx, dy)
@njit(cache=True)
def _lift(cx, cy, cs, vid, vz, up_, T0, T1, T2, L, tree):
    """How far each corner has to rise so that no point of the surface sticks out. Every cell is a fan of 8 (missing edge points are the mean of their ends)."""
    worst = 0.0
    for c in range(len(cx)):
        s = cs[c]; x0 = cx[c]; y0 = cy[c]; z = np.empty(9)
        for k in range(9): z[k] = vz[vid[c, k]] if vid[c, k] >= 0 else np.nan
        # 0 sw 1 se 2 ne 3 nw 4 s 5 e 6 n 7 w 8 centre
        for k, a, b in ((4, 0, 1), (5, 1, 2), (6, 2, 3), (7, 3, 0)):
            if vid[c, k] < 0: z[k] = .5*(z[a]+z[b])
        ce = vid[c, 8] >= 0
        if not ce: z[8] = .5*(z[0]+z[2])
        if x0 >= L[0, 0] and y0 >= L[0, 1] and x0+s <= L[0, 2] and y0+s <= L[0, 3]: T, li = T0, 0
        elif x0 >= L[1, 0] and y0 >= L[1, 1] and x0+s <= L[1, 2] and y0+s <= L[1, 3]: T, li = T1, 1
        else: T, li = T2, 2
        r = L[li, 4]; i0 = int(np.floor((x0-L[li, 0])/r)); i1 = int(np.ceil((x0+s-L[li, 0])/r)); j0 = int(np.floor((L[li, 3]-y0-s)/r)); j1 = int(np.ceil((L[li, 3]-y0)/r)); st = max(1, (i1-i0)//64)
        for j in range(max(j0, 0), min(j1+1, T.shape[0]), st):
            for i in range(max(i0, 0), min(i1+1, T.shape[1]), st):
                u = (L[li, 0]+(i+.5)*r-x0)/s; v = (L[li, 3]-(j+.5)*r-y0)/s; u = min(max(u, 0.), 1.); v = min(max(v, 0.), 1.); t = T[j, i]
                if ce:
                    du = u-.5; dv = v-.5
                    if abs(du) > abs(dv): e, (a, b), q = (5, (1, 2), v) if du > 0 else (7, (0, 3), v)
                    else: e, (a, b), q = (6, (3, 2), u) if dv > 0 else (4, (0, 1), u)
                    m = max(abs(du), abs(dv))*2; w8 = 1-m
                    # inside the triangle centre, a or b, edge middle
                    p = .5+((q-.5)/m if m > 1e-6 else 0.); 
                    if p < .5: wa, wb, we = (1-2*p)*m, 0., 2*p*m
                    else: wa, wb, we = 0., (2*p-1)*m, (2-2*p)*m
                    ids = (8, a, b, e); ws = (w8, wa, wb, we)
                else:
                    if u >= v: ids = (0, 1, 2, 2); ws = (1-u, u-v, v, 0.)
                    else: ids = (0, 2, 3, 3); ws = (1-v, u, v-u, 0.)
                h = 0.; n2 = 0.
                for k in range(4): h += z[ids[k]]*ws[k]; n2 += ws[k]*ws[k]
                f = t-h
                if f > 0.02:
                    worst = max(worst, f)
                    for k in range(4):
                        g = f*ws[k]/n2; o = ids[k]
                        if vid[c, o] >= 0: up_[vid[c, o]] = max(up_[vid[c, o]], g)
                        elif o >= 4:
                            a2, b2 = ((0, 1), (1, 2), (2, 3), (3, 0))[o-4]; up_[vid[c, a2]] = max(up_[vid[c, a2]], g); up_[vid[c, b2]] = max(up_[vid[c, b2]], g)
    return worst
def mesh():
    G = [np.load(f"{TMP}/g{i}.npy") for i in range(3)]; C = [np.load(f"{TMP}/c{i}.npy") for i in range(3)]
    # what has to be covered, at 2 m, 8 m, 32 m; inside the forest job's rectangle only the ground
    def top(g, c, l, k):
        n = c.shape[0]; gg = cv2.resize(g, (n, n), interpolation=cv2.INTER_LINEAR); r = (LEVELS[l][2]-LEVELS[l][0])/n; x = LEVELS[l][0]+(np.arange(n)+.5)*r; y = LEVELS[l][3]-(np.arange(n)+.5)*r; m = (x > TREES[0]+3) & (x < TREES[2]-3); q = (y > TREES[1]+3) & (y < TREES[3]-3); c = c.copy(); c[np.ix_(q, m)] = 0
        return (gg+c+np.where(c > 0, .3, .05)-0.0).astype("float32")
    T = [top(G[0], C[0], "L0", 2), top(G[1], C[1], "L1", 2), top(G[2], C[2], "L2", 2)]
    X0, Y0, X1, Y1, _ = LEVELS["L2"]; size_ = X1-X0; K = 8; split = {}                       # level k: cells of 8 * 2^k metres
    rough = {}
    for k in range(1, 5):                                                                        # refine where the ground itself bends
        s = 8*2**k; n = int(12288/s); g = G[0]; q = cv2.resize(cv2.resize(g, (n, n), interpolation=cv2.INTER_AREA), (3072, 3072), interpolation=cv2.INTER_LINEAR); rough[k] = np.abs(g-q).reshape(n, s//4, n, s//4).max((1, 3))
    for k in range(1, K+1):
        s = 8*2**k; n = int(size_/s); x = X0+np.arange(n)*s; y = Y1-(np.arange(n)+1)*s; d = rdist(x[None], y[:, None], x[None]+s, y[:, None]+s); m = s > np.clip(d/60, 8, 1e9)*1.001
        if k in rough:
            i = int((LEVELS["L0"][0]-X0)/s); j = int((Y1-LEVELS["L0"][3])/s); q = rough[k]; h = q.shape[0]; dd = d[j:j+h, i:i+h]; m[j:j+h, i:i+h] = (m[j:j+h, i:i+h] & (dd > 1200)) | (q > np.maximum(.35, dd*.0012)) | ((s > 32) & (dd < 1200))
        split[k] = m
    for k in range(2, K+1):
        a = split[k-1]; b = a.copy(); b[1:] |= a[:-1]; b[:-1] |= a[1:]; b[:, 1:] |= a[:, :-1]; b[:, :-1] |= a[:, 1:]; n = split[k].shape[0]; split[k] |= b.reshape(n, 2, n, 2).any((1, 3))
    lake = np.isfinite(rasterio.open(os.path.expanduser("~/data/world/water/level_L1.tif")).read(1)); cx, cy, cs = [], [], []; ex = np.ones(split[K].shape, bool)
    for k in range(K, -1, -1):
        s = 8*2**k; leaf = ex & ~split[k] if k else ex; j, i = np.nonzero(leaf); cx.append(X0+i*s); cy.append(Y1-(j+1)*s); cs.append(np.full(len(i), s, "float64"))
        if k: ex = np.repeat(np.repeat(ex & split[k], 2, 0), 2, 1)
    cx, cy, cs = map(np.concatenate, (cx, cy, cs)); inside = (cx >= CORE[0]+4) & (cy >= CORE[1]+4) & (cx+cs <= CORE[2]-4) & (cy+cs <= CORE[3]-4)
    # nothing to draw below deep open water
    lk = cv2.erode(lake.astype("uint8"), np.ones((7, 7))) > 0; S = np.pad(lk.astype("int64").cumsum(0).cumsum(1), ((1, 0), (1, 0))); a, b = LEVELS["L1"][0], LEVELS["L1"][3]; i0 = np.clip(((cx-a)/8).astype(int), 0, 4096); i1 = np.clip(((cx+cs-a)/8).astype(int), 0, 4096); j0 = np.clip(((b-cy-cs)/8).astype(int), 0, 4096); j1 = np.clip(((b-cy)/8).astype(int), 0, 4096); wet = (S[j1, i1]-S[j0, i1]-S[j1, i0]+S[j0, i0]) >= (cs/8)**2-.5
    keep = ~inside & ~wet & (np.hypot(cx+cs/2, cy+cs/2) < 66000); cx, cy, cs = cx[keep], cy[keep], cs[keep]; log("cells", len(cx), dict(zip(*[v.tolist() for v in np.unique(cs, return_counts=True)])))
    key = lambda x, y: ((x-X0)/4).astype("int64")*65536+((y-Y0)/4).astype("int64")
    cor = np.unique(np.concatenate([key(cx, cy), key(cx+cs, cy), key(cx+cs, cy+cs), key(cx, cy+cs)])); mid = [key(cx+cs/2, cy), key(cx+cs, cy+cs/2), key(cx+cs/2, cy+cs), key(cx, cy+cs/2)]; hm = [np.isin(m, cor) for m in mid]; fan = np.any(hm, 0)
    V = np.unique(np.concatenate([cor, key(cx+cs/2, cy+cs/2)[fan]])); vid = np.full((len(cx), 9), -1, "int64"); f = lambda k: np.searchsorted(V, k)
    for q, k in enumerate((key(cx, cy), key(cx+cs, cy), key(cx+cs, cy+cs), key(cx, cy+cs))): vid[:, q] = f(k)
    for q in range(4): vid[hm[q], 4+q] = f(mid[q][hm[q]])
    vid[fan, 8] = f(key(cx+cs/2, cy+cs/2)[fan]); vx = X0+(V//65536)*4.0; vy = Y0+(V % 65536)*4.0; L = np.array([[*LEVELS["L0"][:4], 2], [*LEVELS["L1"][:4], 8], [*LEVELS["L2"][:4], 32]], "float64")
    def at(x, y):
        z = np.zeros(len(x))
        for g, l in ((G[2], "L2"), (G[1], "L1"), (G[0], "L0")):
            r = (LEVELS[l][2]-LEVELS[l][0])/g.shape[0]; m = (x >= LEVELS[l][0]) & (x <= LEVELS[l][2]) & (y >= LEVELS[l][1]) & (y <= LEVELS[l][3]); z[m] = ndi.map_coordinates(g, [np.clip((LEVELS[l][3]-y[m])/r-.5, 0, g.shape[0]-1), np.clip((x[m]-LEVELS[l][0])/r-.5, 0, g.shape[0]-1)], order=1)
        return z
    vz = at(vx, vy); log("vertices", len(V)); base = vz.copy()
    for it in range(14):
        u = np.zeros(len(V)); w = _lift(cx, cy, cs, vid, vz, u, T[0], T[1], T[2], L, 0); vz += u*(1.0 if it < 12 else 1.4)
        if it in (0, 3, 13): log("lift", it, "worst", round(w, 2), "mean height over ground", round(float((vz-base).mean()), 2))
    # triangles, grouped by blocks for culling
    tri = []; ctr = []
    n = ~fan; tri.append(np.stack([vid[n, 0], vid[n, 1], vid[n, 2]], 1)); tri.append(np.stack([vid[n, 0], vid[n, 2], vid[n, 3]], 1)); ow = [np.flatnonzero(n)]*2
    for q, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):
        m = fan & hm[q]; tri += [np.stack([vid[m, 8], vid[m, a], vid[m, 4+q]], 1), np.stack([vid[m, 8], vid[m, 4+q], vid[m, b]], 1)]; ow += [np.flatnonzero(m)]*2; m = fan & ~hm[q]; tri.append(np.stack([vid[m, 8], vid[m, a], vid[m, b]], 1)); ow.append(np.flatnonzero(m))
    tri = np.concatenate(tri); ow = np.concatenate(ow); B = np.clip(cs*64, 1024, 65536); bk = (np.log2(B).astype("int64") << 40)+(((cx-X0)//B).astype("int64") << 20)+((cy-Y0)//B).astype("int64"); tb = bk[ow]; o = np.argsort(tb, kind="stable"); tri, tb = tri[o], tb[o]; cut = np.r_[0, np.flatnonzero(np.diff(tb))+1, len(tb)]; head, blob = [], []
    vz -= drop(vx, vy)
    for a, b in zip(cut[:-1], cut[1:]):
        t = tri[a:b]; u, inv = np.unique(t, return_inverse=True); assert len(u) < 65536; ox, oy = vx[u].min(), vy[u].min(); q = np.stack([(vx[u]-ox)/4, (vy[u]-oy)/4, (vz[u]+900)/.05], 1).round().astype("int64"); assert q.max() < 65536 and q.min() >= 0
        head.append([ox, oy, len(u), len(t), round(float(vz[u].min()), 1), round(float(vz[u].max()), 1), float(vx[u].max()), float(vy[u].max())]); blob += [q.astype("uint16").T.tobytes(), inv.reshape(-1, 3).astype("uint16").tobytes()]
    raw = b"".join(blob); open(f"{OUT}/mesh.bin.z", "wb").write(zlib.compress(raw, 9)); json.dump(head, open(f"{OUT}/mesh.json", "w")); log("mesh", len(head), "blocks", len(tri), "triangles", len(raw)//1024, "KB raw", os.path.getsize(f"{OUT}/mesh.bin.z")//1024, "KB packed")
def index():
    t = lambda d, e: sorted(f[:-len(e)] for f in os.listdir(f"{OUT}/{d}") if f.endswith(e)); size_ = {f: os.path.getsize(f"{OUT}/{f}") for f in os.listdir(OUT) if os.path.isfile(f"{OUT}/{f}") and f != "index.json"}
    json.dump(dict(version=1, stamp=int(time.time()), levels={k: v[:4] for k, v in LEVELS.items()}, z0=Z0, zs=ZS, trees=TREES, core=CORE, tile=1024, colour=t("a", ".ktx2"), canopy=t("c", ".webp"), mesh=json.load(open(f"{OUT}/mesh.json")), bytes=size_), open(f"{OUT}/index.json", "w"), separators=(",", ":")); log("index", sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)//1024, "KB in all")
if __name__ == "__main__":
    A = dict(heights=heights, canopy=canopy, skip=skip, colour=colour, far=far, seasons=seasons, mesh=mesh, index=index)
    for s in (list(A) if sys.argv[1:] == ["all"] else sys.argv[1:]): A[s]()
