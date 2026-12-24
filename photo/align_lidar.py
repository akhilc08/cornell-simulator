"""Second step: refine the GPS similarity against the 2020 lidar (ground and roofs), point to plane, robust. Writes ~/data/quad/world.npz."""
import numpy as np, sys, os, laspy, rasterio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle import load, Q
from scipy.spatial import cKDTree
D = os.path.expanduser("~/data"); BOX = (-170, -190, 230, 420)
def lidar(cls=None):
    f = f"{Q}/lidar_quad.npz"
    if not os.path.exists(f):
        P = []; K = []
        for t in ("-1_-1", "-1_0", "0_-1", "0_0"):
            l = laspy.read(f"{D}/lidar/t_{t}.laz"); p = np.stack([l.x, l.y, l.z], 1); q = (p[:, 0] > BOX[0]) & (p[:, 0] < BOX[2]) & (p[:, 1] > BOX[1]) & (p[:, 1] < BOX[3]); P.append(p[q]); K.append(np.stack([np.asarray(l.classification)[q], np.asarray(l.return_number)[q], np.asarray(l.number_of_returns)[q]], 1))
        np.savez(f, P=np.concatenate(P), K=np.concatenate(K).astype(np.uint8))
    z = np.load(f); return z["P"], z["K"]
def planes(P, k=12):
    T = cKDTree(P); _, j = T.query(P, k=k, workers=-1); n = P[j]; c = n.mean(1); n = n - c[:, None]; C = np.einsum("nki,nkj->nij", n, n) / k; w, v = np.linalg.eigh(C)
    return T, v[:, :, 0], np.sqrt(np.maximum(w[:, 0], 0)), np.sqrt(np.maximum(w[:, 1], 0))   # normal, thickness, width across
class DTM:
    def __init__(s, f=f"{D}/world/dtm.tif"):
        with rasterio.open(f) as r: s.a = r.read(1); s.t = ~r.transform
    def __call__(s, x, y):
        c, r = s.t * (np.asarray(x), np.asarray(y)); c = np.clip(c - .5, 0, s.a.shape[1] - 1.001); r = np.clip(r - .5, 0, s.a.shape[0] - 1.001); i, j = r.astype(int), c.astype(int); u, v = c - j, r - i; a = s.a
        return (a[i, j] * (1 - u) + a[i, j + 1] * u) * (1 - v) + (a[i + 1, j] * (1 - u) + a[i + 1, j + 1] * u) * v
def swap(X): return np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1)       # model (x east, y up, z south) to z-up
def rot_to_up(n):
    n = n / np.linalg.norm(n); v = np.cross(n, [0, 0, 1.]); c = n[2]; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def start(kind):
    """GPS gives yaw, scale and shift; people hold cameras about 1.6 m above the ground, which gives the tilt and height."""
    g = np.load(f"{Q}/gpsfit_{kind}.npz"); s, th, t = float(g["s"]), float(g["th"]), g["t"]; R = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]]); t = np.array([t[0], t[1], 0.])
    d = load(kind); P = swap(d["C"]); o = d["ok"]; dtm = DTM(); H = g["H"]; gi = g["idx"]
    for it in range(12):
        C = s * P[o] @ R.T + t; q = (C[:, 0] > BOX[0]) & (C[:, 0] < BOX[2]) & (C[:, 1] > BOX[1]) & (C[:, 1] < BOX[3]); C = C[q]; h = C[:, 2] - dtm(C[:, 0], C[:, 1]); m = np.array([30., 110.])
        A = np.stack([C[:, 0] - m[0], C[:, 1] - m[1], np.ones(len(C))], 1); b = h - np.median(h); w = (np.abs(b) < 15).astype(float)
        for _ in range(40): x = np.linalg.lstsq(A * w[:, None], b * w, rcond=None)[0]; w = 1 / np.sqrt(np.maximum(np.abs(b - A @ x), .05))
        dR = rot_to_up(np.array([-x[0], -x[1], 1])); c = np.array([m[0], m[1], np.median(C[:, 2])]); t = dR @ (t - c) + c; R = dR @ R; t[2] -= np.median(h) + x[2] - 1.6
        G = s * P[gi] @ R.T + t; W = np.ones(len(G))          # yaw, scale and shift again, now that it is level
        for _ in range(40):
            W /= W.sum(); mp, mq = W @ G[:, :2], W @ H; p, q2 = G[:, :2] - mp, H - mq; a = (W[:, None] * p * q2).sum(); b2 = (W * (p[:, 0] * q2[:, 1] - p[:, 1] * q2[:, 0])).sum(); ds = np.hypot(a, b2) / (W[:, None] * p ** 2).sum(); y = np.arctan2(b2, a); r2 = np.array([[np.cos(y), -np.sin(y)], [np.sin(y), np.cos(y)]]); e = np.hypot(*((ds * p @ r2.T + mq) - H).T); W = 1 / np.maximum(e, .05)
        z0 = np.median(G[:, 2]); Rz = np.eye(3); Rz[:2, :2] = r2; R = Rz @ R; s *= ds; t = ds * Rz @ (t - [mp[0], mp[1], z0]) + [mq[0], mq[1], z0]
    C = s * P[o] @ R.T + t; h = C[:, 2] - dtm(C[:, 0], C[:, 1]); q = (C[:, 0] > BOX[0]) & (C[:, 0] < BOX[2]) & (C[:, 1] > BOX[1]) & (C[:, 1] < BOX[3])
    print(f"{kind} start: scale {s:.5f} tilt {np.degrees(np.arccos(R[2,2])):.3f} deg, survey GPS residual median {np.median(e):.3f} m p90 {np.percentile(e,90):.3f}, camera height p10/50/90 {np.percentile(h[q],[10,50,90]).round(2)}"); return s, R, t
if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "iba"; s, R, t = start(kind); print("start", s, t)
    d = load(kind, True); X = swap(d["X"]); q = d["nv"] >= 5; X = X[q]
    L, K = lidar(); T, N, th, wd = planes(L); flat = (th < .06) & (wd > .15); print("lidar points", len(L), "planar", int(flat.sum()))
    TF = cKDTree(L[flat]); LF, NF = L[flat], N[flat]
    def move(X): return s * X @ R.T + t
    W = move(X); q = (W[:, 0] > BOX[0] + 5) & (W[:, 0] < BOX[2] - 5) & (W[:, 1] > BOX[1] + 5) & (W[:, 1] < BOX[3] - 5) & (W[:, 2] > 225) & (W[:, 2] < 300); X = X[q]; print("model points in the box", len(X))
    rng = np.random.default_rng(1)
    for it, lim in enumerate([3, 3, 3, 2, 2, 2, 1.5, 1.5, 1.5, 1, 1, 1, .8, .8, .8, .6, .6, .6] + [.5] * 20 + [.3] * 60):
        W = move(X); dist, j = TF.query(W, distance_upper_bound=lim, workers=-1); q = np.isfinite(dist); p, l, n = W[q], LF[j[q]], NF[j[q]]; e = ((p - l) * n).sum(1)
        # balance: ground is most of the points, slopes are what fix the horizontal
        up = np.abs(n[:, 2]) > .97; w = 1 / (1 + (e / .12) ** 2) ** 2; w[up] *= .25 * (~up).sum() / max(up.sum(), 1) if up.sum() > .25 * (~up).sum() else 1
        c = p.mean(0); r = p - c; J = np.concatenate([np.cross(r, n), n, (r * n).sum(1, keepdims=True)], 1); H = (J * w[:, None]).T @ J; b = -(J * w[:, None]).T @ e; x = np.linalg.solve(H + 1e-9 * np.eye(7), b)
        a = np.linalg.norm(x[:3]); k = x[:3] / max(a, 1e-12); Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); dR = np.eye(3) + np.sin(a) * Kx + (1 - np.cos(a)) * Kx @ Kx; ds = 1 + x[6]
        t = ds * dR @ (t - c) + c + x[3:6]; R = dR @ R; s *= ds
        if it % 12 == 0 or it == 94: print(f"it {it} lim {lim} pairs {q.sum()} sloped {int((~up).sum())} median |e| {np.median(np.abs(e)):.3f} sloped {np.median(np.abs(e[~up])):.3f} step {np.abs(x[3:6]).max():.4f} m {np.degrees(a):.4f} deg {x[6]:.2e}")
    g = np.load(f"{Q}/gpsfit_{kind}.npz"); C = s * swap(d["C"][g["idx"]]) @ R.T + t; dv = C[:, :2] - g["H"]; m = np.median(dv, 0); e = np.hypot(*(dv - m).T)
    print("scale", s, "yaw", np.degrees(np.arctan2(R[1, 0], R[0, 0])), "tilt", np.degrees(np.arccos(R[2, 2]))); print(f"survey GPS against the lidar fit: common offset {m}, spread after it median {np.median(e):.3f} p90 {np.percentile(e,90):.3f}, raw median {np.median(np.hypot(*dv.T)):.3f}")
    dtm = DTM(); C = s * swap(d["C"][d["ok"]]) @ R.T + t; q = (C[:, 0] > -160) & (C[:, 0] < 220) & (C[:, 1] > -180) & (C[:, 1] < 410); h = C[q, 2] - dtm(C[q, 0], C[q, 1]); print("camera height over the ground p10/50/90", np.percentile(h, [10, 50, 90]))
    np.savez(f"{Q}/world_{kind}.npz", s=s, R=R, t=t)
    # what is left, building by building: a local shift that would bring its roof and walls onto the lidar
    import json; W = move(X); dist, j = TF.query(W, distance_upper_bound=.8, workers=-1); q = np.isfinite(dist); p, l, n = W[q], LF[j[q]], NF[j[q]]; e = ((p - l) * n).sum(1); print("local shift still wanted, cm (east, north, up), and median misfit cm")
    for b in json.load(open(f"{Q}/footprints.json")):
        if not b["name"]: continue
        r = np.array(b["ring"]); m = (p[:, 0] > r[:, 0].min() - 1) & (p[:, 0] < r[:, 0].max() + 1) & (p[:, 1] > r[:, 1].min() - 1) & (p[:, 1] < r[:, 1].max() + 1) & (p[:, 2] > dtm(p[:, 0], p[:, 1]) + 2.5)
        if m.sum() < 250: continue
        w = np.ones(m.sum()); 
        for _ in range(30): x, *_r = np.linalg.lstsq(n[m] * w[:, None], -e[m] * w, rcond=None); w = 1 / (1 + ((e[m] + n[m] @ x) / .08) ** 2)
        print(f"  {b['name'][:28]:28s} n {m.sum():6d} shift {np.round(100*x,1)} misfit {100*np.median(np.abs(e[m])):.1f}")
