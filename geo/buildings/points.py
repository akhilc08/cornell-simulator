"""Lidar as a random-access store: every point sorted by 1 m cell, so a building can fetch its own points in milliseconds.
  $GEO geo/buildings/points.py        builds ~/scratch/buildings/pts/{xyz,att}.npy + start.npy
  from points import Points; P = Points(); xyz, att = P.box(x0, y0, x1, y1)
att columns: class, return number, number of returns, intensity (uint16)."""
import os, glob, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import CORE
OUT = os.path.expanduser("~/scratch/buildings/pts")
X0, Y0, X1, Y1 = CORE; W, H = X1 - X0, Y1 - Y0

class Points:
    def __init__(s, mmap=True):
        m = "r" if mmap else None
        s.xyz = np.load(f"{OUT}/xyz.npy", mmap_mode=m); s.att = np.load(f"{OUT}/att.npy", mmap_mode=m); s.start = np.load(f"{OUT}/start.npy", mmap_mode=m)
    def box(s, x0, y0, x1, y1):
        i0, i1 = max(0, int(x0 - X0)), min(W - 1, int(x1 - X0)); j0, j1 = max(0, int(y0 - Y0)), min(H - 1, int(y1 - Y0))
        if i1 < i0 or j1 < j0: return np.zeros((0, 3), "f4"), np.zeros((0, 4), "u2")
        a = [(int(s.start[j * W + i0]), int(s.start[j * W + i1 + 1])) for j in range(j0, j1 + 1)]
        xyz = np.concatenate([s.xyz[p:q] for p, q in a]); att = np.concatenate([s.att[p:q] for p, q in a])
        k = (xyz[:, 0] >= x0) & (xyz[:, 0] <= x1) & (xyz[:, 1] >= y0) & (xyz[:, 1] <= y1)
        return xyz[k], att[k]

def read(f):
    import laspy
    p = laspy.read(f); c = np.asarray(p.classification)
    xyz = np.stack([np.asarray(p.x), np.asarray(p.y), np.asarray(p.z)], 1).astype("f4")
    att = np.stack([c, np.asarray(p.return_number), np.asarray(p.number_of_returns), np.asarray(p.intensity)], 1).astype("u2")
    k = (c != 7) & (c != 18) & (xyz[:, 0] >= X0) & (xyz[:, 0] < X1) & (xyz[:, 1] >= Y0) & (xyz[:, 1] < Y1)
    return xyz[k], att[k]

if __name__ == "__main__":
    import concurrent.futures as cf
    os.makedirs(OUT, exist_ok=True)
    with cf.ProcessPoolExecutor(12) as ex: R = list(ex.map(read, sorted(glob.glob(os.path.expanduser("~/data/lidar/t_*.laz")))))
    xyz = np.concatenate([r[0] for r in R]); att = np.concatenate([r[1] for r in R]); del R
    cell = (xyz[:, 1] - Y0).astype(np.int64) * W + (xyz[:, 0] - X0).astype(np.int64)
    o = np.argsort(cell, kind="stable"); cell = cell[o]
    np.save(f"{OUT}/xyz.npy", xyz[o]); np.save(f"{OUT}/att.npy", att[o])
    np.save(f"{OUT}/start.npy", np.searchsorted(cell, np.arange(W * H + 1)).astype(np.int64))
    c = att[:, 0]; print(len(xyz) / 1e6, "M points; classes", dict(zip(*np.unique(c, return_counts=True))), "returns", np.bincount(att[:, 1])[:8], "of", np.bincount(att[:, 2])[:8])
