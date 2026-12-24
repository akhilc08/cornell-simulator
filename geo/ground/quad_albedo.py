"""The colour of the Arts Quad without what five spring flights left in it: branch shade under the oaks (a brown disc round every trunk) and turf colour on the edges of walks that were drawn too narrow.
$GP geo/ground/quad_albedo.py   after albedo.py and surfaces.py, before tiles.py albedo -100 0 200 400. Keeps the untouched original in albedo_quad0.npy, so it can run again."""
import os, sys, numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from surfaces import QUAD, Block, O
K = Block(-20, 50, 125, 325, 0); s = np.s_[K.j0:K.j1, K.i0:K.i1]; A = np.load(O+"/albedo.npy", mmap_mode="r+"); f = O+"/albedo_quad0.npy"
if not os.path.exists(f): np.save(f, np.asarray(A[s]))
a = (np.load(f).astype(np.float32)/255)**2.2; C = np.load(O+"/cls.npy", mmap_mode="r")[s]; q = K.ras([QUAD]) > 0
def blur(m, sg): w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), sg)+1e-4; return np.stack([cv2.GaussianBlur(a[..., k]*m, (0, 0), sg)/w for k in range(3)], -1)
out = a.copy(); l = lambda v: (v*[.3, .6, .1]).sum(-1, keepdims=True)
g = (C == 1) & q; gi = ndi.binary_erosion(g, iterations=4); m = np.median(a[gi], 0); r = np.clip(l(a)/l(m), .3, 3)**.15; hue = (a/l(a))/(m/l(m)); out[g | (C == 5) & q] = (m*r*np.clip(hue, .5, 2)**.25)[g | (C == 5) & q]
p = (C == 10) & q; pi = ndi.binary_erosion(p, iterations=4); mp = np.median(a[pi], 0); b = blur(pi, 5); has = cv2.GaussianBlur(pi.astype(np.float32), (0, 0), 5)[..., None] > .02; b = np.where(has, b, mp); gray = l(b)*mp/l(mp); out[p] = (gray*.5+mp*.5)[p]
A[s] = np.clip(out**(1/2.2)*255+.5, 0, 255).astype(np.uint8); A.flush(); print("lawn", m, "walks", mp)
