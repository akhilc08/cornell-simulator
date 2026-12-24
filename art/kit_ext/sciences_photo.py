"""Find where a photograph was taken from, then measure from it and render beside it. Runs on the build machine:

  tools/on2 tools/forge run '$GEO art/kit_ext/sciences_photo.py solve baker-laboratory 01'
        camera of data/refs/<slug>/photos/01_*.jpg from the points listed in POINTS below: prints the error per point and the --at string for tools/hero
  ... wall baker-laboratory 06 "-29.72,37.5,-29.72,-37.8" -1 21 [--ppm 30] [--out .1]
        one wall seen square on with a metre grid. Ends of the wall in the building's own metres, left end first seen from outside, then lowest and highest z
        --of clark-hall: the ends are in that building's metres (one photograph often shows several buildings)
  ... beside baker-laboratory 06 at0.jpg
        the render tools/hero made with that --at string and the photograph turned to the same zero-roll camera, one above the other

_rotation: turn of each building in degrees, checked against lidar walls; the same number stands in INFO of the building file.
POINTS (sciences_points.json): pixel x, y in the published picture and the building's own x, y, z (footprint centre, metres above the datum), read off the lidar.
The photographs are for looking and measuring only: nothing made here may ship. Pictures land in ~/scratch/photo/<slug>/."""
import argparse, glob, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.expanduser('~/scratch/photo'); PTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sciences_points.json')


def photo(slug, n):
    import cv2
    f = sorted(glob.glob(f'{ROOT}/data/refs/{slug}/photos/{n}_*.jpg')); return cv2.imread(f[0])


def rot(v):
    """yaw (from +y, clockwise), pitch, roll in radians -> rows right, up, back."""
    y, p, r = v; f = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)]); R = np.array([math.cos(y), -math.sin(y), 0.]); U = np.cross(R, f); c, s = math.cos(r), math.sin(r); return np.stack([R * c + U * s, U * c - R * s, -f])


def project(v, P, w, h):
    """v: eye x y z, yaw pitch roll, log f, k1, principal point off the middle (parts of the width): photographs with straightened verticals have it far off."""
    C, R, f, k = v[:3], rot(v[3:6]), math.exp(v[6]), v[7]; q = (np.asarray(P, float) - C) @ R.T; z = np.where(-q[..., 2] < 1e-3, 1e-3, -q[..., 2]); a = q[..., :2] / z[..., None]; a = a * (1 + k * np.minimum((a ** 2).sum(-1), 4))[..., None] * f; return np.stack([w / 2 + v[8] * w + a[..., 0], h / 2 + v[9] * w - a[..., 1]], -1), -q[..., 2]


def frame(slug):
    m = json.load(open(f'{ROOT}/data/refs/{slug}/measure.json')); r = math.radians(json.load(open(PTS)).get('_rotation', {}).get(slug, (m['rotation'] + 45) % 90 - 45)); return np.array(m['origin'], float), np.array([[math.cos(r), math.sin(r), 0], [-math.sin(r), math.cos(r), 0], [0, 0, 1]])


def control(slug, D):
    """[px, py, x, y, z] in this building's metres. A sixth entry names another building whose own metres the point is given in; a seventh, 0, leaves the point out."""
    o, M = frame(slug); out = []
    for q in D['pts']:
        if len(q) > 6 and not q[6]: continue
        P = np.array(q[2:5], float)
        if len(q) > 5: o2, M2 = frame(q[5]); P = M @ (P @ M2 + o2 - o)
        out.append([np.nan if q[0] is None else q[0], q[1], *P])   # null for x: only the height in the picture counts (a level line)
    return np.array(out)


def solve(slug, n, quiet=False):
    from scipy.optimize import least_squares
    D = json.load(open(PTS))[slug][n]; im = photo(slug, n); h, w = im.shape[:2]; A = control(slug, D); px, X = A[:, :2], A[:, 2:5]; g = np.array(D['guess'], float); best = None; f0 = math.log(D.get('f', 1.1) * w); sh = D.get('shift', 0); c = X.mean(0); zs = D.get('zs', 2.); ks = .05 if D.get('k') else 1e-6
    prior = lambda v: np.r_[60 * v[5] if not sh else 400 * v[5], (v[:2] - g[:2]) / 25., (v[2] - g[2]) / zs, (v[6] - f0) * D.get('fs', 3.), v[7] / ks, (v[8] / .02, v[9] / (.25 if D.get('crop') else .02)) if not sh else (v[8] / .1, v[9] / .6), 0 if not sh else v[4] / .02]
    for dx in (0, -12, 12):
        for dy in (0, -12, 12):
            for ff in ((.7, 1., 1.5) if not D.get('crop') else (1., 1.1)):
                C = g + [dx, dy, 0]; d = c - C; v0 = np.r_[C, math.atan2(d[0], d[1]), 0 if sh else math.atan2(d[2], math.hypot(d[0], d[1])) + (.1 if ff == 1.1 else 0), 0, f0 + math.log(ff), 0., 0., 0. if not sh else .2]
                try: s = least_squares(lambda v: np.r_[np.nan_to_num((project(v, X, w, h)[0] - px) / 2.0).ravel(), prior(v)], v0, loss='soft_l1', f_scale=3. if not D.get('crop') else 20., max_nfev=600)
                except Exception: continue
                if best is None or s.cost < best.cost: best = s
    v = best.x; p, z = project(v, X, w, h); e = np.linalg.norm(np.nan_to_num(p - px), axis=1)
    if not quiet:
        for a, b, q in zip(A, p, e): print(f'   px {a[0]:6.0f},{a[1]:6.0f}  model {b[0]:6.0f},{b[1]:6.0f}  off {q:5.1f}   at {a[2]:.2f},{a[3]:.2f},{a[4]:.2f}')
        print(f'camera {np.round(v[:3], 2).tolist()} yaw {math.degrees(v[3]):.1f} pitch {math.degrees(v[4]):.1f} roll {math.degrees(v[5]):.2f} f {math.exp(v[6]):.0f} px of {w} ({math.degrees(2 * math.atan(w / 2 / math.exp(v[6]))):.0f} deg wide) shift {v[8]:+.3f} {v[9]:+.3f} k {v[7]:+.3f}  median error {np.median(e):.1f} px, worst {e.max():.1f}')
    return v, im


def aim(v, w, h):
    """Zero-roll camera that looks at the middle of the picture: direction and height field of view that keeps the top and bottom edges."""
    R, f = rot(v[3:6]), math.exp(v[6]); ray = lambda x, y: (R[0] * (x - w / 2 - v[8] * w) + R[1] * (h / 2 + v[9] * w - y)) / f - R[2]
    q = [ray(w / 2, y) for y in (0, h / 2, h)]; q = [k / np.linalg.norm(k) for k in q]; el = [math.asin(k[2]) for k in q]; mid = (el[0] + el[2]) / 2; az = math.atan2(q[1][0], q[1][1]); return np.array([math.sin(az) * math.cos(mid), math.cos(az) * math.cos(mid), math.sin(mid)]), math.degrees(el[0] - el[2])


def at(v, w, h):
    d, fv = aim(v, w, h); t = v[:3] + d * 40; return ','.join(f'{q:.2f}' for q in (*v[:3], *t, fv))


def level(v, im, W, H):
    """The photograph as the zero-roll camera of tools/hero sees it."""
    import cv2
    h, w = im.shape[:2]; d, fv = aim(v, w, h); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d); f = H / 2 / math.tan(math.radians(fv) / 2); X, Y = np.meshgrid(np.arange(W) + .5 - W / 2, H / 2 - np.arange(H) - .5); P = v[:3] + (X / f)[..., None] * r + (Y / f)[..., None] * u + d; p, z = project(v, P, w, h); m = p.astype('f4') - .5; o = cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_LANCZOS4, borderValue=(60, 60, 60)); o[z < .01] = 60; return o


def main():
    import cv2
    a = argparse.ArgumentParser(); a.add_argument('cmd'); a.add_argument('slug'); a.add_argument('n'); a.add_argument('rest', nargs='*'); a.add_argument('--ppm', type=float, default=30); a.add_argument('--out', type=float, default=0); a.add_argument('--tag', default=''); a.add_argument('--plain', action='store_true'); a.add_argument('--of', default=None, help='the wall is given in the metres of this other building'); V = [' ' + x if x[:1] == '-' and x[1:2].isdigit() else x for x in sys.argv[1:]]; a = a.parse_args(V); os.makedirs(f'{OUT}/{a.slug}', exist_ok=True)
    v, im = solve(a.slug, a.n, a.cmd != 'solve'); h, w = im.shape[:2]
    if a.cmd == 'solve':
        o = im.copy()
        for q in control(a.slug, json.load(open(PTS))[a.slug][a.n]): p, _ = project(v, np.array(q[2:5]), w, h); cv2.circle(o, (int(p[0] if np.isnan(q[0]) else q[0]), int(q[1])), 5, (0, 0, 255), 2); cv2.drawMarker(o, (int(p[0]), int(p[1])), (0, 255, 0), cv2.MARKER_CROSS, 12, 2)
        cv2.imwrite(f'{OUT}/{a.slug}/solve_{a.n}.jpg', o); print(f"--at {at(v, w, h)}    ratio {w}:{h}")
    elif a.cmd == 'wall':
        x0, y0, x1, y1 = [float(q) for q in a.rest[0].split(',')]; z0, z1 = float(a.rest[1]), float(a.rest[2]); L = math.hypot(x1 - x0, y1 - y0); W, H = int(L * a.ppm), int((z1 - z0) * a.ppm); d = np.array([(x1 - x0) / L, (y1 - y0) / L]); n = np.array([d[1], -d[0]]); U, Z = np.meshgrid((np.arange(W) + .5) / a.ppm, z1 - (np.arange(H) + .5) / a.ppm); P = np.stack([x0 + d[0] * U + n[0] * a.out, y0 + d[1] * U + n[1] * a.out, Z], -1); P = P if not a.of else (lambda f, q: ((P @ q[1] + q[0]) - f[0]) @ f[1].T)(frame(a.slug), frame(a.of)); p, z = project(v, P, w, h); m = p.astype('f4') - .5; o = cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_LANCZOS4, borderValue=(40, 40, 40)); o[z < .5] = 40
        if not a.plain:
            for k in range(int(L) + 1): cv2.line(o, (int(k * a.ppm), 0), (int(k * a.ppm), H), (0, 200, 255) if k % 5 == 0 else (120, 160, 90), 1); k % 5 or cv2.putText(o, str(k), (int(k * a.ppm) + 3, 14), 0, .5, (0, 0, 255), 1, cv2.LINE_AA)
            for k in range(math.ceil(z0), int(z1) + 1): y = int((z1 - k) * a.ppm); cv2.line(o, (0, y), (W, y), (0, 200, 255) if k % 5 == 0 else (120, 160, 90), 1); cv2.putText(o, str(k), (3, y - 3), 0, .5, (0, 0, 255), 1, cv2.LINE_AA)
        f = f'{OUT}/{a.slug}/wall_{a.n}{a.tag}.jpg'; cv2.imwrite(f, o, [1, 92]); print(f, W, 'x', H, 'real px/m in the middle', round(float(math.exp(v[6]) / z[H // 2, W // 2]), 1))
    elif a.cmd == 'beside':
        r = cv2.imread(a.rest[0] if os.path.exists(a.rest[0]) else os.path.expanduser(f'~/scratch/hero/{a.slug}/{a.rest[0]}')); H, W = r.shape[:2]; o = level(v, im, W, H); side = W < H * 1.25; f = f'{OUT}/{a.slug}/beside_{a.n}{a.tag}.jpg'; cv2.imwrite(f, np.hstack([r, np.full((H, 12, 3), 255, np.uint8), o]) if side else np.vstack([r, np.full((12, W, 3), 255, np.uint8), o]), [1, 90]); print(f)


if __name__ == '__main__': main()
