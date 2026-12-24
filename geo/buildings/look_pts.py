"""One building's points large: plan coloured by height, and both elevations, with the fitted surface.  look_pts.py out.jpg id"""
import sys, json, numpy as np, cv2, roofs as R, model as M
from shapely.geometry import Polygon
R.init(); B = {b["id"]: b for b in json.load(open(R.S+"/footprints.json"))}; out = []
for i in sys.argv[2:]:
    r = R.one(B[i], keep=True); BB, kind, info, ft, u, v, z, rough, ins, F = r["_"]; b = F.bounds; k = (u > b[0]-2) & (u < b[2]+2) & (v > b[1]-2) & (v < b[3]+2) & (z > r["zg"]+1.2); s = min(740/(b[2]-b[0]+5), 560/(b[3]-b[1]+5)); im = np.full((600, 1560, 3), 255, np.uint8)
    hi = np.percentile(z[k & (rough < 16)], 97)+1.5; q = np.clip((z-r["zg"]-2)/(hi-r["zg"]-2), 0, 1); col = cv2.applyColorMap((q*255).astype("u1")[None], cv2.COLORMAP_TURBO)[0]
    for a in np.flatnonzero(k)[np.argsort(z[k])]: cv2.circle(im, (int(10+(u[a]-b[0]+2.5)*s), int(20+(b[3]+2.5-v[a])*s)), 3 if rough[a] < 12 else 1, tuple(int(c) for c in col[a]), -1, cv2.LINE_AA)
    cv2.polylines(im, [np.array([[int(10+(x-b[0]+2.5)*s), int(20+(b[3]+2.5-y)*s)] for x, y in F.exterior.coords])], True, (0, 0, 0), 1, cv2.LINE_AA)
    for bl, t in zip(BB, kind): p = bl.r; cv2.rectangle(im, (int(10+(p[0]-b[0]+2.5)*s), int(20+(b[3]+2.5-p[3])*s)), (int(10+(p[1]-b[0]+2.5)*s), int(20+(b[3]+2.5-p[2])*s)), (150, 150, 150), 1); cv2.putText(im, f"{R.prim.NAMES[bl.t]}/{t}", (int(14+(p[0]-b[0]+2.5)*s), int(32+(b[3]+2.5-p[3])*s)), 0, .36, (120, 0, 120), 1, cv2.LINE_AA)
    for ax, (A, o, y0) in enumerate(((u, v, 290), (v, u, 585))):
        w = b[ax+2]-b[ax]+4; sx = min(760/w, 260/(hi-r["zg"]+1)); zz = np.full(len(A), np.nan)
        for bl in BB: m = (u >= bl.r[0]) & (u <= bl.r[1]) & (v >= bl.r[2]) & (v <= bl.r[3]); zz[m] = np.fmax(zz[m], bl.z(u[m], v[m]))
        for a in np.flatnonzero(k & ins):
            if np.isfinite(zz[a]): cv2.circle(im, (int(790+(A[a]-b[ax]+2)*sx), int(y0-(zz[a]-r["zg"])*sx)), 1, (0, 170, 0), -1)
        for a in np.flatnonzero(k & ins): cv2.circle(im, (int(790+(A[a]-b[ax]+2)*sx), int(y0-(z[a]-r["zg"])*sx)), 2 if rough[a] < 12 else 1, (0, 0, 0) if rough[a] < 12 else (170, 170, 170), -1)
    cv2.putText(im, f"{i} {B[i]['addr']} smooth {int((k & ins & (rough < 12)).sum())} of {int((k & ins).sum())} area {F.area:.0f}", (790, 14), 0, .42, (0, 0, 0), 1, cv2.LINE_AA); out.append(im)
cv2.imwrite(sys.argv[1], np.vstack(out), [1, 85])
