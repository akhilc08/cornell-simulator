import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_lidar import *
for kind in ("iba", "disco"):
    s, R, t = start(kind); d = load(kind); o = d["ok"]; C = s * swap(d["C"][o]) @ R.T + t; dtm = DTM(); h = C[:, 2] - dtm(C[:, 0], C[:, 1])
    print(kind, "camera height above ground (dm), median per 25 m cell"); 
    for y in range(400, -200, -25): print(f"{y:5d}", " ".join(f"{10*np.median(h[m]):5.0f}" if (m := (np.abs(C[:, 0] - x) < 12.5) & (np.abs(C[:, 1] - y) < 12.5)).sum() > 3 else "    ." for x in range(-150, 201, 25)))
    # plane fit of the height error
    q = (np.abs(h - 1.6) < 12) & (C[:, 0] > -160) & (C[:, 0] < 220) & (C[:, 1] > -180) & (C[:, 1] < 410); A = np.stack([C[q, 0] / 100, C[q, 1] / 100, np.ones(q.sum())], 1); b = h[q] - 1.6; w = np.ones(len(b))
    for _ in range(50): x = np.linalg.lstsq(A * w[:, None], b * w, rcond=None)[0]; w = 1 / np.sqrt(np.maximum(np.abs(b - A @ x), .05))
    print("  tilt (m per 100 m east, north) and offset", x, "median |res|", np.median(np.abs(b - A @ x)))
