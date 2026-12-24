"""Measured reflectance along the middle of every fitted road and path (green band, shadow-free composite). -> strip_ref.npy, used by surfaces.py to tell concrete from asphalt"""
import os, pickle, numpy as np
O = os.path.expanduser("~/scratch/ground2"); S = pickle.load(open(O+"/strips.pkl", "rb")); A = np.load(O+"/albedo_lin.npy", mmap_mode="r")[1]; r = np.full(len(S), np.nan)
for k, s in enumerate(S):
    m = s["mid"]; n = max(1, len(m)//40); p = np.concatenate([m[1:-1:n] if len(m) > 4 else m, (s["left"]*.3+s["mid"]*.7)[1:-1:n], (s["right"]*.3+s["mid"]*.7)[1:-1:n]]); i, j = ((p[:, 0]+1500)*4).astype(int).clip(0, 13999), ((1500-p[:, 1])*4).astype(int).clip(0, 11999); v = np.asarray(A[j, i]).astype(float); v = v[v > .01]
    if len(v) >= 4: r[k] = np.median(v)
np.save(O+"/strip_ref.npy", r); c = np.array([s["cls"] for s in S]); kd = np.array([s["kind"] for s in S]); [print(n, "median %.3f, 10-90%% %.3f..%.3f" % tuple(np.nanpercentile(r[(c == v) & (kd == "path")], [50, 10, 90]))) for n, v in (("concrete", 9), ("asphalt", 10)) if ((c == v) & (kd == "path")).any()]
