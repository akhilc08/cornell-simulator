"""The hill as the 2020 lidar sees it from the lake, for the loading picture, and the true horizon round the tower, for the sun dial.
Run on the forge: $GEO web/src/ui/make_sky.py                                  -> web/public/data/skyline.json
                  $GEO web/src/ui/make_sky.py look|lines E N Z LE LN LZ FOV name  -> a test picture in ~/scratch/interface/out
The camera of VIEW is the first frame of the film in web/src/ui/film.ts. Change both together: the drawing turns into the picture."""
import sys, os, json, math, numpy as np, rasterio, numba as nb
VIEW = dict(p=[-2900, 2700, 124], l=[0, 0, 240])
D = os.path.expanduser('~/data/'); OUT = os.path.expanduser('~/scratch/interface/'); os.makedirs(OUT, exist_ok=True)

def world():
    f = OUT + 'ground.npz'
    if os.path.exists(f): z = np.load(f); return z['core'], z['l0'], z['l1'], z['l2']
    core = rasterio.open(D + 'world/dsm.tif').read(1)                                     # 0.5 m, x -1500..2000, y -1500..1500
    a = np.load(D + 'valley/ept_L0.npz'); g = rasterio.open(D + 'valley/dem13_L0.tif').read(1); g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    l0 = np.where(np.isfinite(a['dsm']) & (a['dsm'] > 50) & (a['dsm'] < 700), a['dsm'], g).astype('f4')    # 2 m, x -8192..4096, y -5120..7168
    l1 = rasterio.open(D + 'valley/dem13_L1.tif').read(1).astype('f4'); l2 = rasterio.open(D + 'valley/dem13_L2.tif').read(1).astype('f4')
    np.savez(f, core=core, l0=l0, l1=l1, l2=l2); return core, l0, l1, l2

@nb.njit(fastmath=True)
def height(x, y, core, l0, l1, l2, wide):
    if not wide and -1499 < x < 1999 and -1499 < y < 1499: return core[int((1500 - y) * 2), int((x + 1500) * 2)]
    if -8190 < x < 4094 and -5118 < y < 7166: return l0[int((7168 - y) / 2), int((x + 8192) / 2)]
    if -18430 < x < 14334 and -12286 < y < 20478: return l1[int((20480 - y) / 8), int((x + 18432) / 8)]
    if -67580 < x < 63480 and -57340 < y < 73720: return l2[int((73728 - y) / 32), int((x + 67584) / 32)]
    return 100.

@nb.njit(parallel=True, fastmath=True)
def look(ex, ey, ez, head, pitch, fx, W, H, core, l0, l1, l2, far):
    """Depth picture of a pinhole camera, column by column: true perspective with a level camera, tilt by shifting the picture."""
    dep = np.zeros((H, W), nb.f4); hit = np.zeros((H, W), nb.f4); cy = H / 2 + fx * math.tan(pitch)
    for c in nb.prange(W):
        t = (c + .5 - W / 2) / fx; a = head + math.atan(t); sx, sy = math.sin(a), math.cos(a); k = math.cos(math.atan(t)); top = H; d = 6.
        while d < far and top > 0:
            z = height(ex + sx * d, ey + sy * d, core, l0, l1, l2, False) - d * d / 14.9e6; zc = d * k
            r = int(cy - (z - ez) / zc * fx)
            if r < top:
                for y in range(max(r, 0), top): dep[y, c] = d; hit[y, c] = z
                top = max(r, 0)
            d += max(.35, d * .00022)
    return dep, hit

def shade(dep, hit):
    g = np.log(np.maximum(dep, 1)); near = np.clip((np.log(8000) - g) / (np.log(8000) - np.log(400)), 0, 1); gy, gx = np.gradient(np.where(dep > 0, dep, 1e5)); v = np.clip(.5 + np.arctan(gx / np.maximum(dep, 1) * 300) / 5, 0, 1)
    im = np.where(dep > 0, 40 + 150 * v * (.35 + .65 * near), 235); return im.astype('u1')

def chains(dep, ratio=1.018, gap=12., jump=5):
    """Silhouettes as polylines: places where the ground behind is much farther than the thing in front, linked from column to column."""
    H, W = dep.shape; up = np.vstack([np.full((1, W), 1e6, 'f4'), dep[:-1]]); up = np.where(up <= 0, 1e6, up); d = np.where(dep <= 0, 1e6, dep)
    edge = (up > d * ratio) & (up - d > gap); live = []; done = []
    for c in range(W):
        rows = np.flatnonzero(edge[:, c]); used = set(); nxt = []
        cand = [(r, d[r, c], up[r, c] >= 9e5) for r in rows]
        for ch in live:
            r0, z0, s0 = ch['last']; best = None
            for i, (r, z, sk) in enumerate(cand):
                if i in used: continue
                dr = abs(r - r0); same = abs(z - z0) < z0 * .012
                if (dr <= jump and abs(z - z0) < z0 * .03) or (same and dr <= 60) or (sk and s0):
                    k = dr + abs(z - z0) / z0 * 200 - (30 if sk and s0 else 0)
                    if best is None or k < best[0]: best = (k, i)
            if best: i = best[1]; used.add(i); r, z, sk = cand[i]; ch['p'].append((c, r)); ch['z'].append(z); ch['last'] = (r, z, sk); ch['sky'] += sk; nxt.append(ch)
            else: done.append(ch)
        for i, (r, z, sk) in enumerate(cand):
            if i not in used: nxt.append(dict(p=[(c, r)], z=[z], last=(r, z, sk), sky=int(sk)))
        live = nxt
    return done + live

def simplify(p, tol):
    import cv2
    q = cv2.approxPolyDP(np.array(p, 'f4').reshape(-1, 1, 2), tol, False).reshape(-1, 2); return q

if __name__ == '__main__':
    import cv2
    w = world(); a = sys.argv
    if len(a) > 2 and a[1] == 'look':
        e, n, z, le, ln, lz, fov = map(float, a[2:9]); W, H = 1512, 982; head = math.atan2(le - e, ln - n); pitch = math.atan2(lz - z, math.hypot(le - e, ln - n)); fx = H / 2 / math.tan(math.radians(fov / 2))
        dep, hit = look(e, n, z, head, pitch, fx, W, H, *w, 60000.); cv2.imwrite(OUT + 'out/' + a[9] + '.jpg', shade(dep, hit)); print(a[9], 'heading', round(math.degrees(head), 1), 'nearest', dep[dep > 0].min(), 'range', dep.max())
    if len(a) > 2 and a[1] == 'lines':
        e, n, z, le, ln, lz, fov = map(float, a[2:9]); S = 2; W, H = 1512 * S, 982 * S; head = math.atan2(le - e, ln - n); pitch = math.atan2(lz - z, math.hypot(le - e, ln - n)); fx = H / 2 / math.tan(math.radians(fov / 2))
        dep, hit = look(e, n, z, head, pitch, fx, W, H, *w, 60000.); ch = [c for c in chains(dep) if len(c['p']) > 7]; im = np.zeros((H, W, 3), 'f4'); im[:] = (16, 13, 11)
        ch.sort(key=lambda c: -np.median(c['z'])); npt = 0
        for c in ch:
            q = simplify(c['p'], .6); npt += len(q); m = np.median(c['z']); k = 1. if c['sky'] > len(c['p']) * .5 else np.clip(.62 - .1 * np.log2(m / 900.), .16, .6); cv2.polylines(im, [np.round(q * 8).astype('i4')], False, tuple(float(v * k + u * (1 - k)) for v, u in zip((210, 226, 233), (16, 13, 11))), 2 if k == 1 else 1, cv2.LINE_AA, 3)
        cv2.imwrite(OUT + 'out/' + a[9] + '.jpg', cv2.resize(im, (W // S, H // S), interpolation=cv2.INTER_AREA), [1, 93]); print(a[9], len(ch), 'lines', npt, 'points')
    if len(a) == 1:
        (e, n, z), (le, ln, lz) = VIEW['p'], VIEW['l']; F = 9000.; half = math.radians(16.5); W = int(2 * F * math.tan(half)); H = 2000; head = math.atan2(le - e, ln - n)
        dep, hit = look(e, n, z, head, 0., F, W, H, *w, 60000.); U = 2e-5; shore_row = H / 2 + (z - 116.5) / 1130 * F; to = lambda q: [int(round(v)) for v in ((q - [W / 2, H / 2]) / F / U).ravel()]   # level camera: u right, v down, in units of 2e-5 of the distance
        top = np.argmax(dep > 0, 0).astype('f4'); D0 = math.hypot(le - e, ln - n)
        for c in range(W):                                                                 # the tower, from its measured corners, eaves and point instead of half-metre cells
            x = (c + .5 - W / 2) / F * D0
            if abs(x) < 5.5: top[c] = H / 2 - (294.6 - abs(x) / 5.5 * 10.2 - z - D0 * D0 / 14.9e6) / D0 * F
        sky = simplify(list(zip(range(W), top)), .45); lines = []
        for c in chains(dep, 1.014, 10.):
            m = float(np.median(c['z'])); q = np.array(c['p'], 'f4')
            if len(q) < 26 or c['sky'] > len(q) * .4 or m < 1250 or np.median(q[:, 1]) > shore_row - 22: continue
            k = 9 if m < 2600 else 5; r = np.convolve(np.pad(q[:, 1], k // 2, 'edge'), np.ones(k) / k, 'valid')
            if np.median(np.abs(r - top[q[:, 0].astype(int)])) < 3: continue
            lines.append([round(m)] + to(simplify(np.stack([q[:, 0], r], 1), .8)))
        lines.sort(key=lambda l: -l[0])
        # horizon round the tower from the bare ground, no trees or walls: highest angle in every direction, degrees
        dem = np.repeat(np.repeat(rasterio.open(D + 'valley/dem13_L0.tif').read(1), 2, 0), 2, 1).astype('f4'); hz = []
        for az in range(0, 360, 2):
            s_, c_ = math.sin(math.radians(az)), math.cos(math.radians(az)); best = -9.
            for d in np.geomspace(300, 60000, 900): best = max(best, math.degrees(math.atan((height(s_ * d, c_ * d, w[0], dem, w[2], w[3], True) - d * d / 14.9e6 - 246.) / d)))
            hz.append(round(best, 2))
        o = dict(view=VIEW, unit=U, sky=to(sky), shore=round((z - 116.5) / 1130 / U), lines=lines, horizon=hz); f = 'web/public/data/skyline.json'; json.dump(o, open(f, 'w'), separators=(',', ':')); print(len(sky), 'skyline points', len(lines), 'lines', sum(len(l) // 2 for l in lines), 'points', os.path.getsize(f) // 1024, 'KB', 'horizon', hz[::15], 'shore row', H / 2 + (z - 116.5) / 1130 * F)
