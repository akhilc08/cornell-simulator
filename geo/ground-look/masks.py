"""Whole-campus masks for the ground shader at 2 m, from the tree census and the terrain. Two pictures of 4 x 3 tiles, 512 px each (500 m x 2 = 1000 m plus 6 texels of border).
masks_a.png  rgb = sqrt(albedo) of the leaves lying here in late October, a = how many (1 = full carpet)
masks_b.png  r = canopy above, g = evergreen share of it, b = hollows where water stands (1 = 6 cm deep), a = share of oak-like leaves (0 maples .. 1 oak, elm, beech)"""
import os, sys, json, numpy as np, cv2, rasterio
from scipy import ndimage as ndi
G = os.path.expanduser("~/far-above/web/public/gen/"); OUT = G+"terrain-look/"; os.makedirs(OUT, exist_ok=True); W, H = 3500, 3000
J = json.load(open(G+"trees/trees.json")); raw = np.fromfile(G+"trees/trees.bin", np.uint8).reshape(J["count"], J["stride"]); F = J["fields"]
def fld(n): t, o = F[n]; d = np.dtype(t); return raw[:, o:o+d.itemsize].copy().view(d)[:, 0].astype(np.float64)
x = fld("x")*.1+J["origin"][0]; y = fld("y")*.1+J["origin"][1]; r = fld("r")*.06; h = fld("h")*.2; sp = fld("sp").astype(int); fl = fld("flags").astype(int); time = fld("time")/127; leaf = np.stack([fld(c) for c in ("fr", "fg", "fb")], 1)/255; conf = fld("fk")/255
x += fld("cx")*.05; y += fld("cy")*.05; name = J["species"]; leaf = leaf**2
FALL = dict(red_oak=.42, crabapple=.6, red_maple=.75, sugar_maple=.72, norway_maple=.38, honeylocust=.5, london_plane=.5, elm=.6, linden=.6, pin_oak=.36, cherry=.55, birch=.6, ginkgo=.55, ash_walnut=.8, beech=.35, magnolia=.4)
OAK = dict(red_oak=1, pin_oak=1, beech=.9, elm=.8, london_plane=.2, linden=.7, crabapple=.8, cherry=.8, birch=.8, ash_walnut=.8, honeylocust=.8, magnolia=.9, ginkgo=.6)
TYP = dict(red_oak=(.20, .085, .035), pin_oak=(.22, .08, .035), sugar_maple=(.36, .17, .035), red_maple=(.32, .07, .03), norway_maple=(.36, .27, .045), honeylocust=(.36, .26, .05), ginkgo=(.45, .34, .04), beech=(.27, .15, .06), elm=(.30, .21, .05), birch=(.36, .27, .05), ash_walnut=(.30, .22, .06), london_plane=(.27, .18, .06), linden=(.33, .25, .05), cherry=(.32, .13, .04), crabapple=(.28, .16, .05), magnolia=(.26, .17, .05))
ev = (fl & 2) > 0; woods = (fl & 8) > 0
D = np.zeros((H, W), np.float32); C = np.zeros((H, W, 3), np.float32); O = np.zeros((H, W), np.float32); cov = np.zeros((H, W), np.float32); evc = np.zeros((H, W), np.float32)
R = np.random.default_rng(3)
for i in range(J["count"]):
    n = name[sp[i]] if sp[i] < len(name) else "red_oak"; px, py = x[i]+1500, 1500-y[i]; rr = max(r[i], .6)
    if not (-20 < px < W+20 and -20 < py < H+20): continue
    k = int(np.ceil(rr*2.4))+2; j0, i0 = int(py)-k, int(px)-k; a, b, c, d = max(j0, 0), min(int(py)+k+1, H), max(i0, 0), min(int(px)+k+1, W)
    if a >= b or c >= d: continue
    yy, xx = np.mgrid[a:b, c:d].astype(np.float32)+.5; q = np.hypot(xx-px, yy-py)/rr; s = np.s_[a:b, c:d]; disc = np.clip((1-q)*rr+.5, 0, 1); cov[s] = 1-(1-cov[s])*(1-disc*.92); evc[s] = np.where(ev[i], np.maximum(evc[s], disc), evc[s]*(1-disc*.5))
    if ev[i]: continue
    # leaves drift a little to the south-east with the prevailing wind
    q = np.hypot(xx-px-.22*rr, yy-py-.16*rr)/rr; g = np.where(q < .6, 1, np.exp(-((q-.6)/.62)**1.6)); f = np.clip(FALL.get(n, .5)*(1+.7*time[i]), .08, 1.)*(.75+.5*R.random())*np.clip(rr/4, .45, 1.1); w = (f*g).astype(np.float32)
    t = np.array(TYP.get(n, (.28, .16, .05))); m = leaf[i]*1.15 if leaf[i].sum() > .03 else t; col = (m*conf[i]*.75+t*(1-conf[i]*.75)); col = col*.78+np.array([.17, .095, .042])*.22
    D[s] += w; C[s] += w[..., None]*col.astype(np.float32); O[s] += w*OAK.get(n, 0)
col = C/np.maximum(D, 1e-5)[..., None]; oak = O/np.maximum(D, 1e-5); w = np.minimum(D, 1.)
# carry colour outwards where nothing lies, so that filtering stays clean
for s in (4, 12, 40): b = ndi.gaussian_filter(w, s)+1e-6; m = np.clip(D/.02, 0, 1); col = col*m[..., None]+(1-m[..., None])*np.stack([ndi.gaussian_filter(col[..., i]*w, s)/b for i in range(3)], -1); oak = oak*m+(1-m)*ndi.gaussian_filter(oak*w, s)/b; w = np.maximum(w, np.minimum(ndi.gaussian_filter(w, s), .02))
D = 1-np.exp(-1.15*ndi.gaussian_filter(D, .8))
z = rasterio.open(os.path.expanduser("~/data/world/ground/terrain.tif")).read(1).astype(np.float32); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_AREA); a1, a4 = ndi.gaussian_filter(z, .9), ndi.gaussian_filter(z, 5); gy, gx = np.gradient(a4); slope = np.hypot(gx, gy); hol = np.clip((a4-a1)/.06, 0, 1)*np.clip(1-slope/.07, 0, 1)
def tiles(ch, f):
    im = np.dstack([cv2.resize(c.astype(np.float32), (W//2, H//2), interpolation=cv2.INTER_AREA) for c in ch]); im = np.pad(im, ((6, 1500-H//2+6+500), (6, 2000-W//2+6+500), (0, 0)), mode="edge"); out = np.zeros((512*3, 512*4, 4), np.uint8)
    for b in range(3):
        for a in range(4): out[b*512:b*512+512, a*512:a*512+512] = np.clip(np.round(im[b*500:b*500+512, a*500:a*500+512]*255), 0, 255)
    cv2.imwrite(OUT+f, out[..., [2, 1, 0, 3]]); return out
q = tiles([np.sqrt(np.clip(col[..., i], 0, 1)) for i in range(3)]+[D], "masks_a.png"); tiles([cov, np.where(cov > .02, evc/np.maximum(cov, .02), 0).clip(0, 1), hol, oak], "masks_b.png")
v = np.clip(col*2.2, 0, 1)**(1/2.2)*D[..., None]+np.array([.30, .38, .22])*(1-D[..., None]); s = np.s_[900:1700, 1100:2200]; cv2.imwrite(os.path.expanduser("~/scratch/ground-look/litter.jpg"), (v[s]*255).astype(np.uint8)[..., ::-1]); cv2.imwrite(os.path.expanduser("~/scratch/ground-look/hollow.jpg"), (hol[s]*255).astype(np.uint8)); print("mean", D.mean(), os.path.getsize(OUT+"masks_a.png")//1024, os.path.getsize(OUT+"masks_b.png")//1024, "KB")
