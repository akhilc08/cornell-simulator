"""Leaf sprays and boughs, modelled in 3D from scanned leaves (ambientCG, CC0) or built needles, and rendered from above to cutout textures.
Every sheet has 4 pictures (2 x 2). The twig runs from the corner (0,0) of its cell to the corner (1,1).
  <leaf>_0a  1024: summer albedo, coverage        <leaf>_0b: normal xy, random per leaf, light passed on (1 one blade .. 0 wood)
  <leaf>_1a, _1b  512: the same for boughs of about a dozen sprays (level of detail 1)
usage: foliage.py [leaf kinds...]     run with ~/opt/trees-venv/bin/python on the forge. PNG + mips go to ~/scratch/trees/tex, pack.sh makes KTX2."""
import sys, os, zlib, numpy as np, moderngl, cv2
CC = os.path.expanduser('~/scratch/trees/cc0/'); OUT = os.path.expanduser('~/scratch/trees/tex/'); os.makedirs(OUT, exist_ok=True)
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
GREEN = (.056, .094, .031)          # a mature broadleaf upper side

# ---------------------------------------------------------------- scanned leaves: turned so that the stalk is at the bottom
class Scan:
    def __init__(s, name, turn, pick=None, green=GREEN, keep=.55, hue=.35, min_area=300):
        d = CC + name + '/'; c = cv2.imread(d + 'color.jpg')[:, :, ::-1]; o = cv2.imread(d + 'opacity.jpg', 0); n = cv2.imread(d + 'normalgl.jpg')[:, :, ::-1]
        if n.shape != c.shape: n = cv2.resize(n, c.shape[1::-1])
        k = turn // 90; c, o, n = np.rot90(c, k), np.rot90(o, k), np.rot90(n, k).astype(np.float32) / 127.5 - 1
        for _ in range(k): n = np.stack([-n[..., 1], n[..., 0], n[..., 2]], -1)
        c = lin(c / 255.).astype(np.float32); sm = cv2.resize(o, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); cnt, lab, st, _ = cv2.connectedComponentsWithStats((sm > 100).astype(np.uint8)); boxes = []
        for i in range(1, cnt):
            if st[i, 4] > min_area: boxes.append(st[i, :4] * 4)
        boxes.sort(key=lambda b: (round(b[1] / (c.shape[0] / 8)), b[0])); s.h, s.w = o.shape; a = (o / 255.).astype(np.float32); rgb = np.zeros_like(c); s.boxes = []
        lum = c @ np.array([.3, .59, .11], np.float32)
        for i, (x, y, w, h) in enumerate(boxes):
            if pick is not None and i not in pick: continue
            y1, x1 = y + h, x + w; m = a[y:y1, x:x1] > .6; L = lum[y:y1, x:x1]; r = np.clip(L / max(L[m].mean(), 1e-4), .15, 4) ** keep; t = np.array(green); hu = c[y:y1, x:x1] / np.maximum(L, 1e-3)[..., None]; hu = np.clip(hu / np.maximum(hu[m].mean(0), 1e-3), .6, 1.6) ** hue
            rgb[y:y1, x:x1] = np.where(m[..., None], r[..., None] * hu * t, rgb[y:y1, x:x1]); mm = m.astype(np.float32); s.boxes.append((x / s.w, 1 - y1 / s.h, x1 / s.w, 1 - y / s.h, w / h))
        s.color = np.dstack([dilate(rgb, a > .6), a])[::-1].astype(np.float32); s.normal = n[::-1].astype(np.float32)
def dilate(rgb, m, n=6):
    out = rgb * m[..., None]; w = m.astype(np.float32); f = out.copy().astype(np.float32); fw = w.copy()
    for k in range(n):
        s = 2 ** k * 2 + 1; b = cv2.blur(out.astype(np.float32), (s, s)); bw = cv2.blur(w, (s, s)); g = (fw < .5) & (bw > 1e-4); f[g] = (b / np.maximum(bw, 1e-6)[..., None])[g]; fw[g] = 1
    return f

# ---------------------------------------------------------------- meshes in spray space: twig along +y, seen from +z, metres
class Geo:
    def __init__(s, side=0): s.v = []; s.f = []; s.k = 0; s.side = side
    def fits(s, P):
        if not s.side: return True
        a = (P[:, 0] + P[:, 1]) * .7071; b = (P[:, 1] - P[:, 0]) * .7071; m = .006 * s.side; return min(a.min(), b.min()) > m and max(a.max(), b.max()) < s.side - m
    def add(s, P, N, T, B, uv, rnd, col, kind, F):
        n = len(P); s.v.append(np.c_[P, N, T, B, uv, np.full(n, rnd) if np.isscalar(rnd) else rnd, np.broadcast_to(col, (n, 3)), np.full(n, kind)].astype('f4')); s.f.append(F + s.k); s.k += n
    def merge(s, o, M, t, scale=1., rnd=0.):
        for v in o.v:
            v = v.copy(); v[:, :3] = v[:, :3] @ M.T * scale + t
            for a in (3, 6, 9): v[:, a:a + 3] = v[:, a:a + 3] @ M.T
            v[:, 14] = (v[:, 14] + rnd) % 1; s.v.append(v)
        for f in o.f: s.f.append(f + s.k)
        s.k += o.k
def frame(d, up): d = nz(d); s = nz(np.cross(d, up)); return s, d, np.cross(s, d)
def leaf(G, scan, rng, p, d, up, L, droop=.25, cup=.12, i=None, rnd=None, aspect=None, col=(1, 1, 1)):
    """One blade with its own stalk: base at p, towards d, upper side towards up, length L."""
    b = scan.boxes[rng.integers(len(scan.boxes)) if i is None else i % len(scan.boxes)]; s, d, n = frame(d, up); w = L * (b[4] if aspect is None else aspect); nx, ny = 5, 9; u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); u = u.ravel(); v = v.ravel(); x = (u - .5) * w; a = droop * rng.uniform(.4, 1.5); tw = rng.normal(0, .25)
    y = L * np.sin(a * v) / a if a > .02 else L * v; z = -L * (1 - np.cos(a * v)) / a if a > .02 else 0 * v; z = z + cup * rng.uniform(.3, 1.6) * np.abs(x) * 1.2 + tw * x * v + .035 * L * np.sin(v * 7 + rng.uniform(0, 6)) * (abs(u - .5) * 2)
    P = np.outer(x, s) + np.outer(y, d) + np.outer(z, n); G3 = P.reshape(ny, nx, 3); T = nz(np.gradient(G3, axis=1)).reshape(-1, 3); B = nz(np.gradient(G3, axis=0)).reshape(-1, 3); N = nz(np.cross(T, B)); uv = np.c_[b[0] + (b[2] - b[0]) * u, b[1] + (b[3] - b[1]) * v]
    if rng.uniform() < .5: uv[:, 0] = b[0] + b[2] - uv[:, 0]
    if not G.fits(P + p): return
    q = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); G.add(P + p, N, T, B, uv, rng.uniform() if rnd is None else rnd, col, 0, np.r_[np.c_[q, q + 1, q + nx], np.c_[q + 1, q + nx + 1, q + nx]])
def stick(G, pts, r, col, rnd=.5):
    pts = np.asarray(pts, float); r = np.broadcast_to(r, len(pts)); t = nz(np.gradient(pts, axis=0)); s = nz(np.cross(t, [0, 0, 1.])); u = np.cross(s, t); P = np.concatenate([pts - s * r[:, None], pts + u * r[:, None], pts + s * r[:, None]]); n = len(pts); N = np.concatenate([nz(-s + .4 * u), u, nz(s + .4 * u)]); q = np.arange(n - 1)
    G.add(P, N, np.tile(s, (3, 1)), np.tile(t, (3, 1)), np.zeros((3 * n, 2)), rnd, col, 1, np.concatenate([np.c_[a + q, a + q + n, a + q + 1] for a in (0, n)] + [np.c_[a + q + n, a + q + n + 1, a + q + 1] for a in (0, n)]))
def needles(G, base, d, L, w, col, rng, curve=.15, rnd=.5, up=(0, 0, 1.)):
    """Many needles at once: bent flat strips of two segments."""
    n = len(base); L = np.broadcast_to(L, n)[:, None]; d = nz(d); s = nz(np.cross(d, np.asarray(up) + rng.normal(0, .35, (n, 3)))); u = np.cross(s, d); m = base + d * L * .55 + u * L * curve * .12; e = base + d * L - np.array([0, 0, 1.]) * L * curve * .35; hw = w * .5; P = np.stack([base - s * hw, base + s * hw, m - s * hw * .95, m + s * hw * .95, e - s * hw * .25, e + s * hw * .25], 1).reshape(-1, 3)
    N = np.repeat(nz(u + rng.normal(0, .2, (n, 3))), 6, 0); N[N[:, 2] < 0] *= -1; q = np.arange(n)[:, None] * 6; c = np.repeat(np.asarray(col) * rng.uniform(.72, 1.28, (n, 1)), 6, 0); G.add(P, N, np.repeat(s, 6, 0), np.repeat(d, 6, 0), np.zeros((6 * n, 2)), np.repeat(np.broadcast_to(rnd, n), 6), c, 2, np.c_[q, q + 1, q + 2, q + 1, q + 3, q + 2, q + 2, q + 3, q + 4, q + 3, q + 5, q + 4].reshape(-1, 3))
def twig(rng, a, d, L, n=12, wig=.05, zig=0., bend=0.):
    p = [np.asarray(a, float)]; d = nz(np.asarray(d, float)); s = np.array([d[1], -d[0], 0])
    for k in range(n): d = nz(d + rng.normal(0, wig, 3) * [1, 1, .6] + s * bend / n + (s * zig * (1 if k % 2 else -1) if zig else 0)); p.append(p[-1] + d * L / n)
    return np.array(p)
def at(p, t): x = t * (len(p) - 1); i = np.minimum(np.floor(x).astype(int), len(p) - 2); f = (x - i)[..., None]; return p[i] * (1 - f) + p[i + 1] * f, nz(p[i + 1] - p[i])
WOOD = np.array([.085, .062, .042])

def broad(rng, sc, S=.42, L=.11, inter=.05, mode='alt', side=2, ang=(62, 28), start=.14, droop=.35, tilt=.32, wood=WOOD, tip=1, zig=.10, wr=.0019, lift=.10, sz=.25):
    """A leafy shoot. mode alt: leaves left and right in turn, opp: in pairs, whorl: crowded at the end (oak)."""
    G = Geo(S * .93); main = twig(rng, [0, 0, 0], [rng.normal(0, .05), 1, .1], S * .92, zig=zig if mode == 'alt' else 0, bend=rng.normal(0, .25)); T = [(main, 1.)]
    for k in range(side):
        t = rng.uniform(.12, .62) if side < 3 else .1 + .55 * (k + rng.uniform(.2, .8)) / side; p, d = at(main, np.array(t)); sg = 1 if k % 2 else -1; a = np.radians(rng.uniform(34, 52)) * sg; T.append((twig(rng, p, [d[0] * np.cos(a) + d[1] * np.sin(a), d[1] * np.cos(a) - d[0] * np.sin(a), .05], S * rng.uniform(.30, .46), 8, zig=zig if mode == 'alt' else 0), .8))
    for p, s in T:
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); stick(G, p, np.linspace(wr, wr * .55, len(p)) * s, wood); m = max(2, int(ln * (1 - start) / inter)); ts = start + (1 - start) * (np.arange(m) + rng.uniform(-.25, .25, m) + .5) / m
        if mode == 'whorl': ts = 1 - (1 - start) * ((np.arange(m) + .5) / m) ** 1.7; ts = ts[::-1]
        ts = np.clip(ts, .02, 1); sg = 1 if rng.uniform() < .5 else -1
        for j, t in enumerate(ts):
            q, d = at(p, np.array(t)); a0 = np.radians(ang[0] + (ang[1] - ang[0]) * t)
            for sd in ((sg, -sg) if mode == 'opp' else ((sg if j % 2 else -sg),)):
                a = a0 * sd * rng.uniform(.7, 1.3) + rng.normal(0, .12); dd = np.array([d[0] * np.cos(a) + d[1] * np.sin(a), d[1] * np.cos(a) - d[0] * np.sin(a), lift + rng.normal(0, .12)]); l = L * s ** .3 * (1 - sz * abs(t - .55) * 1.4) * rng.uniform(.78, 1.14)
                leaf(G, sc, rng, q + [0, 0, .004 + .02 * rng.uniform()], dd, [rng.normal(0, tilt), rng.normal(0, tilt), 1], l, droop)
        for k in range(tip): q, d = at(p, np.array(1.)); a = (k - (tip - 1) / 2) * .55 + rng.normal(0, .15); leaf(G, sc, rng, q, [d[0] * np.cos(a) + d[1] * np.sin(a), d[1] * np.cos(a) - d[0] * np.sin(a), .06], [rng.normal(0, tilt), rng.normal(0, tilt), 1], L * rng.uniform(.8, 1.08), droop)
    return G
def pinnate(rng, sc, S=.40, n=5, L=.17, pairs=10, lf=.03, asp=.36, wood=WOOD, term=True, droop=.3, spur=.6, bip=0.):
    """Compound leaves (locust, ash, walnut): leaflets in pairs along a stalk."""
    G = Geo(S * .93); main = twig(rng, [0, 0, 0], [0, 1, .05], S * .80, bend=rng.normal(0, .3), zig=.08); stick(G, main, np.linspace(.0024, .0014, len(main)), wood)
    for k in range(n):
        t = .15 + .85 * (k + rng.uniform(.1, .7)) / n; q, d = at(main, np.array(min(t, 1.))); a = np.radians(rng.uniform(25, 75)) * (1 if k % 2 else -1) * (1 if k < n - 1 else .15); dd = np.array([d[0] * np.cos(a) + d[1] * np.sin(a), d[1] * np.cos(a) - d[0] * np.sin(a), .12]); l = L * rng.uniform(.8, 1.15); r = twig(rng, q + [0, 0, .01 * k], dd, l, 14, wig=.025, bend=rng.normal(0, .45)); r[:, 2] -= droop * l * np.linspace(0, 1, len(r)) ** 2; stick(G, r, np.linspace(.0011, .0005, len(r)), (.075, .105, .03)); rid = rng.uniform(); m = pairs + rng.integers(-1, 2)
        for j in range(m):
            tt = .14 + .84 * (j + .5) / m; q, d = at(r, np.array(tt))
            for sd in (1, -1): b = np.radians(rng.uniform(58, 80)) * sd; leaf(G, sc, rng, q, [d[0] * np.cos(b) + d[1] * np.sin(b), d[1] * np.cos(b) - d[0] * np.sin(b), rng.normal(0, .15)], [rng.normal(0, .3), rng.normal(0, .3), 1], lf * (1 - .35 * abs(tt - .5) * 2) * rng.uniform(.85, 1.12), .25, aspect=asp, rnd=(rid + rng.uniform(-.07, .07)) % 1)
        if term: q, d = at(r, np.array(1.)); leaf(G, sc, rng, q, d, [0, .2, 1], lf * .95, .2, aspect=asp, rnd=rid)
    return G
def spruce(rng, S=.46, col=(.030, .052, .022), nl=.016, nw=.0013, step=.030, flat=.45, hang=.0, dens=1500, young=(.050, .080, .026), a2=52, wmax=.36, wood=(.11, .07, .04), taper=1., curve=.1, fwd=1.0):
    """Shoots with needles all round (spruce, fir) or in two rows (hemlock, yew: flat near 0)."""
    G = Geo(); main = twig(rng, [0, 0, 0], [rng.normal(0, .06), 1, 0], S * .97, 16, .035, bend=rng.normal(0, .25)); T = [(main, S)]; m = int(S * .9 / step)
    for k in range(m):
        t = .05 + .87 * (k + rng.uniform(.2, .8)) / m; q, d = at(main, np.array(t)); sg = 1 if k % 2 else -1; a = np.radians(a2 + rng.normal(0, 7)) * sg; l = S * wmax * (1 - t * .82) ** taper * (.35 + .65 * min(1, t / .22)) * rng.uniform(.65, 1.2)
        if l < .02: continue
        b = twig(rng, q, [d[0] * np.cos(a) + d[1] * np.sin(a), d[1] * np.cos(a) - d[0] * np.sin(a), rng.normal(0, .15)], l, 8, .05, bend=-sg * .35); T.append((b, l))
        if l > .10:
            for j in range(int(l / .045)):
                tt = rng.uniform(.25, .8); q2, d2 = at(b, np.array(tt)); a = np.radians(rng.uniform(38, 55)) * (1 if j % 2 else -1); T.append((twig(rng, q2, [d2[0] * np.cos(a) + d2[1] * np.sin(a), d2[1] * np.cos(a) - d2[0] * np.sin(a), 0], l * rng.uniform(.25, .45), 5, .05), l * .35))
    for p, l in T:
        stick(G, p, np.linspace(.0016, .0009, len(p)), wood); n = int(dens * l); t = np.sort(rng.uniform(.0, 1, n)); q, d = at(p, t); s = nz(np.cross(d, [0, 0, 1.])); u = np.cross(s, d); ph = rng.uniform(0, 6.283, n); cs = np.cos(ph)[:, None]; sn = (np.sin(ph) * flat + .15 * (1 - flat))[:, None]; dd = nz(d * fwd * rng.uniform(.55, 1.0, (n, 1)) + nz(s * np.sign(cs) * np.abs(cs) ** (.4 if flat < .3 else 1) + u * sn)); y = np.clip((t - .72) / .28, 0, 1)[:, None]; needles(G, q, dd, nl * rng.uniform(.75, 1.15, n), nw, np.array(col) * (1 - y) + np.array(young) * y, rng, curve, rng.uniform())
    return G
def pine(rng, S=.42, nl=.105, nw=.0011, fas=5, col=(.036, .066, .034), shoots=6, brush=.13, per=56, spread=(.30, .75), wood=(.10, .07, .045), curve=.5, ends=True):
    """Tufts of long needles in bundles at the ends of the shoots."""
    G = Geo(); main = twig(rng, [0, 0, 0], [0, 1, .05], S * .66, 12, .04, bend=rng.normal(0, .3)); T = [(main, 1.)]; stick(G, main, np.linspace(.0042, .0026, len(main)), wood)
    for k in range(shoots):
        t = .25 + .72 * (k + rng.uniform(.1, .9)) / shoots; q, d = at(main, np.array(min(t, 1.))); a = np.radians(rng.uniform(32, 62)) * (1 if k % 2 else -1); b = twig(rng, q, [d[0] * np.cos(a) + d[1] * np.sin(a), d[1] * np.cos(a) - d[0] * np.sin(a), rng.uniform(0, .5)], S * rng.uniform(.18, .34) * (1.2 - t * .5), 6, .06, bend=-(1 if k % 2 else -1) * .3); stick(G, b, np.linspace(.0026, .0018, len(b)), wood); T.append((b, .85))
    for p, s in T:
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); n = int(per * s); t = 1 - rng.uniform(0, 1, n) ** 1.3 * min(brush / ln, 1.); q, d = at(p, t); ax = nz(np.cross(d, [.2, .1, 1.])); bx = np.cross(ax, d); ph = rng.uniform(0, 6.283, n)[:, None]; r = ax * np.cos(ph) + bx * np.sin(ph); fw = rng.uniform(*spread, (n, 1)); rid = rng.uniform()
        for f in range(fas): needles(G, q, nz(d * (1 - fw * .75) + r * fw + rng.normal(0, .085, (n, 3))), nl * rng.uniform(.8, 1.1, n), nw, col, rng, curve, (rid + rng.uniform(-.1, .1, n)) % 1)
    return G
def sprig(rng, sc, S, i=None, wood=WOOD, n=1, ang=0.):
    """A scanned sprig used whole (box, arborvitae)."""
    G = Geo(S * .93)
    for k in rng.permutation(n):
        m = k - (n - 1) / 2; a = m * ang + rng.normal(0, .04); l = S * (1. if n == 1 else .86 - .13 * abs(m)) * rng.uniform(.88, 1.)
        for _ in range(6):                           # shorter until the whole sprig fits the cell
            f0 = len(G.v); leaf(G, sc, rng, [0, .16 * S * (1 - abs(m) / n) * (n > 1), .006 * k], [np.sin(a), np.cos(a), .02], [rng.normal(0, .12), rng.normal(0, .12), 1], l, .12, .05, i); l *= .86
            if len(G.v) > f0: break
    return G

# ---------------------------------------------------------------- drawing
VS = '''#version 330
uniform mat4 M; in vec3 p, n, t, b; in vec2 uv; in float r; in vec3 c; in float k; out vec3 N, T, B, C; out vec2 U; out float R; flat out float K;
void main(){ gl_Position = M * vec4(p, 1.); N = n; T = t; B = b; U = uv; R = r; C = c; K = k; }'''
FS = '''#version 330
uniform sampler2D tc, tn; uniform mat3 Rz; uniform int layers; in vec3 N, T, B, C; in vec2 U; in float R; flat in float K; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ vec3 n = normalize(N), a = C; float q = 1.; if (K < .5) { vec4 c = texture(tc, U); if (c.a < .5) discard; a *= c.rgb; vec3 m = texture(tn, U).xyz; n = normalize(normalize(T) * m.x + normalize(B) * m.y + n * max(m.z, .3)); }
  else q = K < 1.5 ? 0. : .25; if (!gl_FrontFacing) n = n.z < 0. ? -n : n; n = Rz * n; n.z = max(n.z, .05); n = normalize(n);
  if (layers == 1) { o0 = vec4(1., K > .5 && K < 1.5 ? 1. : 0., 0., 1.); o1 = vec4(0.); return; } o0 = vec4(a, 1.); o1 = vec4(n.xy * .5 + .5, R, q); }'''
class Painter:
    def __init__(s): s.ctx = moderngl.create_context(standalone=True, backend='egl', require=330); s.p = s.ctx.program(vertex_shader=VS, fragment_shader=FS); s.ctx.enable(moderngl.DEPTH_TEST); s.tex = {}
    def bind(s, sc):
        if sc is None: return
        if id(sc) not in s.tex:
            a = s.ctx.texture((sc.w, sc.h), 4, sc.color.tobytes(), dtype='f4'); b = s.ctx.texture((sc.w, sc.h), 3, sc.normal.tobytes(), dtype='f4')
            for t in (a, b): t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8.
            s.tex[id(sc)] = (a, b)
        a, b = s.tex[id(sc)]; a.use(0); b.use(1); s.p['tc'] = 0
        if 'tn' in s.p: s.p['tn'] = 1
    def draw(s, G, sc, size, side, centre=False, ss=4):
        """side: edge of the square cell in metres. The twig goes along the diagonal."""
        W = size * ss; s.bind(sc); cs = np.sqrt(.5); R = np.array([[cs, cs, 0], [-cs, cs, 0], [0, 0, 1]]); O = np.array([0., 0., 0.]) if not centre else np.array([side / 2, side / 2, 0]); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = O; V = np.eye(4); V[0, 0] = V[1, 1] = 2 / side; V[0, 3] = V[1, 3] = -1; V[2, 2] = -1 / (side * 1.5); s.p['M'].write((V @ M).T.astype('f4').tobytes()); s.p['Rz'].write(R.T.astype('f4').tobytes())
        vb = s.ctx.buffer(np.concatenate(G.v).tobytes()); ib = s.ctx.buffer(np.concatenate(G.f).astype('i4').tobytes()); va = s.ctx.vertex_array(s.p, [(vb, '3f 3f 3f 3f 2f 1f 3f 1f', 'p', 'n', 't', 'b', 'uv', 'r', 'c', 'k')], ib); T = [s.ctx.texture((W, W), 4, dtype='f2') for _ in range(2)]; fb = s.ctx.framebuffer(T, s.ctx.depth_renderbuffer((W, W))); fb.use(); fb.clear(0, 0, 0, 0); s.p['layers'] = 0; s.ctx.enable(moderngl.DEPTH_TEST); s.ctx.disable(moderngl.BLEND); va.render()
        a, b = [np.frombuffer(t.read(), 'f2').reshape(W, W, 4).astype(np.float32) for t in T]; fb.clear(0, 0, 0, 0); s.p['layers'] = 1; s.ctx.disable(moderngl.DEPTH_TEST); s.ctx.enable(moderngl.BLEND); s.ctx.blend_func = moderngl.ONE, moderngl.ONE; va.render(); l = np.frombuffer(T[0].read(), 'f2').reshape(W, W, 4).astype(np.float32); s.ctx.disable(moderngl.BLEND)
        for x in (va, vb, ib, fb, *T): x.release()
        b[..., 3] *= np.exp(-.75 * np.maximum(l[..., 0] - 1, 0)); m = a[..., 3]; box = lambda x: x.reshape(size, ss, size, ss, -1).mean((1, 3)); al = box(m[..., None])[..., 0]; d = np.maximum(al, 1e-5)[..., None]; return box(a[..., :3] * m[..., None]) / d, al, box(b * m[..., None]) / d

def fill(x, a):
    """Push the colours outwards under the cutout, so that no dark rim shows."""
    w = (a > .02).astype(np.float32); X = [x * w[..., None]]; Wt = [w]
    while X[-1].shape[0] > 1: n = X[-1].shape[0] // 2; X.append(X[-1].reshape(n, 2, n, 2, -1).sum((1, 3))); Wt.append(Wt[-1].reshape(n, 2, n, 2).sum((1, 3))); s = np.maximum(Wt[-1], 1e-9); k = np.minimum(1, 1 / s); X[-1] = X[-1] * k[..., None]; Wt[-1] = Wt[-1] * k
    y = X[-1] / np.maximum(Wt[-1], 1e-9)[..., None]
    for i in range(len(X) - 2, -1, -1): y = np.repeat(np.repeat(y, 2, 0), 2, 1); w = np.clip(Wt[i], 0, 1)[..., None]; y = X[i] / np.maximum(Wt[i], 1e-9)[..., None] * (w > 0) + y * (w == 0)
    return y
def save(name, A, al, B):
    """Mips by hand: colours averaged under coverage, alpha scaled so that every level covers as much as the first one at the 0.5 cut."""
    A = fill(A, al); B = fill(B, al); cov = (al > .5).mean(); lv = 0; w = np.maximum(al, .004)[..., None]
    while True:
        k = 1.
        if lv:
            lo, hi = .2, 6.
            for _ in range(22):
                k = (lo + hi) / 2
                if (al * k > .5).mean() < cov: lo = k
                else: hi = k
        a = np.clip(al * k, 0, 1); cv2.imwrite(f'{OUT}{name}a.{lv}.png', np.dstack([(srgb(np.clip(A[..., ::-1], 0, 1)) * 255), a * 255]).round().astype(np.uint8)); cv2.imwrite(f'{OUT}{name}b.{lv}.png', np.dstack([np.clip(B[..., [2, 1, 0, 3]], 0, 1) * 255]).round().astype(np.uint8))
        n = al.shape[0] // 2
        if n < 1: break
        q = lambda x: x.reshape(n, 2, n, 2, -1).sum((1, 3)); W = q(w); A = q(A * w) / W; B = q(B * w) / W; al = q(al[..., None])[..., 0] / 4; w = np.maximum(al, .004)[..., None]; lv += 1
    return cov

def fan(green=(.075, .118, .034)):
    """Ginkgo: no scan to be had, so drawn: a fan with a wavy edge, a cleft and veins that fork from the stalk."""
    s = Scan.__new__(Scan); n = 1024; s.w = s.h = n; s.boxes = []; rgb = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32); nor = np.dstack([np.zeros((n, n, 2)), np.ones((n, n))]).astype(np.float32); r = np.random.default_rng(3)
    for k in range(4):
        m = n // 2; Y, X = np.mgrid[0:m, 0:m] / m; x, y = X - .5, 1 - Y - .02; bx = x - .03 * np.sin(y * 6 + k); py = y - .34; a = np.arctan2(bx, py); d = np.hypot(bx, py); w = 1.02 + .13 * r.uniform(-1, 1); edge = .50 + .022 * np.sin(a * 13 + k * 2) + .012 * np.sin(a * 29 + k) - .10 * np.exp(-(a / .055) ** 2) * (k != 2) - .05 * np.exp(-((a - .5) / .05) ** 2) * (k % 2); blade = (d < edge) & (np.abs(a) < w) & (d > .004); stalk = (np.abs(bx) < .008) & (y > .0) & (y < .36); A = cv2.GaussianBlur((blade | stalk).astype(np.float32), (0, 0), .8)
        q = np.sin(a * 150) * .5 + np.sin(a * 75 + 1) * .3; L = 1 + .10 * q * np.clip(d * 5, 0, 1) - .10 * np.clip((d - edge + .05) / .05, 0, 1); yy, xx = slice(m * (k // 2), m * (k // 2) + m), slice(m * (k % 2), m * (k % 2) + m); rgb[yy, xx] = L[..., None] * np.array(green); al[yy, xx] = A; nor[yy, xx, 0] = -.22 * np.cos(a * 150) * np.clip(d * 5, 0, 1); s.boxes.append(((m * (k % 2) + .02 * m) / n, 1 - (m * (k // 2) + m) / n, (m * (k % 2) + .98 * m) / n, 1 - m * (k // 2) / n, .96))
    s.color = np.dstack([dilate(rgb, al > .5), al])[::-1].astype(np.float32); s.normal = nz(nor)[::-1].astype(np.float32); SC['fan'] = s; return s
SC = {}
def scan(*a, **k):
    key = str((a, sorted(k.items())))
    if key not in SC: SC[key] = Scan(*a, **k)
    return SC[key]
maple = lambda **k: scan('LeafSet010', 0, **k)
KINDS = {   # spray length in metres, how to make one, bough diameter in metres
    'maple': (.58, lambda r: broad(r, maple(keep=.8, hue=.5), .58, .150, .075, 'opp', 4, (72, 40), .12, .38, .28, tip=1), 1.5),
    'oak': (.70, lambda r: broad(r, scan('LeafSet030', 270, pick=(4, 5, 0, 12, 13, 14), green=(.050, .082, .028), keep=.35, hue=0.), .70, .185, .042, 'whorl', 5, (76, 32), .15, .3, .32, tip=3, wr=.0028), 1.7),
    'redmaple': (.52, lambda r: broad(r, scan('LeafSet028', 90, pick=(4, 7, 10, 3, 11, 15), green=(.058, .094, .033), keep=.4, hue=0.), .52, .128, .066, 'opp', 4, (70, 38), .12, .38, .3, wood=(.13, .055, .04), tip=1), 1.45),
    'elm': (.58, lambda r: broad(r, scan('LeafSet014', 0, green=(.054, .090, .030), keep=.7, hue=.4), .58, .092, .032, 'alt', 7, (62, 36), .08, .3, .22, tip=1, zig=.14, wr=.0018), 1.55),
    'plane': (.76, lambda r: broad(r, maple(green=(.064, .100, .034), keep=.7, hue=.4), .76, .215, .075, 'alt', 4, (74, 34), .10, .35, .3, tip=1, wr=.0032), 1.8),
    'apple': (.32, lambda r: broad(r, scan('LeafSet003', 0, pick=(1, 2, 3), green=(.053, .083, .032), keep=.7, hue=.4), .32, .068, .020, 'whorl', 5, (76, 30), .10, .3, .34, tip=2, wr=.0018), 1.0),
    'locust': (.58, lambda r: pinnate(r, scan('LeafSet024', 0, pick=(0, 1, 2, 4), green=(.070, .108, .032), keep=.6, hue=.3), .58, 12, .175, 11, .031, .38, droop=.35), 1.5),
    'spruce': (.62, lambda r: spruce(r, S=.62, step=.028, nl=.017, nw=.0017, dens=1300), 1.4),
    'hemlock': (.56, lambda r: spruce(r, S=.56, col=(.026, .047, .020), young=(.044, .074, .024), nl=.0115, nw=.0017, step=.021, flat=.10, dens=1150, a2=50, wmax=.40, wood=(.09, .06, .04), curve=.05, fwd=.55), 1.3),
    'blackpine': (.56, lambda r: pine(r, S=.56, nl=.128, nw=.0017, fas=2, col=(.025, .046, .021), shoots=9, brush=.17, per=95, spread=(.35, .95), curve=.25, wood=(.12, .09, .06)), 1.4),
    'cedar': (.34, lambda r: sprig(r, scan('LeafSet019', 270, green=(.040, .068, .022), keep=.6, hue=.5), .34, n=5, ang=.30), 1.0),
    'linden': (.52, lambda r: broad(r, scan('LeafSet004', 0, green=(.054, .092, .030), keep=.7, hue=.4), .52, .115, .038, 'alt', 6, (64, 36), .08, .4, .28, tip=1, zig=.12, wr=.0018), 1.45),
    'pinoak': (.58, lambda r: broad(r, scan('LeafSet030', 270, pick=(0, 1, 2, 3, 8, 9, 10, 11), green=(.050, .084, .028), keep=.35, hue=0.), .58, .135, .036, 'whorl', 6, (76, 32), .12, .3, .32, tip=3, wr=.0022), 1.5),
    'cherry': (.46, lambda r: broad(r, scan('LeafSet007', 90, pick=(0, 1, 2, 5), green=(.055, .086, .032), keep=.6, hue=.2), .46, .105, .032, 'whorl', 5, (72, 30), .10, .55, .3, tip=2, wr=.0019), 1.3),
    'birch': (.46, lambda r: broad(r, scan('LeafSet001', 0, green=(.058, .096, .031), keep=.7, hue=.4), .46, .075, .027, 'alt', 7, (62, 36), .06, .55, .3, tip=1, zig=.10, wr=.0013), 1.35),
    'ginkgo': (.42, lambda r: broad(r, fan(), .42, .085, .022, 'whorl', 5, (78, 30), .08, .3, .36, tip=3, wr=.0024), 1.25),
    'pinnate': (.66, lambda r: pinnate(r, scan('LeafSet003', 0, pick=(1, 2, 3), green=(.056, .092, .031), keep=.7, hue=.4), .66, 9, .30, 4, .098, .38, droop=.45), 1.7),
    'beech': (.52, lambda r: broad(r, scan('LeafSet024', 0, pick=(0, 1, 2, 3, 4, 5), green=(.055, .092, .029), keep=.7, hue=.4), .52, .088, .031, 'alt', 7, (60, 36), .07, .2, .2, tip=1, zig=.12, wr=.0016), 1.4),
    'magnolia': (.48, lambda r: broad(r, scan('LeafSet022', 0, pick=(1, 2, 4), green=(.052, .088, .029), keep=.6, hue=.3), .48, .150, .048, 'whorl', 3, (72, 30), .12, .3, .3, tip=2, wr=.0028), 1.3),
    'yew': (.26, lambda r: spruce(r, S=.26, col=(.020, .040, .015), young=(.040, .070, .020), nl=.020, nw=.0025, step=.020, flat=.12, dens=1050, a2=48, wmax=.42, wood=(.09, .06, .035), curve=.06, fwd=.5), .7),
    'box': (.15, lambda r: sprig(r, scan('LeafSet002', 0, green=(.046, .082, .022), keep=.8, hue=.5), .15, n=5, ang=.34), .45),
    'rhodo': (.34, lambda r: broad(r, scan('LeafSet022', 0, pick=(1, 2, 4, 5), green=(.034, .062, .022), keep=.6, hue=.3), .34, .125, .022, 'whorl', 3, (84, 34), .30, .5, .3, tip=3, wr=.0032), .95),
    'lance': (.36, lambda r: broad(r, scan('LeafSet001', 0, pick=(0, 2, 3, 5), green=(.055, .096, .028), keep=.7, hue=.4), .36, .078, .030, 'opp', 4, (58, 32), .06, .25, .3, tip=1, wr=.0017), 1.0),
    'whitepine': (.58, lambda r: pine(r, S=.58, shoots=9), 1.45),
}
META = {}
def make(kind):
    S, f, D = KINDS[kind]; rng = np.random.default_rng(zlib.crc32(kind.encode())); PT = make.pt = getattr(make, 'pt', None) or Painter(); sp = [f(rng) for _ in range(6)]; sc = list(SC.values())[-1] if SC else None
    for lod, size, n in ((0, 512, 4), (1, 256, 4)):
        A = np.zeros((size * 2, size * 2, 3), np.float32); al = np.zeros((size * 2, size * 2), np.float32); B = np.zeros((size * 2, size * 2, 4), np.float32)
        for i in range(4):
            if lod == 0: g = sp[i]; side = S * .93 if g.side else S / np.sqrt(2) * 1.06; r = PT.draw(g, sc, size, side)
            else:                                  # a bough: sprays on a branching stem, all sides, gaps between
                g = Geo(); m = int(14 * (D / 1.3) ** 2 * (.42 / S) ** 1.6)
                for j in range(m):
                    a = 2.39996 * j + rng.normal(0, .3); rr = D * .5 * np.sqrt((j + .3) / m) * rng.uniform(.75, 1.02); o = np.array([rr * np.cos(a), rr * np.sin(a), rng.normal(0, .06)]); b = a + rng.normal(0, .7); d = np.array([np.cos(b), np.sin(b), rng.normal(0, .3)]); s_, d_, n_ = frame(d, np.array([rng.normal(0, .4), rng.normal(0, .4), 1])); g.merge(sp[rng.integers(6)], np.stack([s_, d_, n_], 1), o - d_ * S * .62, 1., rng.uniform())
                r = PT.draw(g, sc, size, D * 1.22, True)
            y, x = size * (i // 2), size * (i % 2); A[y:y + size, x:x + size] = r[0]; al[y:y + size, x:x + size] = r[1]; B[y:y + size, x:x + size] = r[2]
        # keep a clear border so that neighbours never bleed in
        for q in (0, size): al[q:q + 1] = 0; al[:, q:q + 1] = 0; al[q + size - 1:q + size] = 0; al[:, q + size - 1:q + size] = 0
        c = save(f'{kind}_{lod}', A, al, B); META.setdefault(kind, {})[lod] = dict(diag=round(float(side * np.sqrt(2) if lod == 0 else D * 1.22 * np.sqrt(2)), 4), cover=round(float((al > .5).mean()), 4)); META[kind]['lum'] = round(float(A[al > .5].mean(0) @ [.3, .59, .11]), 4); print(kind, lod, 'cover %.2f' % c, 'albedo', (A[al > .5].mean(0)).round(3), flush=True)
if __name__ == '__main__':
    import json
    for k in sys.argv[1:] or KINDS: SC.clear(); META.clear(); make(k); make.pt.tex.clear(); json.dump(META[k], open(OUT + k + '.json', 'w'))
