"""The coarse levels of a landmark light the same windows as its finest one.
    python art/samelights.py <slug>... [--dir web/public/gen/heroes] [--write]
Whether a window is lit follows from its seed and lamp chance (COLOR_0 r, g; web/src/core/arch/room.ts), and each level draws those anew. Here every opening of LOD1, LOD2 (and of a
middle level, <slug>.mid.glb) takes seed, chance and blind of the opening of LOD0 it stands for if that is as wide: then room, blind and
lamp are the same. Otherwise chance 1 or 0 and the seed whose lamp is most like it. Nothing else in the file changes. Without --write it only counts.
Afterwards the hash in manifest.json has to be renewed, or browsers keep the old files."""
import argparse, os, shutil, subprocess, sys, tempfile
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{HERE}/weather')
import meshio


def rnd(k, b, c):
    """archRnd(ivec3(k, b, c)) of web/src/core/arch/set.ts, bit for bit."""
    v = (np.stack([np.asarray(k, np.int64), np.full(len(k), b), np.full(len(k), c)], 1) + 32768).astype(np.uint32)
    with np.errstate(over='ignore'):
        v = v * np.uint32(1664525) + np.uint32(1013904223)
        for t in (0, 1):
            for x, y, z in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): v[:, x] += v[:, y] * v[:, z]
            if t == 0: v ^= v >> np.uint32(16)
    return v / 4294967295.


def key(seed, width): return (np.float32(seed) / np.float32(255) * np.float32(65535)).astype(int) + (np.asarray(width, 'f4') * np.float32(100)).astype(int)


def strength(k):
    """Brightness of the lamp if it is on, as in room.ts."""
    l, u = rnd(k, 11, 8), rnd(k, 9, 4); t = np.clip((u[:, 2] * .5 + l[:, 2] * .5) / .55, 0, 1); return (.65 + .7 * l[:, 2]) * (.22 + .78 * t * t * (3 - 2 * t))


def node(*a): subprocess.run(['node', f'{HERE}/weather/glb.mjs', *a], check=True)


def panes(M):
    g = M['glass']; r = g['raw']; P, I = g['P'], g['I']; T = P[I]; v = I[:, 0]; c = r['COLOR_0'].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = key(c[v, 0], r['TEXCOORD_1'][v, 0]); on = rnd(k, 11, 8)[:, 0] <= c[v, 1] / 255
    e = np.concatenate([I[:, :2], I[:, 1:]]); w = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(P),) * 2), directed=False)[1]
    return dict(at=T.mean(1), T=T, area=np.linalg.norm(n, axis=1) / 2, on=on, power=np.where(on, strength(k), 0), wid=r['TEXCOORD_1'][v, 0], part=w[v], n=g['N'][v], col=r['COLOR_0'][v])


def spots(p, step=.35):
    """Points spread evenly over the glass, each with its own share of the area."""
    A, B, C = p['T'].transpose(1, 0, 2); out, own = [], []
    for i, a in enumerate(p['area']):
        m = int(np.clip(a / step ** 2, 1, 400)); q = np.random.default_rng(i).random((m, 2)); f = q.sum(1) > 1; q[f] = 1 - q[f]; out.append(A[i] + q[:, :1] * (B[i] - A[i]) + q[:, 1:] * (C[i] - A[i])); own.append(np.full(m, i))
    return np.concatenate(out), np.concatenate(own)


def run(slug, d, write):
    tmp = tempfile.mkdtemp(prefix='samelights-')
    try:
        def load(n): node('unpack', f'{d}/{slug}.{n}.glb', f'{tmp}/{n}'); return meshio.load(f'{tmp}/{n}')
        a = load('lod0')
        if 'glass' not in a: print(f'{slug:20s} no glass'); return
        a = panes(a); Q, own = spots(a); tree = cKDTree(Q); line = f"{slug:20s} finest {100 * (a['on'] * a['area']).sum() / a['area'].sum():3.0f} % lit"
        for n in ('mid', 'lod1', 'lod2'):
            if not os.path.exists(f'{d}/{slug}.{n}.glb'): continue
            M = load(n)
            if 'glass' not in M: line += f' | {n} no glass'; continue
            p = panes(M); S, so = spots(p); near, hit = tree.query(S, k=6); f = own[hit]; ok = (near < 1.5) & ((a['n'][f] * p['n'][so][:, None]).sum(-1) > .5); first = ok.argmax(1); r = np.arange(len(S)); good = ok.any(1); f = f[r, first]
            share = p['area'][so] / np.bincount(so, minlength=len(p['area']))[so]; bad = lambda on: 100 * (share * good * (on[so] != a['on'][f])).sum() / max((share * good).sum(), 1e-9)
            line += f" | {n} {100 * (p['on'] * p['area']).sum() / p['area'].sum():3.0f} % lit, wrong {bad(p['on']):3.0f} %"; g = M['glass']; col = g['raw']['COLOR_0'] = g['raw']['COLOR_0'].copy(); pc = p['part'][so]; I = g['I']; seeds = np.arange(256); same = 0.
            for c in np.unique(p['part']):
                q = (pc == c) & good
                if not q.any(): continue
                w = share[q]; lit = (w * a['on'][f[q]]).sum() > w.sum() / 2; vs = np.unique(I[p['part'] == c]); own_ = p['wid'][p['part'] == c][0]
                k = a['on'][f[q]] == lit; u, pos = np.unique(a['part'][f[q]][k], return_inverse=True); best = f[q][k][(pos == np.bincount(pos.ravel(), w[k]).argmax()).argmax()]      # the opening of the finest level that lies in front of most of this one
                cb = a['col'][best]; col[vs, 2] = cb[2]
                if abs(a['wid'][best] - own_) < .004 and int(np.float32(a['wid'][best]) * np.float32(100)) == int(np.float32(own_) * np.float32(100)): col[vs, 0], col[vs, 1] = cb[0], cb[1]; same += share[q].sum(); continue      # as wide: the very same room, blind and lamp
                col[vs, 1] = 255 if lit else 0
                if lit: want = a['power'][best]; k = key(seeds, np.full(256, own_)); e = np.maximum(abs(strength(k) - want), np.maximum(abs(strength(k - 1) - want), abs(strength(k + 1) - want))); col[vs, 0] = e.argmin()
            now = panes(M); line += f" -> {100 * (now['on'] * now['area']).sum() / now['area'].sum():3.0f} %, {bad(now['on']):3.0f} %, same room {100 * same / max((share * good).sum(), 1e-9):3.0f} %"
            if write: meshio.save(f'{tmp}/{n}', M); node('pack', f'{tmp}/{n}', f'{tmp}/{n}.glb'); shutil.move(f'{tmp}/{n}.glb', f'{d}/{slug}.{n}.glb')
        print(line, flush=True)
    finally: shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('slugs', nargs='+'); a.add_argument('--dir', default=f'{HERE}/../web/public/gen/heroes'); a.add_argument('--write', action='store_true'); a = a.parse_args()
    for s in a.slugs: run(s, a.dir, a.write)
