import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle import load, names
d = load("iba", True); f, k1, k2, R, t = (d[k] for k in ("f", "k1", "k2", "R", "t")); ci = d["ci"]; pi = np.repeat(np.arange(len(d["nv"])), d["nv"]); X = d["X"][pi]
P = np.einsum("nij,nj->ni", R[ci], X) + t[ci]; p = -P[:, :2] / P[:, 2:]; r2 = (p ** 2).sum(1); q = (f[ci] * (1 + k1[ci] * r2 + k2[ci] * r2 ** 2))[:, None] * p; e = np.hypot(*(q - d["xy"]).T)
print("reprojection error px: median %.3f p75 %.3f p90 %.3f p99 %.3f" % tuple(np.percentile(e, [50, 75, 90, 99])), "behind", np.mean(P[:, 2] > 0))
N = names(); ok = d["ok"]; n = np.bincount(ci, minlength=len(ok)); print("observations per camera p5/50/95", np.percentile(n[ok], [5, 50, 95]))
rng = [("flickr", 0, 963), ("mar5+", 963, 2244), ("mar6 am", 2244, 3170), ("mar6 pm", 3170, 4100), ("mar7..15", 4100, 5160), ("aug", 5160, 5568), ("apr", 5568, 6514)]
for a, i, j in rng: m = (ci >= i) & (ci < j); print(f"{a:9s} reconstructed {ok[i:j].sum():5d} of {j-i:5d}, median error {np.median(e[m]):.3f} px, median focal {np.median(f[i:j][ok[i:j]]):.0f}, focal p5/p95 {np.percentile(f[i:j][ok[i:j]],[5,95]).round()}, k1 {np.median(k1[i:j][ok[i:j]]):.3f}")
print("views per point p50/90/99", np.percentile(d["nv"], [50, 90, 99]), "track>=3", (d["nv"] >= 3).sum(), ">=6", (d["nv"] >= 6).sum())
