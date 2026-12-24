"""Pictures of the raw bake: ground map (leaf | bare) and one layer of the five sky faces. args: xmin ymin xmax ymax out.jpg [layer]"""
import sys, os, numpy as np, cv2
from fa import SKY, GND, heights, SKY_H
W = os.path.expanduser("~/scratch/light/bake/"); a, b, c, d = map(float, sys.argv[1:5]); lay = int(sys.argv[6]) if len(sys.argv) > 6 else 1
g = np.load(W+"ground.npy", mmap_mode="r"); x0, z0, cs = GND[:3]; s = np.s_[int((-d-z0)/cs):int((-b-z0)/cs), int((a-x0)/cs):int((c-x0)/cs)]; q = np.asarray(g[s]).astype(np.float32)
top = np.concatenate([q[..., 0], q[..., 1]], 1)
v = np.load(W+"sky0.npy", mmap_mode="r"); x0, z0, cs = SKY[0][:3]; s = np.s_[lay, int((-d-z0)/cs):int((-b-z0)/cs), int((a-x0)/cs):int((c-x0)/cs)]; q = np.asarray(v[s]).astype(np.float32)
R = lambda i, w: cv2.resize(np.concatenate(list(i), 1), (w, int(w*i[0].shape[0]/sum(j.shape[1] for j in i))), interpolation=cv2.INTER_AREA)
w = 1600; im = np.concatenate([R([top], w), R([q[..., k] for k in range(5)], w), R([q[..., k+5] for k in range(5)], w)], 0)
cv2.imwrite(sys.argv[5], (np.sqrt(np.clip(im, 0, 1))*255).astype(np.uint8), [1, 88]); print("faces +x -x +y +z -z at", heights(SKY_H)[lay], "m")
