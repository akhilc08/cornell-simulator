"""Lidar in the frame of each bridge: s along the deck, t across it (left positive), z up.
Writes ~/scratch/props/bridge_<slug>.npz and a side/plan picture, prints the deck profile."""
import json, sys, os, glob, pathlib, numpy as np, laspy, concurrent.futures as cf
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
OUT = os.path.expanduser("~/scratch/props"); os.makedirs(OUT, exist_ok=True)
B = {  # slug: (A, B, half width of the corridor, extra length each end)
 "suspension": ((-83.9, 455.1), (-82.9, 538.3), 9, 22),
 "thurston": ((257.1, 420.8), (304.5, 474.2), 16, 25),
 "stewart-fall": ((-393.3, 502.8), (-389.0, 560.8), 14, 25),
 "triphammer": ((418.5, 438.6), (415.2, 480.9), 10, 18),
 "sackett": ((970.2, 471.1), (994.1, 456.9), 8, 14),
 "college-ave": ((-19.3, -478.1), (-13.0, -514.2), 16, 20),
 "trolley": ((58.2, -509.0), (72.9, -467.1), 9, 16),
 "stewart-casc": ((-370.4, -448.4), (-378.2, -496.1), 14, 20),
 "eddy-dam": ((359.8, -567.8), (341.0, -559.6), 8, 14),
 "mvr": ((498.5, 328.3), (476.8, 324.7), 7, 10),
 "forest-home-low": ((1180.6, 608.8), (1209.4, 626.9), 10, 14),
 "forest-home-up": ((1511.3, 422.7), (1547.6, 399.0), 10, 14),
 "hoy": ((707.1, -483.6), (677.6, -490.9), 14, 14),
 "beebe-isl": ((987.2, 410.8), (987.9, 419.1), 6, 14),
}
def tile(f):
    p = laspy.read(f); x, y, z = np.asarray(p.x), np.asarray(p.y), np.asarray(p.z); c = np.asarray(p.classification); i = np.asarray(p.intensity); r = np.asarray(p.return_number)
    out = {}
    for k, (a, b, w, e) in B.items():
        a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); u = (b-a)/L; dx, dy = x-a[0], y-a[1]
        s = dx*u[0]+dy*u[1]; t = -dx*u[1]+dy*u[0]; m = (s > -e)&(s < L+e)&(abs(t) < w)
        if m.any(): out[k] = np.stack([s[m], t[m], z[m], c[m].astype(float), i[m].astype(float), r[m].astype(float)], 1)
    return out
if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    R = {k: [] for k in B}
    with cf.ProcessPoolExecutor(12) as ex:
        for o in ex.map(tile, sorted(glob.glob(os.path.expanduser("~/data/lidar/t_*.laz")))):
            for k, v in o.items(): R[k].append(v)
    for k, v in R.items():
        if not v: print(k, "no points"); continue
        P = np.concatenate(v); a, b, w, e = B[k]; L = np.hypot(b[0]-a[0], b[1]-a[1]); np.savez_compressed(f"{OUT}/bridge_{k}.npz", P=P, L=L)
        fig, ax = plt.subplots(2, 1, figsize=(16, 9), gridspec_kw=dict(height_ratios=[2, 1]))
        o = np.argsort(P[:, 1]); ax[0].scatter(P[:, 0], P[:, 2], c=np.where(P[:, 3] == 2, 0.0, P[:, 1]), s=2, cmap="coolwarm", vmin=-w, vmax=w); ax[0].set_aspect("equal"); ax[0].grid(alpha=.3); ax[0].set_title(f"{k} L={L:.1f} n={len(P)} classes {dict(zip(*np.unique(P[:,3], return_counts=True)))}")
        top = np.percentile(P[abs(P[:, 1]) < 2, 2], 98); ax[1].scatter(P[:, 0], P[:, 1], c=np.clip(P[:, 2], top-12, top+3), s=3, cmap="viridis"); ax[1].set_aspect("equal"); ax[1].grid(alpha=.3)
        plt.tight_layout(); plt.savefig(f"{OUT}/bridge_{k}.jpg", dpi=80); plt.close()
        prof = []
        for s in np.linspace(-6, L+6, 13):
            q = P[(abs(P[:, 0]-s) < 1.5)&(abs(P[:, 1]) < 1.2)]
            prof.append("-" if len(q) == 0 else f"{np.median(q[:,2]):.2f}")
        print(f"{k:16s} L={L:5.1f} n={len(P):6d} deck {' '.join(prof)}")
