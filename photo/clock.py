"""Was the clock of the camera right?  Shadows of buildings (lidar surface, sun of the date) are laid over the ground seen by the photographs
of one session, for every five minutes around the time written in the photographs.   clock.py <ground.npz> <date> <mean HH:MM> <out.jpg>"""
import sys, os, numpy as np, torch, cv2, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_lidar import DTM, D
from sun import sun, vec
def shade(dsm, dtm, X, Y, az, el, step=.5, reach=140):
    """True where the straight way to the sun is blocked by something 3 m or taller than its surroundings."""
    v = vec(az, el); Z = dtm(X, Y) + .3; s = np.zeros(X.shape, bool); h = np.hypot(v[0], v[1])
    for d in np.arange(2, reach, step): s |= dsm(X + v[0] / h * d, Y + v[1] / h * d) > Z + d * v[2] / h
    return s
def main(f, date, mid, out):
    g = np.load(f); rgb, w, ppm = g["rgb"].astype(np.float32), g["w"].astype(np.float32), float(g["ppm"]); x0, y0, x1, y1 = g["box"]; H, W = w.shape; X, Y = np.meshgrid(x0 + (np.arange(W) + .5) / ppm, y1 - (np.arange(H) + .5) / ppm); dsm, dtm = DTM(f"{D}/world/dsm.tif"), DTM(); from refs import footprints; from matplotlib.path import Path
    inside = np.zeros((H, W), bool); P = np.stack([X.ravel(), Y.ravel()], 1)
    for b in footprints(): inside |= Path(np.array(b["ring"])).contains_points(P).reshape(H, W)
    A = np.full(dsm.a.shape, -999., np.float32); r, c = np.meshgrid(np.arange(A.shape[0]), np.arange(A.shape[1]), indexing="ij"); px, py = (~dsm.t) * (c + .5, r + .5); q = np.zeros(A.shape, bool); near = (px > x0 - 150) & (px < x1 + 150) & (py > y0 - 150) & (py < y1 + 150); Pn = np.stack([px[near], py[near]], 1); m = np.zeros(len(Pn), bool)      # only buildings throw shadows here: the trees of 2020 are not those of 2010
    for b in footprints():
        if b["name"] not in ("Klarman Hall", "Milstein Hall"): m |= Path(np.array(b["ring"])).contains_points(Pn, radius=.5)
    q[near] = m; dsm.a = np.where(q, dsm.a, dtm.a if dtm.a.shape == dsm.a.shape else -999.).astype(np.float32); lum = np.log(np.maximum(rgb[1], .01)); ok = (w > .15) & ~inside; t0 = dt.datetime.fromisoformat(f"{date}T{mid}") + dt.timedelta(hours=5); R = []; k = slice(None, None, 3)
    for off in range(-120, 121, 5):
        a, e = sun(t0 + dt.timedelta(minutes=off)); s = shade(dsm, dtm, X[k, k], Y[k, k], a, e) if e > 1 else np.zeros_like(X[k, k], bool); o = ok[k, k]; v, u = lum[k, k][o], s[o].astype(float); R.append((off, np.corrcoef(v, u)[0, 1] if u.std() > 0 else 0, a, e))
    R = np.array(R); i = R[:, 1].argmin(); print("minutes off, correlation of brightness with shade (more negative is better):"); print("  " + "  ".join(f"{int(r[0]):+d}:{r[1]:.3f}" for r in R[::2])); print(f"best at {int(R[i,0]):+d} minutes: sun azimuth {R[i,2]:.1f} elevation {R[i,3]:.1f}"); im = np.clip(rgb / np.quantile(rgb[1][w > .1], .97) * .9, 0, 1).transpose(1, 2, 0) ** (1 / 2.2); im[w < .01] = 0; im = (im[:, :, ::-1] * 255).astype(np.uint8).copy()
    for off, col in ((0, (0, 200, 255)), (int(R[i, 0]), (60, 60, 255)), (-60, (255, 160, 0))):
        a, e = sun(t0 + dt.timedelta(minutes=off)); s = shade(dsm, dtm, X, Y, a, e).astype(np.uint8); c, _ = cv2.findContours(s, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); cv2.drawContours(im, c, -1, col, 1)
    cv2.imwrite(out, im, [1, 90])
main(*sys.argv[1:5])
