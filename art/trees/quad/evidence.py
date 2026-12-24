"""The real limbs of one tree, measured from many photographs of it without leaves.
Every photograph votes for each small cube of air round the tree: is this spot covered by something thin and dark? Wood is dark from every side,
air is not. Then the limbs are the cheapest ways through the dark cubes down to the root.
usage: evidence.py <id> x y z0 h r dbh_cm [voxel m]      writes ~/scratch/quadtrees/ev/<id>.npz and pictures"""
import numpy as np, os, sys, cv2, time, json
from numba import njit, prange
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from views import Views
OUT = os.path.expanduser('~/scratch/quadtrees/ev'); os.makedirs(OUT, exist_ok=True)

def dark(im, ppm, wide):
    """0..1: darker (in blue, where sky and snow are bright and bark is not) than what stands around it, for things narrower than `wide` metres"""
    b = cv2.GaussianBlur(im[:, :, 0], (0, 0), .6).astype(np.float32); R = int(np.clip(round(wide * .5 * ppm), 3, 60)); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1, 2 * R + 1))
    bg = cv2.morphologyEx(b, cv2.MORPH_CLOSE, k); bg = np.maximum(cv2.GaussianBlur(bg, (0, 0), R * .5), 1); return np.clip((bg - b) / bg / .45, 0, 1)

@njit(parallel=True, fastmath=True, cache=True)
def vote(lo, vs, nx, ny, nz, A, b, K, D, off, L, S, wt):
    """adds log darkness of one photograph to the volume. D is a crop of the photograph starting at off."""
    dh, dw = D.shape; f, cx, cy, k1, k2 = K[0], K[1], K[2], K[3], K[4]
    for iz in prange(nz):
        z = lo[2] + (iz + .5) * vs
        for iy in range(ny):
            y = lo[1] + (iy + .5) * vs
            for ix in range(nx):
                x = lo[0] + (ix + .5) * vs
                P2 = A[2, 0] * x + A[2, 1] * y + A[2, 2] * z + b[2]
                if P2 < 1.: continue
                p0 = (A[0, 0] * x + A[0, 1] * y + A[0, 2] * z + b[0]) / P2; p1 = (A[1, 0] * x + A[1, 1] * y + A[1, 2] * z + b[1]) / P2; r2 = p0 * p0 + p1 * p1; g = f * (1 + k1 * r2 + k2 * r2 * r2)
                u = cx + g * p0 - .5 - off[0]; v = cy + g * p1 - .5 - off[1]; i = int(u); j = int(v)
                if u < 0 or v < 0 or i >= dw - 1 or j >= dh - 1: continue
                a = u - i; c = v - j; q = (D[j, i] * (1 - a) + D[j, i + 1] * a) * (1 - c) + (D[j + 1, i] * (1 - a) + D[j + 1, i + 1] * a) * c
                S[iz, iy, ix] += wt * np.log(q + .06); L[iz, iy, ix] += wt

def main():
    t0 = time.time(); name = sys.argv[1]; x, y, z0, h, r, dbh = map(float, sys.argv[2:8]); vs = float(sys.argv[8]) if len(sys.argv) > 8 else .10
    V = Views(); see = V.see(x, y, z0, h, r); see = [a for a in see if V.f(a[0]) / a[1] > 16]; 
    # the best 48: close, sharp, and from all sides
    if len(see) > 48:
        see.sort(key=lambda a: -V.f(a[0]) / a[1] * a[2]); pick = []; left = list(see); got = np.zeros(24)
        while len(pick) < 48: k = max(range(len(left)), key=lambda j: min(V.f(left[j][0]) / left[j][1], 90) * left[j][2] / (1 + got[int(left[j][3] // 15) % 24]) ** 1.3); a = left.pop(k); pick.append(a); got[int(a[3] // 15) % 24] += 1
        see = pick
    print(name, len(see), 'photographs', flush=True)
    if len(see) < 7: print('too few photographs'); sys.exit(3)
    rad = r * 1.15; lo = np.array([x - rad, y - rad, z0 - .2]); nx = ny = int(2 * rad / vs); nz = int((h * 1.06 + .2) / vs); S = np.zeros((nz, ny, nx), np.float32); L = np.zeros_like(S)
    # the same direction many times must not outvote the others
    az = np.array([a[3] for a in see]); w = np.array([1 / (1 + .5 * (np.abs((az - a + 180) % 360 - 180) < 8).sum()) for a in az]); C8 = np.array([[lo[0] + a * nx * vs, lo[1] + b * ny * vs, lo[2] + c * nz * vs] for a in (0, 1) for b in (0, 1) for c in (0, 1)])
    # second, small grid round the trunk for wood thicker than half a metre
    rb = 2.2 + dbh / 200 * 1.2; lo2 = np.array([x - rb, y - rb, z0 - .2]); m2 = int(2 * rb / vs); mz = int(min(h * .5, 9.) / vs); S2 = np.zeros((mz, m2, m2), np.float32); L2 = np.zeros_like(S2); wide2 = float(np.clip(dbh / 100 * 1.35, .5, 1.9))
    def prep(q):
        (i, dist, inn, a) = q; im = V.image(i); H, W = im.shape[:2]; uv, dep = V.project(i, C8)
        o = np.array([0, 0]); e = np.array([W, H])
        if (dep > 1).all(): o = np.clip(np.floor(uv.min(0)) - 40, 0, [W, H]).astype(int); e = np.clip(np.ceil(uv.max(0)) + 40, 0, [W, H]).astype(int)
        c = im[o[1]:e[1], o[0]:e[0]]; return i, W, H, o, dark(c, V.f(i) / dist, .5), dark(c, V.f(i) / dist, wide2)
    with ThreadPoolExecutor(8) as ex:
        for (q, wt) in zip(ex.map(prep, see), w):
            i, W, H, o, D, D2 = q; vote(lo2, vs, m2, m2, mz, V.R[i], V.t[i], V.K[i], D2, o.astype(np.float64), L2, S2, float(wt)); vote(lo, vs, nx, ny, nz, V.R[i], V.t[i], V.K[i], D, o.astype(np.float64), L, S, float(wt))
    M = np.where(L > w.sum() * .12, S / np.maximum(L, 1e-6), -3.); M = np.exp(M).astype(np.float32); print('volume', M.shape, '%.0f s' % (time.time() - t0), 'pct', np.percentile(M[::3, ::3, ::3], [50, 90, 99, 99.9]).round(3), flush=True)
    M2 = np.exp(np.where(L2 > w.sum() * .12, S2 / np.maximum(L2, 1e-6), -3.)).astype(np.float32)
    np.savez_compressed(f'{OUT}/{name}_vol.npz', M=(M * 255).astype(np.uint8), M2=(M2 * 255).astype(np.uint8), lo2=lo2, lo=lo, vs=vs, seen=np.array([a[0] for a in see]))
    pic = [np.power(M.max(k), 1.2) for k in (1, 2)]; cv2.imwrite(f'{OUT}/{name}_mip.jpg', np.hstack([(255 * np.clip(p[::-1] * 1.4, 0, 1)).astype(np.uint8) for p in pic]))
    n = int(round(1 / vs)); cv2.imwrite(f'{OUT}/{name}_slices.jpg', np.vstack([np.hstack([(255 * np.clip(M[min(nz - 1, int((q * 4 + p) * 1.0 / vs + .4 / vs))][::-1] * 1.4, 0, 1)).astype(np.uint8) for p in range(4)]) for q in range(3)]))
if __name__ == '__main__': main()
