"""Fallen-leaf atlas from CC0 leaf scans (ambientCG): 4 x 4 leaves, 256 px each. rgb = the scan's own colour (sRGB), brightness evened out to a mean linear luminance of 0.22, a = shape.
Row 0-1 maples, row 2 oaks, row 3 oval leaves. $GEO gen/plants/litter_atlas.py"""
import cv2, os, numpy as np
D = os.path.expanduser("~/scratch/trees/cc0"); O = os.path.expanduser("~/far-above/web/public/gen/plants"); os.makedirs(O, exist_ok=True); N = 256
def leaves(k):
    c = cv2.imread(f"{D}/LeafSet{k}/color.jpg").astype("f4")/255; h, w = c.shape[:2]; a = cv2.resize(cv2.imread(f"{D}/LeafSet{k}/opacity.jpg", 0), (w, h)).astype("f4")/255
    n, lab, st, ce = cv2.connectedComponentsWithStats((a > .5).astype("u1")); out = []
    for i in range(1, n):
        x, y, ww, hh, ar = st[i]
        if ar < 6000: continue
        m = (lab == i).astype("u1"); ed = cv2.erode(m, np.ones((9, 9), "u1")); ys, xs = np.where(ed); 
        q = np.stack([xs, ys], 1).astype("f4"); p = q.mean(0); u, s, v = np.linalg.svd(q-p, full_matrices=False); ang = np.degrees(np.arctan2(v[0, 1], v[0, 0]))
        L = max((((q-p)@v.T).max(0)-((q-p)@v.T).min(0)))*1.04+14; M = cv2.getRotationMatrix2D(tuple(map(float, p)), ang, N/L); mid = ((q-p)@v.T); mid = (mid.max(0)+mid.min(0))/2; pm = p+mid@v
        r = M[:, :2]@pm+M[:, 2]; M[:, 2] += N/2-r; aa = cv2.warpAffine(a*(cv2.dilate(m, np.ones((5, 5), "u1"))), M, (N, N), flags=cv2.INTER_AREA); cc = cv2.warpAffine(c, M, (N, N), flags=cv2.INTER_AREA); out.append((ar, y, x, cc, aa))
    out.sort(key=lambda t: (round(t[1]/300), t[2])); return [(t[3], t[4]) for t in out]
A = leaves("021"); B = leaves("027"); C = leaves("028"); K = leaves("030"); E = leaves("008"); F = leaves("011"); H = leaves("007"); print([len(q) for q in (A, B, C, K, E, F, H)])
pick = [B[2], B[4], A[0], A[7], B[6], B[8], C[0], C[8]]+[K[0], K[4], K[9], K[13]]+[E[2], F[0], H[2], F[5]]
im = np.zeros((4*N, 4*N, 4), "f4")
for i, (c, a) in enumerate(pick):
    l = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); m = a > .6; mu = np.average((l@np.array([.1, .6, .3]))[m]); rel = l*.22/mu
    w = cv2.GaussianBlur(m.astype("f4"), (0, 0), 6)[..., None]+1e-3; fill = cv2.GaussianBlur(rel*m[..., None], (0, 0), 6)/w; rel = np.where(m[..., None], rel, fill); y, x = divmod(i, 4)
    im[y*N:(y+1)*N, x*N:(x+1)*N, :3] = np.where(rel <= .0031308, rel*12.92, 1.055*np.maximum(rel, 1e-6)**(1/2.4)-.055); im[y*N:(y+1)*N, x*N:(x+1)*N, 3] = a
v = (im*255+.5).clip(0, 255).astype("u1"); cv2.imwrite(O+"/litter-leaves.webp", v, [cv2.IMWRITE_WEBP_QUALITY, 92]); print(os.path.getsize(O+"/litter-leaves.webp")/1e3, "kB")
cv2.imwrite(os.path.expanduser("~/scratch/grass/atlas.jpg"), (v[..., :3]*(v[..., 3:]/255.)+70*(1-v[..., 3:]/255.)).astype("u1"))
