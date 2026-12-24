"""One file with a light skeleton of every tree, for levels 2 and 3 (from about 60 m): its thick limbs and an even draw of its shoots. The full files are then only fetched near by.
usage: farpack.py      reads gen/trees/quad/*.qt, writes gen/trees/quad/far.qp (gzip): uint32 length of a JSON list [[id, offset, bytes]..], the list, then one unzipped .qt after the other"""
import numpy as np, os, sys, json, gzip, glob, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pack import write, OUT
L = []; B = bytearray()
for f in sorted(glob.glob(OUT + '/*.qt')):
    raw = gzip.open(f).read(); n = int(np.frombuffer(raw[:4], '<u4')[0]); h = json.loads(raw[4:4 + n]); A = {k: np.frombuffer(raw, t, c, 4 + n + o) for k, t, o, c in h['arrays']}; cnt = A['count'].astype(int); st = np.r_[0, np.cumsum(cnt)]; nc = len(cnt); r0 = A['r'][st[:-1]] * 2e-5; rng = np.random.default_rng(zlib.crc32(h['id'].encode()))
    thick = np.nonzero(r0 > .0034)[0][:int(np.clip(130 * h['r'] ** 1.4, 150, 2900))]; rest = np.setdiff1d(np.arange(nc), thick)
    # shoot ends evenly through the crown: a random order, each kept only if no kept one is near
    xyz = np.stack([np.cumsum(A[k].astype(np.int64)) for k in 'xyz'], 1); ends = np.stack([xyz[st[1:] - 1, a] - (xyz[st[:-1], a] - np.stack([A[k] for k in 'xyz'], 1)[st[:-1], a]) for a in range(3)], 1) / 1000.; want = int(np.clip(44 * h['r'] ** 1.4, 120, 1100)); o = rng.permutation(rest); lo_, hi_ = .02, 3.
    for _ in range(9):
        g = (lo_ + hi_) / 2; q = np.floor(ends[o] / g).astype(int); keep = o[np.unique(q, axis=0, return_index=True)[1]]
        if len(keep) > want: lo_ = g
        else: hi_ = g
    c = np.sort(np.r_[thick, keep]); N = np.concatenate([np.arange(st[i], st[i + 1]) for i in c]); D = {k: (A[k].reshape(-1, 2)[c].ravel() if k == 'pd' else A[k].reshape(-1, 2)[N].ravel() if k == 'n' else A[k][c] if k in ('count', 'pr', 'limb', 'order') else A[k][N]) for k in A}
    b = write([(k, D[k]) for k, *_ in h['arrays']], {**h, 'chains': len(c), 'nodes': len(N)}); b += b'\0' * (-len(b) % 4); L.append([h['id'], len(B), len(b)]); B += b
j = json.dumps(L, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); z = gzip.compress(np.array([len(j)], '<u4').tobytes() + j + bytes(B), 9, mtime=0); open(OUT + '/far.qp.tmp', 'wb').write(z); os.replace(OUT + '/far.qp.tmp', OUT + '/far.qp'); print(len(L), 'trees, raw %.1f MB, packed %.1f MB' % (len(B) / 1e6, len(z) / 1e6))
