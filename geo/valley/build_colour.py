"""Valley colour as real albedo, without baked sun or shadow.
  python geo/valley/build_colour.py sun     sun position of the flight, from its shadows (check only)
  python geo/valley/build_colour.py align   moves the aerial onto the lidar crowns (trees lean in the picture)   -> naip_aligned.npy (1 m, uint8)
  python geo/valley/build_colour.py c0      late October at 1 m: 2022-10-21 NAIP, scaled to Sentinel-2 surface reflectance of the next day, light taken out -> alb_L0.tif (sRGB code values)
  python geo/valley/build_colour.py kinds   what each cell is: evergreen share, built or paved, water                -> kinds_L0.tif (4 m), kinds_L1.tif (8 m)
  python geo/valley/build_colour.py far     L1 8 m and L2 32 m late October albedo                                  -> alb_L1.tif, alb_L2.tif
  python geo/valley/build_colour.py seasons spring, summer, leafless: colour of tree tops and of open ground apart  -> sea_<season>_<tree|ground>_<L1|L2>.tif
The light model here (light()) is the same as in web/src/world/valley/shader.ts: what is divided out here is put back there."""
import sys, numpy as np, rasterio, cv2, time, math
from numba import njit, prange
from scipy import ndimage as ndi
from rasterio.windows import from_bounds
from grid import *
import vec
t0 = time.time(); log = lambda *a: print(f"{time.time()-t0:5.0f}s", *a, flush=True)
def rd(n, b=1): return rasterio.open(f"{W}/{n}.tif").read(b)
def wr(n, a, l, r=None, dt="float32"):
    a = a if a.ndim == 3 else a[..., None]
    with rasterio.open(f"{W}/{n}.tif", "w", **profile(l, r, count=a.shape[2], dtype=dt)) as o:
        for i in range(a.shape[2]): o.write(a[..., i].astype(dt), i+1)
LUT = np.array([v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in np.arange(256)/255], "float32")
def lin(a): return LUT[a]
def enc(l): l = np.clip(l, 0, 1); return np.where(l < .0031308, l*12.92, 1.055*l**(1/2.4)-.055)
def enc8(l): return np.clip(enc(l)*255+.5, 0, 255).astype("uint8")
def gauss(a, s): return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT)
def down(a, k): return cv2.resize(a, (a.shape[1]//k, a.shape[0]//k), interpolation=cv2.INTER_AREA)
def up(a, shape): return cv2.resize(a, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)
def mip(a, k): return up(down(a, 2**k), a.shape) if k else a          # what textureLod(map, uv, k) gives
def blurm(v, m, s, k=8):
    """Mean of v over mask m within about s pixels (done on a k times coarser grid)."""
    d = down(m.astype("float32"), k); n = down(v*(m[..., None] if v.ndim == 3 else m).astype("float32"), k); d = gauss(d, s/k); n = gauss(n, s/k); r = n/np.maximum(d, 1e-5)[..., None] if v.ndim == 3 else n/np.maximum(d, 1e-5)
    return r, d
FLIGHT = (196.0, 34.5); S2SUN = (165.0, 35.0); DIRECT = 0.82; WRAP = 0.35
@njit(parallel=True, fastmath=True)
def cast(h, r, az, el, n, step, soft=1.2):
    """Sun visibility 0..1 (soft over about a metre) on a height field. az from north clockwise, el, degrees."""
    H, W_ = h.shape; dx = math.sin(math.radians(az))*step/r; dy = -math.cos(math.radians(az))*step/r; up = math.tan(math.radians(el))*step; o = np.ones((H, W_), np.float32)
    for j in prange(H):
        for i in range(W_):
            z = h[j, i]+0.15; v = 1.0
            for k in range(1, n):
                x = i+dx*k; y = j+dy*k; a = int(x); b = int(y)
                if a < 0 or b < 0 or a >= W_-1 or b >= H-1: break
                u = x-a; w = y-b; q = (h[b, a]*(1-u)+h[b, a+1]*u)*(1-w)+(h[b+1, a]*(1-u)+h[b+1, a+1]*u)*w
                c = 1-(q-(z+up*k))/soft
                if c < v: v = c
                if v <= 0: v = 0.0; break
            o[j, i] = v
    return o
def ndotl(h, r, az, el):
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*r); gy = (np.roll(h, 1, 0)-np.roll(h, -1, 0))/(2*r)          # east, north
    a, e = math.radians(az), math.radians(el); n = 1/np.sqrt(1+gx*gx+gy*gy); return (-gx*math.sin(a)*math.cos(e)-gy*math.cos(a)*math.cos(e)+math.sin(e))*n
def openness(c):
    """How much sky a point on the canopy or beside it sees, from blurred canopy height."""
    return np.clip(1-0.045*np.maximum(mip(c, 2)-c, 0)-0.022*np.maximum(mip(c, 4)-c, 0), .22, 1)
def light(g, c, sun):
    """Light on the top surface over light on open level ground: sun with shadows, wrap light in leaves, sky."""
    h = g+c; nl = ndotl(h, 2.0, *sun); s = math.sin(math.radians(sun[1])); t = np.clip((c-1)/2, 0, 1); w = WRAP*t; nl = np.clip((nl+w)/(1+w), 0, 1)
    v = cast(h.astype("float32"), 2.0, sun[0], sun[1], 40, 2.0); return (DIRECT*nl/s*v+(1-DIRECT)*openness(c)).astype("float32"), v
# ---------------------------------------------------------------------------------------------------------------- sun
def sun():
    d = rasterio.open(f"{W}/naip_autumn.tif"); R = 2.0; g, c, b = rd("ground_L0"), rd("can_L0"), rd("bldh_L0")
    for name, (cx, cy) in dict(west=(-4900, 400), inlet=(-2300, 300), south=(-3500, -3000), campus=(600, 200), north=(500, 4500), nw=(-6200, 5500)).items():
        S = 700; a = lin(np.moveaxis(d.read(window=from_bounds(cx-S, cy-S, cx+S, cy+S, d.transform))[:3], 0, -1)).mean(-1); a = down(a, 2)
        x0, y0, x1, y1, _ = LEVELS["L0"]; j, i = int((y1-(cy+S))/2), int((cx-S-x0)/2); s = (slice(j, j+S), slice(i, i+S)); h = (g+np.maximum(c, b))[s]; op = (np.maximum(c, b)[s] < .7); lg = np.log(a+.01); best = []
        for az in range(150, 236, 5):
            for el in range(22, 42, 3): best.append((np.corrcoef(cast(h, R, az, el, 40, 2.0)[op], lg[op])[0, 1], az, el))
        best.sort(reverse=True); _, az0, el0 = best[0]
        for az in range(az0-4, az0+5, 2):
            for el in range(el0-2, el0+3): best.append((np.corrcoef(cast(h, R, az, el, 40, 2.0)[op], lg[op])[0, 1], az, el))
        best.sort(reverse=True); print(name, "best corr %.3f azimuth %d elevation %d" % best[0], flush=True)
# -------------------------------------------------------------------------------------------------------------- align
def align():
    d = rasterio.open(f"{W}/naip_autumn.tif"); a = np.moveaxis(d.read(), 0, -1); H = a.shape[0]
    g, c, b = rd("ground_L0"), rd("can_L0"), rd("bldh_L0"); c = np.maximum(c, b); sim, _ = light(g, c, FLIGHT); sim = cv2.resize(sim, (H, H), interpolation=cv2.INTER_LINEAR)
    lum = lin(a[..., :3]).mean(-1); hp = lambda q: q-gauss(q, 12); A = hp(np.log(lum+.01)); B = hp(np.log(sim+.05)); A /= np.sqrt(gauss(A*A, 40)+1e-4); B /= np.sqrt(gauss(B*B, 40)+1e-4); log("filtered")
    N = 512; st = 256; K = (H-N)//st+1; win = np.outer(np.hanning(N), np.hanning(N)).astype("float32"); D = np.zeros((K, K, 3), "float32"); R = 9
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        j, i = p; s = (slice(j*st, j*st+N), slice(i*st, i*st+N)); fa = np.fft.rfft2(A[s]*win); fb = np.fft.rfft2(B[s]*win); q = np.fft.irfft2(fa*np.conj(fb)); q = np.fft.fftshift(q)[N//2-R:N//2+R+1, N//2-R:N//2+R+1]; q /= win.__pow__(2).sum()
        m = np.unravel_index(q.argmax(), q.shape); pk = q[m]; dy, dx = m[0]-R, m[1]-R
        if 0 < m[0] < 2*R and 0 < m[1] < 2*R:
            f = lambda l, c_, r: 0.5*(l-r)/(l-2*c_+r+1e-9); dy += f(q[m[0]-1, m[1]], pk, q[m[0]+1, m[1]]); dx += f(q[m[0], m[1]-1], pk, q[m[0], m[1]+1])
        D[j, i] = dx, dy, max(pk, 0)
    with ThreadPoolExecutor(12) as ex: list(ex.map(one, [(j, i) for j in range(K) for i in range(K)]))
    log("shift px median", np.median(D[..., 0]).round(2), np.median(D[..., 1]).round(2), "p5 p95", np.percentile(D[..., 0], [5, 95]).round(1), np.percentile(D[..., 1], [5, 95]).round(1), "peak", np.percentile(D[..., 2], [10, 50, 90]).round(2))
    w = np.clip(D[..., 2]-.08, 0, 1)**2; med = np.stack([ndi.median_filter(D[..., k], 3) for k in (0, 1)], -1); w *= np.exp(-((D[..., :2]-med)**2).sum(-1)/2)
    F = np.stack([gauss(D[..., k]*w, 1.2) for k in (0, 1)], -1)/(gauss(w, 1.2)[..., None]+1e-6)
    yy, xx = np.mgrid[0:H, 0:H].astype("float32"); u = (xx-N/2)/st; v = (yy-N/2)/st; fx = cv2.remap(F[..., 0], u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); fy = cv2.remap(F[..., 1], u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    o = np.stack([cv2.remap(a[..., k], xx+fx, yy+fy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for k in range(4)], -1); np.save(f"{W}/naip_aligned.npy", o); np.save(f"{W}/naip_shift.npy", F); log("aligned")
# ----------------------------------------------------------------------------------------------------------------- c0
def fit(x, y, w, n=4):
    """y (n,3) from x (n,3) plus offset, least squares with outliers weighted down."""
    X = np.c_[x, np.ones(len(x))]
    for _ in range(n):
        M = np.linalg.lstsq(X*w[:, None]**.5, y*w[:, None]**.5, rcond=None)[0]; e = np.abs(X@M-y).mean(1); w = 1/(1+(e/(np.median(e)*2))**2)
    return M, 1-((X@M-y)**2).sum(0)/((y-y.mean(0))**2).sum(0)
def split3(c): g = np.log(np.maximum(c[..., 1], .003)); return np.stack([g, np.log(np.maximum(c[..., 0], .003))-g, np.log(np.maximum(c[..., 2], .003))-g], -1)
def join3(t): g = np.exp(t[..., 0]); return np.stack([g*np.exp(t[..., 1]), g, g*np.exp(t[..., 2])], -1)
def spread(p, y):
    """Least squares comes out pale, because two pictures never match exactly. Gives brightness and hue (as ratios) the spread they have in y."""
    a, b = split3(p), split3(y); ma, mb = np.median(a, 0), np.median(b, 0); iq = lambda t: np.percentile(t, 84, 0)-np.percentile(t, 16, 0); return ma, mb, np.clip(iq(b)/iq(a), .8, 1.6)
def c0():
    a = np.load(f"{W}/naip_aligned.npy"); H = a.shape[0]; src = rd("naip_autumn_src"); s2 = np.moveaxis(rasterio.open(f"{W}/s2_autumn_L0.tif").read(), 0, -1).astype("float32")[..., :4]/1e4; log("Sentinel gaps", int((~np.isfinite(s2)).any(-1).sum())); good = np.isfinite(s2).all(-1); s2 = np.where(good[..., None], np.maximum(np.nan_to_num(s2), .001), np.nanmedian(s2, (0, 1))).astype("float32"); L = lin(a[..., :3]); log("read")
    R = np.zeros_like(L); d8 = down(gauss(L, 5.5), 8); s8 = cv2.resize(src, (H//8, H//8), interpolation=cv2.INTER_NEAREST)
    for k in np.unique(src):
        m = (s8 == k) & good; idx = np.flatnonzero(m)[::7]; M, r2 = fit(d8.reshape(-1, 3)[idx], s2.reshape(-1, 4)[idx, :3], np.ones(len(idx))); log("source", k, "fit r2", r2.round(2), "\n", M.T.round(3)); ma, mb, g = spread(d8.reshape(-1, 3)[idx]@M[:3]+M[3], s2.reshape(-1, 4)[idx, :3]); log("spread of brightness, r/g, b/g", g.round(2)); q = src == k; R[q] = join3(mb+(split3(L[q]@M[:3].astype("float32")+M[3].astype("float32"))-ma)*g).astype("float32")
    R = np.maximum(R, .004); del L
    q = gauss(s2[..., :3], 2.5)/np.maximum(gauss(down(R, 8), 2.5), .003); q = np.clip(q, .4, 2.5); log("ratio to Sentinel p5 p50 p95", np.percentile(q, [5, 50, 95], axis=(0, 1)).round(2).tolist()); R *= up(q, (H, H))
    g, c, b = rd("ground_L0"), rd("can_L0"), rd("bldh_L0"); top = np.maximum(c, b); F, v = light(g, top, FLIGHT); F = up(F, (H, H)); v = up(v, (H, H)); T = up(c, (H, H)); lum = R.mean(-1); log("light", F.mean())
    tree = T > 1.5; near = up(cv2.dilate((c > 1.5).astype("float32"), np.ones((3, 3))), (H, H)) > .5
    # open ground: sunlit cells keep every detail, shaded ones take the colour of the nearest sunlit ground
    lit = (v > .9) & ~near & (lum > .45*up(gauss(down(lum, 8), 6), (H, H))); G = R/np.maximum(F, .15)[..., None]
    f, wsum = None, None
    for s, k in ((3, 1), (10, 4), (40, 8), (160, 16)):
        r, d = blurm(G, lit, s, k); r = up(r, (H, H)); d = np.clip(up(d, (H, H))*8, 0, 1)[..., None]
        if f is None: f, wsum = r*d, d
        else: f += r*d*(1-wsum); wsum = wsum+d*(1-wsum)
    f /= np.maximum(wsum, 1e-3); w = np.clip(gauss(lit.astype("float32"), 1.2)*1.6-.3, 0, 1)[..., None]; Ag = G*w+f*(1-w); log("ground", Ag[~tree].mean(0).round(3)); del G, f
    # tree tops: colour of the sunlit part of each crown (bright pixels count most), brightness set so that relighting returns the measured reflectance
    e = np.clip(lum/np.maximum(gauss(lum*tree, 4)/np.maximum(gauss(tree.astype("float32"), 4), .05), .004), 0, 3)**3*tree; n = gauss(e, 1.6)+1e-4; At = gauss(R*e[..., None], 1.6)/n[..., None]
    n0, _ = blurm(R, tree, 40, 8); n1, dd = blurm(At*F[..., None], tree, 40, 8); k = np.clip(n0/np.maximum(n1, .002), .3, 3); At *= up(k, (H, H)); log("crown gain", np.percentile(k[dd > .2], [5, 50, 95], axis=0).round(2).tolist())
    fine = np.clip((lum/np.maximum(F, .2))/np.maximum(gauss(lum/np.maximum(F, .2), 2.2), .004), .45, 1.9); At *= (1+.75*(fine-1))[..., None]; log("trees", At[tree].mean(0).round(3))
    x0, _, _, y1, _ = LEVELS["L0"]; q = slice(int(y1-2500+6), int(y1+2500-6)), slice(int(-2500-x0+6), int(3000-x0-6)); tree[q] = False       # real trees stand there, so show what lies under them
    o = np.where(tree[..., None], At, Ag); o = np.clip(o, .004, .85); wr("alb_L0", enc8(o), "L0", 1.0, "uint8"); log("alb_L0 written")
# -------------------------------------------------------------------------------------------------------------- kinds
def water_mask(l, r):
    P = [p for *_, p in vec.water()]; return vec.raster(P, l, r) > 0
def kinds():
    for l, r in (("L0", 4.0), ("L1", 8.0)):
        n = size(l)[0]*int(LEVELS[l][4]*1000)//int(r*1000); rs = lambda a: cv2.resize(a, (n, n), interpolation=cv2.INTER_LINEAR if a.shape[0] < n else cv2.INTER_AREA)
        bare = np.moveaxis(rasterio.open(f"{W}/s2_bare_{l}.tif").read(), 0, -1)[..., :4]/1e4; aut = np.moveaxis(rasterio.open(f"{W}/s2_autumn_{l}.tif").read(), 0, -1)[..., :4]/1e4; bare, aut = np.nan_to_num(bare).astype("float32"), np.nan_to_num(aut).astype("float32")
        nd = lambda s: (s[..., 3]-s[..., 0])/np.maximum(s[..., 3]+s[..., 0], .01); c = rs(rd(f"chm_{l}")); tree = np.clip((c-1)/2, 0, 1)
        ev = np.clip((nd(bare)-.42)/.22, 0, 1)*np.clip((.085-bare[..., 0])/.03, 0, 1); ev = rs(ev.astype("float32"))
        if l == "L0":   # single dark green crowns inside mixed woods, from the aerial
            a = lin(np.load(f"{W}/naip_aligned.npy")[..., :3]); a = gauss(a, 2); a = down(a, 4); gr = np.clip((a[..., 1]/np.maximum(a[..., 0], .003)-1.02)/.25, 0, 1)*np.clip((.11-a.mean(-1))/.05, 0, 1); ev = np.clip(ev*.55+gr*.75*np.clip(ev*2+.15, 0, 1), 0, 1)
        ev *= tree; w = water_mask(l, r).astype("float32"); w = np.maximum(w, rs((np.clip((.06-aut[..., 3])/.02, 0, 1)*np.clip((.05-aut[..., 0])/.02, 0, 1)).astype("float32"))*(c < .5))
        ndvi = rs(nd(aut).astype("float32")); built = np.clip((.38-ndvi)/.15, 0, 1)*(1-tree)*(1-w)*np.clip(rs((np.moveaxis(rasterio.open(f"{W}/cover_{l}.tif").read(), 0, -1)[..., 0] == 50).astype("float32"))*1.6, 0, 1)
        o = np.stack([ev, built, w], -1); wr(f"kinds_{l}", np.clip(o*255+.5, 0, 255), l, r, "uint8"); log(l, "evergreen share of trees", float(ev.sum()/tree.sum()), "built", float(built.mean()), "water", float(w.mean()))
# ---------------------------------------------------------------------------------------------------------------- far
HAZE = {"autumn": (0, 0, 0, 0), "autumn24": (-.002, -.005, -.008, 0), "summer": (.012, .014, .021, .01), "spring": (.007, .012, .014, .006), "bare": (.005, .008, .012, .004)}
def s2(se, l):
    a = np.moveaxis(rasterio.open(f"{W}/s2_{se}_{l}.tif").read(), 0, -1).astype("float32"); scl = np.nan_to_num(a[..., 4]); a = a[..., :4]/1e4-np.array(HAZE[se], "float32"); bad = np.isnan(a).any(-1) | np.isin(scl, (0, 1, 3, 8, 9, 10)); bad = cv2.dilate(bad.astype("uint8"), np.ones((5, 5))) > 0; return np.maximum(np.nan_to_num(a), .003), ~bad
def by_class(x, y, ok, cov, x_all):
    """x turned into y, one straight line per land cover class and band, learnt where both exist."""
    o = x_all.copy()
    for k in (10, 30, 40, 50, 60, 80, 90):
        m = ok & (cov == k); q = cov == k
        if m.sum() < 2000: continue
        for b in range(x.shape[-1]):
            u, v = x[..., b][m], y[..., b][m]; s = np.std(v)/max(np.std(u), 1e-4); s = np.clip(s, .4, 2.5); o[..., b][q] = np.maximum(v.mean()+(x_all[..., b][q]-u.mean())*s, .003)
    return o
def autumn(l):
    a, ok = s2("autumn", l); b, ok2 = s2("autumn24", l); cov = cv2.resize(rd(f"cover_{l}"), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST); f = by_class(b, a, ok & ok2, cov, b); w = gauss(cv2.erode(ok.astype("uint8"), np.ones((9, 9))).astype("float32"), 6)[..., None]*ok[..., None]; log(l, "filled from 2024", float((~ok).mean())); return a*w+f*(1-w), cov
def relief_gain(c):
    """Mean light on a wood of canopy height c over open ground, at the satellite's sun."""
    return 1-.07*np.clip(c/14, 0, 1)
def far():
    F0 = None
    for l in ("L1", "L2"):
        a, cov = autumn(l); n = a.shape[0]
        if l == "L1": c = rd("chm_L1"); g = rd("ground_L1")
        else: c = np.where(cov == 10, 16., 0).astype("float32"); c = gauss(c, .7); g = rd("ground_L2")
        c = cv2.resize(c, (n, n), interpolation=cv2.INTER_AREA); nl = np.clip(ndotl(gauss(g, 1.5), LEVELS[l][4], *S2SUN)/math.sin(math.radians(S2SUN[1])), .3, 2); gain = (DIRECT*nl+1-DIRECT)*relief_gain(c); o = a[..., :3]/gain[..., None]
        if l == "L1":   # the middle comes from the 1 m albedo, so that levels agree
            A0 = lin(np.moveaxis(rasterio.open(f"{W}/alb_L0.tif").read(), 0, -1)); A0 = down(A0, 8); x0, y0, x1, y1, _ = LEVELS["L1"]; X0, Y0, X1, Y1, _ = LEVELS["L0"]; j, i = int((y1-Y1)/8), int((X0-x0)/8); m = A0.shape[0]; wt = np.zeros((n, n), "float32"); wt[j+20:j+m-20, i+20:i+m-20] = 1; wt = gauss(wt, 7)
            old = o[j:j+m, i:i+m].copy(); tr = c[j:j+m, i:i+m]; log("L1 against L0: woods", old[tr > 8].mean(0).round(3), A0[tr > 8].mean(0).round(3), "open", old[tr < .3].mean(0).round(3), A0[tr < .3].mean(0).round(3)); w = wt[j:j+m, i:i+m, None]; o[j:j+m, i:i+m] = A0*w+old*(1-w); keep = o
        else:
            k = down(keep, 4); x0, y0, x1, y1, _ = LEVELS["L2"]; X0, Y0, X1, Y1, _ = LEVELS["L1"]; j, i = int((y1-Y1)/32), int((X0-x0)/32); m = k.shape[0]; w = np.zeros((n, n), "float32"); w[j+8:j+m-8, i+8:i+m-8] = 1; w = gauss(w, 4)[j:j+m, i:i+m, None]; o[j:j+m, i:i+m] = k*w+o[j:j+m, i:i+m]*(1-w)
        wr(f"alb_{l}", enc8(np.clip(o, .004, .8)), l, None if l == "L1" else 32.0, "uint8"); log(l, "written", o.mean((0, 1)).round(3))
# ------------------------------------------------------------------------------------------------------------ seasons
def seasons():
    for l, k in (("L1", 2), ("L2", 2)):
        aut, cov = autumn(l); n = aut.shape[0]; c = rd("chm_L1") if l == "L1" else gauss(np.where(cov == 10, 16., 0).astype("float32"), .7); c = cv2.resize(c, (n, n), interpolation=cv2.INTER_AREA); fr = np.clip(c/9, 0, 1); tree = (fr > .8) & (cov == 10); open_ = (fr < .12) & (cov != 80) & (cov != 10); gain = relief_gain(c)[..., None]
        for se in ("spring", "summer", "bare"):
            a, ok = s2(se, l); a = a[..., :3]
            if not ok.all(): f = by_class(aut[..., :3], a, ok & (aut[..., 0] > .003), cov, aut[..., :3]); w = gauss(cv2.erode(ok.astype("uint8"), np.ones((9, 9))).astype("float32"), 5)[..., None]*ok[..., None]; a = a*w+f*(1-w)
            a = a/gain
            for nm, m in (("tree", tree), ("ground", open_)):
                acc = None; ws = None
                for s in (1.2, 4, 14, 50):
                    d = gauss(m.astype("float32"), s); v = gauss(a*m[..., None].astype("float32"), s)/np.maximum(d, 1e-5)[..., None]; w = np.clip(d*6, 0, 1)[..., None]
                    if acc is None: acc, ws = v*w, w
                    else: acc += v*w*(1-ws); ws = ws+w*(1-ws)
                acc = np.where(ws > .02, acc/np.maximum(ws, 1e-3), a[m].mean(0)); wr(f"sea_{se}_{nm}_{l}", enc8(np.clip(down(acc.astype("float32"), k), .004, .8)), l, LEVELS[l][4]*k, "uint8")
                log(l, se, nm, acc.reshape(-1, 3).mean(0).round(3), "ok", float(ok.mean()))
if __name__ == "__main__":
    for s in sys.argv[1:]: {"sun": sun, "align": align, "c0": c0, "kinds": kinds, "far": far, "seasons": seasons}[s]()
