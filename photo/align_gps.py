"""First step into the campus frame: similarity from the survey GPS cameras (and a check against the consumer GPS)."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../geo"))
from bundle import load, names, Q
from frame import PROJ
from pyproj import Transformer
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
N = names(); ix = {n: i for i, n in enumerate(N)}
geo = {l.split()[0]: tuple(map(float, l.split()[1:3])) for l in open(f"{Q}/meta/geotags.txt")}
en = {l.split()[0]: tuple(map(float, l.split()[1:3])) for l in open(f"{Q}/meta/east_north.txt")}
gt = {l.split()[0]: tuple(map(float, l.split()[1:3])) for l in open(f"{Q}/meta/east_north.ground_truth.txt")}
# east_north frame -> campus frame, from the geotags of the same photographs
k = [n for n in geo if n in en]; A = np.array([en[n] for n in k]) * [1, -1]; B = np.array([T.transform(geo[n][1], geo[n][0]) for n in k])
ok = np.hypot(*(A - np.median(A, 0)).T) < 3000; A, B = A[ok], B[ok]
def sim2(P, Q_):
    p, q = P - P.mean(0), Q_ - Q_.mean(0); a = (p * q).sum(); b = (p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum(); d = (p ** 2).sum(); s = np.hypot(a, b) / d; th = np.arctan2(b, a)
    R = s * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); return R, Q_.mean(0) - R @ P.mean(0), s, np.degrees(th)
for _ in range(6): R2, t2, s, th = sim2(A, B); r = np.hypot(*(B - (A @ R2.T + t2)).T); q = r < max(3 * np.median(r), .02); A, B = A[q], B[q]
r = np.hypot(*(B - (A @ R2.T + t2)).T)
print(f"east_north -> campus: scale {s:.6f} rot {th:.4f} deg shift {t2} residual max {r.max():.4f} m, n {len(A)}")
G = {ix[n]: R2 @ (np.array(v) * [1, -1]) + t2 for n, v in gt.items() if n in ix}
print("survey GPS photographs", len(G), "distinct stations", len({tuple(np.round(v, 2)) for v in G.values()}))
def sim3(P, Q_, w=None):
    w = np.ones(len(P)) if w is None else w; w = w / w.sum(); mp, mq = w @ P, w @ Q_; p, q = P - mp, Q_ - mq
    U, S, Vt = np.linalg.svd((w[:, None] * q).T @ p); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); R = U @ D @ Vt; s = (S * np.diag(D)).sum() / (w @ (p ** 2).sum(1)); return s, R, mq - s * R @ mp
def irls2d(C, H, it=60):
    """Similarity with y as model up, using only horizontal survey positions; vertical stays level (yaw, scale, shift)."""
    P = np.stack([C[:, 0], -C[:, 2]], 1); w = np.ones(len(P))
    for _ in range(it):
        W = w / w.sum(); mp, mq = W @ P, W @ H; p, q = P - mp, H - mq; a = (W[:, None] * p * q).sum(); b = (W * (p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0])).sum(); d = (W[:, None] * p ** 2).sum()
        s = np.hypot(a, b) / d; th = np.arctan2(b, a); R = s * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); t = mq - R @ mp
        e = np.hypot(*(H - (P @ R.T + t)).T); w = 1 / np.maximum(e, .05)
    return s, th, t, e
for kind in ("iba", "disco"):
    d = load(kind); i = [j for j in G if d["ok"][j]]; C = d["C"][i]; H = np.array([G[j] for j in i])
    s, th, t, e = irls2d(C, H)
    print(f"{kind}: {len(i)} survey cameras, scale {s:.5f} yaw {np.degrees(th):.3f} deg, residual median {np.median(e):.3f} m, p25 {np.percentile(e,25):.3f}, p75 {np.percentile(e,75):.3f}, p90 {np.percentile(e,90):.3f}, <0.5 m {np.mean(e<.5):.2f}, <1 m {np.mean(e<1):.2f}")
    np.savez(f"{Q}/gpsfit_{kind}.npz", s=s, th=th, t=t, idx=i, e=e, H=H)
    P = np.stack([d["C"][:, 0], -d["C"][:, 2]], 1); Rm = s * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); W = P @ Rm.T + t
    j = [ix[n] for n in geo if n in ix and d["ok"][ix[n]]]; g = np.array([T.transform(geo[N[a]][1], geo[N[a]][0]) for a in j]); e2 = np.hypot(*(W[j] - g).T); dv = np.median(W[j] - g, 0)
    print(f"   consumer GPS: {len(j)} cameras, median distance {np.median(e2):.2f} m, median offset {dv}")
    o = d["ok"]; h, _, _ = np.histogram2d(W[o, 0], W[o, 1], bins=[np.arange(-200, 301, 25), np.arange(-250, 451, 25)]); print("   cameras per 25 m cell, north at top, x -200..300, y 450..-250"); print("\n".join(" ".join(f"{int(v):4d}" for v in row) for row in h.T[::-1]))
