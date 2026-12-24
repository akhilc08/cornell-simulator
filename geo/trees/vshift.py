"""Crown circles over several aerials, optionally with the estimated lean: python vshift.py x0 y0 x1 y1 scale out.jpg [shift.pkl] layers..."""
import sys, numpy as np, cv2, rasterio, pickle
from rasterio.windows import from_bounds
from cfg import *
x0, y0, x1, y1, S_ = map(float, sys.argv[1:6]); out = sys.argv[6]; L = sys.argv[7:]; K = None
if L[0].endswith(".pkl"): K = pickle.load(open(L.pop(0), "rb"))
D = np.load(f"{OUT}/trees.npz"); T = []; KEY = {"2023": "s23", "2023_cir": "cir"}
for lay in L:
    W, H = int((x1-x0)*S_), int((y1-y0)*S_)
    with rasterio.open(f"{ORT}/{lay}.tif") as s: a = cv2.resize(s.read(window=from_bounds(x0, y0, x1, y1, s.transform))[:3].transpose(1, 2, 0)[..., ::-1], (W, H), interpolation=cv2.INTER_CUBIC)
    a = np.ascontiguousarray(a)
    for i in np.nonzero((D["x"] > x0) & (D["x"] < x1) & (D["y"] > y0) & (D["y"] < y1) & (D["h"] > 6))[0]:
        k = (0, 0) if K is None else K[(int(D["x"][i]//500), int(D["y"][i]//500))][KEY.get(lay, lay[5:])][:2]; h = D["h"][i]*.75
        cv2.circle(a, (int((D["x"][i]+k[0]*h-x0)*S_), int((y1-D["y"][i]-k[1]*h)*S_)), int(D["r"][i]*S_), (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(a, lay, (8, 24), 0, .8, (255, 255, 255), 2); T.append(a)
cv2.imwrite(out, np.hstack(T), [1, 90])
