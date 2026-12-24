"""Quick picture of the traced world: buildings by height, crowns by leaf depth, evergreens blue-green, bridges red. args: xmin ymin xmax ymax out.jpg"""
import sys, os, numpy as np, cv2
W = os.path.expanduser("~/scratch/light/world/"); L = lambda n: np.load(W+n+".npy", mmap_mode="r")
a, b, c, d = map(float, sys.argv[1:5]); i0, i1, j0, j1 = int((a+1500)*2), int((c+1500)*2), int((1500-d)*2), int((1500-b)*2); s = np.s_[j0:j1, i0:i1]; s1 = np.s_[j0//2:j1//2, i0//2:i1//2]
T, B, A, bid = [np.asarray(L(n)[s]) for n in ("T", "B", "A", "bid")]; h = np.where(B > -1e3, B, T); gy, gx = np.gradient(h, .5); sh = np.clip(.65+.35*(gx-gy)/np.sqrt(1+gx*gx+gy*gy), .1, 1.2)
im = np.stack([np.full_like(T, .5)]*3, -1); m = bid > 0; hh = np.clip((B-T)/30, 0, 1); im[m] = np.stack([.9-.3*hh, .75-.45*hh, .5-.4*hh], -1)[m]; im[bid == -1] = (1, .1, .1); im *= sh[..., None]
cr = np.asarray(L("crown")[(slice(None),)+s1]).astype(np.float32)/200; up = lambda q: cv2.resize(q, (T.shape[1], T.shape[0]), interpolation=cv2.INTER_LINEAR)
tl = up(cr[..., 0].sum(0)); ev = up(np.asarray(L("ever")[s1])); al = (1-np.exp(-tl))[..., None]*.75; top = up((cr[..., 0] > .1).sum(0).astype(np.float32)); ty, tx = np.gradient(top); q = np.clip(.7+.12*(tx-ty), .2, 1.2)
col = np.stack([.25+.0*ev, .55-.15*ev, .15+.35*ev], -1)*q[..., None]; im = im*(1-al)+col*al
o = (np.clip(im, 0, 1)*255).astype(np.uint8)[..., ::-1]; k = 1500/max(o.shape[:2]); cv2.imwrite(sys.argv[5], cv2.resize(o, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [1, 86])
