"""Feature values of low masses at known places. For tuning shrubs.py."""
import numpy as np, os, sys
H = os.path.expanduser("~"); Z = np.load(H+"/scratch/grass/shrub_cache.npz"); L, k, top, nd, lu, cls = Z["L"], Z["k"], Z["top"], Z["ndvi"], Z["lum"], Z["cls"]; W = top.shape[1]
from scipy.spatial import cKDTree
T = cKDTree(L[:, :2])
K = {
  "WALL_uris": (-60, -14, 1.5), "WALL_terr": (-50, 2, 1), "WALL_gate": (20, -100, 1.2), "WALL_ws": (-13, -128, 1), "BRANCH_a": (-85, -54, 1.5), "BRANCH_b": (10, -50, 2), "BRANCH_c": (23, -112, 2.5), "CAR?": (-54, 32, 2.5), "shrub_stairs": (16, -74, 2), "shrub_sage": (25, -78, 2), "shrub_chapel": (28, -48, 2), "shrub_chapel2": (48, -62, 2), "shrub_barnes": (35, -145, 3), "shrub_barnes2": (65, -155, 4), "balls": (99, -117, 2), "uris_n": (-18, 48, 2), "uris_e": (-8, 45, 1.5), "uris_s": (-6, -9, 2)}
print("name            n  dens  hmed h85 hmax topmed  score  multi  thick  ndvi  lum")
for n, (x, y, r) in K.items():
    q = T.query_ball_point((x, y), r); P = L[q]
    if len(P) < 3: print(n, "few", len(P)); continue
    D = P[:, :2]-P[:, :2].mean(0); th = np.sqrt(np.linalg.eigvalsh(np.cov(D.T))[0]); kk = k[q]; t = top.ravel()[kk]
    print(f"{n:14s} {len(P):4d} {len(P)/(np.pi*r*r):5.1f} {np.median(P[:,3]):5.2f} {np.percentile(P[:,3],85):5.2f} {P[:,3].max():5.2f} {np.median(t):6.2f} {P[:,4].mean():6.2f} {P[:,5].mean():6.2f} {th:6.2f} {np.nanmedian(nd.ravel()[kk]):6.2f} {np.nanmedian(lu.ravel()[kk]):6.2f}")
