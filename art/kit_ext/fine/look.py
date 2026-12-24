"""Build one file and photograph it from your own cameras. On the second machine:
  tools/on2 tools/forge run '$GEO art/kit_ext/fine/look.py <file.py> --at x,y,z,tx,ty,tz[,fov][,name] ... [--only board] [--size 1600x1000] [--spp 48] [--sun az,alt] [--lod 0] [--out dir]'
The file is like a hero file: INFO and build(b). INFO['flat'] = level ground. VIEWS = {name: (x, y, z, tx, ty, tz, fov)} are taken when no --at is given."""
import argparse, importlib.util, json, math, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.abspath(os.path.join(HERE, '..', '..')); ROOT = os.path.dirname(ART); sys.path.insert(0, ART)
import numpy as np
from kit import Building, export
from kit.core import unit


def main():
    p = argparse.ArgumentParser(); p.add_argument('file'); p.add_argument('--at', action='append', default=[]); p.add_argument('--only'); p.add_argument('--size', default='1600x1000'); p.add_argument('--spp', type=int, default=48); p.add_argument('--sun', default='215,38'); p.add_argument('--lod', type=int, default=0); p.add_argument('--out'); p.add_argument('--no-cull', action='store_true'); p.add_argument('--no-render', action='store_true'); p.add_argument('--ev', type=float, default=0); p.add_argument('--glb')
    v = sys.argv[1:]; v = [f'{x}={v[i + 1]}' if x in ('--at', '--sun', '--ev') else x for i, x in enumerate(v) if i == 0 or v[i - 1] not in ('--at', '--sun', '--ev')]; a = p.parse_args(v); f = a.file if os.path.exists(a.file) else os.path.join(HERE, a.file); t = time.time(); s = importlib.util.spec_from_file_location('scene', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); I = dict(m.INFO); slug = I['slug']
    out = os.path.expanduser(a.out or f'~/scratch/fine-parts/{slug}'); os.makedirs(out, exist_ok=True); b = Building(slug, a.lod, I)
    if I.get('flat'): o = b.origin; b.dtm = (np.full((4, 4), float(o[2])), o[0] - 2, o[1] + 2, 1.)
    if a.only: b.only = a.only.split(',')
    m.build(b); b.finish(); t1 = time.time(); B = export.buffers(b, cull=not a.no_cull); n = export.lint(b, B, 14); print(f"LOD{a.lod}: {len(B['I']) + len(B['gI']):,} triangles, {b.stats['hidden']:,} hidden removed, draw {t1 - t:.1f} s, cull {time.time() - t1:.1f} s")
    for w in b.logs[:40]: print('  !', w)
    if n[0]: print(f'  ! {n[0]} coplanar places, {n[1]:.3f} m2')
    if a.glb: print(export.write(b, B, a.glb) // 1024, 'KB', a.glb)
    np.savez(f'{out}/show.npz', **B)
    if a.no_render: return
    G, F = export.ground_mesh(b, pad=90, step=1.5); G = np.c_[b.world(G[:, :2]) - b.origin[:2], G[:, 2] + .25]; N = np.zeros_like(G); fn = np.cross(G[F[:, 1]] - G[F[:, 0]], G[F[:, 2]] - G[F[:, 0]]); [np.add.at(N, F[:, k], fn) for k in range(3)]; np.savez(f'{out}/ground.npz', P=G, N=unit(N), I=F)
    c, s = math.cos(math.radians(b.rot)), math.sin(math.radians(b.rot)); R = lambda x, y: (x * c - y * s, x * s + y * c); V = []; size = [int(q) for q in a.size.split('x')]; src = [q.split(',') for q in a.at] or [[*map(str, q), k] for k, q in getattr(m, 'VIEWS', {}).items() if not a.only or any(k.startswith(o) for o in a.only.split(','))]
    for i, q in enumerate(src):
        nm = q.pop() if not q[-1].replace('.', '').replace('-', '').isdigit() else f'at{i}'; q = [float(x) for x in q]; V.append(dict(name=nm, pos=[*R(q[0], q[1]), q[2]], look=[*R(q[3], q[4]), q[5]], fov=q[6] if len(q) > 6 else 45, size=size, out=f'{out}/{nm}.jpg'))
    json.dump(dict(npz=f'{out}/show.npz', ground=f'{out}/ground.npz', materials=f'{ART}/materials.json', tex=f'{ROOT}/gen/tex/maps', views=V, spp=a.spp, sun=[float(x) for x in a.sun.split(',')], ev=a.ev), open(f'{out}/job.json', 'w')); r = subprocess.run(['blender', '-b', '--factory-startup', '-P', f'{ART}/kit/render.py', '--', f'{out}/job.json'], capture_output=True, text=True); miss = [v['name'] for v in V if not os.path.exists(v['out']) or os.path.getmtime(v['out']) < t]
    if miss: print('render failed', miss, r.stdout[-1500:], r.stderr[-800:]); sys.exit(1)
    print('pictures', ' '.join(v['name'] for v in V), 'in', out, f'{time.time() - t:.0f} s')


main()
