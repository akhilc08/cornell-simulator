"""Backpacks modelled in full (zips with teeth, stitching, piping, webbing, buckles, creased cloth) and baked onto light meshes.
   blender -b -P pack.py -- out_dir [size]      writes pack{0,1,2}.npz (mesh, metres, back at z = 0, bottom at y = 0) and pack{k}_{color,normal,rough}.png, plus preview jpgs"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rb import *
import numpy as np
out = args()[0]; SIZE = int(args()[1]) if len(args()) > 1 else 1024; KINDS = [int(v) for v in args()[2:]] or [0, 1, 2]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(3)
CLOTH, TAPE, COIL, WEB, PLASTIC, LEATHER, LABEL, MESH, METAL, CORD = [(.35,) * 3, (.085,) * 3, (.03,) * 3, (.075,) * 3, (.022,) * 3, (.2, .115, .058), (.27, .16, .08), (.06,) * 3, (.33, .33, .34), (.03,) * 3]
ROUGH = {CLOTH: .86, TAPE: .8, COIL: .4, WEB: .72, PLASTIC: .32, LEATHER: .62, LABEL: .55, MESH: .85, METAL: .28, CORD: .7}
_perm = np.random.default_rng(11).permutation(256); _perm = np.r_[_perm, _perm]; _grad = np.random.default_rng(12).normal(size=(256, 3)); _grad /= np.linalg.norm(_grad, axis=1, keepdims=True)
def noise(p):
    """gradient noise for many points at once, about -1..1"""
    p = np.asarray(p, float); i = np.floor(p).astype(int); f = p - i; i &= 255; w = f * f * f * (f * (f * 6 - 15) + 10); o = np.zeros(len(p))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): g = _grad[_perm[_perm[_perm[i[:, 0] + a & 255] + i[:, 1] + b & 255] + i[:, 2] + c & 255]]; o += (g * (f - [a, b, c])).sum(1) * (w[:, 0] if a else 1 - w[:, 0]) * (w[:, 1] if b else 1 - w[:, 1]) * (w[:, 2] if c else 1 - w[:, 2])
    return o * 1.5
class Shell:
    """soft box: rounded rectangle sections from bottom to top; u around (0 = right side, .25 = back, .5 = left, .75 = front), v up. Back at z = 0, front at -d."""
    def __init__(s, w, h, d, n=4.2, top=.3, taper=.74, bulge=.06, at=(0, 0, 0), crease=1., seed=0., sag=0.): s.w, s.h, s.d, s.n, s.top, s.taper, s.bulge, s.at, s.crease, s.seed, s.sag = w, h, d, n, top, taper, bulge, np.array(at, float), crease, seed, sag
    def smooth(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); g = u * 2 * np.pi; c, q = np.cos(g), np.sin(g); sx, sz = np.sign(c) * np.abs(c) ** (2 / s.n), np.sign(q) * np.abs(q) ** (2 / s.n); k = np.sqrt(np.maximum(0, 1 - np.clip((v - (1 - s.top)) / s.top, 0, 1) ** 2.6)) ** .8; kb = 1 - .5 * np.clip(1 - v / .05, 0, 1) ** 2.2; dd = s.d * (1 + (s.taper - 1) * v) * (1 + s.bulge * np.sin(np.pi * np.minimum(1, v * 1.25))); ww = s.w * (1 - .07 * v)
        return np.stack([sx * ww / 2 * np.maximum(k, .015) * kb, v * s.h, -dd / 2 + sz * dd / 2 * np.maximum(k, .03) * kb], -1)
    def __call__(s, u, v, lift=0.):
        e = 2e-3; p = s.smooth(u, v); n = np.cross(s.smooth(np.asarray(u) + e, v) - s.smooth(np.asarray(u) - e, v), s.smooth(u, np.clip(np.asarray(v) + e, 0, .999)) - s.smooth(u, np.clip(np.asarray(v) - e, 0, .999))); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12; c = np.array([0, s.h * .45, -s.d / 2]); n *= np.sign(((p - c) * n).sum(-1, keepdims=True) + 1e-9); return p + n * (s.folds(p) * s.crease + np.asarray(lift)[..., None] if np.ndim(lift) else s.folds(p)[..., None] * s.crease + lift) + s.at if not np.ndim(lift) else p + n * (s.folds(p)[..., None] * s.crease + np.asarray(lift)[..., None]) + s.at
    def folds(s, p):
        """creases: long soft buckles across the load, finer ones near the corners"""
        q = p.reshape(-1, 3); a = noise(q * [9, 21, 9] + [s.seed, 0, 0]); b = 1 - np.abs(noise(q * [17, 34, 17] + [5, s.seed, 0])) * 2; c = noise(q * 60 + [0, s.seed, 0]); return (a * .0042 + np.maximum(0, b - .62) * .0052 + c * .0006).reshape(p.shape[:-1])
hi = []
def mesh(name, p, f, col, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(p).tolist(), [], f if isinstance(f, list) else np.asarray(f).tolist()); m.polygons.foreach_set('use_smooth', [smooth] * len(m.polygons)); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); a = m.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.asarray(col, float); c = np.repeat(c[None], len(p), 0) if c.ndim == 1 else c; r = ROUGH.get(tuple(np.round(c[0], 4)), .8); a.data.foreach_set('color', np.c_[c, np.full(len(c), r)].ravel()); hi.append(o); return o
def quads(r, c, close=True): i = np.arange(r * c).reshape(r, c); k = np.arange(c if close else c - 1); return np.stack([i[:-1][:, k], i[:-1][:, (k + 1) % c], i[1:][:, (k + 1) % c], i[1:][:, k]], -1).reshape(-1, 4)
def skin(sh, name, col, rows=150, cols=420, v0=0., v1=.998, colour=None):
    v = v0 + (v1 - v0) * np.linspace(0, 1, rows); U, V = np.meshgrid(np.linspace(0, 1, cols, endpoint=False), v); P = sh(U, V); f = quads(rows, cols); C = np.repeat(np.array(col, float)[None], U.size, 0) if colour is None else colour(U, V, P).reshape(-1, 3); m = len(C); Q = np.vstack([P.reshape(-1, 3), P[0].mean(0), P[-1].mean(0)]); C = np.vstack([C, C[:1], C[-1:]]); k = np.arange(cols); k2 = (k + 1) % cols; e = (rows - 1) * cols; f = [list(q) for q in f] + [[m, int(b), int(a)] for a, b in zip(k, k2)] + [[m + 1, int(e + a), int(e + b)] for a, b in zip(k, k2)]; return mesh(name, Q, f, C)
def along(sh, u, v, n):
    """even steps on the surface along a (u, v) polyline: points, tangents, normals"""
    t = np.linspace(0, 1, 1500); U, V = np.interp(t, np.linspace(0, 1, len(u)), u), np.interp(t, np.linspace(0, 1, len(v)), v); p = sh(U, V); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; w = np.linspace(0, s[-1], n); U, V = np.interp(w, s, U), np.interp(w, s, V); p = sh(U, V); q = sh(U, V, .004); nn = q - p; nn /= np.linalg.norm(nn, axis=1, keepdims=True); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; return p, T, nn, s[-1]
def strip(name, p, T, n, half, lift, th, col):
    b = np.cross(T, n); b /= np.linalg.norm(b, axis=1, keepdims=True); half = np.broadcast_to(half, (len(p),))[:, None]; sec = [(-1, 0), (-.96, 1), (.96, 1), (1, 0)]; P = np.stack([p + b * half * a + n * (lift + th * h) for a, h in sec], 1); mesh(name, P.reshape(-1, 3), quads(len(p), 4, False), col)
def pipe(name, p, r, col, sides=10): 
    T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; a = np.cross(T, [.13, .96, .22]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); g = np.linspace(0, 2 * np.pi, sides, endpoint=False); mesh(name, (p[:, None] + r * (np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None])).reshape(-1, 3), quads(len(p), sides), col)
def boxes(name, c, X, Y, Z, col):
    """many small boxes at once; X, Y, Z half axes per box"""
    k = np.array([[a, b, d] for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], float); P = c[:, None] + k[None, :, :1] * X[:, None] + k[None, :, 1:2] * Y[:, None] + k[None, :, 2:] * Z[:, None]; f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); mesh(name, P.reshape(-1, 3), (f[None] + np.arange(len(c))[:, None, None] * 8).reshape(-1, 4), col, False)
def zipper(sh, u, v, name, pull=(.02,), half=.0125):
    p, T, n, L = along(sh, u, v, 260); strip(name + 'tape', p, T, n, half, .0012, .0008, TAPE); k = int(L / .0026); q, T2, n2, _ = along(sh, u, v, k); b = np.cross(T2, n2); s = np.where(np.arange(k) % 2, 1, -1)[:, None]; boxes(name + 'teeth', q + n2 * .0032 + b * s * .0011, T2 * .00085, b * .0022, n2 * .0013, COIL)
    for o in (-1, 1): seam(sh, None, None, name + 'st%d' % o, frame=(p, T, n), side=o * half * .82, lift=.0024, col=TAPE)
    for f in pull:
        i = min(259, max(0, int(f * 259))); e = p[i]; bt = np.cross(T[i], n[i]); boxes(name + 'slider', (e + n[i] * .0055)[None], T[i][None] * .0065, bt[None] * .0046, n[i][None] * .0024, METAL); down = np.array([0, -1., 0]) - n[i] * (np.array([0, -1., 0]) @ n[i]); down /= np.linalg.norm(down); w = np.cross(down, n[i]); g = np.linspace(0, 1, 12)[:, None]; c = e + n[i] * .0085 + down * g * .034 + n[i] * np.sin(g * 3) * .002; strip(name + 'pull', c, np.repeat(down[None], 12, 0), np.repeat(n[i][None], 12, 0), .0036, 0, .0022, CORD)
def seam(sh, u, v, name, side=0., lift=.0006, col=(.27,) * 3, frame=None, pitch=.0042):
    p, T, n = frame if frame else along(sh, u, v, 260)[:3]; b = np.cross(T, n); c = p + b * side; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; k = max(4, int(s[-1] / pitch)); w = np.linspace(0, s[-1], k); I = lambda A: np.stack([np.interp(w, s, A[:, a]) for a in range(3)], 1); boxes(name, I(c) + I(n) * lift, I(T) * pitch * .33, I(b) * .00055, I(n) * .0005, col)
def piping(sh, u, v, name, r=.0026, col=(.24,) * 3): p, *_ = along(sh, u, v, 320); pipe(name, p, r, col)
def patch(c, x, y, z, w, h, name, col, round_=.35):
    g = np.linspace(0, 2 * np.pi, 48, endpoint=False); e = 2 / (2 + 6 * (1 - round_)); a, b = np.sign(np.cos(g)) * np.abs(np.cos(g)) ** e, np.sign(np.sin(g)) * np.abs(np.sin(g)) ** e; R = [c + (x * (a * k)[:, None] * w + y * (b * k)[:, None] * h) / 2 + z * t for k, t in ((1.02, -.003), (1.01, .0009), (.97, .0015), (.5, .0014), (.02, .0013))]; mesh(name, np.concatenate(R), quads(5, 48), col); q = c + (x * (a * .88)[:, None] * w + y * (b * .88)[:, None] * h) / 2 + z * .0014; q = np.vstack([q, q[:1]]); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); seam(None, None, None, name + 'st', frame=(q, T, np.repeat(z[None], len(q), 0)), lift=.0004, col=(.5, .4, .27), pitch=.0035)
def buckle(c, x, y, z, name): boxes(name, np.array([c + y * .0085, c - y * .0085, c + x * .0145, c - x * .0145, c + y * .001]) + z * .003, np.array([x * .017, x * .017, x * .0028, x * .0028, x * .0125]), np.array([y * .0025, y * .0025, y * .011, y * .011, y * .0022]), np.repeat(z[None] * .0022, 5, 0), PLASTIC)

def loop(p, n, half, name, col=WEB, th=.0024): T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); strip(name, p, T, n, half, 0, th, col); strip(name + 'b', p, T, -n, half, 0, th, col)
SPEC = [dict(w=.31, h=.455, d=.18, n=4.2, top=.3, taper=.74, bulge=.07), dict(w=.275, h=.385, d=.135, n=8., top=.13, taper=.98, bulge=.05), dict(w=.305, h=.475, d=.2, n=3.6, top=.36, taper=.66, bulge=.1)]
def build(kind):
    sp = SPEC[kind]; H, W, D = sp['h'], sp['w'], sp['d']; M = Shell(**sp, crease=[1., .55, 1.1][kind], seed=kind * 7.); xf, yf, zf = np.array([1., 0, 0]), np.array([0, 1., 0]), np.array([0, 0, -1.])
    base = {0: .2, 1: -1, 2: -1}[kind]
    def body(U, V, P): c = np.repeat(np.array(CLOTH)[None], U.size, 0).reshape(U.shape + (3,)); c *= (1 + .1 * noise(P.reshape(-1, 3) * 30).reshape(U.shape))[..., None]; c[(V < base)] = LEATHER; bk = (U > .1) & (U < .4) & (V < .93); c[bk] = np.array(WEB) * 1.6; return c
    skin(M, 'body', CLOTH, 170, 460, colour=body); ed = np.linspace(0, 1, 40)
    if base > 0: v = np.full(40, base); u = np.linspace(.41, 1.09, 40); piping(M, u, v, 'basepipe', .0018, (.13, .075, .04)); seam(M, u, v - .012, 'baseseam', col=(.5, .4, .27)); seam(M, u, v + .012, 'baseseam2')
    # edge of the back panel and of the front panel
    for uu, r in ((.055, .0028), (.955, .0024)): vv = np.r_[np.linspace(.03, .985, 60), np.linspace(.985, .03, 60)]; u = np.r_[np.full(60, uu), np.full(60, .5 - uu if uu < .5 else 1.5 - uu)]; u = np.where(vv > .93, u, u); piping(M, np.r_[np.full(60, uu), np.linspace(uu, .5 - uu if uu < .5 else 1.5 - uu - 0., 60)] if False else np.full(60, uu), np.linspace(.03, .97, 60), 'pipeR%d' % int(uu * 100), r); piping(M, np.full(60, (.5 - uu) % 1 if uu < .5 else 1.5 - uu), np.linspace(.03, .97, 60), 'pipeL%d' % int(uu * 100), r)
    # main zip: up one side, over the top, down the other
    if kind != 1: a = np.linspace(0, 1, 60); uz = np.r_[np.full(50, .995), np.linspace(.995, .505, 40), np.full(50, .505)]; uz[:50] = .995; vz = np.r_[np.linspace(.36, .9, 50), .9 + .06 * np.sin(np.linspace(0, np.pi, 40)), np.linspace(.9, .36, 50)]; zipper(M, uz, vz, 'main', (.42, .47))
    else: zipper(M, np.r_[np.full(40, .985), np.linspace(.985, .515, 60), np.full(40, .515)], np.r_[np.linspace(.3, .955, 40), np.full(60, .965), np.linspace(.955, .3, 40)], 'main', (.3, .7), .0105)
    # front pocket
    pk = [(W * .87, H * .5, .06, .3, .78, H * .055), (W * .84, H * .43, .036, .14, .92, H * .06), (W * .84, H * .4, .055, .34, .72, H * .05)][kind]; fp = Shell(pk[0], pk[1], pk[2] + .03, 4.6 if kind != 1 else 9, pk[3], pk[4], .1, (0, pk[5], -D * [.93, 1., .95][kind] + .028), 1.2, 3.3 + kind); skin(fp, 'pocket', CLOTH, 110, 380, colour=lambda U, V, P: np.where((V < (base * H - pk[5]) / pk[1])[..., None], np.array(LEATHER), np.array(CLOTH) * 1.0)); u = np.linspace(.96, .54, 80); zipper(fp, u, .74 + .13 * np.sin(np.linspace(0, np.pi, 80)) if kind != 1 else np.full(80, .8), 'pz', (.12,)); piping(fp, np.linspace(.985, .515, 100), .84 + .1 * np.sin(np.linspace(0, np.pi, 100)) if kind != 1 else np.full(100, .93), 'pp', .0022); [seam(fp, np.full(40, uu), np.linspace(.05, .8, 40), 'ps%d' % i) for i, uu in enumerate((.975, .525))]
    if kind == 0: up = Shell(W * .66, H * .2, .034, 5, .3, .85, .1, (0, H * .6, -D * .835 + .012), 1., 9.1); skin(up, 'upper', CLOTH, 60, 260); zipper(up, np.linspace(.95, .55, 60), .7 + .1 * np.sin(np.linspace(0, np.pi, 60)), 'uz', (.85,), .0105)
    if kind == 0: p = np.array([0, H * .845, 0.]); pp = M(np.array([.75]), np.array([.845]), .001)[0]; patch(pp, xf, yf - zf * .0, zf, .062, .034, 'label', LABEL, .2)
    if kind == 1: pp = fp(np.array([.75]), np.array([.42]), .001)[0]; patch(pp, xf, yf, zf, .052, .052, 'label', LABEL, 1.)
    if kind == 2:   # elastic cord laced over the front
        L = [(.86, .5), (.64, .6), (.86, .7), (.64, .8), (.86, .88)]; pts = []; [pts.extend(M(np.linspace(a[0], b[0], 40), np.linspace(a[1], b[1], 40), .006)) for a, b in zip(L[:-1], L[1:])]; pipe('cord1', np.array(pts), .0021, CORD, 8); L = [(1.5 - a, b) for a, b in L]; pts = []; [pts.extend(M(np.linspace(a[0], b[0], 40), np.linspace(a[1], b[1], 40), .0085)) for a, b in zip(L[:-1], L[1:])]; pipe('cord2', np.array(pts), .0021, CORD, 8)
        for a, b in [(.86, .5), (.64, .6), (.86, .7), (.64, .8), (.86, .88), (.64, .5), (.86, .6), (.64, .7), (.86, .8), (.64, .88)]: q = M(np.array([a]), np.array([b]), .0035)[0]; boxes('eye', q[None], xf[None] * .007, yf[None] * .0045, zf[None] * .0022, WEB)
    # side pockets
    for sd, u0 in ((1, 0.), (-1, .5)):
        sp_ = Shell(.034, H * .36, D * .74, 4, .1, 1., .05, (sd * (W / 2 - .008), H * .05, -D * .13), 1.4, 5 + sd); skin(sp_, 'side', MESH if kind != 1 else CLOTH, 70, 220); rim = sp_(np.linspace(0, 1, 120, endpoint=False), np.full(120, .9), .001); pipe('rim', np.vstack([rim, rim[:1]]), .0028, WEB)
        if kind != 1: p, T, n, _ = along(M, np.linspace(u0 + (.06 if sd > 0 else -.06), u0 - (.1 if sd > 0 else -.1), 30), np.full(30, .56), 60); strip('comp', p, T, n, .0095, .002, .002, WEB); buckle(p[34] + n[34] * .003, T[34], np.cross(T[34], n[34]), n[34], 'cb')
    # haul loop, back pad quilting
    a = np.linspace(0, np.pi, 40); y1 = M(np.array([.25]), np.array([.985]))[0][1]
    if kind != 1: p = np.stack([np.cos(a) * .046, y1 - .008 + np.sin(a) * .04, np.full(40, -.016)], 1); n = np.stack([np.cos(a), np.sin(a), 0 * a], 1); loop(p, n, .0115, 'haul')
    else:
        for z in (-D * .3, -D * .7): p = np.stack([np.cos(a) * .062, y1 - .012 + np.sin(a) ** .7 * .058, np.full(40, z)], 1); n = np.stack([np.cos(a), np.sin(a), 0 * a], 1); loop(p, n, .012, 'haul', WEB, .0032)
        p = np.stack([np.linspace(-.022, .022, 12), np.full(12, y1 + .046), np.full(12, -D * .5)], 1); pipe('grip', p, .012, WEB)
    for y in np.linspace(.2, .82, 5): seam(M, np.linspace(.12, .38, 40), np.full(40, y), 'q%.2f' % y, lift=.001, col=(.03,) * 3)
    return M, sp
def low(kind, M, sp):
    """light mesh: the same surfaces without folds, coarse"""
    parts = []; H, W, D = sp['h'], sp['w'], sp['d']
    def add(sh, r, c, v1=.996, cap=True):
        k = sh.crease; sh.crease = .75; v = np.r_[0, .035, np.linspace(.1, .82, r - 6), .9, .955, .985, v1] if r > 8 else np.linspace(0, v1, r); U, V = np.meshgrid(np.linspace(0, 1, c, endpoint=False), v); P = sh(U, V, .0015).reshape(-1, 3); f = [list(q) for q in quads(len(v), c)] + [list(range(c))[::-1], list(range((len(v) - 1) * c, len(v) * c))]; sh.crease = k; parts.append((P, f))
    add(M, 17, 32); pk = [(W * .87, H * .5, .06, .3, .78, H * .055), (W * .84, H * .43, .036, .14, .92, H * .06), (W * .84, H * .4, .055, .34, .72, H * .05)][kind]; add(Shell(pk[0], pk[1], pk[2] + .03, 4.6 if kind != 1 else 9, pk[3], pk[4], .1, (0, pk[5], -D * [.93, 1., .95][kind] + .028), 1.2, 3.3 + kind), 11, 24)
    if kind == 0: add(Shell(W * .66, H * .2, .034, 5, .3, .85, .1, (0, H * .6, -D * .835 + .012), 1., 9.1), 8, 20)
    for sd in (1, -1): add(Shell(.034, H * .36, D * .74, 4, .1, 1., .05, (sd * (W / 2 - .008), H * .05, -D * .13), 1.4, 5 + sd), 6, 14, .98)
    a = np.linspace(0, np.pi, 11); y1 = M(np.array([.25]), np.array([.985]))[0][1]
    for z in ((-.016,) if kind != 1 else (-D * .3, -D * .7)):
        q = np.stack([np.cos(a) * (.046 if kind != 1 else .062), y1 - (.008 if kind != 1 else .012) + np.sin(a) ** (1 if kind != 1 else .7) * (.04 if kind != 1 else .058), np.full(11, z)], 1); n = np.stack([np.cos(a), np.sin(a), 0 * a], 1); R = np.stack([q + np.array([0, 0, 1.]) * s * .0125 + n * t * .0032 for s, t in ((-1, -1), (-1, 1), (1, 1), (1, -1))], 1); parts.append((R.reshape(-1, 3), [list(f) for f in quads(11, 4)]))
    P, F, k = [], [], 0
    for p, f in parts: P.append(p); F += [[i + k for i in q] for q in f]; k += len(p)
    m = bpy.data.meshes.new('low'); m.from_pydata(np.concatenate(P).tolist(), [], F); o = bpy.data.objects.new('low', m); bpy.context.scene.collection.objects.link(o); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); bpy.context.view_layer.objects.active = o; [x.select_set(False) for x in bpy.data.objects]; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.006, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); return o

def look(pos, at, fov):
    c = camera(pos, at, fov); f = (Vector(at) - Vector(pos)).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); u = r.cross(f); c.matrix_world = Matrix(((r.x, u.x, -f.x, pos[0]), (r.y, u.y, -f.y, pos[1]), (r.z, u.z, -f.z, pos[2]), (0, 0, 0, 1)))
for kind in KINDS:
    bpy.ops.wm.read_factory_settings(use_empty=True); hi.clear(); s = stage(640, 640, 24, sun=3.2); [setattr(o, 'rotation_euler', (math.radians(-38), math.radians(28), 0)) for o in bpy.data.objects if o.type == 'LIGHT']; M, sp = build(kind); H, W, D = sp['h'], sp['w'], sp['d']
    mt = bpy.data.materials.new('hi'); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'; nt.links.new(ca.outputs['Color'], b.inputs['Base Color']); nt.links.new(ca.outputs['Alpha'], b.inputs['Roughness'])
    # weave: fine bump in object space
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = [nt.nodes.new('ShaderNodeTexWave') for _ in range(2)]; mp = nt.nodes.new('ShaderNodeMath'); mp.operation = 'MULTIPLY'; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .16; bp.inputs['Distance'].default_value = .0008
    for w, d in zip(wv, ('DIAGONAL', 'Y')): w.bands_direction = d; w.inputs['Scale'].default_value = 150; nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    nt.links.new(wv[0].outputs['Fac'], mp.inputs[0]); nt.links.new(wv[1].outputs['Fac'], mp.inputs[1]); nt.links.new(mp.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    for o in hi: o.data.materials.append(mt)
    print('kind', kind, 'high poly', sum(len(o.data.polygons) for o in hi), flush=True)
    look((.62, .62, -1.15), (0, H * .48, -D * .5), 27); render(f'{out}/pack{kind}_hi.jpg')
    lo = low(kind, M, sp); bm = bpy.data.materials.new('bake'); bm.use_nodes = True; lo.data.materials.append(bm); im = {}
    for k in ('color', 'normal', 'rough', 'ao'): im[k] = bpy.data.images.new(k, SIZE, SIZE, alpha=False, float_buffer=True); im[k].colorspace_settings.name = 'Non-Color'
    tx = bm.node_tree.nodes.new('ShaderNodeTexImage'); bm.node_tree.nodes.active = tx; [x.select_set(False) for x in bpy.data.objects]; [o.select_set(True) for o in hi]; lo.select_set(True); bpy.context.view_layer.objects.active = lo; s.cycles.samples = 16; s.render.bake.use_selected_to_active = True; s.render.bake.cage_extrusion = .012; s.render.bake.max_ray_distance = .035; s.render.bake.margin = 10
    px = {}
    for k, ty in (('normal', 'NORMAL'), ('color', 'EMIT'), ('rough', 'ROUGHNESS'), ('ao', 'AO')):
        tx.image = im[k]
        if k == 'color': em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(ca.outputs['Color'], em.inputs['Color']); ot = nt.nodes['Material Output']; nt.links.new(em.outputs[0], ot.inputs['Surface'])
        else: nt.links.new(b.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
        with quiet(): bpy.ops.object.bake(type=ty)
        a = np.empty(SIZE * SIZE * 4, np.float32); im[k].pixels.foreach_get(a); px[k] = a.reshape(SIZE, SIZE, 4)[::-1, :, :3].copy()
    m = lo.data; m.calc_loop_triangles(); nl = len(m.loops); li = np.empty(nl, int); m.loops.foreach_get('vertex_index', li); uv = np.empty(nl * 2); m.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); no = np.empty(nl * 3); m.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); tri = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('loops', tri); co = np.array([v.co for v in m.vertices]); key = np.c_[li, np.round(uv * 8192).astype(int)]; u, first, inv = np.unique(key[tri], axis=0, return_index=True, return_inverse=True); f = tri[first]
    np.savez_compressed(f'{out}/pack{kind}.npz', p=co[li[f]].astype(np.float32), n=no[f].astype(np.float32), uv=uv[f].astype(np.float32), i=inv.reshape(-1, 3).astype(np.int32), size=[W, H, D], **{k: (np.clip(v, 0, 1) * 65535).astype(np.uint16) for k, v in px.items()}); print('kind', kind, 'light mesh', len(inv) // 3, 'tris', len(f), 'verts', flush=True)
    # check: the light mesh with its maps
    for o in hi: o.hide_render = True
    N = bm.node_tree; pb = N.nodes['Principled BSDF']
    def img(k): n = N.nodes.new('ShaderNodeTexImage'); n.image = im[k]; return n
    mx = N.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = .7; N.links.new(img('color').outputs[0], mx.inputs['A']); N.links.new(img('ao').outputs[0], mx.inputs['B']); N.links.new(mx.outputs['Result'], pb.inputs['Base Color']); nm = N.nodes.new('ShaderNodeNormalMap'); N.links.new(img('normal').outputs[0], nm.inputs['Color']); N.links.new(nm.outputs[0], pb.inputs['Normal']); N.links.new(img('rough').outputs[0], pb.inputs['Roughness']); s.cycles.samples = 24
    for v, (px_, py, pz) in enumerate(((.5, .55, -.85), (-.75, .3, -.35))): look((px_ * 1.3, py * 1.1, pz * 1.35), (0, H * .48, -D * .5), 27); render(f'{out}/pack{kind}_lo{v}.jpg')
