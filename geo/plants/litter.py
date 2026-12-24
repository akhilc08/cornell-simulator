"""Fallen leaves in late October, 2 m map over CORE, from every real tree's place, size, species and measured October colour.
Writes gen/plants/litter-type.png (R maple-like, G oak-like, B oval leaves, A small leaflets and ginkgo; value/255 = share of open ground covered),
gen/plants/litter-colour.png (sRGB mean leaf colour) and litter.json. Run on the forge: $GEO geo/plants/litter.py"""
import json, os, sys, numpy as np, cv2, numba as nb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+"/.."); from frame import CORE
G = os.path.expanduser("~/far-above/web/public/gen"); O = G+"/plants"; os.makedirs(O, exist_ok=True)
J = json.load(open(G+"/trees/trees.json")); B = np.fromfile(G+"/trees/trees.bin", "u1").reshape(-1, J["stride"]); F = J["fields"]
def f(n):
    t, o = F[n]; w = {"uint16": 2, "uint8": 1, "int8": 1}[t]; return np.frombuffer(B[:, o:o+w].tobytes(), {"uint16": "<u2", "uint8": "u1", "int8": "i1"}[t]).astype("f4")
x, y = f("x")*.1+J["origin"][0], f("y")*.1+J["origin"][1]; r = f("r")*.06; h = f("h")*.2; sp = f("sp").astype(int); fl = f("flags").astype(int); col = (np.stack([f("fr"), f("fg"), f("fb")], 1)/255)**2; tm = f("time")/127; name = J["species"]
# kind of leaf, share already down on 24 October, brightness of the leaf once down, usual colour (linear) to lean on where the measured one is dull
S = dict(red_oak=(1, .22, (.30, .13, .05)), pin_oak=(1, .2, (.30, .10, .045)), sugar_maple=(0, .5, (.50, .20, .035)), red_maple=(0, .6, (.42, .10, .035)), norway_maple=(0, .22, (.52, .36, .05)), london_plane=(0, .3, (.36, .24, .09)),
  crabapple=(2, .45, (.36, .20, .05)), cherry=(2, .5, (.40, .18, .05)), magnolia=(2, .4, (.33, .22, .08)), elm=(2, .5, (.48, .34, .06)), linden=(2, .6, (.46, .34, .08)), birch=(2, .5, (.52, .38, .06)), beech=(2, .25, (.38, .21, .07)),
  honeylocust=(3, .75, (.55, .40, .06)), ash_walnut=(3, .9, (.42, .31, .08)), ginkgo=(3, .25, (.62, .47, .05)))
x0, y0, x1, y1 = CORE; R = 2.0; W, H = int((x1-x0)/R), int((y1-y0)/R)
kind = np.full(len(x), -1); down = np.zeros(len(x), "f4"); use = np.zeros((len(x), 3), "f4")
for i, n in enumerate(name):
    m = sp == i
    if n in S: k, d, c = S[n]; kind[m] = k; down[m] = np.clip(d+tm[m]*.25, .05, .97); use[m] = np.array(c)
lum = lambda c: c@np.array([.3, .6, .1])
sat = np.clip((col[:, 0]-col[:, 2])/(col.max(1)+1e-3), 0, 1); w = (.55*sat*(col[:, 0] > col[:, 1]*.8))[:, None]; c = col*(lum(use)/np.maximum(lum(col), .02))[:, None]; use = use*(1-w)+np.clip(c, 0, .7)*w
ok = (kind >= 0) & ((fl & 2) == 0) & (h > 2.5) & (x > x0-40) & (x < x1+40) & (y > y0-40) & (y < y1+40); print("leaf-dropping trees", ok.sum())
@nb.njit(cache=True)
def stamp(x, y, r, kind, amt, use, A, C, x0, y1, R):
    H, W, _ = A.shape
    for t in range(len(x)):
        rr = max(r[t], .8); reach = rr*3.6+4; cx, cy = x[t]+1.2, y[t]-.4
        s1, s2 = .62*rr+.4, 1.5*rr+1.5; n1 = .68*rr*rr/(2*s1*s1); n2 = .32*rr*rr/(2*s2*s2)
        for j in range(max(0, int((y1-cy-reach)/R)), min(H, int((y1-cy+reach)/R)+1)):
            for i in range(max(0, int((cx-reach-x0)/R)), min(W, int((cx+reach-x0)/R)+1)):
                dx = x0+(i+.5)*R-cx; dy = y1-(j+.5)*R-cy; d2 = dx*dx+dy*dy; v = amt[t]*(n1*np.exp(-d2/(2*s1*s1))+n2*np.exp(-d2/(2*s2*s2)))
                A[j, i, kind[t]] += v
                for q in range(3): C[j, i, q] += v*use[t, q]
A = np.zeros((H, W, 4), "f4"); C = np.zeros((H, W, 3), "f4"); i = np.where(ok)[0]
stamp(x[i], y[i], r[i], kind[i], down[i]*4.5, use[i], A, C, float(x0), float(y1), R)          # 4.5 = leaf area over crown area
tot = A.sum(2, keepdims=True); C = C/np.maximum(tot, 1e-4); base = np.array([.40, .22, .06]); k = np.clip(tot/.02, 0, 1); C = C*k+base*(1-k)
cov = 1-np.exp(-tot*.8); A = A/np.maximum(tot, 1e-6)*cov
srgb = lambda v: np.where(v <= .0031308, v*12.92, 1.055*np.maximum(v, 1e-9)**(1/2.4)-.055)
import zlib
P = [np.round(A[..., k]*63).astype("u1") for k in range(4)]+[np.round(srgb(C[..., k])*63).clip(0, 63).astype("u1") for k in range(3)]
D = np.stack(P); L = D.copy(); L[:, :, 1:] = D[:, :, 1:]-D[:, :, :-1]; b = zlib.compress(L.tobytes(), 9); open(O+"/litter.bin.z", "wb").write(b)
json.dump(dict(version=1, file="litter.bin.z", x0=x0, y1=y1, step=R, w=W, h=H, planes=["maple", "oak", "oval", "small", "r", "g", "b"], encoding="zlib of uint8 planes, each row stored as difference to the left; values 0..63. First four: share of open woodland floor covered on 24 October by that kind of leaf. r g b: sRGB leaf colour. Row 0 is north. Lawns are raked and mown, use about 0.35 of it there, walks 0.12"), open(O+"/litter.json", "w"))
print(W, H, "mean cover", cov.mean(), round(len(b)/1e6, 2), "MB")
s = 750; a = int((y1-360)/R), int((-260-x0)/R); q = slice(a[0], a[0]+230), slice(a[1], a[1]+280); im = (srgb(C)*np.clip(cov, 0, 1)+.15*(1-cov))[q]; cv2.imwrite(os.path.expanduser("~/scratch/grass/litter.jpg"), cv2.resize((im[..., ::-1]*255).clip(0, 255).astype("u1"), None, fx=5, fy=5))
