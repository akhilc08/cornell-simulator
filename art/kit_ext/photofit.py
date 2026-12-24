"""Measure a building from any photograph, and render from the photographer's eye. Runs on the build machine:

  tools/on2 tools/forge run '$GEO art/kit_ext/photofit.py <command> ...'
    ortho <slug> x0,y0,x1,y1 [--years 2007,2012] [--ppm 24]      aerials turned into the building's own metres, with a metre grid
    side  <slug> S|E|N|W lo,hi [--u a,b] [--z a,b]                lidar seen from one side, only points between two depths (local y or x)
    plan  <slug> z0,z1 [--box x0,y0,x1,y1]                       lidar seen from above between two heights
    probe <slug> x0,y0,x1,y1,z0,z1 ...                           extent and height of the lidar points in a box, as numbers
    line  <slug> x0,y0,x1,y1,z0,z1 ...                           fit a wall line: is the rotation right?
    fit   <slug> <photo number>                                  solve the camera from the pairs in art/heroes/_photo/<slug>.json
    px    <slug> <photo number> x,y,z ...                        where local points land in the photograph
    ray   <slug> <photo number> px,py,x=7.2 ...                  where a pixel lies on the plane x= (or y=, z=)
    wall  <slug> <photo number> x0,y0,x1,y1 z0 z1 [--ppm 40]     one wall made straight (left end first, seen from outside)
    show  <slug> <photo number>[,..]                             render the built model from that eye, beside the photograph

pairs file: {"01": {"file": "01_....jpg", "pairs": [[px, py, x, y, z], ...], "shift": true}}, pixels of the published picture, local metres.
shift: the picture was straightened (verticals parallel), so the horizon may lie off centre. The photographs are for measuring only."""
import argparse, glob, json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(HERE); ROOT = os.path.dirname(ART); sys.path.insert(0, ART)
OUT = os.path.expanduser('~/scratch/photofit'); PAIRS = f'{ART}/heroes/_photo'


class Site:
    def __init__(s, slug):
        s.slug = slug; s.m = json.load(open(f'{ROOT}/data/refs/{slug}/measure.json')); h = f'{ART}/heroes/{slug}.py'; I = {}
        if os.path.exists(h):   # the building file may set its own origin or rotation
            import ast
            for n in ast.parse(open(h).read()).body:
                if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'INFO': I = {k.arg: ast.literal_eval(k.value) for k in n.value.keywords if k.arg in ('origin', 'rotation')}
        s.o = np.array(I.get('origin', s.m['origin']), float); r = float(I.get('rotation', s.m['rotation']))
        s.rot = (r + 45) % 90 - 45; a = math.radians(s.rot); s.c, s.k = math.cos(a), math.sin(a)
    def local(s, P):
        P = np.asarray(P, float); q = P[..., :2] - s.o[:2]; a = np.stack([q[..., 0] * s.c + q[..., 1] * s.k, -q[..., 0] * s.k + q[..., 1] * s.c], -1)
        return np.concatenate([a, P[..., 2:3] - s.o[2]], -1) if P.shape[-1] > 2 else a
    def world(s, P):
        P = np.asarray(P, float); a = np.stack([P[..., 0] * s.c - P[..., 1] * s.k, P[..., 0] * s.k + P[..., 1] * s.c], -1) + s.o[:2]
        return np.concatenate([a, P[..., 2:3] + s.o[2]], -1) if P.shape[-1] > 2 else a
    def points(s, half=95):
        from kit.check import points
        P = points(s.slug, s.o, half); return s.local(P[:, :3]), P[:, 3]
    def out(s, name): os.makedirs(f'{OUT}/{s.slug}', exist_ok=True); return f'{OUT}/{s.slug}/{name}'


def nums(t): return [float(v) for v in t.split(',')]


def ortho(a):
    import cv2, rasterio
    from rasterio.windows import from_bounds
    s = Site(a.slug); x0, y0, x1, y1 = nums(a.box); ppm = a.ppm; W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm); u, v = np.meshgrid(x0 + (np.arange(W) + .5) / ppm, y1 - (np.arange(H) + .5) / ppm); w = s.world(np.stack([u, v], -1))
    for yr in a.years.split(','):
        with rasterio.open(os.path.expanduser(f'~/data/ortho/{yr}.tif')) as r:
            b = (w[..., 0].min() - 3, w[..., 1].min() - 3, w[..., 0].max() + 3, w[..., 1].max() + 3); win = from_bounds(*b, r.transform).round_offsets().round_lengths(); im = np.moveaxis(r.read([1, 2, 3], window=win), 0, -1); t = r.window_transform(win)
        mx = ((w[..., 0] - t.c) / t.a - .5).astype('f4'); my = ((t.f - w[..., 1]) / t.a - .5).astype('f4'); o = cv2.remap(im, mx, my, cv2.INTER_LANCZOS4)[..., ::-1].copy()
        if a.gain != 1: o = np.clip(o.astype(float) ** (1 / a.gain) * 255 ** (1 - 1 / a.gain), 0, 255).astype(np.uint8)
        grid(o, x0, y1, ppm, a.step, a.plain); f = s.out(f'ortho_{yr}{a.tag}.jpg'); cv2.imwrite(f, o, [1, 90]); print(f, o.shape)


def grid(o, u0, v1, ppm, step, plain=False):
    import cv2
    if plain: return
    H, W = o.shape[:2]; k = math.ceil(u0 / step) * step
    while (k - u0) * ppm < W:
        x = int((k - u0) * ppm); big = abs(k / (step * 5) - round(k / (step * 5))) < 1e-6; cv2.line(o, (x, 0), (x, H), (0, 220, 255) if big else (150, 190, 60), 1); big and cv2.putText(o, f'{k:g}', (x + 2, 13), 0, .45, (0, 0, 255), 1, cv2.LINE_AA); k += step
    k = math.ceil((v1 - H / ppm) / step) * step
    while k < v1:
        y = int((v1 - k) * ppm); big = abs(k / (step * 5) - round(k / (step * 5))) < 1e-6; cv2.line(o, (0, y), (W, y), (0, 220, 255) if big else (150, 190, 60), 1); big and cv2.putText(o, f'{k:g}', (2, y - 3), 0, .45, (0, 0, 255), 1, cv2.LINE_AA); k += step


def scatter(a, P, u, v, c, name, title, lim):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    w, h = lim[1] - lim[0], lim[3] - lim[2]; k = min(a.width / 100, 19); fig, ax = plt.subplots(figsize=(k, max(3, k * h / w + .6)), dpi=100); q = ax.scatter(u, v, c=c, s=a.dot, cmap='turbo', lw=0); ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3]); ax.set_aspect('equal'); st = 1 if w < 45 else 2 if w < 80 else 5; ax.set_xticks(np.arange(math.ceil(lim[0] / st) * st, lim[1] + .01, st)); ax.set_yticks(np.arange(math.ceil(lim[2]), lim[3] + .01, 1 if h < 45 else 5)); ax.tick_params(labelsize=7); ax.grid(alpha=.45, lw=.5); ax.set_title(title, fontsize=9); plt.colorbar(q, ax=ax, fraction=.02, pad=.01); fig.tight_layout(); fig.savefig(name, pil_kwargs=dict(quality=90)); print(name)


def side(a):
    s = Site(a.slug); P, c = s.points(); lo, hi = nums(a.depth); ax = {'S': (0, 1, 1), 'N': (0, 1, -1), 'E': (1, 0, 1), 'W': (1, 0, -1)}[a.dir]; d = P[:, ax[1]]; k = (d > lo) & (d < hi); u = P[k, ax[0]] * ax[2]; v = P[k, 2]; U = nums(a.u) if a.u else (u.min(), u.max()); U = U if ax[2] > 0 or not a.u else (-U[1], -U[0]); Z = nums(a.z) if a.z else (v.min() - .5, v.max() + .5); m = (u > U[0]) & (u < U[1]) & (v > Z[0]) & (v < Z[1])
    scatter(a, P, u[m], v[m], d[k][m], s.out(f'side_{a.dir}{a.tag}.jpg'), f'{a.slug} from {a.dir}: across = {"-" if ax[2] < 0 else ""}{"xy"[ax[0]]}, up = z, colour = {"xy"[ax[1]]}', (*U, *Z))


def plan(a):
    s = Site(a.slug); P, c = s.points(); lo, hi = nums(a.heights); k = (P[:, 2] > lo) & (P[:, 2] < hi); B = nums(a.box) if a.box else (P[k, 0].min(), P[k, 1].min(), P[k, 0].max(), P[k, 1].max()); k &= (P[:, 0] > B[0]) & (P[:, 0] < B[2]) & (P[:, 1] > B[1]) & (P[:, 1] < B[3]); scatter(a, P, P[k, 0], P[k, 1], P[k, 2], s.out(f'plan{a.tag}.jpg'), f'{a.slug} from above, z {lo} to {hi}', (B[0], B[2], B[1], B[3]))


def line(a):
    """Direction of walls: fits a straight line to the points in 'x0,y0,x1,y1,z0,z1'. Prints its turn against the local axes and its offset."""
    s = Site(a.slug); P, c = s.points(); print('rotation in use', round(s.rot, 3))
    for t in a.boxes:
        b = nums(t); k = (P[:, 0] > b[0]) & (P[:, 1] > b[1]) & (P[:, 0] < b[2]) & (P[:, 1] < b[3]) & (P[:, 2] > b[4]) & (P[:, 2] < b[5]); Q = P[k, :2]; v = b[3] - b[1] > b[2] - b[0]
        if len(Q) < 6: print(t.strip(), 'too few'); continue
        u, w = (Q[:, 1], Q[:, 0]) if v else (Q[:, 0], Q[:, 1]); ok = np.ones(len(u), bool)
        for _ in range(12): A = np.polyfit(u[ok], w[ok], 1); r = w - np.polyval(A, u); m = np.median(r[ok]); q = 1.4826 * np.median(abs(r[ok] - m)); ok = abs(r - m) < max(2.2 * q, .03)
        d = math.degrees(math.atan(A[0])) * (-1 if v else 1); print(f"{t.strip()}  {'x' if v else 'y'} = {np.polyval(A, u.min()):.2f} .. {np.polyval(A, u.max()):.2f} for {'y' if v else 'x'} {u.min():.1f} .. {u.max():.1f}; turned {d:+.2f} deg; {ok.sum()} of {len(u)} points, spread {r[ok].std():.2f}")


def probe(a):
    """Numbers instead of pictures: extent and height of the points inside boxes 'x0,y0,x1,y1,z0,z1'."""
    s = Site(a.slug); P, c = s.points()
    for t in a.boxes:
        b = nums(t); k = (P[:, 0] > b[0]) & (P[:, 1] > b[1]) & (P[:, 0] < b[2]) & (P[:, 1] < b[3]) & (P[:, 2] > b[4]) & (P[:, 2] < b[5]); Q = P[k]
        if not len(Q): print(t.strip(), 'empty'); continue
        h, e = np.histogram(Q[:, 2], np.arange(b[4], b[5] + .1, .1)); top = np.argsort(-h)[:4]; f = lambda v: ' '.join(f'{x:.2f}' for x in np.percentile(v, [0, 2, 10, 50, 90, 98, 100])); print(f"{t.strip()}  n={len(Q)}\n   x {f(Q[:, 0])}\n   y {f(Q[:, 1])}\n   z {f(Q[:, 2])}   levels {', '.join(f'{e[i] + .05:.2f} ({h[i]})' for i in sorted(top))}")


# ------------------------------------------------------------------ cameras
def rotm(q): rx, ry, rz = q; cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz); A = np.array([[cz, sz, 0], [-sz, cz, 0], [0, 0, 1]]); B = np.array([[1, 0, 0], [0, cx, sx], [0, -sx, cx]]); C = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); return C @ B @ A
# camera axes from the heading rz (0 looks north, + turns left), pitch rx, roll ry: x right, y forward, z up


class Cam:
    """x right, y forward, z up. p = [X, Y, Z, heading, pitch, roll, f, cx, cy, k1]"""
    def __init__(s, p, w, h): s.p = np.asarray(p, float); s.w, s.h = w, h
    def px(s, P):
        X, Y, Z, rz, rx, ry, f, cx, cy, k = s.p; q = (np.asarray(P, float) - [X, Y, Z]) @ rotm((rx, ry, rz)).T; d = np.where(np.abs(q[..., 1]) < 1e-6, 1e-6, q[..., 1]); a, b = q[..., 0] / d, q[..., 2] / d; r = 1 + k * (a * a + b * b); return np.stack([cx + f * a * r, cy - f * b * r], -1), d


def solve(rec, w, h, x0=None):
    from scipy.optimize import least_squares
    D = np.array([q[:5] for q in rec['pairs']], float); uv, P = D[:, :2], D[:, 2:]; c = P.mean(0); free = [0, 1, 2, 3, 4, 5, 6] + ([8] if rec.get('shift') else []) + ([7] if rec.get('shiftx') else []) + ([9] if rec.get('k1') else []); best = None
    if rec.get('level'): free = [i for i in free if i not in (4, 5)]
    starts = [rec['near']] if rec.get('near') else [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for r in (30, 60, 110) for t in np.arange(0, 2 * math.pi, math.pi / 8)]
    for e in starts:
        for f0 in (rec.get('f', 0) and [rec['f']]) or (.75 * w, 1.2 * w):
            z0 = rec.get('eye', 1.7); p = np.array([e[0], e[1], z0, math.atan2(-(c[0] - e[0]), c[1] - e[1]), 0, 0, f0, w / 2, h / 2, 0.])
            def res(v):
                q = p.copy(); q[free] = v; U, d = Cam(q, w, h).px(P); r = (U - uv).ravel() / (w / 1280); return np.concatenate([r, np.where(d < 1, 50 * (1 - d), 0), [.15 * (v[free.index(6)] / f0 - 1) if rec.get('f') else 0]])
            try: r = least_squares(res, p[free], x_scale=np.maximum(1e-2, np.array([10, 10, 3, .3, .1, .05, .3 * w, 100, 100, .1])[free]), loss='soft_l1', f_scale=4, max_nfev=200)
            except Exception: continue
            if best is None or r.cost < best[0]: q = p.copy(); q[free] = r.x; best = (r.cost, q)
    q = best[1]; U, d = Cam(q, w, h).px(P); return q, U - uv


def load(slug, n):
    import cv2
    R = json.load(open(f'{PAIRS}/{slug}.json')); rec = R[n]; f = f'{ROOT}/data/refs/{slug}/photos/{rec["file"]}'; f = f if os.path.exists(f) else rec.get('path', f); im = cv2.imread(f); return rec, im


def camera(slug, n, quiet=False):
    rec, im = load(slug, n); h, w = im.shape[:2]; q, e = solve(rec, w, h)
    if not quiet:
        print(f"{slug} {n}: eye local ({q[0]:.2f}, {q[1]:.2f}, {q[2]:.2f}) heading {math.degrees(q[3]):.1f} pitch {math.degrees(q[4]):.2f} roll {math.degrees(q[5]):.2f} f {q[6]:.0f} of {w} px, centre ({q[7]:.0f}, {q[8]:.0f}), k1 {q[9]:.3f}; typical error {np.median(np.linalg.norm(e, axis=1)):.1f} px")
        for r, d in zip(rec['pairs'], e): print('   ', r[2:5], 'off by', np.round(d, 1).tolist(), r[5] if len(r) > 5 else '')
    return Cam(q, w, h), im, rec


def fit(a):
    import cv2
    for n in a.photo.split(','):
        C, im, rec = camera(a.slug, n); s = Site(a.slug); o = im.copy()
        for r in rec['pairs']: p = C.px(np.array(r[2:5], float))[0]; cv2.circle(o, (int(r[0]), int(r[1])), 5, (0, 0, 255), 1); cv2.drawMarker(o, (int(p[0]), int(p[1])), (0, 255, 0), cv2.MARKER_CROSS, 12, 1)
        cv2.imwrite(s.out(f'fit_{n}.jpg'), o, [1, 90]); print(s.out(f'fit_{n}.jpg'))


def px(a):
    """Where local points x,y,z land in the photograph."""
    C, im, rec = camera(a.slug, a.photo, True)
    for t in a.items: p, d = C.px(np.array(nums(t))); print(t.strip(), '->', np.round(p, 1).tolist(), f'{d:.1f} m away')


def ray(a):
    """Where the line of sight through a pixel meets a plane: 'px,py,x=7.2' or y= or z=."""
    C, im, rec = camera(a.slug, a.photo, True); X, Y, Z, rz, rx, ry, f, cx, cy, k = C.p; M = rotm((rx, ry, rz)); o = np.array([X, Y, Z])
    for t in a.items:
        u, v, pl = t.strip().split(','); ax, val = pl.split('='); q = np.array([(float(u) - cx) / f, (cy - float(v)) / f]); r = q.copy()
        for _ in range(8): r = q / (1 + k * (r @ r))
        d = np.array([r[0], 1, r[1]]) @ M; i = 'xyz'.index(ax); h = (float(val) - o[i]) / d[i]; print(t.strip(), '->', np.round(o + d * h, 2).tolist())


def wall(a):
    import cv2
    s = Site(a.slug); x0, y0, x1, y1 = nums(a.ends); L = math.hypot(x1 - x0, y1 - y0); ppm = a.ppm; W, H = int(L * ppm), int((a.z1 - a.z0) * ppm); u, v = np.meshgrid((np.arange(W) + .5) / ppm, a.z1 - (np.arange(H) + .5) / ppm); d = np.array([(x1 - x0) / L, (y1 - y0) / L]); P = np.stack([x0 + d[0] * u, y0 + d[1] * u, v], -1)
    for n in a.photo.split(','):
        C, im, rec = camera(a.slug, n, True); p, dep = C.px(P); o = cv2.remap(im, (p[..., 0] - .5).astype('f4'), (p[..., 1] - .5).astype('f4'), cv2.INTER_CUBIC, borderValue=(60, 60, 60)); o[dep < .5] = 60; o = o.copy(); grid(o, a.u0, a.z1, ppm, a.step, a.plain); f = s.out(f'wall_{a.tag or n}.jpg'); cv2.imwrite(f, o, [1, 92]); q, z = C.px(np.array([(x0 + x1) / 2, (y0 + y1) / 2, (a.z0 + a.z1) / 2])); print(f, o.shape[1], 'x', o.shape[0], 'px; real px per metre there', round(float(C.p[6] / z), 1))


def show(a):
    """Render the last build from the photographer's eye. A straightened picture is rendered with a shifted lens."""
    import cv2
    s = Site(a.slug); hero = os.path.expanduser(f'~/scratch/hero/{a.slug}'); vs = []; keep = []; rt = math.radians(s.rot); R = lambda x, y: [x * math.cos(rt) - y * math.sin(rt), x * math.sin(rt) + y * math.cos(rt)]
    for n in a.photo.split(','):
        C, im, rec = camera(a.slug, n, True); X, Y, Z, rz, rx, ry, f, cx, cy, k = C.p; M = rotm((rx, ry, rz)); k_ = a.height / C.h; w, h = int(round(C.w * k_)), a.height; top, left = max(cy, C.h - cy), max(cx, C.w - cx); H, W = int(math.ceil(2 * top * k_)), int(math.ceil(2 * left * k_)); W += W % 2; H += H % 2; fwd = M[1]; pos = [*R(X, Y), Z]; q = np.array([X, Y, Z]) + fwd * 30
        vs.append(dict(name=f'eye{n}', pos=pos, look=[*R(q[0], q[1]), q[2]], fov=math.degrees(2 * math.atan(H / 2 / (f * k_))), size=[W, H], roll=-ry, out=f'{hero}/eye{n}.jpg')); keep.append((n, im, C, k_, w, h, W, H, ry))
    J = json.load(open(f'{hero}/job.json')); J['views'] = vs; J['spp'] = a.spp
    if a.sun: J['sun'] = nums(a.sun)
    elif rec.get('sun'): J['sun'] = rec['sun']
    json.dump(J, open(f'{hero}/job_eye.json', 'w')); r = subprocess.run(['blender', '-b', '--factory-startup', '-P', f'{ART}/kit/render.py', '--', f'{hero}/job_eye.json'], capture_output=True, text=True)
    for n, im, C, k_, w, h, W, H, ry in keep:
        o = cv2.imread(f'{hero}/eye{n}.jpg')
        if o is None: print(r.stdout[-1500:]); return
        if abs(ry) > 1e-3: o = cv2.warpAffine(o, cv2.getRotationMatrix2D((W / 2, H / 2), -math.degrees(ry), 1), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        x0, y0 = int(round(W / 2 - C.p[7] * k_)), int(round(H / 2 - C.p[8] * k_)); o = o[y0:y0 + h, x0:x0 + w]; p = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); o = cv2.resize(o, (w, h)) if o.shape[:2] != (h, w) else o; gap = np.full((h, 10, 3), 255, np.uint8); f = s.out(f'show_{n}.jpg'); cv2.imwrite(f, np.hstack([o, gap, p]) if a.side or w <= h * 1.7 else np.vstack([o, np.full((10, w, 3), 255, np.uint8), p]), [1, 90]); cv2.imwrite(s.out(f'eye_{n}.jpg'), o, [1, 92]); cv2.imwrite(s.out(f'mix_{n}.jpg'), cv2.addWeighted(o, .5, p, .5, 0), [1, 88]); print(f)


def main():
    p = argparse.ArgumentParser(); q = p.add_subparsers(dest='cmd', required=True)
    o = q.add_parser('ortho'); o.add_argument('slug'); o.add_argument('box'); o.add_argument('--years', default='2007,2012,2018,2023'); o.add_argument('--ppm', type=float, default=20); o.add_argument('--gain', type=float, default=1)
    d = q.add_parser('side'); d.add_argument('slug'); d.add_argument('dir'); d.add_argument('depth'); d.add_argument('--u'); d.add_argument('--z')
    l = q.add_parser('plan'); l.add_argument('slug'); l.add_argument('heights'); l.add_argument('--box')
    for z in (d, l): z.add_argument('--width', type=int, default=1600); z.add_argument('--dot', type=float, default=5)
    for n in ('probe', 'line'): r = q.add_parser(n); r.add_argument('slug'); r.add_argument('boxes', nargs='+')
    for n in ('px', 'ray'): r = q.add_parser(n); r.add_argument('slug'); r.add_argument('photo'); r.add_argument('items', nargs='+')
    f = q.add_parser('fit'); w = q.add_parser('wall'); h = q.add_parser('show')
    for z in (f, w, h): z.add_argument('slug'); z.add_argument('photo')
    w.add_argument('ends'); w.add_argument('z0', type=float); w.add_argument('z1', type=float); w.add_argument('--ppm', type=float, default=40); w.add_argument('--u0', type=float, default=0)
    h.add_argument('--height', type=int, default=900); h.add_argument('--spp', type=int, default=48); h.add_argument('--sun'); h.add_argument('--side', action='store_true')
    for z in (o, w): z.add_argument('--step', type=float, default=1); z.add_argument('--plain', action='store_true')
    for z in (o, d, l, w): z.add_argument('--tag', default='')
    v = [x if not (x[:1] == '-' and (x[1:2].isdigit() or x[1:2] == '.')) else ' ' + x for x in sys.argv[1:]]; a = p.parse_args(v); globals()[a.cmd](a)


if __name__ == '__main__': main()
