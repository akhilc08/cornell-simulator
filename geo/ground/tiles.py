"""Surface and albedo texture tiles in the shared pyramid.  $GP geo/ground/tiles.py surf|albedo [x0 y0 x1 y1]
surf:   outlines (surf/*.pkl) drawn 4x finer than the texels over the smoothed natural classes -> gen/ground/surf/<L>/<ix>_<iy>.png  (class, class across the edge, distance in cm)
albedo: albedo.npy (0.25 m, 3 x uint8, sRGB-encoded reflectance) -> gen/ground/albedo/<L>/<ix>_<iy>.ktx2"""
import os, sys, time, pickle, subprocess, numpy as np, cv2, concurrent.futures as cf
from scipy import ndimage as ndi; from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_origin
O = os.path.expanduser("~/scratch/ground2"); G = os.path.expanduser("~/far-above/web/public/gen/ground"); X0, Y0, X1, Y1 = -1500, -1500, 2000, 1500
LV = [(0, 125, 28, 24, 1), (1, 250, 14, 12, 2), (2, 500, 7, 6, 4)]; B = 6; Q = 4
def cut(a, i0, j0, n):
    """square window of a whole-campus array, edges repeated"""
    H, W = a.shape[:2]; ii = np.clip(np.arange(i0, i0+n), 0, W-1); jj = np.clip(np.arange(j0, j0+n), 0, H-1); return np.asarray(a[jj[0]:jj[-1]+1, ii[0]:ii[-1]+1])[jj-jj[0]][:, ii-ii[0]]
def fine(L, ix, iy, m=12):
    """class raster of the tile plus border, Q cells per texel, row 0 north"""
    _, S, nx, ny, k = LV[L]; px = .25*k; n = 512+2*m; i0 = (ix*S*4)-(B+m)*k; j0 = (ny-1-iy)*S*4-(B+m)*k; N = cut(np.load(O+"/natural.npy", mmap_mode="r"), i0, j0, n*k); r = px/Q; xw, yn = X0+i0*.25, Y1-j0*.25
    v = np.unique(N); best = None; out = np.zeros((n*Q, n*Q), np.uint8)
    for c in v:
        q = cv2.resize((N == c).astype(np.float32), (n*Q, n*Q), interpolation=cv2.INTER_LINEAR if n*k <= n*Q else cv2.INTER_AREA); q = cv2.GaussianBlur(q, (0, 0), .35/r)
        if best is None: best = q; out[:] = c
        else: u = q > best; best[u] = q[u]; out[u] = c
    T = from_origin(xw, yn, r, r); b0, b1 = int((xw+1500)//250), int((xw+n*px+1500)//250); c0, c1 = int((yn-n*px+1500)//250), int((yn+1500)//250); H_, W_ = [], []
    for by in range(c0, c1+1):
        for bx in range(b0, b1+1):
            f = f"{O}/surf/{bx}_{by}.pkl"
            if os.path.exists(f): D = pickle.load(open(f, "rb")); H_ += [(p, c) for p, c in D["hard"] if not p.is_empty]; W_.append((D["bld"], 23))
    H_ += [(g, 23) for g, _ in W_ if not g.is_empty]
    if H_: rasterize(H_, out=out, transform=T)
    return out, r
def surf(a):
    L, ix, iy = a; m = 12; c, r = fine(L, ix, iy, m); n = len(c); d = np.full((n, n), 1e6, np.float32); o = c.copy()
    for v in np.unique(c):
        w = c == v
        if w.all(): continue
        e, ii = ndi.distance_transform_edt(w, return_indices=True); d[w] = e[w].astype(np.float32); o[w] = c[ii[0], ii[1]][w]
    # texel centre lies between the four middle cells: class of one of them, signed mean of the four distances
    t = m*Q+Q//2-1+np.arange(512)*Q; j, i = np.meshgrid(t, t, indexing="ij"); k = c[j, i]; sd = np.zeros(k.shape, np.float32)
    for dj in (0, 1):
        for di in (0, 1): q = (d[j+dj, i+di]-.5)*r; sd += np.where(c[j+dj, i+di] == k, q, -q)/4
    flip = sd < 0; other = o[j, i]; k2 = np.where(flip, other, k); o2 = np.where(flip, k, other); im = np.stack([np.clip(np.rint(np.abs(sd)*100), 0, 255).astype(np.uint8), o2, k2], 2)  # cv2 writes B G R
    p = f"{G}/surf/{L}"; os.makedirs(p, exist_ok=True); f = f"{p}/{ix}_{iy}.png"; cv2.imwrite(f+".tmp.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 9]); os.replace(f+".tmp.png", f); w = f[:-4]+".webp"; Image.fromarray(im[..., ::-1]).save(w+".tmp", "WEBP", lossless=True, quality=60, method=4, exact=True); os.replace(w+".tmp", w)   # the app reads the webp
    return os.path.getsize(f)
def albedo(a):
    L, ix, iy = a; _, S, nx, ny, k = LV[L]; A = np.load(O+"/albedo.npy", mmap_mode="r"); i0 = (ix*S*4)-B*k; j0 = (ny-1-iy)*S*4-B*k; c = cut(A, i0, j0, 512*k)
    if k > 1: l = (c.astype(np.float32)/255)**2.2; c = (l.reshape(512, k, 512, k, 3).mean((1, 3))**(1/2.2)*255+.5).astype(np.uint8)
    p = f"{G}/albedo/{L}"; os.makedirs(p, exist_ok=True); t = f"/dev/shm/gd_{L}_{ix}_{iy}.png"; cv2.imwrite(t, c[..., ::-1]); f = f"{p}/{ix}_{iy}.ktx2"
    r = subprocess.run([os.path.expanduser("~/opt/ktx/bin/toktx"), "--t2", "--encode", "etc1s", "--clevel", "2", "--qlevel", "160", "--genmipmap", "--assign_oetf", "srgb", "--threads", "1", f+".tmp", t], capture_output=True, text=True, env=dict(os.environ, LD_LIBRARY_PATH=os.path.expanduser("~/opt/ktx/lib"))); os.remove(t)
    if r.returncode: return r.stderr[-300:]
    os.replace(f+".tmp" if os.path.exists(f+".tmp") else f+".tmp.ktx2", f); return os.path.getsize(f)
if __name__ == "__main__":
    t0 = time.time(); w = sys.argv[1]; q = [float(v) for v in sys.argv[2:6]] if len(sys.argv) > 5 else [X0, Y0, X1, Y1]
    J = [(L, i, j) for L, S, nx, ny, k in LV for j in range(ny) for i in range(nx) if X0+(i+1)*S > q[0] and X0+i*S < q[2] and Y0+(j+1)*S > q[1] and Y0+j*S < q[3]]
    with cf.ProcessPoolExecutor(12) as ex: r = list(ex.map(dict(surf=surf, albedo=albedo)[w], J, chunksize=2))
    bad = [v for v in r if isinstance(v, str)]; print(bad[:2]) if bad else None; print(w, len(r), "tiles %.1f MB %.0f s" % (sum(v for v in r if not isinstance(v, str))/1e6, time.time()-t0))
