"""Undistorted photographs, labels and exposures for the splat (environment: ~/opt/bin/sp).  Writes ~/data/quad/und/ and views.npz
Sessions: 0 = 5 March 2010 afternoon, 1 = 6 March morning, 2 = 6 March late afternoon. Other dates are left out."""
import sys, os, numpy as np, cv2, json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheets import exif
Q = os.path.expanduser("~/data/quad"); OUT = f"{Q}/und"; LONG = 1600
def session(d):
    if d[:10] == "2010:03:05": return 0
    if d[:10] == "2010:03:06": return 1 if int(d[11:13]) < 13 else 2
    return -1
def one(a):
    n, K, wh = a; f, cx, cy, k1, k2 = K; s = min(LONG / max(wh), 1.); W, H = int(round(wh[0] * s)), int(round(wh[1] * s)); fn = f"{OUT}/{n[:-4]}"; Kn = np.array([f * s, W / 2., H / 2.])
    if not os.path.exists(fn + ".jpg"):
        im = cv2.imread(f"{Q}/img/{n}", cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION); seg = cv2.imread(f"{Q}/seg/{n[:-4]}.png", 0)
        if im is None or seg is None: return None
        x, y = np.meshgrid((np.arange(W) + .5 - W / 2) / Kn[0], (np.arange(H) + .5 - H / 2) / Kn[0]); r2 = x * x + y * y; d = 1 + k1 * r2 + k2 * r2 * r2; u, v = (f * x * d + cx - .5).astype(np.float32), (f * y * d + cy - .5).astype(np.float32)
        if s < .8: im = cv2.GaussianBlur(im, (0, 0), .35 / s)
        o = cv2.remap(im, u, v, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101); g = cv2.remap(seg, (u * seg.shape[1] / wh[0]).astype(np.float32), (v * seg.shape[0] / wh[1]).astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=255); g[(u < 1) | (v < 1) | (u > wh[0] - 2) | (v > wh[1] - 2)] = 255
        cv2.imwrite(fn + ".jpg", o, [1, 97]); cv2.imwrite(fn + ".png", g)
    e = exif(f"{Q}/img/{n}"); t, N, iso = e["exp"], e["fn"], e["iso"]; t, N, iso = float(t or 0), float(N or 0), float(np.atleast_1d(iso or 0)[0]); ev = np.log2(t * iso / N ** 2) if t > 0 and N > 0 and iso > 0 else np.nan
    return n, session(e["date"]), Kn, W, H, ev, e["date"], float(e["fl"] or 0), N
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); z = np.load(f"{Q}/sfm/cams.npz", allow_pickle=True); names = [str(n) for n in z["name"]]; M = json.load(open(f"{Q}/sfm/meta.json")); k = [i for i, n in enumerate(names) if session(M[n]["date"]) >= 0]
    with ProcessPoolExecutor(16) as ex: R = list(ex.map(one, [(names[i], z["K"][i], z["wh"][i]) for i in k], chunksize=8))
    j = [a for a, r in enumerate(R) if r]; k = [k[a] for a in j]; R = [R[a] for a in j]; np.savez(f"{Q}/views.npz", name=np.array([r[0] for r in R]), session=np.array([r[1] for r in R]), K=np.array([r[2] for r in R]), wh=np.array([[r[3], r[4]] for r in R]), ev=np.array([r[5] for r in R]), date=np.array([r[6] for r in R]), fl=np.array([r[7] for r in R]), fnum=np.array([r[8] for r in R]), R=z["R"][k], t=z["t"][k])
    s = np.array([r[1] for r in R]); ev = np.array([r[5] for r in R]); print("views", len(R), "per session", np.bincount(s), "exposure p5/50/95 (stops)", [np.nanpercentile(ev[s == i], [5, 50, 95]).round(2).tolist() for i in range(3) if (s == i).any()], "without exposure data", int(np.isnan(ev).sum()))
