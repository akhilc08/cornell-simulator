"""Look at any campus raster.  look.py <out.jpg> x0 y0 x1 y1 pxPerM layer [layer...]   panels side by side
layer: 2023|2018|2015|2012|2007|naip_2024...   aerial colours (add :nir for false colour)
       hs:<tif>   hillshade     h:<tif>  height tint + contours      cls:<tif>  ground classes      v:<tif>[:lo:hi]  grey values
Adds a 10 m tick frame. Rasters without a slash are looked up in ~/data/ortho, ~/data/world, ~/data/world/ground."""
import sys, os, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
D = os.path.expanduser("~/data")
CLSCOL = {0: (255, 0, 255), 1: (96, 160, 70), 2: (140, 170, 90), 3: (190, 200, 110), 4: (110, 90, 60), 5: (150, 80, 160), 6: (190, 150, 100), 7: (120, 120, 130), 8: (210, 200, 170), 9: (235, 230, 220), 10: (130, 130, 140), 11: (70, 70, 78), 12: (95, 95, 120), 13: (200, 90, 60), 14: (110, 150, 190), 15: (250, 240, 160), 16: (40, 200, 80), 17: (220, 60, 40), 18: (60, 180, 180), 19: (230, 160, 100), 20: (250, 220, 150), 21: (60, 220, 60), 22: (40, 90, 230), 23: (170, 170, 170), 24: (255, 60, 200), 25: (160, 110, 60), 26: (200, 180, 90), 27: (210, 210, 235)}
def path(n):
    if "/" in n: return os.path.expanduser(n)
    for d in ("ortho", "world", "world/ground"):
        f = f"{D}/{d}/{n}.tif"
        if os.path.exists(f): return f
    raise SystemExit("no raster " + n)
def crop(n, b, s, bands=None, rs="cubic"):
    if n.endswith(".npy"):  # whole-campus array, row 0 north, any cell size
        a = np.load(os.path.expanduser(n if "/" in n else "~/scratch/ground2/"+n), mmap_mode="r"); r = 3500/a.shape[1]; W, H = int(round((b[2]-b[0])*s)), int(round((b[3]-b[1])*s))
        i0, i1, j0, j1 = int((b[0]+1500)/r), int(np.ceil((b[2]+1500)/r)), int((1500-b[3])/r), int(np.ceil((1500-b[1])/r)); q = np.array(a[max(j0, 0):j1, max(i0, 0):i1]); q = q.astype(np.float32) if q.dtype == bool else q
        return cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST if rs == "nearest" else cv2.INTER_AREA if W < q.shape[1] else cv2.INTER_LINEAR)[None]
    d = rasterio.open(path(n)); W, H = int(round((b[2]-b[0])*s)), int(round((b[3]-b[1])*s)); bands = bands or list(range(1, d.count+1))
    return d.read(bands, window=from_bounds(*b, d.transform), out_shape=(len(bands), H, W), boundless=True, fill_value=0, resampling=getattr(rasterio.enums.Resampling, rs))
def shade(z, r, az=315, al=35, k=1.0):
    gy, gx = np.gradient(z, r); gy = -gy; a, e = np.radians(az), np.radians(al); n = np.stack([-gx*k, -gy*k, np.ones_like(z)]); n /= np.linalg.norm(n, axis=0)
    return np.clip(n[0]*np.sin(a)*np.cos(e)+n[1]*np.cos(a)*np.cos(e)+n[2]*np.sin(e), 0, 1)
def panel(l, b, s):
    k, _, r = l.partition(":")
    if k == "hs": z = crop(r, b, s, [1], "bilinear")[0].astype(float); g = shade(z, 1/s, k=1.5)*255; return np.repeat(g[..., None], 3, 2)
    if k == "h":
        z = crop(r, b, s, [1], "bilinear")[0].astype(float); lo, hi = np.percentile(z, [1, 99]); t = np.clip((z-lo)/(hi-lo+1e-9), 0, 1); c = cv2.applyColorMap((t*255).astype(np.uint8), cv2.COLORMAP_TURBO)[..., ::-1].astype(float)*(0.4+0.8*shade(z, 1/s)[..., None])
        f = np.floor(z); e = (f != np.roll(f, 1, 0)) | (f != np.roll(f, 1, 1)); c[e] *= 0.5; return c
    if k == "cls": z = crop(r, b, s, [1], "nearest")[0]; lut = np.zeros((256, 3)); [lut.__setitem__(i, c) for i, c in CLSCOL.items()]; return lut[z]
    if k == "seg": z = crop(r or "seg.npy", b, s, [1], "nearest")[0]; lut = np.zeros((256, 3)); [lut.__setitem__(i, c) for i, c in enumerate([(96, 160, 70), (110, 90, 60), (150, 80, 160), (75, 75, 85), (235, 230, 220), (200, 160, 90), (170, 60, 60), (40, 90, 230), (120, 160, 190), (230, 90, 40)])]; return lut[z]
    if k == "v":
        r, *q = r.split(":"); z = crop(r, b, s, [1], "bilinear")[0].astype(float); lo, hi = (float(q[0]), float(q[1])) if q else np.nanpercentile(z, [1, 99]); return np.repeat((np.clip((z-lo)/(hi-lo+1e-9), 0, 1)*255)[..., None], 3, 2)
    a = crop(k, b, s, [4, 1, 2] if r == "nir" else [1, 2, 3]).astype(float); return a.transpose(1, 2, 0)
def frame(a, b, s):
    a = np.clip(a, 0, 255).astype(np.uint8)[..., ::-1].copy(); H, W = a.shape[:2]; st = 10 if (b[2]-b[0]) < 260 else 100
    for x in np.arange(np.ceil(b[0]/st)*st, b[2], st): i = int((x-b[0])*s); a[:8 if x % (st*5) else 16, max(i-1, 0):i+1] = (0, 255, 255)
    for y in np.arange(np.ceil(b[1]/st)*st, b[3], st): j = int((b[3]-y)*s); a[max(j-1, 0):j+1, :8 if y % (st*5) else 16] = (0, 255, 255)
    return a
if __name__ == "__main__":
    o, *b = sys.argv[1:6]; b = [float(v) for v in b]; s = float(sys.argv[6]); P = []
    for l in sys.argv[7:]: P += [frame(panel(l, b, s), b, s), np.full((int(round((b[3]-b[1])*s)), 6, 3), 255, np.uint8)]
    n = len(P)//2; per = n if n <= 3 else (n+1)//2; rows = []
    for i in range(0, n, per):
        r = np.hstack(P[2*i:2*(i+per)][:-1]); rows += [r, None]
    w = max(r.shape[1] for r in rows if r is not None); rows = [np.full((6, w, 3), 255, np.uint8) if r is None else np.pad(r, ((0, 0), (0, w-r.shape[1]), (0, 0))) for r in rows[:-1]]
    cv2.imwrite(o, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
