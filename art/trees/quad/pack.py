"""Skeleton -> one small file per tree for the browser (web/src/world/plants/quad-mesh.ts builds bark, twigs and leaves from it).
usage: pack.py <id>...      reads sk/<id>.npz, writes gen/trees/quad/<id>.qt (gzip)
Layout after unzipping: uint32 length of the JSON head, the head, then the arrays one after the other, each starting at a multiple of 4:
  chains (thick to thin): count u16, parent radius u16 (0.02 mm), parent direction i8 x2 (octahedral), limb phase u8, order u8
  nodes, chain by chain: x y z i16 (mm, first value of a chain absolute, then steps), radius u16 (0.02 mm), sky seen u8, swing u8, direction of light i8 x2 (octahedral). Axes: x east, y up, z south."""
import numpy as np, os, sys, json, gzip, time
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]
import growth as G
SK = os.path.expanduser('~/scratch/quadtrees/sk'); OUT = os.path.expanduser('~/far-above/web/public/gen/trees/quad'); os.makedirs(OUT, exist_ok=True)
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def oct_(v):
    v = v / np.maximum(np.abs(v).sum(1, keepdims=True), 1e-9); x, y, z = v.T; s = lambda a: np.where(a >= 0, 1., -1.); u = np.where(z >= 0, x, (1 - abs(y)) * s(x)); w = np.where(z >= 0, y, (1 - abs(x)) * s(y)); return np.clip(np.round(np.c_[u, w] * 127), -127, 127).astype('i1')
@njit(cache=True)
def main_child(par, w):
    N = len(par); best = np.zeros(N); mn = np.full(N, -1, np.int64)
    for i in range(N):
        p = par[i]
        if p >= 0 and w[i] > best[p]: best[p] = w[i]; mn[p] = i
    return mn
@njit(cache=True)
def rdp(p, tol, keep):
    n = len(p); keep[0] = True; keep[n - 1] = True; st = np.zeros((n + 4, 2), np.int64); st[0, 0] = 0; st[0, 1] = n - 1; k = 1
    while k:
        k -= 1; a, b = st[k]
        if b - a < 2: continue
        d0 = p[b, 0] - p[a, 0]; d1 = p[b, 1] - p[a, 1]; d2 = p[b, 2] - p[a, 2]; l2 = d0 * d0 + d1 * d1 + d2 * d2 + 1e-12; best = 1.; bi = -1
        for i in range(a + 1, b):
            q0 = p[i, 0] - p[a, 0]; q1 = p[i, 1] - p[a, 1]; q2 = p[i, 2] - p[a, 2]; t = min(max((q0 * d0 + q1 * d1 + q2 * d2) / l2, 0.), 1.); e = np.sqrt((q0 - t * d0) ** 2 + (q1 - t * d1) ** 2 + (q2 - t * d2) ** 2) / tol[i]
            if e > best: best = e; bi = i
        if bi >= 0: keep[bi] = True; st[k, 0] = a; st[k, 1] = bi; k += 1; st[k, 0] = bi; st[k, 1] = b; k += 1
def sample(T, o, g, Q):
    i = np.clip((Q - o) / g, 0, np.array(T.shape[2::-1]) - 1.001); a = i.astype(int); f = i - a; out = 0
    for z in (0, 1):
        for y in (0, 1):
            for x in (0, 1):
                w = (f[:, 0] if x else 1 - f[:, 0]) * (f[:, 1] if y else 1 - f[:, 1]) * (f[:, 2] if z else 1 - f[:, 2]); v = T[a[:, 2] + z, a[:, 1] + y, a[:, 0] + x]; out = out + (w[:, None] * v if v.ndim > 1 else w * v)
    return out
def write(arr, head):
    head = {**head, 'arrays': []}; body = bytearray()
    for k, a in arr: body.extend(b'\0' * (-len(body) % 4)); head['arrays'].append([k, a.dtype.str, len(body), int(a.size)]); body.extend(a.tobytes())
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); return np.array([len(h)], '<u4').tobytes() + h + bytes(body)
def pack(name, lai=4.2, twigtol=.010):
    t0 = time.time(); z = np.load(f'{SK}/{name}.npz', allow_pickle=True); P, par, rad = z['P'].astype(float), z['par'].astype(int), z['rad'].astype(float); H_, R, dbh, foot = float(z['h']), float(z['r']), float(z['dbh']), z['foot']; N = len(P); rng = np.random.default_rng(5); mn = main_child(par, rad); kids = np.bincount(par[par >= 0], minlength=N); tips = np.nonzero(kids == 0)[0]
    # light inside the leafy crown: leaf area at the ends of the shoots
    area = lai * np.pi * R * R * .55; g = max(H_ / 60, .14); o = P.min(0) - 1.5; o[2] = -.3; dim = np.ceil((P.max(0) + 1.5 - o) / g).astype(int) + 1; D = np.zeros(dim[::-1], np.float32); near = tips; pp = par[tips]; pp = pp[pp >= 0]
    for q, w in ((tips, .5), (pp, .3), (par[pp][par[pp] >= 0], .2)):
        i = ((P[q] - o) / g).astype(int); np.add.at(D, (i[:, 2], i[:, 1], i[:, 0]), area * w / len(q) / g ** 3)
    T, L = G.sky_light(D, g, .5, *G.sky_dirs()); ao = sample(T, o, g, P); ln = nz(nz(sample(L, o, g, P)) * .72 + .28 * nz(P - [0, 0, H_ * .5]))
    # limbs: each bough of the stem swings on its own
    limb = np.zeros(N); run = np.zeros(N); lr = rng.uniform(.05, 1, N); stem = rad[np.argmin(abs(P[:, 2] - 1.3) + 5 * np.hypot(P[:, 0], P[:, 1]))]
    for i in range(N):
        j = par[i]
        if j < 0: continue
        limb[i] = limb[j] if limb[j] > 0 else (0 if rad[i] > .42 * stem else lr[i]); run[i] = 0 if limb[i] == 0 else run[j] + np.linalg.norm(P[i] - P[j])
    swing = np.clip(run / max(np.percentile(run, 99.5), .3), 0, 1) ** 1.25
    # chains
    heads = np.nonzero((par < 0) | (mn[np.maximum(par, 0)] != np.arange(N)))[0]; C = []; od = np.zeros(N, int)
    for i in range(N):
        if par[i] >= 0: od[i] = od[par[i]] + (mn[par[i]] != i)
    for h in heads:
        c = [h]; i = mn[h]
        while i >= 0: c.append(i); i = mn[i]
        c = np.array(c); p = P[c]; r = rad[c].copy(); a = ao[c]; s = swing[c]; n = ln[c]; pr = 0.; pd = np.array([0, 0, 1.])
        if par[h] >= 0:
            j = par[h]; p = np.r_[P[j][None], p]; r = np.r_[r[0], r]; a = np.r_[ao[j], a]; s = np.r_[swing[j], s]; n = np.r_[ln[j][None], n]; pr = rad[j]; k = mn[j] if mn[j] >= 0 else j; b = par[j] if par[j] >= 0 else j; pd = nz(P[k] - P[b])
        r = np.minimum.accumulate(r); r[-1] *= .75; keep = np.zeros(len(p), bool); rdp(p, np.maximum(r * .22, twigtol if r[0] < .012 else .006), keep)
        if len(p) > 2: # keep where the thickness changes a lot
            last = r[0]
            for k in range(1, len(p)):
                if keep[k]: last = r[k]
                elif last / max(r[k], 1e-5) > 1.5: keep[k] = True; last = r[k]
        q = np.nonzero(keep)[0]; C.append((r[0], p[q], r[q], a[q], s[q], n[q], pr, pd, limb[h], min(od[h], 255)))
    C.sort(key=lambda c: -c[0]); yup = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1); X = [np.round(yup(c[1]) * 1000).astype(int) for c in C]; dX = [np.r_[x[:1], np.diff(x, axis=0)] for x in X]; cat = np.concatenate
    arr = [('count', np.array([len(x) for x in X], '<u2')), ('pr', np.array([min(65535, round(c[6] / 2e-5)) for c in C], '<u2')), ('pd', oct_(yup(np.array([c[7] for c in C])))), ('limb', np.array([round(c[8] * 255) for c in C], 'u1')), ('order', np.array([c[9] for c in C], 'u1')),
           ('x', cat([d[:, 0] for d in dX]).astype('<i2')), ('y', cat([d[:, 1] for d in dX]).astype('<i2')), ('z', cat([d[:, 2] for d in dX]).astype('<i2')), ('r', np.clip(np.round(cat([c[2] for c in C]) / 2e-5), 1, 65535).astype('<u2')), ('ao', np.clip(np.round(cat([c[3] for c in C]) * 255), 0, 255).astype('u1')), ('swing', np.round(cat([c[4] for c in C]) * 255).astype('u1')), ('n', oct_(yup(cat([c[5] for c in C]))))]
    fl = z['floor'] if 'floor' in z else None; head = dict(v=1, id=name, key=str(z['key']), h=round(H_, 2), r=round(R, 2), dbh=round(dbh, 3), base=round(float(z['base']), 2), foot=[round(float(v), 3) for v in foot], chains=len(C), nodes=int(sum(len(x) for x in X)), arrays=[])
    body = bytearray()
    for k, a in arr: body.extend(b'\0' * (-len(body) % 4)); head['arrays'].append([k, a.dtype.str, len(body), int(a.size)]); body.extend(a.tobytes())
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); raw = np.array([len(h)], '<u4').tobytes() + h + bytes(body); b = gzip.compress(raw, 9, mtime=0); open(f'{OUT}/{name}.qt.tmp', 'wb').write(b); os.replace(f'{OUT}/{name}.qt.tmp', f'{OUT}/{name}.qt')
    rr = np.array([c[0] for c in C]); nn = np.array([len(c[1]) for c in C]); print(name, 'chains', len(C), 'nodes', head['nodes'], 'raw %.0f kB' % (len(raw) / 1e3), 'packed %.0f kB' % (len(b) / 1e3), 'segments r>9mm', int((nn - 1)[rr > .009].sum()), 'thin', int((nn - 1)[rr <= .009].sum()), 'ao p5/50/95', np.percentile(ao[tips], [5, 50, 95]).round(2), '%.1f s' % (time.time() - t0), flush=True); return head
if __name__ == '__main__':
    for n in sys.argv[1:]: pack(n)
