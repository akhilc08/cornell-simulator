"""Fallen leaves for the ground shader, from CC0 leaf scans (ambientCG LeafSet 007 008 011 015 021 027 028 030).
Two sets (0 maples, 1 oaks and others), each a periodic tile of whole leaves lying on each other. Every leaf has a rank: the shader shows it when
the ground carries more leaves than its rank. Low ranks lie on top, so any amount from three leaves to a full carpet comes from the same picture.
Out: gen/terrain-look/leaves_{0,1}{c,n}.png   c = sqrt(albedo) rgb, rank a (255 = no leaf)   n = normal xy (u right, v DOWN the picture), height b, leaf a"""
import os, sys, numpy as np, cv2
from multiprocessing import Pool
SRC = os.path.expanduser("~/scratch/trees/cc0/"); OUT = os.path.expanduser("~/far-above/web/public/gen/terrain-look/"); os.makedirs(OUT, exist_ok=True)
N, TILE = 1024, 2.048; PX = TILE/N
SETS = [dict(src=[("LeafSet027", .115, .16, 4), ("LeafSet028", .095, .15, 7), ("LeafSet021", .10, .15, 2), ("LeafSet030", .13, .17, 1.2)], n=2300, seed=5),
        dict(src=[("LeafSet030", .125, .18, 7), ("LeafSet011", .07, .11, 2.2), ("LeafSet008", .07, .11, 1.6), ("LeafSet007", .06, .10, 1.4), ("LeafSet015", .08, .12, 1), ("LeafSet028", .09, .13, 1)], n=2300, seed=9)]
lin = lambda v: np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
def leaves(name):
    d = SRC+name+"/"; c = cv2.imread(d+"color.jpg").astype(np.float32)[..., ::-1]/255; a = cv2.imread(d+"opacity.jpg", 0).astype(np.float32)/255; n = cv2.imread(d+"normalgl.jpg").astype(np.float32)[..., ::-1]/255*2-1
    if a.shape != c.shape[:2]: a = cv2.resize(a, c.shape[1::-1])
    k, lab, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8), connectivity=8); out = []
    for i in range(1, k):
        x, y, w, h, ar = st[i]
        if ar < c.shape[0]*c.shape[1]*.004: continue
        p = 4; s = np.s_[max(0, y-p):y+h+p, max(0, x-p):x+w+p]; m = np.where(cv2.dilate((lab[s] == i).astype(np.uint8), np.ones((3, 3))) > 0, a[s], 0)
        out.append((lin(c[s]), m, n[s], max(w, h)))
    return out
def make(j):
    S = SETS[j]; R = np.random.default_rng(S["seed"]); lib = {s[0]: leaves(s[0]) for s in S["src"]}; pw = np.array([s[3] for s in S["src"]]); pw /= pw.sum()
    C = np.zeros((N, N, 3), np.float32); K = np.full((N, N), 1., np.float32); NR = np.zeros((N, N, 3), np.float32); NR[..., 2] = 1; H = np.zeros((N, N), np.float32); M = np.zeros((N, N), np.float32)
    for q in range(S["n"]):
        rank = .996*(1-(q+.5)/S["n"]); s = S["src"][R.choice(len(pw), p=pw)]; L = lib[s[0]]; c, a, n, big = L[R.integers(len(L))]
        size = R.uniform(s[1], s[2]); k = size/PX/big; th = R.uniform(0, 2*np.pi); sq = R.uniform(.78, 1); fl = R.random() < .5; back = R.random() < .3
        A = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])@np.diag([(-1 if fl else 1)*k, k*sq]); W = int(np.ceil(np.hypot(*a.shape)*k))+4; o = A@np.array([a.shape[1]/2, a.shape[0]/2]); fx, fy = R.random(2)
        T = np.hstack([A, (np.array([W/2+fx, W/2+fy])-o)[:, None]]).astype(np.float32)
        ck = int(max(1, round(1/k/1.5)))|1; blur = lambda v: cv2.GaussianBlur(v, (0, 0), .42/k) if k < .7 else v
        a2 = cv2.warpAffine(blur(a), T, (W, W), flags=cv2.INTER_LINEAR); pre = cv2.warpAffine(blur(c*a[..., None]), T, (W, W), flags=cv2.INTER_LINEAR)/np.maximum(a2, .02)[..., None]; n2 = cv2.warpAffine(blur(n), T, (W, W), flags=cv2.INTER_LINEAR)
        nx, ny = n2[..., 0]*(-1 if fl else 1), -n2[..., 1]; rx, ry = nx*np.cos(th)-ny*np.sin(th), nx*np.sin(th)+ny*np.cos(th)   # image axes: x right, y down
        tilt = R.normal(0, .16, 2); lift = R.uniform(.15, .45); yy, xx = np.mgrid[0:W, 0:W].astype(np.float32); xx = (xx-W/2)*PX; yy = (yy-W/2)*PX
        curl = R.uniform(-.8, 2.6); rr = np.hypot(xx, yy)/(size/2); hh = lift+(-(tilt[0]*xx+tilt[1]*yy)+curl*.006*rr**2)/.03
        gx = tilt[0]-curl*.012*xx/(size/2)**2*1.; gy = tilt[1]-curl*.012*yy/(size/2)**2
        y = pre@np.array([.2126, .7152, .0722]); v = R.uniform(.72, 1.12)
        if back: pre = (pre*.45+y[..., None]*np.array([1.12, .98, .72])*.55)*1.12
        pre = np.clip(pre*v*np.array([1, R.uniform(.92, 1.04), R.uniform(.8, 1.05)]), .004, .85)
        nn = np.stack([rx*.9*(-1 if back else 1)+gx, ry*.9*(-1 if back else 1)+gy, np.maximum(n2[..., 2], .4)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
        X = (np.arange(W)+R.integers(N)) % N; Y = (np.arange(W)+R.integers(N)) % N; ix = np.ix_(Y, X)
        sh = np.roll(cv2.GaussianBlur(a2, (0, 0), 3.2), (2, 1), (0, 1))*.5; C[ix] *= (1-sh*(1-a2*0))[..., None]            # soft shadow on whatever lies below
        t = np.clip((a2-.35)/.3, 0, 1); C[ix] = C[ix]*(1-t[..., None])+pre*t[..., None]; NR[ix] = NR[ix]*(1-t[..., None])+nn*t[..., None]; hard = a2 > .5
        k2 = K[ix]; k2[hard] = rank; K[ix] = k2; h2 = H[ix]; h2[hard] = np.clip(hh, .02, 1)[hard]; H[ix] = h2; m2 = M[ix]; m2[hard] = 1; M[ix] = m2
    # colour under the gaps, so that filtering has no dark rims
    w = M.copy(); c = C*M[..., None]; acc, ww = c.copy(), w.copy()
    for s in (2, 6, 18, 60):
        P = 128; b = lambda v: cv2.GaussianBlur(np.pad(v, [(P, P), (P, P)]+[(0, 0)]*(v.ndim-2), mode="wrap"), (0, 0), s)[P:-P, P:-P]
        acc += b(c)*1e-3; ww += b(w)*1e-3
    C = np.where(M[..., None] > 0, C, acc/np.maximum(ww, 1e-9)[..., None]); NR /= np.linalg.norm(NR, axis=-1, keepdims=True)
    q = lambda v: np.clip(np.round(v*255), 0, 255).astype(np.uint8)
    rank = np.where(M > 0, np.round(K*254), 255).astype(np.uint8)
    cv2.imwrite(OUT+f"leaves_{j}c.png", np.dstack([q(np.sqrt(C))[..., ::-1], rank])); cv2.imwrite(OUT+f"leaves_{j}n.png", np.dstack([q(H), q(NR[..., 1]*.5+.5), q(NR[..., 0]*.5+.5), q(M)]))
    # what share of the ground is covered at each amount, and the mean colour
    cov = [float((rank < round(t*254)).mean()) for t in np.linspace(0, 1, 11)]; mean = C[M > 0].mean(0)
    for t, f in ((.12, "a"), (.35, "b"), (1.01, "c")): v = np.where((K < t)[..., None] & (M > 0)[..., None], C, np.array([.06, .095, .03])); cv2.imwrite(os.path.expanduser(f"~/scratch/ground-look/leaves_{j}{f}.jpg"), q(np.clip(v*1.6, 0, 1)**(1/2.2))[..., ::-1])
    return j, cov, mean.tolist()
if __name__ == "__main__":
    import json
    with Pool(2) as p: r = p.map(make, range(2))
    json.dump(dict(tile=TILE, sets=[dict(cover=c, mean=m) for _, c, m in r]), open(OUT+"leaves.json", "w"), indent=1); print(r)
