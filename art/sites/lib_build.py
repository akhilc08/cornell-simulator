"""Builds places and parts. Runs on a forge:  $GEO art/sites/lib_build.py <file>... [--parts] [--view name:x,y,z,tx,ty,tz,fov ...]
Reads ~/scratch/sites/<slug>.npz, writes web/public/gen/sites/<slug>/{place.json, card.glb, <cell>.lod<k>.glb}, parts/<name>.glb, parts.json, index.json."""
import argparse, concurrent.futures as cf, fcntl, hashlib, importlib, json, math, os, shutil, subprocess, sys, time, traceback
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib
from lib import *
GEN = os.path.join(ROOT, 'web/public/gen/sites'); TMP = os.path.expanduser('~/scratch/sites/tmp'); PACK = os.path.join(ROOT, 'art/kit/pack.mjs')
ax = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def glb(meshes, out, tag):
    """meshes: {name: buffer} -> compressed GLB, the format of docs/DESIGN.md"""
    raw = f'{TMP}/{tag}.raw'; os.makedirs(os.path.dirname(raw), exist_ok=True); os.makedirs(os.path.dirname(out), exist_ok=True); spec = dict(meshes=[], out=out); blob = []; off = 0
    def put(a, t): nonlocal off; a = np.ascontiguousarray(a, t); q = a.tobytes(); q += b'\0' * (-len(q) % 4); blob.append(q); r = off; off += len(q); return dict(offset=r, n=1 if a.ndim == 1 else a.shape[1], t=np.dtype(t).name)
    for name, B in meshes.items():
        if B is None or not len(B['I']): continue
        at = dict(POSITION=put(ax(B['P']), 'f4'), NORMAL=put(ax(B['N']), 'f4'), TEXCOORD_0=put(B['T'], 'f4'), COLOR_0=put(np.round(B['C'] * 255), 'u1')); at.update({} if name.startswith(('print', 'decal', 'drape_decal')) else dict(_MATID=put(B['M'], 'u1')))
        spec['meshes'].append(dict(name=name, count=len(B['P']), index=dict(put(B['I'].ravel(), 'u4'), count=int(B['I'].size)), attributes=at))
    if not spec['meshes']: return 0
    open(raw, 'wb').write(b''.join(blob)); json.dump(spec, open(raw + '.json', 'w')); r = subprocess.run(['node', PACK, raw], capture_output=True, text=True); os.remove(raw); os.remove(raw + '.json')
    if r.returncode: raise RuntimeError(r.stderr[-900:])
    return os.path.getsize(out)


def module(f):
    m = importlib.import_module(f); lib.PARTS.update({}); return m


def draw(job):
    f, slug, lod = job; t = time.time()
    try:
        m = module(f); I = m.INFO if m.INFO['slug'] == slug else next(q for q in m.ALSO if q['slug'] == slug); s = Site(slug, lod, I); (I.get('build') or m.build)(s); B = dict(opaque=buffers(s.g), flat=buffers(s.f, lod == 0), drape=buffers(s.d), print=quads(s.prints), decal=quads(s.decals), drape_decal=quads(s.ddecals)); np.savez(f'{TMP}/{slug}.{lod}.npz', **{f'{n}_{k}': v for n, b in B.items() if b for k, v in b.items()})
        q = dict(slug=slug, lod=lod, sec=round(time.time() - t, 1), warn=s.logs)
        if lod == 0: json.dump(dict(items=s.items, cut=[p.round(3).tolist() for p in s.cuts]), open(f'{TMP}/{slug}.info.json', 'w'))
        if lod == 0: q.update(items=s.items, solids=[(p.round(3).tolist(), round(a, 2), round(b, 2)) for p, a, b in s.solids], picks=s.picks, beds=s.beds, cut=[p.round(3).tolist() for p in s.cuts], base=s.sv.base(I['box']), cards=s.cards, outlines=s.outlines, print=getattr(s, 'print_atlas', None), decal=getattr(s, 'decal_atlas', None))
        return q
    except Exception: return dict(slug=slug, lod=lod, error='\n'.join(traceback.format_exc().splitlines()[-14:]))


def quads(L):
    """Pictures on things: (four corners, normal, uv rectangle, tint)"""
    if not L: return None
    P = np.concatenate([q[0] for q in L]).astype(float); n = len(L); N = np.repeat(arr([q[1] for q in L]), 4, 0); T = np.concatenate([[(u0, v1), (u1, v1), (u1, v0), (u0, v0)] for (u0, v0, u1, v1) in (q[2] for q in L)]); C = np.ones((4 * n, 4)); C[:, :3] = np.repeat(arr([q[3] for q in L]), 4, 0)
    return dict(P=P, N=N, T=T, C=C, M=np.zeros(4 * n, int), I=(np.array([(0, 1, 2), (0, 2, 3)])[None] + 4 * np.arange(n)[:, None, None]).reshape(-1, 3))


def make_part(job):
    files, name = job; t = time.time()
    try:
        [module(f) for f in files]; import lib_parts; p = lib.PARTS[name]
        M = {}; tris = []; lo = np.full(3, 9e9); hi = -lo
        for lod in (0, 1, 2):
            g = Geo(lod, zlib.crc32(name.encode()), .3, .004); g.default = 'iron_black'; g.prints = []; r = p['fn'](g); B = buffers(g)
            if r is False or B is None: break
            M[f'opaque{lod}'] = B; tris.append(len(B['I'])); lo = np.minimum(lo, B['P'].min(0)); hi = np.maximum(hi, B['P'].max(0))
            if g.prints: M[f'print{lod}'] = quads(g.prints)
        size = glb(M, f'{GEN}/parts/{name}.glb', 'part-' + name); return name, dict(v=hashlib.md5(open(f'{GEN}/parts/{name}.glb', 'rb').read()).hexdigest()[:8], tris=tris, near=p['near'], mid=p['mid'], reach=p['reach'], box=np.round(np.concatenate([lo, hi]), 2).tolist(), **({'solids': p['solids']} if p['solids'] else {}), **({'print': p['print']} if p.get('print') else {})), round(size / 1024, 1), round(time.time() - t, 1)
    except Exception: return name, None, '\n'.join(traceback.format_exc().splitlines()[-10:]), 0


def merge(f, fill):
    """Read, change and write a shared json under a lock."""
    os.makedirs(GEN, exist_ok=True)
    with open(f'{GEN}/.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); p = f'{GEN}/{f}'; J = json.load(open(p)) if os.path.exists(p) else {}; fill(J); json.dump(J, open(p + '.tmp', 'w'), separators=(',', ':')); os.replace(p + '.tmp', p)


def finish(slug, name, box, R, pool):
    q = R[0]; d = f'{GEN}/{slug}'; new = f'{d}.new'; shutil.rmtree(new, ignore_errors=True); os.makedirs(new); cells = {}; jobs = []
    for lod in range(3):
        D = dict(np.load(f'{TMP}/{slug}.{lod}.npz'))
        for n in ('opaque', 'flat', 'drape', 'print', 'decal', 'drape_decal'):
            if f'{n}_I' not in D: continue
            B = {k: D[f'{n}_{k}'] for k in 'PNTCMI'}; c = B['P'][B['I']].mean(1); k = np.floor(c[:, :2] / CELL).astype(int); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel()
            for i, (a, b) in enumerate(u): cells.setdefault((int(a), int(b)), [{}, {}, {}])[lod][n] = take(B, inv == i)
    out = []; tot = [0, 0, 0]; kb = 0; b_ = q['base']; zref = b_['z0'] + float(np.median(b_['cm'])) / 100
    for (a, b), L in sorted(cells.items()):
        P = np.concatenate([v['P'] + ([0, 0, zref] if k.startswith('drape') else 0) for m in L for k, v in m.items()]); lo, hi = P.min(0), P.max(0); c = dict(id=f'{a}_{b}', box=np.round(np.concatenate([lo, hi]), 2).tolist(), lods=[]); last = max(i for i in range(3) if L[i])
        for i in range(last + 1):
            f = f'{a}_{b}.lod{i}.glb'; n = int(sum(len(v['I']) for v in L[i].values())); tot[i] += n; c['lods'].append(dict(file=f'{slug}/{f}', tris=n, kb=0)); jobs.append((c, i, pool.submit(glb, L[i], f'{new}/{f}', f'{slug}-{a}_{b}-{i}')))
        out.append(c)
    for c, i, j in jobs: k = j.result(); c['lods'][i]['kb'] = k // 1024; kb += k / 1024
    for c in out: c['lods'] = [l if l['tris'] else dict(l, file='') for l in c['lods']]
    P = dict(version=1, slug=slug, name=name, box=[round(float(v), 2) for v in (*np.min([c['box'][:3] for c in out], 0), *np.max([c['box'][3:] for c in out], 0))], cells=out, put={k: [v for i in l for v in i] for k, l in sorted(q['items'].items())}, solids=[dict(poly=p, y0=a, y1=b) for p, a, b in q['solids']], picks=q['picks'], cut=q['cut'], beds=q['beds'], base=q['base'], **{k: q[k] for k in ('print', 'decal') if q.get(k)})
    if q['cards']:
        o = 0; V, C, M, I = [], [], [], []
        for v, i, m, t in q['cards']: V.append(v); C.append(np.tile([*t, .3], (len(v), 1))); M.append(np.full(len(v), m)); I.append(i + o); o += len(v)
        V, C, M, I = np.concatenate(V), np.clip(np.concatenate(C), 0, 1), np.concatenate(M), np.concatenate(I); n = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = np.where(n[:, 2:3] < 0, I[:, [0, 2, 1]], I); glb(dict(card=dict(P=V, N=np.tile([0, 0, 1.], (len(V), 1)), T=V[:, :2], C=C, M=M, I=I)), f'{new}/card.glb', f'{slug}-card'); P['card'] = f'{slug}/card.glb'
    h = hashlib.md5(); [h.update(open(f'{new}/{f}', 'rb').read()) for f in sorted(os.listdir(new))]; h.update(json.dumps(P, sort_keys=True).encode()); P['v'] = h.hexdigest()[:8]; json.dump(P, open(f'{new}/place.json', 'w'), separators=(',', ':'))
    old = f'{d}.old'; shutil.rmtree(old, ignore_errors=True)
    if os.path.exists(d): os.rename(d, old)
    os.rename(new, d); shutil.rmtree(old, ignore_errors=True)
    def add(J): J.setdefault('version', 1); J.setdefault('places', {})[slug] = dict(name=name, box=P['box'], v=P['v'])
    merge('index.json', add); merge('outlines.json', lambda J: J.update({slug: q['outlines']})); print(f"{slug}: {len(out)} cells, triangles {tot[0]:,} / {tot[1]:,} / {tot[2]:,}, {kb / 1024:.1f} MB, {sum(len(l) for l in q['items'].values())} copies of {len(q['items'])} parts, {len(q['solids'])} solids, {len(q['cut'])} cut pieces, card {sum(len(c[1]) for c in q['cards'])} triangles", flush=True); return set(q['items'])


def main():
    p = argparse.ArgumentParser(); p.add_argument('files', nargs='*'); p.add_argument('--all-parts', action='store_true'); p.add_argument('--lod', type=int, default=0); p.add_argument('--view', action='append', default=[]); p.add_argument('--sun', default='225,38'); p.add_argument('--spp', type=int, default=64); p.add_argument('--size', default='1500x940'); p.add_argument('--quick', action='store_true'); p.add_argument('--with', dest='near', default=''); a = p.parse_args(); t0 = time.time(); os.makedirs(TMP, exist_ok=True); J = []; ok = True
    for f in a.files:
        f = f.replace('.py', '').replace('art/sites/', '').replace('/', ''); m = module(f)
        for I in [m.INFO] + list(getattr(m, 'ALSO', [])): J += [(f, I['slug'], k) for k in ((0,) if a.quick else (0, 1, 2))]
    with cf.ProcessPoolExecutor(min(12, max(3, len(J)))) as ex, cf.ThreadPoolExecutor(12) as pool:
        R = {}
        for r in ex.map(draw, J):
            if 'error' in r: print(f"{r['slug']} lod{r['lod']} FAILED\n{r['error']}"); ok = False
            else: R.setdefault(r['slug'], {})[r['lod']] = r; [print('  !', w) for w in r['warn'][:12]] if r['lod'] == 0 else 0
        used = set()
        for f, slug, k in J:
            if k == 0 and len(R.get(slug, {})) == 3: m = module(f); I = m.INFO if m.INFO['slug'] == slug else next(q for q in m.ALSO if q['slug'] == slug); used |= finish(slug, I['name'], I['box'], R[slug], pool)
            elif k == 0 and slug in R: used |= set(R[slug][0]['items'])
        import lib_parts
        names = [n for n in lib.PARTS if a.all_parts or n in used]; miss = used - set(lib.PARTS)
        if miss: print('  ! unknown parts:', sorted(miss)); ok = False
        D = {}
        for n, d, kb, sec in ex.map(make_part, [(sorted({j[0] for j in J}), n) for n in names]):
            if d is None: print(f'part {n} FAILED\n{kb}'); ok = False
            else: D[n] = d; print(f"  part {n}: {' / '.join(f'{t:,}' for t in d['tris'])} triangles, {kb} KB")
        if D: merge('parts.json', lambda P: P.update(D))
    if a.view and ok: import lib_look, lib_parts; lib_look.shoot([s for f, s, k in J if k == 0], a, [q for q in a.near.split(',') if q])
    print(f'done in {time.time() - t0:.0f} s'); sys.exit(0 if ok else 1)


if __name__ == '__main__': main()
