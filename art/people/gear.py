"""What students carry and wear on top: backpacks fitted to every body, headphones fitted to every head, phone, coffee, umbrella.  Shapes are made here from measurements; nothing is downloaded.
   python gear.py mesh_dir clip_dir gen_dir [picture.jpg]     (venv ~/opt/people-venv)      ->  gen/life/gear.{json,bin.z}"""
import sys, os, json, zlib, math
import numpy as np, mitsuba as mi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips import NAMES, PAR, NB, NF
from build import Bin, compact, four, fk, local, simplify
from cast import CAST, sex
COVERED = {'Female_Adult_06', 'Male_Adult_18', 'Delivery_Male_01', 'Male_Adult_17', 'Male_Adult_04'}   # hoods, scarves, hats, big hair: no headphones
mi.set_variant('llvm_ad_rgb'); B = {n: i for i, n in enumerate(NAMES)}
FABRIC, STRAP, METAL, DARK, PATCH, GLOSS = (1, 1, 1), (.55, .55, .55), (.75, .75, .75), (.3, .3, .3), (.62, .42, .26), (.09, .09, .1)   # vertex colours, multiplied by the item's colour
class Part:
    """triangles with a colour and weights"""
    def __init__(s): s.p, s.i, s.c, s.w, s.u, s.n = [], [], [], [], [], 0
    def add(s, p, i, c, w, uv=None):
        p = np.asarray(p, float); s.p.append(p); s.i.append(np.asarray(i) + s.n); s.c.append(np.repeat([c], len(p), 0) if np.ndim(c) == 1 else c); W = np.zeros((len(p), len(NAMES))) if isinstance(w, dict) else w
        if isinstance(w, dict):
            for k, v in w.items(): W[:, B[k]] = v
        s.w.append(W); s.u.append(p[:, :2] if uv is None else uv); s.n += len(p)
    def out(s):
        p, i, c, w, u = map(np.concatenate, (s.p, s.i, s.c, s.w, s.u)); f = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); n = np.zeros_like(p); [np.add.at(n, i[:, k], f) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        i, (p, n, c, w, u) = compact(i, p, n, c, w, u); j, q = four(w); r = np.stack([np.full(len(p), 5 * 32), np.full(len(p), 255), np.full(len(p), 235)], 1).astype(np.uint8); C = np.round(np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055) * 255).clip(0, 255).astype(np.uint8)
        return dict(I=i, p=p, n=n, uv=(u * 4) % 1. * 0 + np.clip((u - u.min(0)) / 1.2, 0, 1), j=j, w=q, r=r, c=C)
def grid(P, close=False, flip=False):
    """P (rows, cols, 3) -> vertices, triangles"""
    r, c = P.shape[:2]; idx = np.arange(r * c).reshape(r, c); a, b = idx[:-1], idx[1:]; k = np.arange(c) if close else np.arange(c - 1); k2 = (k + 1) % c; q = np.concatenate([np.stack([a[:, k], a[:, k2], b[:, k2]], -1).reshape(-1, 3), np.stack([a[:, k], b[:, k2], b[:, k]], -1).reshape(-1, 3)]); return P.reshape(-1, 3), q[:, ::-1] if flip else q
def tube(path, rad, sides=6, closed=False):
    path = np.asarray(path, float); t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; up = np.array([.12, .97, .2]); a = np.cross(t, up); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; b = np.cross(t, a); g = np.linspace(0, 2 * np.pi, sides, endpoint=False); R = np.broadcast_to(np.asarray(rad, float).reshape(-1, 1, 1), (len(path), 1, 1)); return grid(path[:, None] + R * (np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None]), True)
def shell(w, h, d, rows, cols, n=4.5, top=.26, taper=.72, bottom=.07, bulge=.05):
    """A soft box: rounded-rectangle sections stacked from bottom to top. Back at z = 0, front at z = -d."""
    v = np.r_[0, np.linspace(0, 1, rows)[1:-1], 1]; v = v ** .9; g = np.linspace(0, 2 * np.pi, cols, endpoint=False) + .001; cg, sg = np.cos(g), np.sin(g); sx, sz = np.sign(cg) * np.abs(cg) ** (2 / n), np.sign(sg) * np.abs(sg) ** (2 / n); P = []
    for q in v:
        k = 1.; k = min(k, math.sqrt(max(0, 1 - max(0, (q - (1 - top)) / top) ** 2.6)) ** .8 if q > 1 - top else 1.); kb = 1 - .16 * max(0, 1 - q / bottom) ** 2; dd = d * (1 + (taper - 1) * q) * (1 + bulge * math.sin(math.pi * min(1, q * 1.25))); ww = w * (1 - .07 * q); zc = -dd / 2; P.append(np.stack([sx * ww / 2 * max(k, .02) * kb, np.full(cols, q * h), zc + sz * dd / 2 * max(k, .05) * kb], 1))
    P = np.array(P); p, i = grid(P, True); m = len(p); p = np.vstack([p, P[0].mean(0), P[-1].mean(0)]); k = np.arange(cols); i = np.vstack([i, np.stack([np.full(cols, m), (k + 1) % cols, k], 1)[:, [0, 2, 1]], np.stack([np.full(cols, m + 1), (rows - 1) * cols + k, (rows - 1) * cols + (k + 1) % cols], 1)[:, [0, 2, 1]]]); return p, i
def outward(p, i, c):
    f = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); m = p[i].mean(1) - c; return i[:, ::-1] if (f * m).sum() < 0 else i

class Surface:
    """the clothed torso, for finding where straps lie"""
    def __init__(s, z):
        P = np.concatenate([z['body_p'], z['head_p']]); W = np.concatenate([z['body_w'], z['head_w']]).astype(float); I = np.concatenate([z['body_i'], z['head_i'] + len(z['body_p'])]); arm = W[:, [B[k] for k in ('armL', 'armR', 'foreL', 'foreR', 'handL', 'handR')] + list(range(NB, NB + NF))].sum(1); hd = W[:, [B['head']]].sum(1); ok = (arm[I].max(1) < .62) & (hd[I].max(1) < .5); s.P, s.W, s.I = P, W, I[ok]
        m = mi.Mesh('t', len(P), len(s.I)); q = mi.traverse(m); q['vertex_positions'] = P.astype(np.float32).ravel(); q['faces'] = s.I.astype(np.uint32).ravel(); q.update(); s.sc = mi.load_dict({'type': 'scene', 'm': m}); N = np.zeros_like(P); f = np.cross(P[s.I[:, 1]] - P[s.I[:, 0]], P[s.I[:, 2]] - P[s.I[:, 0]]); [np.add.at(N, s.I[:, k], f) for k in range(3)]; s.N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12); s.used = np.unique(s.I)
    def hit(s, o, d):
        o, d = np.atleast_2d(o).astype(np.float32), np.atleast_2d(d).astype(np.float32); r = s.sc.ray_intersect(mi.Ray3f(mi.Point3f(*o.T), mi.Vector3f(*np.broadcast_to(d, o.shape).T))); t = np.array(r.t); return np.where(np.isfinite(t)[:, None], o + t[:, None] * d, np.nan)
    def weights(s, q, k=8):
        from scipy.spatial import cKDTree
        d, i = cKDTree(s.P[s.used]).query(q, k); w = 1 / (d + .004); w /= w.sum(1, keepdims=True); return np.einsum('ik,ikb->ib', w, s.W[s.used][i]), np.einsum('ik,ikb->ib', w, s.N[s.used][i])

def backpack(n, z, kind, lod):
    s = sex(n); S = Surface(z); f = s == 'f'; ys = 1.475 if not f else 1.405; H, W, D = (.45, .305, .175) if not f else (.42, .285, .165); H, W, D = (H * .9, W * .93, D * .8) if kind == 1 else (H, W, D); top = ys - .015; y0 = top - H; G = Part(); rows, cols = [(15, 32), (8, 16), (5, 8)][lod]
    yy, xx = np.meshgrid(np.linspace(y0 + .06, top - .05, 9), np.linspace(-.09, .09, 5)); h = S.hit(np.stack([xx.ravel(), yy.ravel(), np.full(xx.size, -1.)], 1), [0, 0, 1]); zb = np.nanpercentile(h[:, 2], 12) - .004
    pk = dict(chest=.75, spine1=.25); at = np.array([0, y0, zb])
    p, i = shell(W, H, D, rows, cols, 4.2 if kind == 0 else 7., .3 if kind == 0 else .16, .74 if kind == 0 else .95); i = outward(p, i, p.mean(0)); g = np.repeat([FABRIC], len(p), 0).astype(float); g[p[:, 2] > -.012] = DARK; G.add(p + at, i, g, pk)
    if lod < 2:      # front pocket and base panel
        fw, fh, fd = (W * .86, H * .52, .052) if kind == 0 else (W * .8, H * .46, .035); q, i = shell(fw, fh, fd, max(5, rows // 2 + 1), cols, 4.5, .3 if kind == 0 else .2, .8); i = outward(q, i, q.mean(0)); zf = -D * (.97 if kind == 0 else 1.); G.add(q + at + [0, H * .06, zf + .012], i, np.repeat([FABRIC], len(q), 0) * .94, pk)
        for sd in (-1, 1): q, i = shell(.03, H * .34, D * .72, max(4, rows // 3), max(8, cols // 2), 4, .12, .95); i = outward(q, i, q.mean(0)); G.add(q + at + [sd * (W / 2 - .004), H * .05, -D * .12], i, np.array(STRAP) * .8, pk)
    if lod == 0:     # zips, handle, patch, buckles
        a = np.linspace(-.12, 1.12, 36) * np.pi; zx, zy = np.cos(a), np.sin(a); arc = np.stack([zx * W * .462, H * (.66 + .285 * np.maximum(zy, -.9)) if kind == 0 else H * (.7 + .24 * zy), np.full(36, -D * .62)], 1); q, i = tube(arc + at, .0042, 5); G.add(q, i, DARK, pk)
        a = np.linspace(0, 1, 18) * np.pi; q, i = tube(np.stack([np.cos(a) * W * .37, H * (.42 + .125 * np.sin(a)), np.full(18, -D * .97 - .036)], 1) + at, .0036, 5); G.add(q, i, DARK, pk)
        a = np.linspace(0, 1, 12) * np.pi; q, i = tube(np.stack([np.cos(a) * .042, H * .985 + np.sin(a) * .036, np.full(12, -.02)], 1) + at, .0065, 6); G.add(q, i, STRAP, pk)
        q, i = shell(.075 if kind == 0 else .06, .05 if kind == 0 else .06, .004, 4, 12, 8, .2, 1); i = outward(q, i, q.mean(0)); G.add(q + at + [0, H * (.68 if kind == 0 else .3), -D * (.905 if kind == 0 else 1.) - (.0 if kind == 0 else .046)], i, PATCH, pk)
        for sd in (-1, 1): q, i = tube(np.array([[sd * W * .5, H * .62, -D * .2], [sd * W * .52, H * .625, -D * .5], [sd * W * .47, H * .63, -D * .86]]) + at, .006, 4); G.add(q, i, STRAP, pk)
    # straps: over the shoulder, down the chest, back under the arm
    m = [26, 13, 7][lod]
    for sd in (-1, 1):
        x0 = .098 if not f else .088; yf = ys - np.array([.05, .1, .15, .2, .25, .295]); xf = x0 + np.array([.004, .012, .018, .024, .034, .052]); F = S.hit(np.stack([sd * xf, yf, np.full(6, 1.)], 1), [0, 0, -1]); zt = np.linspace(.055, -.085, 6) + (.0 if not f else -.03); T = S.hit(np.stack([np.full(6, sd * (x0 - .004)), np.full(6, 2.), zt], 1), [0, -1, 0]); T = T[(T[:, 1] > ys - .1) & (T[:, 1] < ys + .12)]
        ba = S.hit([[sd * (x0 - .012), top - .035, -1.]], [0, 0, 1]); ba[:, 2] = np.minimum(np.nan_to_num(ba[:, 2], nan=zb), zb + .012); yb = ys - .345; side = S.hit(np.stack([np.full(3, sd * 1.), np.full(3, yb), np.array([.05, .0, -.05])], 1), [-sd, 0, 0]); end = np.array([[sd * W * .47, y0 + .075, zb - .012]])
        K = np.vstack([ba, T[::-1], F, side, end]); K = K[np.isfinite(K).all(1)]; dK = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; t = np.linspace(0, dK[-1], 90); C = np.stack([np.interp(t, dK, K[:, a]) for a in range(3)], 1)
        for _ in range(26): C[1:-1] = C[1:-1] * .5 + (C[:-2] + C[2:]) * .25
        w, nn = S.weights(C); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        for _ in range(14): nn[1:-1] = nn[1:-1] * .5 + (nn[:-2] + nn[2:]) * .25
        nn /= np.linalg.norm(nn, axis=1, keepdims=True); C = C + nn * .007; k = np.round(np.linspace(0, 89, m)).astype(int); C, nn, w, tt = C[k], nn[k], w[k], t[k] / t[-1]; tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); bi = np.cross(tg, nn); bi /= np.linalg.norm(bi, axis=1, keepdims=True); wide = np.interp(tt, [0, .08, .5, .62, .68, 1], [.026, .03, .029, .024, .011, .011])[:, None]; th = np.interp(tt, [0, .55, .66, 1], [.0062, .0062, .0022, .0018])[:, None]
        sec = [(-1, 0), (-.8, 1), (.8, 1), (1, 0), (.8, -1), (-.8, -1)] if lod == 0 else [(-1, 0), (0, 1), (1, 0), (0, -1)]; R = np.stack([C + bi * wide * a + nn * th * b for a, b in sec], 1); q, i = grid(R, True); f_ = np.cross(q[i[:, 1]] - q[i[:, 0]], q[i[:, 2]] - q[i[:, 0]]); c0 = np.repeat(C, len(sec), 0); i = i[:, ::-1] if (f_ * (q[i].mean(1) - c0[i].mean(1))).sum() < 0 else i; ww = np.repeat(w, len(sec), 0); fix = np.clip((np.r_[np.linspace(1, 0, max(2, m // 9)), np.zeros(m)][:m] + np.r_[np.zeros(m), np.linspace(0, 1, max(2, m // 9))][-m:]), 0, 1); fx = np.repeat(fix, len(sec))[:, None]; pw = np.zeros(len(NAMES)); pw[B['chest']], pw[B['spine1']] = .75, .25; G.add(q, i, np.repeat([STRAP], len(q), 0) * (1.1 if kind == 0 else 1.5), ww * (1 - fx) + pw * fx)
    return G.out()

def ear(P, s):
    """height and depth of the ears: where the bare head sticks out furthest at eye level"""
    y0 = 1.686 if s == 'm' else 1.606; q = P[(np.abs(P[:, 1] - y0 + .012) < .04)]; x = np.abs(q[:, 0]); near = q[(x > np.percentile(x, 90)) & (q[:, 2] < (.03 if s == 'm' else -.02))]; return float(np.median(near[:, 1])), float(np.median(near[:, 2])) + .004
def headphones(n, z, lod):
    s = sex(n); P = z['head_p']; H = np.concatenate([P, z['hair_p']]) if 'hair_p' in z else P; eary, zc = ear(P, s); G = Part(); wt = dict(head=1.)
    side = P[(np.abs(P[:, 1] - eary) < .03) & (np.abs(P[:, 2] - zc) < .035)]; ex = np.percentile(np.abs(side[:, 0]), 90) + .004; mid = H[(np.abs(H[:, 0]) < .05) & (np.abs(H[:, 2] - zc) < .035)]; top = np.percentile(mid[:, 1], 98) + .006; a = np.linspace(0, np.pi, [22, 11, 6][lod]); arc = np.stack([np.cos(a) * (ex + .012), eary + .02 + np.sin(a) ** .85 * (top - eary - .02), np.full(len(a), zc)], 1)
    sec = [(-1, 0), (-.7, 1), (.7, 1), (1, 0), (.7, -1), (-.7, -1)]; t = np.gradient(arc, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); nn = np.stack([-t[:, 1], t[:, 0], t[:, 2]], 1); nn *= np.sign((nn * (arc - [0, eary, zc])).sum(1, keepdims=True)); R = np.stack([arc + np.array([0, 0, 1]) * .0125 * p + nn * .0045 * q for p, q in sec], 1); q, i = grid(R, True); c0 = np.repeat(arc, 6, 0); f = np.cross(q[i[:, 1]] - q[i[:, 0]], q[i[:, 2]] - q[i[:, 0]]); i = i[:, ::-1] if (f * (q[i].mean(1) - c0[i].mean(1))).sum() < 0 else i; G.add(q, i, FABRIC, wt)
    m = [18, 10, 6][lod]; g = np.linspace(0, 2 * np.pi, m, endpoint=False)
    for sd in (-1, 1):
        prof = [(.0, .036), (.012, .039), (.02, .036), (.03, .033), (.034, .024), (.035, .0005)] if lod < 2 else [(.0, .036), (.026, .034), (.034, .001)]; R = np.stack([np.stack([np.full(m, sd * (ex - .012 + x)), eary + np.cos(g) * r * 1.12, zc + np.sin(g) * r * .92], 1) for x, r in prof]); q, i = grid(R, True); i = outward(q, i, q.mean(0)); c = np.repeat([FABRIC], len(q), 0).astype(float); c[:m * (2 if lod < 2 else 1)] = DARK; G.add(q, i, c, wt)
    return G.out()

def inhand(s, clip, cd, side='R', frame=0):
    """rest-space frame of a hand as it is posed in a clip: takes posed positions back to rest"""
    z = np.load(f'{cd}/{s}_{clip}.npz'); L = local(z, frame); D, t = fk(L, z['rp']); h = B['hand' + side]; pos = lambda n: D[B[n]] @ z['rp'][B[n]] + t[B[n]]; back = lambda p: (np.asarray(p) - t[h]) @ D[h]; return pos, back, z
def held(s, cd, what, lod):
    G = Part(); w = dict(handR=1.)
    if what in ('phone', 'call'):
        pos, back, _ = inhand(s, 'text' if what == 'phone' else 'phone', cd, frame=300 if what == 'phone' else 60); kn = [pos(f'fR{k}0') for k in (1, 2, 3, 4)]; tip = [pos(f'fR{k}2') for k in (1, 2, 3)]; wr = pos('handR'); th = pos('fR02'); mid = np.mean([kn[0], kn[3], np.mean(tip, 0), th], 0)
        if what == 'phone': n = pos('eyeR') * .5 + pos('eyeL') * .5 - mid; n /= np.linalg.norm(n); up = np.array([0, 1., .0]); up = up - n * (up @ n); up /= np.linalg.norm(up); x = np.cross(up, n); c = np.mean([np.mean(tip, 0), th, kn[1]], 0) + up * .035 + n * .004
        else: hd = pos('head') + [0, .09, .02]; n = np.array([1., 0, 0]); up = np.array([.12, .86, -.5]); up /= np.linalg.norm(up); n = n - up * (n @ up); n /= np.linalg.norm(n); x = np.cross(up, n); c = np.mean([np.mean(tip, 0), th], 0) + n * .008
        a, b, d = .0365, .0745, .0042; V = np.array([[sx * a, sy * b, sz * d] for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); P = c + V[:, :1] * x + V[:, 1:2] * up + V[:, 2:] * n; q = []
        for f, col in (((0, 1, 2, 3), DARK), ((4, 5, 6, 7), GLOSS), ((0, 1, 5, 4), DARK), ((1, 2, 6, 5), DARK), ((2, 3, 7, 6), DARK), ((3, 0, 4, 7), DARK)): p = P[list(f)]; i = np.array([[0, 1, 2], [0, 2, 3]]); fn = np.cross(p[1] - p[0], p[2] - p[0]); i = i[:, ::-1] if fn @ (p.mean(0) - c) < 0 else i; G.add(back(p), i, col, w)
        if lod == 0 and what == 'phone': p = c + np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])[:, :1] * a * .92 * x + np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])[:, 1:] * b * .94 * up + n * (d + .0005); i = np.array([[0, 1, 2], [0, 2, 3]]); i = i[:, ::-1] if np.cross(p[1] - p[0], p[2] - p[0]) @ n < 0 else i; G.add(back(p), i, (.16, .19, .24), w)
    if what == 'cup':
        pos, back, _ = inhand(s, 'drink_idle', cd, frame=0); c = np.mean([pos('fR12'), pos('fR22'), pos('fR02'), pos('fR10')], 0); m = [20, 10, 6][lod]; g = np.linspace(0, 2 * np.pi, m, endpoint=False)
        pr = [(-.055, .0275, 1), (-.055, .029, 1), (.028, .0385, 1), (.03, .0385, 1), (.045, .0402, 1), (.046, .0425, 0), (.052, .0425, 0), (.053, .039, 0), (.064, .037, 0), (.064, .0005, 0)] if lod == 0 else [(-.055, .029, 1), (.045, .0402, 1), (.046, .042, 0), (.062, .037, 0), (.063, .0005, 0)]; R = np.stack([c + np.stack([np.cos(g) * r, np.full(m, y), np.sin(g) * r], 1) for y, r, _ in pr]); p, i = grid(R, True); i = outward(p, i, c); col = np.concatenate([np.repeat([(1., 1., 1.) if k else (.93, .93, .92)], m, 0) for *_, k in pr]).astype(float)
        if lod == 0: col[m * 1:m * 3] = (1., 1., 1.); col[m * 3:m * 5] = (1., 1., 1.)
        G.add(back(p), i, col, w)
        if lod < 2: R = np.stack([c + np.stack([np.cos(g) * r, np.full(m, y), np.sin(g) * r], 1) for y, r in ((-.028, .0326), (-.028, .0338), (.018, .0385), (.018, .0375))]); p, i = grid(R, True); i = outward(p, i, c); G.add(back(p), i, (.3, .19, .11), w)
    if what == 'umbrella':
        pos, back, _ = inhand(s, 'umbrella', cd, frame=0); c = np.mean([pos('fR12'), pos('fR22'), pos('fR02'), pos('fR10')], 0); ax = np.array([0, .985, .02]); hd = pos('head'); top = np.array([c[0] * .8 + hd[0] * .2, hd[1] + .52, hd[2] * .5 + c[2] * .5]); ax = top - c; ax /= np.linalg.norm(ax); p, i = tube(np.array([c - ax * .11, c, c + ax * .3, top + ax * .05]), .0055 if lod < 2 else .008, 6 if lod == 0 else 4); G.add(back(p), i, (.3, .3, .3), w); p, i = tube(np.array([c - ax * .12, c - ax * .02]), .013, 8 if lod == 0 else 4); G.add(back(p), i, DARK, w)
        a = np.cross(ax, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(ax, a); m, k = [(48, 7), (24, 4), (8, 3)][lod]; g = np.linspace(0, 2 * np.pi, m, endpoint=False); r = np.linspace(.002, 1, k); rib = np.abs(np.sin(g * 4)); R = []
        for q in r: rad = .53 * q * (1 - .055 * rib * q ** 2); dip = -.19 * q ** 2.1 - .018 * rib * q; R.append(top + np.cos(g)[:, None] * rad[:, None] * a + np.sin(g)[:, None] * rad[:, None] * b + dip[:, None] * ax)
        R = np.array(R); p, i = grid(R, True); i = outward(p, i, top - ax * .4); G.add(back(p), i, FABRIC, w); p, i = grid(R - ax * .002, True); i = outward(p, i, top - ax * .4)[:, ::-1]; G.add(back(p), i, np.array(FABRIC) * .7, w)
    return G.out()

def ground_pack(kind, lod):
    """the same pack set down on the grass: sagging, leaning back a little, straps fallen flat"""
    H, W, D = (.41, .3, .185) if kind == 0 else (.37, .28, .15); G = Part(); rows, cols = [(15, 32), (8, 16), (5, 8)][lod]; w = dict(pelvis=1.); lean = np.array([[1, 0, 0], [0, math.cos(.24), -math.sin(.24)], [0, math.sin(.24), math.cos(.24)]]); put = lambda q: (q @ lean.T) * [1, .97, 1] + [0, -.012, .05]
    p, i = shell(W, H, D, rows, cols, 4.2 if kind == 0 else 7., .34 if kind == 0 else .2, .62 if kind == 0 else .85, bulge=.12); i = outward(p, i, p.mean(0)); g = np.repeat([FABRIC], len(p), 0).astype(float); g[p[:, 2] > -.012] = DARK; G.add(put(p), i, g, w)
    if lod < 2:
        q, i = shell(W * .86, H * .5, .055, max(5, rows // 2 + 1), cols, 4.5, .3, .8); i = outward(q, i, q.mean(0)); G.add(put(q + [0, H * .05, -D * .93 + .012]), i, np.repeat([FABRIC], len(q), 0) * .94, w)
        for sd in (-1, 1): q, i = shell(.03, H * .34, D * .7, max(4, rows // 3), max(8, cols // 2), 4, .12, .95); i = outward(q, i, q.mean(0)); G.add(put(q + [sd * (W / 2 - .004), H * .05, -D * .12]), i, np.array(STRAP) * .8, w)
        for sd in (-1, 1): t = np.linspace(0, 1, 14 if lod == 0 else 7); c = np.stack([sd * (.07 + .05 * np.sin(t * 2.6)), H * (.93 - .85 * t), .012 + .03 * np.sin(t * math.pi) * (1 + .4 * sd)], 1); R = np.stack([c + np.array([1, 0, 0]) * a * .029 + np.array([0, 0, 1]) * b * .006 for a, b in ((-1, 0), (0, 1), (1, 0), (0, -1))], 1); q, i = grid(R, True); f = np.cross(q[i[:, 1]] - q[i[:, 0]], q[i[:, 2]] - q[i[:, 0]]); c0 = np.repeat(c, 4, 0); i = i[:, ::-1] if (f * (q[i].mean(1) - c0[i].mean(1))).sum() < 0 else i; G.add(put(q), i, STRAP, w)
    if lod == 0:
        a = np.linspace(-.12, 1.12, 36) * np.pi; q, i = tube(np.stack([np.cos(a) * W * .455, H * (.64 + .28 * np.maximum(np.sin(a), -.9)), np.full(36, -D * .6)], 1), .0042, 5); G.add(put(q), i, DARK, w); a = np.linspace(0, 1, 12) * np.pi; q, i = tube(np.stack([np.cos(a) * .042, H * .975 + np.sin(a) * .03, np.full(12, -.02)], 1), .0065, 6); G.add(put(q), i, STRAP, w)
    return G.out()
def slab(G, c, ex, ey, ez, col, w, r=.004):
    """thin box with softened edges; ex, ey, ez are half axes"""
    ex, ey, ez, c = (np.asarray(v, float) for v in (ex, ey, ez, c)); lx, ly, lz = (np.linalg.norm(v) for v in (ex, ey, ez)); P = []
    for sz, k in ((-1, .9), (-.6, 1), (.6, 1), (1, .9)):
        for sx, sy in ((-1, -.94), (-.94, -1), (.94, -1), (1, -.94), (1, .94), (.94, 1), (-.94, 1), (-1, .94)): P.append(c + ex * sx * (1 - (1 - k) * .02 / lx) + ey * sy * (1 - (1 - k) * .02 / ly) + ez * sz)
    P = np.array(P).reshape(4, 8, 3); p, i = grid(P, True); m = len(p); fan = np.array([[0, k, k + 1] for k in range(1, 7)]); i = np.vstack([i, fan[:, ::-1], fan + 24]); i = outward(p, i, c) if False else i; f = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); s = np.sign((f * (p[i].mean(1) - c)).sum(1)); i[s < 0] = i[s < 0][:, ::-1]; G.add(p, i, col, w)
def thing(what, lod):
    G = Part(); w = dict(pelvis=1.)
    if what == 'laptop':     # open, screen towards its owner, who sits behind it (owner looks along +z)
        slab(G, (0, .03, 0), (.155, 0, 0), (0, 0, .11), (0, .007, 0), (.52, .53, .55), w); up = np.array([0, math.cos(.32), math.sin(.32)]); n = np.array([0, math.sin(.32), -math.cos(.32)]); slab(G, np.array([0, .04, .112]) + up * .105, (.155, 0, 0), up * .105, n * .004, (.52, .53, .55), w)
        if lod < 2: c = np.array([0, .04, .112]) + up * .107 + n * .0046; q = np.array([c + np.array([1, 0, 0]) * a * .147 + up * b * .096 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); i = np.array([[0, 1, 2], [0, 2, 3]]); i = i[:, ::-1] if np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0 else i; G.add(q, i, (.13, .15, .19), w); q = np.array([[a * .13, .0376, b] for a, b in ((-1, .0), (1, .0), (1, .085), (-1, .085))]); i = np.array([[0, 2, 1], [0, 3, 2]]); G.add(q, i, (.05, .05, .055), w)
    if what == 'book':       # lying open
        for sd in (-1, 1): slab(G, (sd * .075, .033, 0), (.073, .006 * sd, 0), (0, 0, .11), (0, .01, 0), (.72, .7, .64), w); slab(G, (sd * .077, .02, 0), (.077, .004 * sd, 0), (0, 0, .115), (0, .0022, 0), (.12, .035, .03) if lod < 2 else (.4, .35, .3), w)
    if what == 'bottle':
        m = [16, 8, 5][lod]; g = np.linspace(0, 2 * np.pi, m, endpoint=False); pr = [(0, .001), (0, .033), (.004, .0355), (.165, .0355), (.185, .028), (.195, .02), (.197, .0225), (.232, .0225), (.236, .02), (.236, .001)]; R = np.stack([np.stack([np.cos(g) * r, np.full(m, y), np.sin(g) * r], 1) for y, r in pr]); p, i = grid(R, True); i = outward(p, i, np.array([0, .1, 0])); c = np.repeat([FABRIC], len(p), 0).astype(float); c[m * 6:] = DARK; G.add(p, i, c, w)
    return G.out()

if __name__ == '__main__':
    md, cd, gen, *pic = sys.argv[1:]; B_ = Bin(); meta = dict(pack=[{}, {}], phones={}, held={}, ground=[], things={}); nt = 0
    for n in CAST:
        z = dict(np.load(f'{md}/{n}.npz'))
        for k in (0, 1): e = [backpack(n, z, k, l) for l in range(3)]; meta['pack'][k][n] = [B_.geo(x) for x in e]; nt += sum(len(x['I']) for x in e)
        if n in COVERED: continue
        e = [headphones(n, z, l) for l in range(3)]; meta['phones'][n] = [B_.geo(x) for x in e]
        if n in ('Male_Adult_20', 'Male_Adult_10', 'Female_Adult_08', 'Female_Adult_01', 'Female_Adult_12'): print(n, 'ear', ear(z['head_p'], sex(n)), 'pack', [len(x['I']) for x in [backpack(n, z, 0, l) for l in range(3)]], 'headphones', [len(x['I']) for x in e], flush=True)
    for w in ('phone', 'call', 'cup', 'umbrella'): meta['held'][w] = {s: [B_.geo(held(s, cd, w, l)) for l in range(3)] for s in 'mf'}
    meta['ground'] = [[B_.geo(ground_pack(k, l)) for l in range(3)] for k in (0, 1)]; meta['things'] = {w: [B_.geo(thing(w, l)) for l in range(3)] for w in ('laptop', 'book', 'bottle')}
    raw = b''.join(B_.b); open(f'{gen}/gear.bin.z', 'wb').write(zlib.compress(raw, 9)); json.dump(meta, open(f'{gen}/gear.json', 'w'), separators=(',', ':')); print('gear raw %.1f MB packed %.1f MB' % (len(raw) / 1e6, os.path.getsize(f'{gen}/gear.bin.z') / 1e6))
