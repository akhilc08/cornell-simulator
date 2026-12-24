"""Contact sheet of the CC0 leaf scans. $GEO gen/plants/leaf_sheet.py out.jpg"""
import cv2, glob, os, sys, numpy as np
D = os.path.expanduser("~/scratch/trees/cc0"); S = 420; tiles = []
for d in sorted(glob.glob(D+"/LeafSet*")):
    c = cv2.imread(d+"/color.jpg"); o = cv2.imread(d+"/opacity.jpg", 0); h, w = c.shape[:2]; o = cv2.resize(o, (w, h)); a = o[..., None]/255.
    k = S/max(h, w); im = cv2.resize((c*a+np.array([110, 90, 90])*(1-a)).astype("u1"), None, fx=k, fy=k, interpolation=cv2.INTER_AREA); t = np.full((S+26, S, 3), 60, "u1"); t[:im.shape[0], :im.shape[1]] = im
    cv2.putText(t, f"{os.path.basename(d)[-3:]}  {w}x{h}  a={o.mean()/255:.2f}", (4, S+19), 0, .55, (255, 255, 255), 1); tiles.append(t)
n = 6; tiles += [np.zeros_like(tiles[0])]*(-len(tiles) % n)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(tiles[i:i+n]) for i in range(0, len(tiles), n)]), [1, 85])
