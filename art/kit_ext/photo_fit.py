"""Measure a building from ordinary photographs, and put a render beside the real thing. Runs on a build machine:

  tools/on2 tools/forge run '$GEO art/kit_ext/photo_fit.py plan sage-hall -36 -36 36 36 --ppm 20 --what lidar,2007,2012,2018,2023'
        lidar heights and the flights in the building's own metres, with a grid
  ... photo_fit.py turn sage-hall -36 -30 34 30 --zmin 2 --zmax 11      the true rotation, from the lidar points on the walls
  ... photo_fit.py fit sage-hall            solve every camera in art/kit_ext/fits/<slug>.txt together, print what does not agree and the solved heights
  ... photo_fit.py wall sage-hall 09 x0,y0,x1,y1 z0 z1 --ppm 40       one wall made straight, with a metre grid (left end first, seen from outside)
  ... photo_fit.py lidar sage-hall 09       lidar drawn over the photograph, to see that the camera is right
  ... photo_fit.py beside sage-hall 09      draw the last built model (tools/hero) from the photographer's eye, beside the photograph

The .txt file (pixels of data/refs/<slug>/photos/NN_*.jpg, metres in the building's own frame, z above the datum):
  var XW = -33.1 ~.2           a shared unknown with its first guess and how sure we are of it, in metres
  pt  nw.eave = XW 27.4~.3 12? a point: names, numbers (sure to .12 m), number~sigma, or number? for a wild guess
  photo 09 shift               shift: the picture was straightened or cropped, so its centre is free (shift=900: very free); stretch: one side was scaled;
                               known: the lens is the darkroom's (q pictures), only the place and direction are solved; dist: lens bends lines; f=1100: focal length known; s=3: pixels are rough. barnes-hall:06 is a photograph of another folder
  nw.eave 612 430              where that point is in the photograph
Photographs q0988, q2994 ... are the Arts Quad pictures in data/refs/_quad, whose cameras the darkroom has solved already.
Photographs are for measuring only: nothing made here may ship. Pictures land in ~/scratch/photo/<slug>/."""
import argparse, glob, json, math, os, re, subprocess, sys
[os.environ.setdefault(k, '4') for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS')]
import cv2
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.expanduser('~/scratch/photo')


class Site:
    def __init__(s, slug):
        m = s.m = json.load(open(f'{ROOT}/data/refs/{slug}/measure.json')); s.slug = slug; s.o = np.array(m['origin'], float); fr = f'{ROOT}/art/kit_ext/fits/frames.json'; r = (json.load(open(fr)) if os.path.exists(fr) else {}).get(slug, m['rotation'])   # frames.json must equal INFO['rotation'] of the building file
        r = s.rot = math.radians((r + 45) % 90 - 45); s.A = np.array([[math.cos(r), math.sin(r), 0], [-math.sin(r), math.cos(r), 0], [0, 0, 1]]); s.out = f'{OUT}/{slug}'; os.makedirs(s.out, exist_ok=True)
    def world(s, P): return np.asarray(P, float) @ s.A + s.o
    def local(s, P): return (np.asarray(P, float) - s.o) @ s.A.T
    def lidar(s, half=75):
        f = os.path.expanduser(f'~/scratch/hero/_lidar/{s.slug}_{s.o[0]:.0f}_{s.o[1]:.0f}.npy')
        if os.path.exists(f): L = np.load(f)
        else: sys.path.insert(0, f'{ROOT}/art'); from kit.check import points; L = points(s.slug, s.o)
        return np.c_[s.local(L[:, :3]), L[:, 3]]
    def photo(s, n):
        d, k = n.split(':') if ':' in n else (s.slug, n); g = sorted(glob.glob(f'{ROOT}/data/refs/_quad/*/*_{n[1:]}.jpg')) if n[0] == 'q' else sorted(glob.glob(f'{ROOT}/data/refs/{d}/photos/{k}_*.jpg'))
        if not g: sys.exit(f'no photograph {n}')
        return cv2.imread(g[0])


# ------------------------------------------------------------------ camera: q = [rx, ry, rz, Cx, Cy, Cz, log f, k1, cx, cy, log(height / width of a pixel), k2]
def project(q, P, w, h):
    R = cv2.Rodrigues(np.asarray(q[:3], float))[0]; X = (P - q[3:6]) @ R.T; z = X[:, 2]; zz = np.where(abs(z) < 1e-6, 1e-6, z); u = X[:, :2] / zz[:, None]; r2 = (u ** 2).sum(1); f = math.exp(q[6]); u = u * (f * (1 + q[7] * r2 + (q[11] if len(q) > 11 else 0) * r2 * r2))[:, None] * [1, math.exp(q[10])]; return np.c_[w / 2 + q[8] + u[:, 0], h / 2 + q[9] + u[:, 1]], z


def rays(q, x, y, w, h):
    """Pixels -> unit directions in local axes."""
    f = math.exp(q[6]); u = np.stack([(x - w / 2 - q[8]) / f, (y - h / 2 - q[9]) / f / math.exp(q[10])], -1); v = u.copy()
    for _ in range(8): r2 = (v ** 2).sum(-1, keepdims=True); v = u / (1 + q[7] * r2 + (q[11] if len(q) > 11 else 0) * r2 * r2)
    R = cv2.Rodrigues(np.asarray(q[:3], float))[0]; d = np.concatenate([v, np.ones(v.shape[:-1] + (1,))], -1) @ R; return d / np.linalg.norm(d, axis=-1, keepdims=True)


def read(slug):
    V, S, N, pts, cams = [], [], {}, {}, {}; cur = None
    def term(t, name):
        if re.fullmatch(r'-?[A-Za-z_][\w.]*', t): return N[t]
        m = re.fullmatch(r'(-?[\d.]+)(\?|~([\d.]+))?', t)
        if not m: sys.exit(f'cannot read "{t}" in {name}')
        V.append(float(m[1])); S.append(6. if m[2] == '?' else float(m[3]) if m[3] else .12); return len(V) - 1
    for ln in open(f'{ROOT}/art/kit_ext/fits/{slug}.txt'):
        ln = ln.split('#')[0].strip()
        if not ln: continue
        w = ln.split()
        if w[0] == 'var': t = ''.join(w[3:]); m = re.fullmatch(r'(-?[\d.]+)(\?|~([\d.]+))?', t); V.append(float(m[1])); S.append(6. if m[2] == '?' else float(m[3]) if m[3] else .12); N[w[1]] = len(V) - 1
        elif w[0] == 'pt': pts[w[1]] = [term(t, w[1]) for t in w[3:6]]
        elif w[0] == 'photo': cur = w[1]; cams[cur] = dict(obs=[], shift=any(t.startswith('shift') for t in w), dist='dist' in w, stretch='stretch' in w, known='known' in w, ss=next((float(t[6:]) for t in w if t.startswith('shift=')), 400.), f=next((float(t[2:]) for t in w if t.startswith('f=')), None), sig=next((float(t[2:]) for t in w if t.startswith('s=')), 1.5))
        else:
            if w[0] not in pts: sys.exit(f'point {w[0]} is not defined');
            cams[cur]['obs'].append((w[0], float(w[1]), float(w[2])))
    return np.array(V), np.array(S), N, pts, cams


def fit(s, quiet=False):
    from scipy.optimize import least_squares
    V, S, N, pts, cams = read(s.slug); Q = {}
    qc = QuadCams(s, {}, {})
    for n, c in cams.items():
        im = s.photo(n); h, w = im.shape[:2]; c['wh'] = (w, h)
        if c['known']: Q[n] = qc[n].copy(); continue
        P = np.array([[V[i] for i in pts[k]] for k, _, _ in c['obs']]); U = np.array([o[1:] for o in c['obs']], float); best = None
        for f in ([c['f']] if c['f'] else np.geomspace(.55, 5, 26) * max(w, h)):
            K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1.]])
            for m in (cv2.SOLVEPNP_SQPNP, cv2.SOLVEPNP_EPNP):
                try: ok, r, t = cv2.solvePnP(P, U, K, None, flags=m)
                except cv2.error: continue
                if not ok: continue
                R = cv2.Rodrigues(r)[0]; C = (-R.T @ t).ravel(); q = np.r_[r.ravel(), C, math.log(f), 0, 0, 0, 0, 0]; x, z = project(q, P, w, h)
                if (z < .5).any(): continue
                e = np.median(np.linalg.norm(x - U, axis=1))
                if best is None or e < best[0]: best = (e, q)
        if best is None: sys.exit(f'photo {n}: no camera found, check the points')
        Q[n] = best[1]
    names = list(cams); nV = len(V); free = [np.array(([1] * 6 + [0] * 6) if c['known'] else [1] * 7 + [c['dist'] or 0, c['shift'], c['shift'], c['stretch'], 0], bool) for c in cams.values()]; x0 = np.concatenate([V] + [Q[n][fr] for n, fr in zip(names, free)])
    scale = np.concatenate([np.maximum(S, .1)] + [np.array([.02] * 3 + [2] * 3 + [.1] + [.1, 100, 100, .05, .1])[fr] for fr in free])
    def unpack(x):
        C = {}; i = nV
        for n, fr in zip(names, free): q = Q[n].copy(); k = fr.sum(); q[fr] = x[i:i + k]; i += k; C[n] = q
        return x[:nV], C
    def res(x):
        v, C = unpack(x); r = [(v - V) / S]
        for n in names: c = cams[n]; P = np.array([[v[i] for i in pts[k]] for k, _, _ in c['obs']]); U = np.array([o[1:] for o in c['obs']], float); p, z = project(C[n], P, *c['wh']); r.append(((p - U) / c['sig']).ravel()); r.append([0.] * 4 if c['known'] else [C[n][7] / .06, C[n][8] / c['ss'], C[n][9] / c['ss'], C[n][10] / .15])
        return np.concatenate(r)
    z = least_squares(res, x0, x_scale=scale, loss='soft_l1', f_scale=2.0, max_nfev=400); v, C = unpack(z.x); inv = {i: k for k, i in N.items()}
    if not quiet:
        for n in names:
            c = cams[n]; P = np.array([[v[i] for i in pts[k]] for k, _, _ in c['obs']]); U = np.array([o[1:] for o in c['obs']], float); p, d = project(C[n], P, *c['wh']); e = np.linalg.norm(p - U, axis=1); f = math.exp(C[n][6]); print(f"photo {n}: median {np.median(e):.1f} px, worst {e.max():.1f}; focal {f:.0f} px; eye {np.round(C[n][3:6], 1).tolist()}; k1 {C[n][7]:.3f} shift {np.round(C[n][8:10], 0).tolist()} stretch {math.exp(C[n][10]):.3f}; about {f / np.median(d):.0f} px/m")
            for (k, a, b), q, t in sorted(zip(c['obs'], e, p - U), key=lambda o: -o[1])[:6]:
                if q > 3: print(f'     {k:18s} off by {t[0]:+.1f} {t[1]:+.1f} px')
        print('named:', {k: round(float(v[i]), 2) for k, i in N.items()})
        for k, ix in pts.items():
            if any(S[i] > .5 for i in ix): print(f'  {k:20s}', np.round(v[ix], 2).tolist())
        far = [(inv.get(i) or next((k for k, ix in pts.items() if i in ix), '?'), round(float(V[i]), 2), round(float(v[i]), 2)) for i in np.argsort(-abs(v - V) / S)[:12] if abs(v[i] - V[i]) > 1.2 * S[i]]
        if far: print('moved furthest from what was given:', far)
    import hashlib
    json.dump(dict(of=hashlib.md5(open(f'{ROOT}/art/kit_ext/fits/{s.slug}.txt', 'rb').read()).hexdigest(), cams={n: C[n].tolist() for n in names}, wh={n: cams[n]['wh'] for n in names}), open(f'{s.out}/fit.json', 'w')); return C, {n: cams[n]['wh'] for n in names}


class QuadCams(dict):
    """Cameras of the Arts Quad photographs, solved by the darkroom: 'q2994' is picture 2994."""
    def __init__(s, site, C, wh): super().__init__(C); s.site, s.wh = site, wh; s.z = None
    def __missing__(s, n):
        if n[0] != 'q': sys.exit(f'no camera for photograph {n}')
        if s.z is None: s.z = np.load(f'{OUT}/sfm_cams.npz', allow_pickle=True); s.ix = {str(v)[:4]: i for i, v in enumerate(s.z['name'])}
        i = s.ix[n[1:]]; h, w = s.site.photo(n).shape[:2]; K = s.z['K'][i]; k = w / s.z['wh'][i][0]; R = s.z['R'][i]; C = -R.T @ s.z['t'][i]; q = np.r_[cv2.Rodrigues(R @ s.site.A.T)[0].ravel(), s.site.local(C), math.log(K[0] * k), K[3], K[1] * k - w / 2, K[2] * k - h / 2, 0, K[4]]; s[n] = q; s.wh[n] = (w, h); return q


def cams(s):
    C, wh = cams_(s); return QuadCams(s, C, dict(wh)), wh if False else _Wh(s, C, wh)


class _Wh(dict):
    def __init__(s, site, C, wh): super().__init__(wh); s.site = site
    def __missing__(s, n): h, w = s.site.photo(n).shape[:2]; s[n] = (w, h); return (w, h)


def cams_(s):
    f = f'{s.out}/fit.json'; t = f'{ROOT}/art/kit_ext/fits/{s.slug}.txt'
    if not os.path.exists(t): return {}, {}
    import hashlib
    if not os.path.exists(f) or json.load(open(f)).get('of') != hashlib.md5(open(t, 'rb').read()).hexdigest(): return fit(s, True)
    d = json.load(open(f)); return {k: np.array(v) for k, v in d['cams'].items()}, d['wh']


# ------------------------------------------------------------------ pictures
def dots(o, x, y, c, r=1):
    H, W = o.shape[:2]; x, y = np.asarray(x).astype(int), np.asarray(y).astype(int)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy > r * r + .5: continue
            k = (x + dx >= 0) & (x + dx < W) & (y + dy >= 0) & (y + dy < H); o[y[k] + dy, x[k] + dx] = c[k]


def grid(o, x0, x1, y0, y1, ppm, step=1, big=5, dim=1):
    H, W = o.shape[:2]
    for a, b, ax in ((x0, x1, 0), (y0, y1, 1)):
        for k in np.arange(math.ceil(a / step) * step, b + 1e-6, step):
            m = abs(k / big - round(k / big)) < 1e-6; col = tuple(int(v * dim) for v in ((0, 215, 255) if m else (150, 170, 90))); i = int((k - a) * ppm) if ax == 0 else int((b - k) * ppm)
            if ax == 0: cv2.line(o, (i, 0), (i, H), col, 1); (m or ppm > 30) and cv2.putText(o, f'{k:g}', (i + 2, 13), 0, .42, (0, 0, 255), 1, cv2.LINE_AA)
            else: cv2.line(o, (0, i), (W, i), col, 1); (m or ppm > 30) and cv2.putText(o, f'{k:g}', (2, i - 3), 0, .42, (0, 0, 255), 1, cv2.LINE_AA)
    return o


def wall(a, s):
    C, wh = cams(s); x0, y0, x1, y1 = [float(v) for v in a.ends.split(',')]; L = math.hypot(x1 - x0, y1 - y0); W, H = int(L * a.ppm), int((a.z1 - a.z0) * a.ppm); d = np.array([(x1 - x0) / L, (y1 - y0) / L]); n = np.array([d[1], -d[0]]); u, v = np.meshgrid((np.arange(W) + .5) / a.ppm, a.z1 - (np.arange(H) + .5) / a.ppm); P = np.stack([x0 + d[0] * u + n[0] * a.out, y0 + d[1] * u + n[1] * a.out, v], -1).reshape(-1, 3)
    for k in a.photo.split(','):
        im = s.photo(k); w, h = wh[k]; p, z = project(C[k], P, w, h); m = p.reshape(H, W, 2).astype('f4') - .5; o = cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_LANCZOS4, borderValue=(60, 60, 60)); o[z.reshape(H, W) < .5] = 60
        if not a.plain: grid(o, 0 if a.zero is None else a.zero, L + (a.zero or 0), a.z0, a.z1, a.ppm)
        f = f"{s.out}/wall_{a.tag}{k.replace(':', '_')}.jpg"; cv2.imwrite(f, o, [1, 93]); print(f, W, 'x', H)


def lidar_over(a, s):
    C, wh = cams(s); L = s.lidar()
    for k in a.photo.split(','):
        im = s.photo(k); q = C[k]; w, h = wh[k]; p, z = project(q, L[:, :3], w, h); ok = (z > 1) & (p[:, 0] > 0) & (p[:, 0] < w) & (p[:, 1] > 0) & (p[:, 1] < h) & (L[:, 2] > a.min); o = np.argsort(-z[ok]); c = cv2.applyColorMap(np.clip((z[ok][o] - np.percentile(z[ok], 2)) / np.ptp(np.percentile(z[ok], [2, 98])) * 255, 0, 255).astype('u1'), cv2.COLORMAP_TURBO).reshape(-1, 3); im = (im * .75).astype('u1')
        dots(im, p[ok][o][:, 0], p[ok][o][:, 1], c, 1)
        f = f"{s.out}/lidar_{k.replace(':', '_')}.jpg"; cv2.imwrite(f, im, [1, 92]); print(f)


def level(q, im, W, H, fov=None):
    """Zero-roll camera with a true centre at the photographer's eye: position, target, vertical field of view, and the photograph as that camera sees it."""
    h, w = im.shape[:2]; d = rays(q, np.array([w / 2.]), np.array([h / 2.]), w, h)[0]; e = rays(q, np.array([0, w, 0, w, w / 2, w / 2], float), np.array([0, 0, h, h, 0, h], float), w, h); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); up = np.cross(r, d); X = np.c_[e @ r, e @ up] / (e @ d)[:, None]
    if fov is None: ty, tx = abs(X[:, 1]).max(), abs(X[:, 0]).max(); fov = 2 * math.degrees(math.atan(max(ty, tx * H / W)))
    f = H / 2 / math.tan(math.radians(fov) / 2); x, y = np.meshgrid((np.arange(W) + .5 - W / 2) / f, (H / 2 - np.arange(H) - .5) / f); D = d + x[..., None] * r + y[..., None] * up; p, z = project(q, q[3:6] + D.reshape(-1, 3) * 10, w, h); m = p.reshape(H, W, 2).astype('f4') - .5
    return q[3:6], q[3:6] + d * 40, fov, cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_LANCZOS4, borderValue=(120, 120, 120))


def beside(a, s):
    C, wh = cams(s); q = C[a.photo]; im = s.photo(a.photo); w, h = wh[a.photo]; H = a.height; W = int(round(H * w / h / 2) * 2)
    if a.crop:   # part of the photograph, in its own pixels
        x, y, cw, ch = [float(v) for v in a.crop.split(',')]; c = q.copy(); c[8] -= x + cw / 2 - w / 2; c[9] -= y + ch / 2 - h / 2; im = im[int(y):int(y + ch), int(x):int(x + cw)]; q = c; W = int(round(H * im.shape[1] / im.shape[0] / 2) * 2)
    e, t, fov, lv = level(q, im, W, H); J = json.load(open(os.path.expanduser(f'~/scratch/hero/{s.slug}/job.json'))); A3 = s.A[:2, :2]; R = lambda v: [*(np.array(v[:2]) @ A3), float(v[2])]; tag = a.tag or a.photo.replace(':', '_')
    J['views'] = [dict(name='b', pos=[float(v) for v in R(e)], look=[float(v) for v in R(t)], fov=fov, size=[W, H], out=f'{s.out}/render_{tag}.jpg')]; J['spp'] = a.spp
    if a.sun: J['sun'] = [float(v) for v in a.sun.split(',')]
    json.dump(J, open(f'{s.out}/job_{tag}.json', 'w')); r = subprocess.run(['blender', '-b', '--factory-startup', '-P', f'{ROOT}/art/kit/render.py', '--', f'{s.out}/job_{tag}.json'], capture_output=True, text=True); b = cv2.imread(f'{s.out}/render_{tag}.jpg')
    if b is None: sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
    g = np.full((H, 10, 3), 255, 'u1'); cv2.imwrite(f'{s.out}/beside_{tag}.jpg', np.hstack([b, g, lv]) if W < H * 1.5 else np.vstack([b, np.full((10, W, 3), 255, 'u1'), lv]), [1, 91]); m = (b * .5 + lv * .5).astype('u1'); cv2.imwrite(f'{s.out}/mix_{tag}.jpg', m, [1, 91])
    print(f'{s.out}/beside_{tag}.jpg  (and mix_{tag}.jpg)   --at ' + ','.join(f'{v:.2f}' for v in (*e, *t, fov)))


def plan(a, s):
    import rasterio
    from rasterio.windows import from_bounds
    x0, y0, x1, y1, ppm = a.x0, a.y0, a.x1, a.y1, a.ppm; W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm); u, v = np.meshgrid(x0 + (np.arange(W) + .5) / ppm, y1 - (np.arange(H) + .5) / ppm); Q = s.world(np.stack([u, v, 0 * u], -1)); X, Y = Q[..., 0], Q[..., 1]; T = []
    for k in a.what.split(','):
        if k == 'lidar':
            L = s.lidar(); L = L[(L[:, 0] > x0) & (L[:, 0] < x1) & (L[:, 1] > y0) & (L[:, 1] < y1) & (L[:, 2] > a.zmin) & (L[:, 2] < a.zmax)]; o = np.full((H, W, 3), 25, 'u1'); L = L[np.argsort(L[:, 2])]; lo, hi = (a.zmin, a.zmax) if a.zmax < 90 else np.percentile(L[:, 2], [1, 99.5]); c = cv2.applyColorMap(np.clip((L[:, 2] - lo) / (hi - lo) * 255, 0, 255).astype('u1'), cv2.COLORMAP_TURBO).reshape(-1, 3)
            grid(o, x0, x1, y0, y1, ppm, dim=.4)
            dots(o, (L[:, 0] - x0) * ppm, (y1 - L[:, 1]) * ppm, c, max(2, int(ppm / 14)))
            if a.numbers:
                for q, cc in zip(L, c): cv2.putText(o, f'{q[2]:.1f}', (int((q[0] - x0) * ppm) + 3, int((y1 - q[1]) * ppm) + 3), 0, .3, cc.tolist(), 1, cv2.LINE_AA)
            cv2.putText(o, f'{lo:.1f} .. {hi:.1f} m', (W - 200, H - 10), 0, .55, (255, 255, 255), 1, cv2.LINE_AA)
        else:
            with rasterio.open(os.path.expanduser(f'~/data/ortho/{k}.tif')) as d:
                w = from_bounds(X.min() - 2, Y.min() - 2, X.max() + 2, Y.max() + 2, d.transform).round_offsets().round_lengths(); b = d.read((1, 2, 3), window=w).transpose(1, 2, 0)[..., ::-1]; cc, rr = ~d.transform * (X, Y); o = cv2.remap(b, (cc - w.col_off - .5).astype('f4'), (rr - w.row_off - .5).astype('f4'), cv2.INTER_CUBIC).copy()
            if a.gain != 1: o = np.clip(o.astype(float) * a.gain, 0, 255).astype('u1')
            grid(o, x0, x1, y0, y1, ppm, step=5 if a.light else 1) if not a.plain else None; cv2.putText(o, k, (W - 90, H - 10), 0, .6, (0, 0, 255), 2, cv2.LINE_AA)
        f = f'{s.out}/plan_{a.tag}{k}.jpg'; cv2.imwrite(f, o, [1, 92]); print(f, W, 'x', H)


def turn(a, s):
    """True rotation: the angle at which the lidar points on the walls line up best. Uses points well above the ground and below the roofs."""
    L = s.lidar(60); k = (L[:, 2] > a.zmin) & (L[:, 2] < a.zmax) & (L[:, 0] > a.x0) & (L[:, 0] < a.x1) & (L[:, 1] > a.y0) & (L[:, 1] < a.y1); P = L[k, :2]; best = []
    for d in np.arange(-6, 6.01, .1):
        t = math.radians(d); q = P @ np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); best.append((sum((np.histogram(q[:, i], np.arange(-60, 60, .1))[0].astype(float) ** 2).sum() for i in (0, 1)), d))
    b = max(best); i = [v for _, v in best].index(b[1]); w = best[max(0, i - 3):i + 4]; c = np.polyfit([v for _, v in w], [e for e, _ in w], 2); print(f'{s.slug}: rotation used {math.degrees(s.rot):.2f}, best {math.degrees(s.rot) + (-c[1] / 2 / c[0] if c[0] < 0 else b[1]):.2f} ({len(P)} points)')


def slice_(a, s):
    """Lidar seen along one axis: points in a band, drawn as height over x or y."""
    L = s.lidar(); k = (L[:, 0] > a.x0) & (L[:, 0] < a.x1) & (L[:, 1] > a.y0) & (L[:, 1] < a.y1) & (L[:, 2] > a.zmin) & (L[:, 2] < a.zmax); L = L[k]; ax = 0 if a.along == 'x' else 1; lo, hi = (a.x0, a.x1) if ax == 0 else (a.y0, a.y1); z0, z1 = max(a.zmin, L[:, 2].min() - .5), L[:, 2].max() + .5; ppm = a.ppm; o = np.full((int((z1 - z0) * ppm), int((hi - lo) * ppm), 3), 25, 'u1'); grid(o, lo, hi, z0, z1, ppm, dim=.4); d = L[:, 1 - ax]; c = cv2.applyColorMap(np.clip((d - d.min()) / max(1e-6, np.ptp(d)) * 255, 0, 255).astype('u1'), cv2.COLORMAP_TURBO).reshape(-1, 3)
    dots(o, (L[:, ax] - lo) * ppm, (z1 - L[:, 2]) * ppm, c, 1)
    f = f'{s.out}/slice_{a.tag}.jpg'; cv2.imwrite(f, o, [1, 92]); print(f, o.shape[1], 'x', o.shape[0], 'colour: blue', round(float(d.min()), 1), 'red', round(float(d.max()), 1))


def main():
    p = argparse.ArgumentParser(); q = p.add_subparsers(dest='cmd', required=True); N = lambda x: [' ' + v if v[:1] == '-' and (v[1:2].isdigit() or v[1:2] == '.') else v for v in x]
    f = q.add_parser('fit'); f.add_argument('slug')
    w = q.add_parser('wall'); w.add_argument('slug'); w.add_argument('photo'); w.add_argument('ends'); w.add_argument('z0', type=float); w.add_argument('z1', type=float); w.add_argument('--ppm', type=float, default=40); w.add_argument('--out', type=float, default=0); w.add_argument('--plain', action='store_true'); w.add_argument('--tag', default=''); w.add_argument('--zero', type=float, help='label of the left end')
    l = q.add_parser('lidar'); l.add_argument('slug'); l.add_argument('photo'); l.add_argument('--min', type=float, default=1.5)
    b = q.add_parser('beside'); b.add_argument('slug'); b.add_argument('photo'); b.add_argument('--height', type=int, default=1100); b.add_argument('--crop'); b.add_argument('--spp', type=int, default=48); b.add_argument('--tag'); b.add_argument('--sun')
    for n in ('plan', 'slice', 'turn'):
        g = q.add_parser(n); g.add_argument('slug'); [g.add_argument(k, type=float) for k in ('x0', 'y0', 'x1', 'y1')]; g.add_argument('--ppm', type=float, default=20); g.add_argument('--tag', default=''); g.add_argument('--zmin', type=float, default=-9); g.add_argument('--zmax', type=float, default=99); g.add_argument('--what', default='lidar,2007,2012,2018,2023'); g.add_argument('--gain', type=float, default=1); g.add_argument('--light', action='store_true'); g.add_argument('--plain', action='store_true'); g.add_argument('--along', default='x'); g.add_argument('--numbers', action='store_true')
    a = p.parse_args(N(sys.argv[1:])); s = Site(a.slug); dict(fit=lambda a, s: fit(s), wall=wall, lidar=lidar_over, beside=beside, plan=plan, slice=slice_, turn=turn)[a.cmd](a, s)


if __name__ == '__main__': main()
