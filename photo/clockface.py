"""Crops of the clock on McGraw Tower from photographs that show it, to read the true time.   clockface.py <out.jpg> <id>..."""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quadcams import C, proj, Q
c = C(); T = []
Z = 243.9 + 31.4      # height of the dials, checked by eye
for k in sys.argv[2:]:
    i = c.ix[k]; P = np.array([[0, -4., Z], [4., 0, Z], [0, 4., Z], [-4., 0, Z]]); n = np.array([[0, -1, 0], [1, 0, 0], [0, 1, 0], [-1, 0, 0.]]); v = c.C[i] - P; f = (v * n).sum(1) / np.linalg.norm(v, axis=1); j = f.argmax(); p, z = proj(c, i, P[j:j + 1]); r = c.K[i][0] / z[0] * 2.9; im = cv2.imread(f"{Q}/img/{c.name[i]}", 1 | cv2.IMREAD_IGNORE_ORIENTATION); x, y = p[0]; pad = int(r) + 5; im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_CONSTANT); a = im[int(y - r) + pad:int(y + r) + pad, int(x - r) + pad:int(x + r) + pad]
    if a.size == 0: continue
    a = cv2.resize(a, (300, 300), interpolation=cv2.INTER_CUBIC); cv2.putText(a, f"{k} {c.meta[c.name[i]]['date'][5:16]} {'SENW'[j]} {2*r:.0f}px", (4, 16), 0, .45, (0, 255, 255), 1, cv2.LINE_AA); T.append(a)
while len(T) % 5: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(T[k:k + 5], 1) for k in range(0, len(T), 5)]), [1, 92])
