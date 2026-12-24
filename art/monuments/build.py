"""Monuments of the campus: stonework of the two Arts Quad statues, Pew sundial, Eddy Street gate, Beebe dam, hydro plant.
Runs on the forge: $GEO art/monuments/build.py [names]. Geometry comes from the landmark kit (art/kit), one file per piece in art/monuments/.
Writes gen/monuments/<name>.lod{0,1,2}.glb (shared architecture vertex format, origin at `pos`) and gen/monuments/index.json."""
import concurrent.futures as cf, fcntl, importlib, json, os, sys, time, traceback
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.join(ROOT, 'art'), HERE]
GEN = os.path.join(ROOT, 'web/public/gen/monuments')
PIECES = ['white', 'ezra', 'sundial', 'eddy_gate', 'beebe_dam', 'hydro_plant']


def make(job):
    slug, lod = job; t = time.time()
    try:
        from kit import Building, export
        m = importlib.import_module(slug); I = dict(m.INFO); b = Building(slug, lod, I, measure=dict(footprint=I.get('footprint', []))); m.build(b); b.finish()
        B = export.buffers(b, cull=lod < 2 and I.get('cull', True)); f = f'{GEN}/{slug}.lod{lod}.glb'; kb = export.write(b, B, f) // 1024; V = np.concatenate([B['P'], B['gP']]); r = dict(slug=slug, lod=lod, tris=len(B['I']) + len(B['gI']), kb=kb, sec=round(time.time() - t, 1), warn=b.logs)
        if lod == 0:
            W = lambda R: np.round(np.asarray([b.world(p) for p in R]), 3).tolist(); z = float(b.origin[2])
            r['rec'] = dict(name=I['name'], id=I.get('id', slug), pos=np.round(b.origin, 3).tolist(), rot=round(b.rot, 3), radius=round(float(np.linalg.norm(V, axis=1).max()), 1), reach=I.get('reach', 900), near=I.get('near', 40), mid=I.get('mid', 160), box=[np.round(V.min(0), 2).tolist(), np.round(V.max(0), 2).tolist()],
                            colliders=[dict(poly=W(R), y0=round(a + z, 2), y1=round(c + z, 2)) for R, a, c in b.colliders], walks=[dict(poly=W(R), z=round(float(h) + z, 3), surface=k) for R, h, k in b.walks], lamps=[[*np.round(b.world(q[:3]), 2).tolist(), q[3]] for q in b.lamps], **getattr(m, 'EXTRA', {}))
        return r
    except Exception: return dict(slug=slug, lod=lod, error='\n'.join(traceback.format_exc().splitlines()[-12:]))


def main():
    names = [a for a in sys.argv[1:] if not a.startswith('-')] or [p for p in PIECES if os.path.exists(f'{HERE}/{p}.py')]; os.makedirs(GEN, exist_ok=True)
    with cf.ProcessPoolExecutor(min(9, 3 * len(names))) as ex: R = list(ex.map(make, [(n, k) for n in names for k in (0, 1, 2)]))
    bad = [r for r in R if 'error' in r]
    for r in bad: print(f"{r['slug']} LOD{r['lod']} FAILED\n{r['error']}")
    for r in R:
        if 'error' not in r: print(f"{r['slug']:12s} LOD{r['lod']} {r['tris']:7,} triangles {r['kb']:5} KB {r['sec']} s", *[f'\n   ! {w}' for w in r['warn'][:8]])
    with open(f'{GEN}/.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); f = f'{GEN}/index.json'; J = json.load(open(f)) if os.path.exists(f) else dict(version=1, pieces={})
        for n in names:
            q = {r['lod']: r for r in R if r['slug'] == n and 'error' not in r}
            if len(q) == 3: J['pieces'][n] = dict(q[0]['rec'], lods=[dict(file=f'monuments/{n}.lod{k}.glb', tris=q[k]['tris'], kb=q[k]['kb']) for k in range(3)], built=time.strftime('%Y-%m-%d %H:%M'))
        J['pieces'] = {k: v for k, v in J['pieces'].items() if k in PIECES}; json.dump(J, open(f + '.tmp', 'w'), separators=(',', ':')); os.replace(f + '.tmp', f)
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
