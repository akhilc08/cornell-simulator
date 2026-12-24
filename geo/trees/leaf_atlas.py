"""Sixteen single leaves for the leaf fall (web/src/world/plants/leaf-fall.ts), cut from CC0 scans by ambientCG -> gen/trees/trees.leaves.webp
4 x 4 cells of 256 px, stalk down. Rows from the top of the file: maple, red maple, oak, oval (elm, beech, linden). Colour fills the gaps, so edges never go dark."""
import numpy as np, cv2, os, json
from scipy import ndimage as ndi
from cfg import GEN
SRC = os.path.expanduser("~/scratch/trees/cc0"); C = 256; PADW = 10
# set, quarter turns anticlockwise that bring the stalk down, which leaves (biggest first in reading order)
ROWS = [[("LeafSet027", 0, (0, 2, 6, 7))], [("LeafSet028", 1, (4, 7, 3, 15))], [("LeafSet030", -1, (0, 5, 8, 14))], [("LeafSet007", 1, (0, 2)), ("LeafSet008", 1, (3, 4))]]
out = np.zeros((4*C, 4*C, 4), "f4"); lum = []
for j, row in enumerate(ROWS):
    i = 0
    for name, turn, pick in row:
        a = cv2.imread(f"{SRC}/{name}/color.jpg").astype("f4")/255; o = cv2.imread(f"{SRC}/{name}/opacity.jpg", 0); o = cv2.resize(o, (a.shape[1], a.shape[0])).astype("f4")/255
        lab, n = ndi.label(o > .5); size = ndi.sum(o > .5, lab, range(1, n+1)); keep = [k+1 for k in range(n) if size[k] > .12*np.max(size)]; box = ndi.find_objects(lab); cen = {k: ((box[k-1][0].start+box[k-1][0].stop)/2, (box[k-1][1].start+box[k-1][1].stop)/2) for k in keep}
        tol = a.shape[0]/9; ys = sorted(c[0] for c in cen.values()); lines = []
        for y in ys:
            if not lines or y-lines[-1] > tol: lines.append(y)
        keep.sort(key=lambda k: (int(np.argmin([abs(cen[k][0]-l) for l in lines])), cen[k][1])); print(name, len(keep), "leaves")
        for p in pick:
            k = keep[min(p, len(keep)-1)]; s = tuple(slice(max(b.start-6, 0), b.stop+6) for b in box[k-1]); m = np.where((lab[s] == k) | (lab[s] == 0), o[s], 0); q = np.dstack([a[s], m]); q = np.rot90(q, turn).copy()
            idx = ndi.distance_transform_edt(q[..., 3] < .9, return_distances=False, return_indices=True); q[..., :3] = q[..., :3][tuple(idx)]
            h, w = q.shape[:2]; f = (C-2*PADW)/max(h, w); q = cv2.resize(q, (max(1, round(w*f)), max(1, round(h*f))), interpolation=cv2.INTER_AREA); h, w = q.shape[:2]
            cell = np.zeros((C, C, 4), "f4"); y, x = (C-h)//2, (C-w)//2; cell[..., :3] = q[..., :3][q[..., 3] > .9].mean(0); cell[y:y+h, x:x+w] = q; idx = ndi.distance_transform_edt(cell[..., 3] < .9, return_distances=False, return_indices=True); cell[..., :3] = cell[..., :3][tuple(idx)]
            lin = np.where(cell[..., :3] <= .04045, cell[..., :3]/12.92, ((cell[..., :3]+.055)/1.055)**2.4); lum.append(float((lin[cell[..., 3] > .5][:, ::-1] @ [.3, .59, .11]).mean())); out[j*C:(j+1)*C, i*C:(i+1)*C] = cell; i += 1
os.makedirs(f"{GEN}/trees", exist_ok=True); f = f"{GEN}/trees/trees.leaves.webp"; cv2.imwrite(f, (np.clip(out, 0, 1)*255).round().astype("uint8"), [cv2.IMWRITE_WEBP_QUALITY, 92]); print(os.path.getsize(f)//1024, "KB; mean luminance per leaf (linear):", [round(v, 3) for v in lum])
g = np.full((4*C, 4*C, 3), .72, "f4"); v = out[..., :3]*out[..., 3:]+g*(1-out[..., 3:]); cv2.imwrite(os.path.expanduser("~/scratch/forest/pic/leaves.jpg"), (v*255).astype("uint8"), [1, 90])
