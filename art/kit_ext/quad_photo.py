"""Measure from the Arts Quad photographs, and put a render beside the real thing. Runs on the build machine:

  tools/on2 tools/forge run '$GEO art/kit_ext/quad_photo.py list olin-library'
        photographs that see the building: size, focal length, camera in the building's own metres
  ... quad_photo.py wall olin-library 1674 "34.2,4.46,-32.4,4.46" 6 19 --ppm 40
        one wall made straight, 40 pixels to the metre, with a metre grid. Ends of the wall in local metres, left end first seen from
        outside, then lowest and highest z above the datum. Several photo numbers with commas give several pictures.
  ... quad_photo.py cam olin-library 1674
        the --at string that puts tools/hero at the photographer's eye (zero roll), and the photograph turned to match it exactly
  ... quad_photo.py beside olin-library 1674 at0.jpg
        that render and that photograph in one picture, the same view
  ... quad_photo.py pf olin-library fit 01        (or show 01, wall 01 ..., px 01 ..., ray 01 ..., tri 01 11 'xa,ya,xb,yb,name' ...)
        photofit.py for a building whose file corrects the rotation: runs it with INFO['rotation'] of art/heroes/<slug>.py

Photographs are read from data/refs/_quad (push that folder first). They are for measuring only: nothing made here may ship.
Pictures land in ~/scratch/photo/<slug>/. Cameras: the darkroom's refined ones (~/scratch/photo/sfm_cams.npz, a copy of its sfm/cams.npz) where
they exist, right to about a pixel. The rest come from the dataset's 2011 bundle file; their focal length can be 10 % out, so such a picture
is marked '2011 camera' and its scale must not be trusted."""
import argparse, glob, json, math, os, sys
import cv2
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); REF = f'{ROOT}/data/refs/_quad'; Q = os.path.expanduser('~/data/quad'); RES = f'{Q}/results/ArtsQuad_dataset_results'; CACHE = os.path.expanduser('~/scratch/photo')


def cams():
    """Every camera of the dataset in campus metres: centre C, rotation R (rows: right, up, back), f, k1, k2."""
    f = f'{CACHE}/cams.npz'
    if os.path.exists(f): return {k: v for k, v in np.load(f, allow_pickle=True).items()}
    os.makedirs(CACHE, exist_ok=True); names = [l.split()[0] for l in open(f'{RES}/list.txt')]
    with open(f'{RES}/artsquad.iba.out') as h: h.readline(); n = int(h.readline().split()[0]); A = np.array([[float(v) for v in h.readline().split()] for _ in range(n * 5)]).reshape(n, 5, 3)
    ok = abs(A[:, 1:4]).sum((1, 2)) > 0; R = A[:, 1:4]; C = -np.einsum('nji,nj->ni', R, A[:, 4]); S = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); C = C @ S.T; ix = json.load(open(f'{REF}/index.json')); at = {n: i for i, n in enumerate(names)}
    P = {v['photo']: v['camera_xyz'] for v in ix.values()}; i = np.array([at[k] for k in P if k in at]); W = np.array([P[k] for k in P if k in at], float); p, w = C[i] - C[i].mean(0), W - W.mean(0); U, D, Vt = np.linalg.svd(w.T @ p); E = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); Rw = U @ E @ Vt; s = (D * np.diag(E)).sum() / (p ** 2).sum(); t = W.mean(0) - s * Rw @ C[i].mean(0)
    print('camera fit, metres: median', round(float(np.median(np.linalg.norm(s * C[i] @ Rw.T + t - W, axis=1))), 3), 'worst', round(float(np.linalg.norm(s * C[i] @ Rw.T + t - W, axis=1).max()), 3))
    out = dict(name=np.array(names), ok=ok, C=s * C @ Rw.T + t, R=R @ S.T @ Rw.T, f=A[:, 0, 0], k1=A[:, 0, 1], k2=A[:, 0, 2]); np.savez(f, **out); return out


_FINE = {}


def fine():
    f = f'{CACHE}/sfm_cams.npz'
    if not _FINE and os.path.exists(f):
        z = np.load(f); 
        for n, K, R, t, wh in zip(z['name'], z['K'], z['R'], z['t'], z['wh']): _FINE[str(n)] = (K[0] * 1600 / max(wh), K[3], K[4], np.stack([R[0], -R[1], -R[2]]), -R.T @ t)
    return _FINE


class Site:
    def __init__(s, slug, rotation=None):
        m = json.load(open(f'{ROOT}/data/refs/{slug}/measure.json')); s.o = np.array(m['origin'], float); r = m['rotation'] if rotation is None else rotation; r = math.radians((r + 45) % 90 - 45); s.A = np.array([[math.cos(r), math.sin(r), 0], [-math.sin(r), math.cos(r), 0], [0, 0, 1]])
    def world(s, P): return np.asarray(P, float) @ s.A + s.o
    def local(s, P): return (np.asarray(P, float) - s.o) @ s.A.T


class Photo:
    def __init__(s, num, c):
        g = sorted(glob.glob(f'{REF}/*/*_{int(num):04d}.jpg')); s.num = int(num); s.im = cv2.imread(g[0]) if g else None; i = int(num); s.C, s.R, s.f, s.k1, s.k2 = c['C'][i], c['R'][i], c['f'][i], c['k1'][i], c['k2'][i]; s.name = str(c['name'][i]); s.fine = False; z = fine()
        if s.name in z: s.f, s.k1, s.k2, s.R, s.C = z[s.name]; s.fine = True
        if s.im is not None: s.h, s.w = s.im.shape[:2]; s.k = 1.0
    def px(s, W):
        """Campus points -> pixels of the published picture, and depth."""
        P = (np.asarray(W, float) - s.C) @ s.R.T; z = -P[..., 2]; q = P[..., :2] / np.where(abs(z) < 1e-6, 1e-6, z)[..., None]; r2 = (q ** 2).sum(-1); q = q * (s.f * (1 + s.k1 * r2 + s.k2 * r2 * r2))[..., None]; return np.stack([s.w / 2 + q[..., 0], s.h / 2 - q[..., 1]], -1), z
    def sample(s, W, inter=cv2.INTER_LANCZOS4): p, z = s.px(W); m = p.astype('f4') - .5; o = cv2.remap(s.im, m[..., 0], m[..., 1], inter, borderValue=(40, 40, 40)); o[z < .5] = 40; return o


def wall(a):
    """A wall as if seen square on."""
    c = cams(); s = Site(a.slug, a.rot); x0, y0, x1, y1 = [float(v) for v in a.ends.split(',')]; L = math.hypot(x1 - x0, y1 - y0); W, H = int(L * a.ppm), int((a.z1 - a.z0) * a.ppm); u, v = np.meshgrid((np.arange(W) + .5) / a.ppm, a.z1 - (np.arange(H) + .5) / a.ppm); d = np.array([(x1 - x0) / L, (y1 - y0) / L]); n = np.array([d[1], -d[0]]); P = np.stack([x0 + d[0] * u + n[0] * a.out, y0 + d[1] * u + n[1] * a.out, v], -1); G = s.world(P)
    os.makedirs(f'{CACHE}/{a.slug}', exist_ok=True)
    for num in a.photos.split(','):
        p = Photo(num, c)
        if p.im is None: print(num, 'is not in data/refs/_quad'); continue
        o = p.sample(G)
        if not a.plain:
            for k in range(int(L) + 1): cv2.line(o, (int(k * a.ppm), 0), (int(k * a.ppm), H), (0, 200, 255) if k % 5 == 0 else (120, 160, 90), 1); (k % 5 == 0) and cv2.putText(o, str(k), (int(k * a.ppm) + 3, 14), 0, .45, (0, 0, 255), 1, cv2.LINE_AA)
            for k in range(math.ceil(a.z0), int(a.z1) + 1): y = int((a.z1 - k) * a.ppm); cv2.line(o, (0, y), (W, y), (0, 200, 255) if k % 5 == 0 else (120, 160, 90), 1); cv2.putText(o, str(k), (3, y - 3), 0, .45, (0, 0, 255), 1, cv2.LINE_AA)
        f = f'{CACHE}/{a.slug}/wall_{a.tag}{num}.jpg'; cv2.imwrite(f, o, [1, 92]); q, z = p.px(s.world(np.array([[(x0 + x1) / 2, (y0 + y1) / 2, (a.z0 + a.z1) / 2]]))); print(f, o.shape[1], 'x', o.shape[0], 'real pixels per metre there', round(float(p.f / z[0]), 1), '' if p.fine else '  2011 camera: scale not to be trusted')


def view(p, s):
    """Zero-roll camera at the photographer's eye: position and target in local metres, vertical field of view."""
    d = -p.R[2]; e = s.local(p.C); t = s.local(p.C + d * 30); return e, t, math.degrees(2 * math.atan(p.h / 2 / p.f))


def level(p, w=1600, h=1000, fov=None):
    """The photograph seen by that zero-roll camera."""
    d = -p.R[2]; d = d / np.linalg.norm(d); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d); f = h / 2 / math.tan(math.radians(fov or math.degrees(2 * math.atan(p.h / 2 / p.f))) / 2); X, Y = np.meshgrid(np.arange(w) + .5 - w / 2, h / 2 - np.arange(h) - .5); return p.sample(p.C + d * 1.0 + (X / f)[..., None] * r + (Y / f)[..., None] * u)


def tri(slug, a, b, items):
    """3D point of a feature picked in two photographs: 'xa,ya,xb,yb[,name]'. miss = how far the two lines of sight pass each other."""
    import photofit; Ca, Cb = [photofit.camera(slug, n, True)[0] for n in (a, b)]
    def ray(C, u, v):
        X, Y, Z, rz, rx, ry, f, cx, cy, k = C.p; q = np.array([(u - cx) / f, (cy - v) / f]); r = q.copy()
        for _ in range(8): r = q / (1 + k * (r @ r))
        d = np.array([r[0], 1, r[1]]) @ photofit.rotm((rx, ry, rz)); return np.array([X, Y, Z]), d / np.linalg.norm(d)
    for t in items:
        v = t.split(','); xa, ya, xb, yb = map(float, v[:4]); o1, d1 = ray(Ca, xa, ya); o2, d2 = ray(Cb, xb, yb); A = np.stack([d1, -d2], 1); s_, u_ = np.linalg.lstsq(A, o2 - o1, rcond=None)[0]; p1, p2 = o1 + d1 * s_, o2 + d2 * u_; print(f"{(v[4] if len(v) > 4 else t):22s}", np.round((p1 + p2) / 2, 2).tolist(), f'miss {np.linalg.norm(p1 - p2):.2f}')


def pf(slug, rest):
    import re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import photofit; m = re.search(r'rotation=(-?[0-9.]+)', open(f'{ROOT}/art/heroes/{slug}.py').read()); old = photofit.Site.__init__
    def init(s, sl):
        old(s, sl)
        if m and sl == slug: s.rot = (float(m.group(1)) + 45) % 90 - 45; a = math.radians(s.rot); s.c, s.k = math.cos(a), math.sin(a)
    photofit.Site.__init__ = init
    if rest[0] == 'tri': return tri(slug, rest[1], rest[2], rest[3:])
    sys.argv = ['photofit.py', rest[0], slug] + rest[1:]; photofit.main()


def main():
    if sys.argv[1:2] == ['pf']: return pf(sys.argv[2], sys.argv[3:])
    a = argparse.ArgumentParser(); q = a.add_subparsers(dest='cmd', required=True); l = q.add_parser('list'); l.add_argument('slug'); w = q.add_parser('wall'); w.add_argument('slug'); w.add_argument('photos'); w.add_argument('ends'); w.add_argument('z0', type=float); w.add_argument('z1', type=float); w.add_argument('--ppm', type=float, default=40); w.add_argument('--out', type=float, default=0, help='measure on a plane this far in front of the wall'); w.add_argument('--plain', action='store_true'); w.add_argument('--tag', default='')
    k = q.add_parser('cam'); k.add_argument('slug'); k.add_argument('photos'); b = q.add_parser('beside'); b.add_argument('slug'); b.add_argument('photo'); b.add_argument('render')
    for z in (l, w, k, b): z.add_argument('--rot', type=float, default=None, help='rotation, if the building file sets its own')
    v = [x if not (x[:1] == '-' and x[1:2].isdigit()) else ' ' + x for x in sys.argv[1:]]; a = a.parse_args(v); os.makedirs(f'{CACHE}/{a.slug}', exist_ok=True)
    if a.cmd == 'wall': return wall(a)
    c = cams(); s = Site(a.slug, a.rot)
    if a.cmd == 'list':
        m = json.load(open(f'{ROOT}/data/refs/{a.slug}/measure.json')); F = np.array(m['footprint'][0]); g = np.linspace(0, 1, 6); L = []; E = np.concatenate([F + (np.roll(F, -1, 0) - F) * t for t in g]); W = np.concatenate([np.c_[E, np.full(len(E), m['origin'][2] + h)] for h in (2, 6, 12)])
        for f in sorted({int(os.path.basename(x).rsplit('_', 1)[1][:4]) for x in glob.glob(f'{REF}/*/*.jpg')}):
            p = Photo(f, c); x, z = p.px(W); ok = (z > 2) & (x[:, 0] > 0) & (x[:, 0] < p.w) & (x[:, 1] > 0) & (x[:, 1] < p.h)
            if ok.mean() > .05: L.append((ok.mean() * p.f / np.median(z[ok]), f, p, ok.mean(), np.median(z[ok])))
        for q_, f, p, r, z in sorted(L, key=lambda t: -t[0]): print(f"{f:04d} {'refined' if p.fine else '2011   '} {p.w}x{p.h}  f {p.f:.0f}  sees {r:.0%}  {z:.0f} m away, {p.f / z:.0f} px/m  camera local {np.round(s.local(p.C), 1).tolist()}")
        return
    for num in (a.photos if a.cmd == 'cam' else a.photo).split(','):
        p = Photo(num, c); e, t, fv = view(p, s); at = ','.join(f'{x:.2f}' for x in (*e, *t, fv)); o = level(p, int(round(1000 * p.w / p.h)) if p.w > p.h else 1000, 1000 if p.w > p.h else int(round(1000 * p.h / p.w)))
        if a.cmd == 'cam': f = f'{CACHE}/{a.slug}/level_{num}.jpg'; cv2.imwrite(f, o, [1, 92]); print(f'--at {at}   ({f}, {o.shape[1]}x{o.shape[0]})')
        else:
            r = cv2.imread(a.render if os.path.exists(a.render) else os.path.expanduser(f'~/scratch/hero/{a.slug}/{a.render}')); H, W = r.shape[:2]; o = level(p, W, H, fv); b_ = np.full((H, 12, 3), 255, np.uint8); f = f'{CACHE}/{a.slug}/beside_{num}.jpg'; cv2.imwrite(f, np.hstack([r, b_, o]) if W < H * 1.2 else np.vstack([r, np.full((12, W, 3), 255, np.uint8), o]), [1, 90]); print(f)


if __name__ == '__main__': main()
