"""Read the dataset's Bundler files into numpy (cameras and sparse points). Data only: nothing that ships with it is run.
Bundler convention: x_cam = R X + t, looking down -z, p = -P/P.z, p' = f (1 + k1 r^2 + k2 r^4) p, origin at the image centre, y up."""
import numpy as np, os, sys
Q = os.path.expanduser("~/data/quad"); RES = f"{Q}/results/ArtsQuad_dataset_results"
def names(): return [l.split()[0] for l in open(f"{RES}/list.txt")]
def load(kind, points=False):
    f = f"{Q}/{kind}{'_pts' if points else ''}.npz"
    if os.path.exists(f): return dict(np.load(f))
    with open(f"{RES}/artsquad.{kind}.out") as h:
        h.readline(); nc, npt = map(int, h.readline().split())
        A = np.array([[float(v) for v in h.readline().split()] for _ in range(nc * 5)])
        A = A.reshape(nc, 5, 3); d = dict(f=A[:, 0, 0], k1=A[:, 0, 1], k2=A[:, 0, 2], R=A[:, 1:4], t=A[:, 4])
        d["ok"] = (np.abs(A[:, 1:4]).sum((1, 2)) > 0); d["C"] = -np.einsum("nji,nj->ni", d["R"], d["t"])
        if points:
            X = np.empty((npt, 3)); rgb = np.empty((npt, 3), np.uint8); nv = np.empty(npt, np.int32); ci = []; xy = []; kid = []
            for i in range(npt):
                X[i] = [float(v) for v in h.readline().split()]; rgb[i] = [int(float(v)) for v in h.readline().split()]
                v = h.readline().split(); n = int(v[0]); nv[i] = n
                ci += v[1::4]; kid += v[2::4]; xy += v[3::4]; xy += v[4::4]
            ci = np.array(ci, np.int32); kid = np.array(kid, np.int32)
            # xy was appended per point as n x values then n y values: untangle
            xy = np.array(xy, np.float32); o = np.repeat(np.concatenate([[0], np.cumsum(nv)[:-1]]), nv); n = np.repeat(nv, nv)
            j = np.arange(len(ci)) - o; xs = xy[2 * o + j]; ys = xy[2 * o + n + j]
            d.update(X=X, rgb=rgb, nv=nv, ci=ci, kid=kid, xy=np.stack([xs, ys], 1))
    np.savez(f, **d); return d
if __name__ == "__main__":
    for k in ("gt", "iba", "disco"):
        d = load(k); o = d["ok"] | (np.abs(d["t"]).sum(1) > 0); C = d["C"]
        print(k, "cameras", int(d["ok"].sum()), "with position", int(o.sum()))
        if d["ok"].any(): c = C[d["ok"]]; print("  centre median", np.median(c, 0), "p5", np.percentile(c, 5, 0), "p95", np.percentile(c, 95, 0), "f", np.percentile(d["f"][d["ok"]], [5, 50, 95]))
    for k in ("iba", "disco"):
        d = load(k, True); print(k, "points", len(d["X"]), "observations", len(d["ci"]), "median X", np.median(d["X"], 0))
