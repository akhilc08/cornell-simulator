"""Build, check and picture one landmark. Runs on the forge; use tools/hero from the Mac."""
import argparse, concurrent.futures as cf, fcntl, hashlib, importlib.util, json, math, os, subprocess, sys, time, traceback
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
GEN = os.path.join(ROOT, 'web/public/gen/heroes'); OUT = os.environ.get('FA_HERO_OUT') or os.path.expanduser('~/scratch/hero')


def load(slug):
    f = os.path.join(HERE, 'heroes', slug + '.py'); s = importlib.util.spec_from_file_location('hero_' + slug.replace('-', '_'), f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def build(slug, lod, out):
    t = time.time()
    try:
        from kit import Building, export; m = load(slug); b = Building(slug, lod, getattr(m, 'INFO', {})); m.build(b); b.finish(); t1 = time.time(); B = export.buffers(b, cull=lod < 2); t2 = time.time(); fl = export.lint(b, B) if lod == 0 else (0, 0); np.savez(f'{out}/lod{lod}.npz', **B); path = f'{GEN}/{slug}.lod{lod}.glb'; tmp = f'{out}/lod{lod}.glb'; size = export.write(b, B, tmp); os.makedirs(GEN, exist_ok=True); os.replace(tmp, path)
        c, s = math.cos(math.radians(b.rot)), math.sin(math.radians(b.rot)); W = lambda R: np.round(np.asarray([b.world(p) for p in R]), 2).tolist(); V = np.concatenate([B['P'], B['gP']]); rot = lambda v: [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]]; info = None
        if lod == 0:
            info = dict(name=b.info.get('name', slug), osm=b.info.get('osm', b.measure.get('osm', [])), pos=np.round(b.origin, 3).tolist(), box=[np.round(V.min(0), 2).tolist(), np.round(V.max(0), 2).tolist()], colliders=[dict(poly=W(R), y0=round(z0 + b.origin[2], 2), y1=round(z1 + b.origin[2], 2)) for R, z0, z1 in b.colliders],
                walks=[dict(poly=W(R), surface=k, **(dict(z=round(z + b.origin[2], 3)) if np.ndim(z) == 0 else dict(plane=plane(b, z)))) for R, z, k in b.walks], clocks=[dict(q, p=np.round(rot(q['p']), 3).tolist(), n=rot(q['n']), up=rot(q['up'])) for q in b.clocks], lamps=[dict(p=np.round(rot(q[:3]), 2).tolist(), power=q[3], warm=q[4]) for q in b.lamps])
        return dict(lod=lod, tris=len(B['I']) + len(B['gI']), opaque=len(B['I']), glass=len(B['gI']), verts=len(B['P']) + len(B['gP']), kb=size // 1024, hidden=int(b.stats['hidden']), warn=b.logs, flicker=fl, sec=[round(t1 - t, 1), round(t2 - t1, 1), round(time.time() - t2, 1)], info=info)
    except Exception:
        e = traceback.format_exc().splitlines(); return dict(lod=lod, error='\n'.join(e[-14:]))


def plane(b, z):
    """[a, b, c] in the building's axes -> z = a x + b y + c in campus metres."""
    c, s = math.cos(math.radians(b.rot)), math.sin(math.radians(b.rot)); a, e = z[0] * c - z[1] * s, z[0] * s + z[1] * c; return [round(a, 5), round(e, 5), round(z[2] + b.origin[2] - a * b.origin[0] - e * b.origin[1], 4)]


def manifest(slug, rec):
    os.makedirs(GEN, exist_ok=True); f = f'{GEN}/manifest.json'
    with open(f'{GEN}/.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); M = json.load(open(f)) if os.path.exists(f) else dict(version=1, heroes={})
        if rec is None: M['heroes'].pop(slug, None)
        else: M['heroes'][slug] = rec
        M['heroes'] = dict(sorted(M['heroes'].items())); json.dump(M, open(f + '.tmp', 'w'), separators=(',', ':')); os.replace(f + '.tmp', f)


def views(b, B, a):
    V = np.concatenate([B['P'], B['gP']]); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; ex = hi - lo; r = math.hypot(ex[0], ex[1]) / 2; from kit.export import ground_z; gz = lambda x, y: float(ground_z(b, b.local(np.array([[x, y]]) + b.origin[:2]))[0]); rt = math.radians(b.rot); R = lambda x, y: (x * math.cos(rt) - y * math.sin(rt), x * math.sin(rt) + y * math.cos(rt)); out = []; s = a.size
    if a.at:
        for i, q in enumerate(a.at):
            q = [float(v) for v in q.split(',')]; p, k = R(q[0], q[1]), R(q[3], q[4]); out.append(dict(name=f'at{i}', pos=[*p, q[2]], look=[*k, q[5]], fov=q[6] if len(q) > 6 else 50, size=a.full))
        return out
    Lb = b.local(V[:, :2] + b.origin[:2]); w, d = np.ptp(Lb[:, 0]), np.ptp(Lb[:, 1]); q0 = (Lb.max(0) + Lb.min(0)) / 2; H = hi[2] - max(lo[2], -3); zc = (hi[2] + max(lo[2], -3)) / 2
    for n, dx, dy, W in (('south', 0, -1, w), ('east', 1, 0, d), ('north', 0, 1, w), ('west', -1, 0, d)):
        D = 3.2 * max(H * 1.12, W * 1.08 * s[1] / s[0]) ; x, y = R(q0[0] + dx * (D + (w if dx else d) / 2), q0[1] + dy * (D + (w if dx else d) / 2)); X, Y = R(*q0); out.append(dict(name=n, pos=[x, y, max(zc, gz(x, y) + 2)], look=[X, Y, zc], fov=2 * math.degrees(math.atan(.5 / 3.2)), size=s))
    k = a.corner; ax, ay = {'sw': (-1, -1), 'se': (1, -1), 'ne': (1, 1), 'nw': (-1, 1)}[k]; x, y = R(q0[0] + ax * (r * 1.5 + H * .4), q0[1] + ay * (r * 1.5 + H * .4)); X, Y = R(*q0); out.append(dict(name='air', pos=[x, y, hi[2] * .9 + r * .8], look=[X, Y, H * .36], fov=42, size=s))
    if a.eye: q = [float(v) for v in a.eye.split(',')]; p, k = R(q[0], q[1]), R(q[2], q[3]); out.append(dict(name='eye', pos=[*p, gz(*p) + 1.7], look=[*k, q[4]], fov=q[5] if len(q) > 5 else 62, size=s))
    else: x, y = R(q0[0] + ax * (w * .5 + 9), q0[1] + ay * (d * .5 + 9)); X, Y = R(q0[0] + ax * w * .12, q0[1] + ay * d * .12); out.append(dict(name='eye', pos=[x, y, gz(x, y) + 1.7], look=[X, Y, gz(x, y) + min(9, H * .45)], fov=66, size=s))
    return out


def main():
    p = argparse.ArgumentParser(); p.add_argument('slug'); p.add_argument('--quick', action='store_true'); p.add_argument('--at', action='append'); p.add_argument('--eye'); p.add_argument('--sun', default=None); p.add_argument('--corner', default='sw'); p.add_argument('--lod', type=int, default=0, help='which level to picture'); p.add_argument('--no-check', action='store_true'); p.add_argument('--no-render', action='store_true'); p.add_argument('--spp', type=int, default=48); p.add_argument('--big', action='store_true'); p.add_argument('--small', action='store_true'); p.add_argument('--remove', action='store_true'); v = sys.argv[1:]; v = [f'{x}={v[i + 1]}' if x in ('--at', '--eye', '--sun') else x for i, x in enumerate(v) if i == 0 or v[i - 1] not in ('--at', '--eye', '--sun')]; a = p.parse_args(v); slug = a.slug; out = f'{OUT}/{slug}'; os.makedirs(out, exist_ok=True); t0 = time.time()
    if a.remove: manifest(slug, None); print('removed from the manifest'); return
    a.size = [800, 600]; a.full = [2400, 1500] if a.big else [1000, 625] if a.small else [1600, 1000]; info = getattr(load(slug), 'INFO', {}); a.eye = a.eye or info.get('eye'); a.corner = info.get('corner', a.corner); lods = [0, 1, 2] if not a.quick and not a.at else sorted({0, a.lod})
    with cf.ProcessPoolExecutor(len(lods)) as ex: R = list(ex.map(build, [slug] * len(lods), lods, [out] * len(lods)))
    err = [r for r in R if 'error' in r]
    if err: print('\n'.join(f"LOD{r['lod']} FAILED\n{r['error']}" for r in err)); sys.exit(1)
    from kit.export import BUDGET; imp = info.get('landmark', False)
    for r in R:
        lim = BUDGET[r['lod']][0 if imp else 1]; print(f"LOD{r['lod']}: {r['tris']:,} triangles of {lim:,}{'  OVER BUDGET' if r['tris'] > lim else ''} ({r['opaque']:,} opaque, {r['glass']:,} glass), {r['kb']} KB, {r['hidden']:,} hidden removed; seconds draw/cull/pack {r['sec']}")
    for w in R[0]['warn'][:20]: print('  !', w)
    if R[0]['flicker'][0]: print(f"  ! {R[0]['flicker'][0]} places with coplanar overlap, {R[0]['flicker'][1]:.2f} m2 in all")
    from kit import Building, check; b = Building(slug, 0, info); B = dict(np.load(f'{out}/lod0.npz')); rec = R[0]['info']
    if len(lods) == 3: rec.update(lods=[dict(file=f"heroes/{slug}.lod{r['lod']}.glb", tris=r['tris'], kb=r['kb']) for r in R], hash=hashlib.md5(b''.join(open(f'{GEN}/{slug}.lod{k}.glb', 'rb').read() for k in range(3))).hexdigest()[:8], built=time.strftime('%Y-%m-%d %H:%M')); manifest(slug, rec)
    job = None
    if not a.no_render:
        from kit.export import ground_mesh; from kit.core import unit; K = dict(np.load(f'{out}/lod{a.lod}.npz')); np.savez(f'{out}/show.npz', **K); G, F = ground_mesh(b, pad=90, step=1.5); G = np.c_[b.world(G[:, :2]) - b.origin[:2], G[:, 2] + .25]; n = np.zeros_like(G); f = np.cross(G[F[:, 1]] - G[F[:, 0]], G[F[:, 2]] - G[F[:, 0]]); [np.add.at(n, F[:, k], f) for k in range(3)]; np.savez(f'{out}/ground.npz', P=G, N=unit(n), I=F)
        vs = views(b, B, a); vs = vs[4:5] if a.quick and not a.at else vs
        if a.quick and not a.at: vs[0]['size'] = a.full
        for v in vs: v['out'] = f"{out}/{v['name']}.jpg"
        sun = [float(v) for v in a.sun.split(',')] if a.sun else info.get('sun', [232, 34]); json.dump(dict(npz=f'{out}/show.npz', ground=f'{out}/ground.npz', materials=f'{HERE}/materials.json', tex=f'{ROOT}/gen/tex/maps', views=vs, spp=a.spp, sun=sun), open(f'{out}/job.json', 'w')); job = subprocess.Popen(['blender', '-b', '--factory-startup', '-P', f'{HERE}/kit/render.py', '--', f'{out}/job.json'], stdout=open(f'{out}/blender.log', 'w'), stderr=subprocess.STDOUT)
    if not a.no_check and not a.quick and not a.at and b.measure:
        c = check.compare(b, B, f'{out}/check.png'); print(f"lidar: footprint overlap {c.get('iou')}; heights: median {c['median']:+} m, typical error {c['abs_median']} m, {c['within_30cm']:.0%} within 30 cm, {c['within_1m']:.0%} within 1 m; top model {c['top_model']} lidar {c['top_lidar']}; {c['lidar_through_model']:.0%} of roof points lie more than 1 m under the model")
        if c['eaves']: print('  eaves off by more than 0.5 m (side, lidar, model):', c['eaves'][:8])
    if job:
        job.wait(); from PIL import Image; miss = [v['name'] for v in vs if not os.path.exists(v['out']) or os.path.getmtime(v['out']) < t0]
        if miss: print('render failed for', miss); print(open(f'{out}/blender.log').read()[-1500:]); sys.exit(1)
        if not a.quick and not a.at:
            S = Image.new('RGB', (2400, 1200)); [S.paste(Image.open(v['out']), (800 * (i % 3), 600 * (i // 3))) for i, v in enumerate(vs)]; S.save(f'{out}/sheet.jpg', quality=88)
    print(f'done in {time.time() - t0:.0f} s')


if __name__ == '__main__': main()
