"""Age of paving, as one periodic picture of 8.192 m (8 mm a texel): cracks, tar bands, gum and stains. Made here, no source material.
wear.png  r = distance to the nearest crack, 0 .. 6 cm   g = rank of that crack (the shader shows cracks whose rank is below the age of the place)
          b = tar band over sealed cracks (distance based, 1 = middle)   a = stains and gum, 0.5 = clean, lower = darker, higher = paler"""
import os, numpy as np, cv2
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
OUT = os.path.expanduser("~/far-above/web/public/gen/terrain-look/"); N, TILE = 1024, 8.192; PX = TILE/N; R = np.random.default_rng(11); S = 4; M = N*S  # draw at 2 mm
C = np.zeros((M, M), np.uint8); K = np.ones((M, M), np.float32); TAR = np.zeros((M, M), np.uint8)
def line(p, rank, tar=False):
    """periodic polyline, p in metres"""
    q = p/TILE*M
    for a, b in zip(q[:-1], q[1:]):
        n = max(2, int(np.hypot(*(b-a))*1.5)); t = np.linspace(0, 1, n)[:, None]; r = np.floor(a+(b-a)*t).astype(int) % M; C[r[:, 1], r[:, 0]] = 1; K[r[:, 1], r[:, 0]] = np.minimum(K[r[:, 1], r[:, 0]], rank)
        if tar: TAR[r[:, 1], r[:, 0]] = 1
def walk(p, th, L, rank, wob=.35, branch=.0, tar=False, depth=0):
    step = .035; n = int(L/step); P = [np.array(p, float)]; h = th; drift = 0
    for i in range(n):
        drift = drift*.92+R.normal(0, wob*.3); h = th+drift+R.normal(0, wob); P.append(P[-1]+step*np.array([np.cos(h), np.sin(h)]))
        if depth < 2 and R.random() < branch*step: walk(P[-1], h+R.choice([-1, 1])*R.uniform(.6, 1.3), L*R.uniform(.12, .4), min(1, rank+R.uniform(.02, .2)), wob, branch, tar and R.random() < .3, depth+1)
    line(np.array(P), rank, tar)
# long cracks that run right through, then shorter ones, then hairlines
for i in range(3): walk(R.uniform(0, TILE, 2), R.choice([0, np.pi/2])+R.normal(0, .18), TILE*R.uniform(.8, 1.3), .58+.12*i, .3, .5, tar=i != 1)
for i in range(12): walk(R.uniform(0, TILE, 2), R.uniform(0, 2*np.pi), R.uniform(.8, 2.6), .20+.5*(i+R.random())/12, .38, .7, tar=R.random() < .3)
for i in range(26): walk(R.uniform(0, TILE, 2), R.uniform(0, 2*np.pi), R.uniform(.3, 1.3), .12+.75*(i+R.random())/26, .45, .5)
# block cracking all over: old asphalt breaks into plates half a metre to a metre wide, joined by finer lines
from scipy.spatial import Voronoi
def plates(cell, r0, r1, keep, wob):
    n = int(round((TILE/cell)**2)); g = R.uniform(0, TILE, (n, 2)); g = np.concatenate([g+[i*TILE, j*TILE] for i in (-1, 0, 1) for j in (-1, 0, 1)]); v = Voronoi(g)
    for a, b in v.ridge_vertices:
        if a < 0 or b < 0: continue
        p, q = v.vertices[a], v.vertices[b]; m = (p+q)/2
        if not (0 <= m[0] < TILE and 0 <= m[1] < TILE) or R.random() > keep: continue
        L = np.hypot(*(q-p)); k = max(3, int(L/.05)); t = np.linspace(0, 1, k)[:, None]; w = np.cumsum(R.normal(0, wob, (k, 2)), 0); w -= w[-1]*t; line(p+(q-p)*t+w, R.uniform(r0, r1))
plates(1.05, .52, .95, .75, .010); plates(.34, .74, 1., .5, .005)
# nests of map cracking
for c, rad, r0 in (((2.1, 5.9), .85, .66), ((6.2, 1.7), .7, .74), ((5.4, 6.4), .5, .56), ((1.2, 2.2), .6, .8)):
    pts = np.array(c)+R.normal(0, rad, (int(rad*rad*230), 2)); v = Voronoi(pts)
    for a, b in v.ridge_vertices:
        if a < 0 or b < 0: continue
        p, q = v.vertices[a], v.vertices[b]; m = np.hypot(*((p+q)/2-c))/rad
        if m > 1.25 or np.hypot(*(p-q)) > .5: continue
        n = 5; t = np.linspace(0, 1, n)[:, None]; pp = p+(q-p)*t; pp[1:-1] += R.normal(0, .006, (n-2, 2)); line(pp, min(.98, r0+.25*m+R.uniform(0, .06)))
pad = 64; w = lambda a: np.pad(a, pad*S, mode="wrap"); un = lambda a: a[pad*S:-pad*S, pad*S:-pad*S]
d, ix = ndi.distance_transform_edt(w(C) == 0, return_indices=True); k = w(K)[ix[0], ix[1]]; d, k = un(d)*PX/S, un(k); dt = un(ndi.distance_transform_edt(w(TAR) == 0))*PX/S
f = lambda a: a.reshape(N, S, N, S).mean((1, 3)); wob = np.zeros((N, N))
def noise(cells, seed):
    g = np.random.default_rng(seed).random((cells, cells)); g = np.pad(g, 2, mode="wrap"); z = cv2.resize(g, None, fx=N/cells, fy=N/cells, interpolation=cv2.INTER_CUBIC); o = int(2*N/cells); return z[o:o+N, o:o+N]
wob = .6*noise(64, 1)+.4*noise(200, 2); tar = np.clip((.036+.02*(wob-.5)-f(dt))/.012, 0, 1)
# stains: soft dark blots, drips, and gum
st = .5+.10*(noise(9, 3)-.5)+.12*(noise(23, 4)-.5)+.07*(noise(70, 5)-.5); yy, xx = np.mgrid[0:N, 0:N]*PX
def blob(x, y, r, v, soft):
    global st
    dx = np.minimum(abs(xx-x), TILE-abs(xx-x)); dy = np.minimum(abs(yy-y), TILE-abs(yy-y)); q = np.hypot(dx, dy)+.35*r*(wob-.5); st = st+v*np.clip((r-q)/(soft*r+PX)+.5, 0, 1)
for i in range(34): blob(*R.uniform(0, TILE, 2), R.uniform(.05, .28), R.uniform(-.13, .03), 1.2)
for i in range(120): blob(*R.uniform(0, TILE, 2), R.uniform(.010, .019), -.33 if R.random() < .8 else .22, .15)
out = np.dstack([np.clip(f(d)/.06, 0, 1), np.clip(f(k), 0, 1), tar, np.clip(st, 0, 1)]); im = np.round(out*255).astype(np.uint8); cv2.imwrite(OUT+"wear.png", im[..., [2, 1, 0, 3]])
v = np.full((N, N), .30); e = 1-np.clip(f(d)/.010, 0, 1); v = v*(1-.75*e*(f(k) < .8))*(.6+.8*out[..., 3]); v = v*(1-.8*tar); cv2.imwrite(os.path.expanduser("~/scratch/ground-look/wear.jpg"), np.clip((v**(1/2.2))*255, 0, 255).astype(np.uint8))
