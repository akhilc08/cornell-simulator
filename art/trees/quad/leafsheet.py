"""Single leaves, 4 x 4 to a sheet, each along the diagonal of its cell (stalk at the corner 0,0). From the CC0 scans of ambientCG, with the Scan class of ../foliage.py.
  leaf_<kind>_a  1024: summer albedo, coverage      leaf_<kind>_b: normal xy, distance from the rim (1 at the rim: browns first), light passed on (less at the ribs)
usage: leafsheet.py [kind...]     run with ~/opt/trees-venv/bin/python on the main forge. PNG mips go to ~/scratch/quadtrees/tex, pack_leaf.sh makes KTX2."""
import sys, os, json, zlib, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import foliage as F
OUT = os.path.expanduser('~/scratch/quadtrees/tex/'); os.makedirs(OUT, exist_ok=True); F.OUT = OUT; C = 256; N = 4
S = lambda *a, **k: F.scan(*a, **k)
KINDS = {   # scans to draw from (keep = how much of the light and dark of the scan stays: ribs and patches), leaf length in metres
    'oak': (lambda: S('LeafSet030', 270, pick=(4, 5, 0, 12, 13, 14, 1, 6, 8, 9), green=(.050, .082, .028), keep=.62, hue=.0), .185),
    'maple': (lambda: S('LeafSet010', 0, keep=.95, hue=.5), .15), 'redmaple': (lambda: S('LeafSet028', 90, pick=(4, 7, 10, 3, 11, 15), green=(.058, .094, .033), keep=.6, hue=0.), .128),
    'elm': (lambda: S('LeafSet014', 0, green=(.054, .090, .030), keep=.95, hue=.4), .092), 'linden': (lambda: S('LeafSet004', 0, green=(.052, .090, .030), keep=.9, hue=.4), .095),
    'round': (lambda: S('LeafSet024', 0, green=(.055, .094, .030), keep=.95, hue=.4), .085), 'beech': (lambda: S('LeafSet001', 0, green=(.050, .084, .028), keep=.95, hue=.4), .09),
    'heart': (lambda: S('LeafSet023', 90, green=(.060, .098, .034), keep=.9, hue=.4), .085), 'lance': (lambda: S('LeafSet022', 0, green=(.045, .074, .026), keep=.8, hue=.35), .14), 'apple': (lambda: S('LeafSet003', 0, green=(.053, .083, .032), keep=.9, hue=.4), .068)}
def make(kind):
    f, L = KINDS[kind]; F.SC.clear(); sc = f(); P = make.p = getattr(make, 'p', None) or F.Painter(); rng = np.random.default_rng(zlib.crc32(kind.encode())); W = C * N; A = np.zeros((W, W, 3), np.float32); al = np.zeros((W, W), np.float32); B = np.zeros((W, W, 4), np.float32); side = L; n = len(sc.boxes)
    order = np.concatenate([rng.permutation(n) for _ in range(-(-N * N // n))])[:N * N]
    for k in range(N * N):
        G = F.Geo(); Ld = side * np.sqrt(2) * .95; b = sc.boxes[order[k]]; asp = b[4]; ln = min(Ld, side * 1.36 / max(asp, .2) if asp > .95 else Ld); F.leaf(G, sc, rng, np.array([0, side * np.sqrt(2) * .02, 0]), [0, 1, 0], [0, 0, 1], ln, 0., .0, int(order[k]))
        for v in G.v: v[:, 2] *= .02          # flat: the folds are made by the geometry in the browser
        r = P.draw(G, sc, C, side, ss=6); y, x = C * (k // N), C * (k % N); a = r[1].copy(); a[:2] = 0; a[:, :2] = 0; a[-2:] = 0; a[:, -2:] = 0; d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); lum = r[0] @ [.3, .59, .11]; m = a > .5; bl = cv2.GaussianBlur(np.where(m, lum, lum[m].mean()).astype(np.float32), (0, 0), 7); rib = np.clip((lum - bl) / (lum[m].std() + 1e-6) * .5, 0, 1)
        # colour is a flat blade plus its ribs; light passes the blade between them
        q = r[2].copy(); q[..., 2] = np.exp(-d / (C * .035)); q[..., 3] = np.clip(1 - .55 * rib, .3, 1); A[y:y + C, x:x + C] = r[0]; al[y:y + C, x:x + C] = a; B[y:y + C, x:x + C] = q
    c = F.save(f'leaf_{kind}_', A, al, B); J = dict(len=L, diag=round(float(side * np.sqrt(2)), 4), cover=round(float(c), 4), lum=round(float(A[al > .5].mean(0) @ [.3, .59, .11]), 4)); json.dump(J, open(f'{OUT}leaf_{kind}.json', 'w')); print(kind, J, flush=True)
if __name__ == '__main__':
    for k in sys.argv[1:] or KINDS: make(k); make.p.tex.clear()
