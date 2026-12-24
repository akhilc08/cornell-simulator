"""Windows and doors. Each is a spec you build once and put on walls. Local frame: x right, y up from the sill, z out of the wall face (0)."""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Polygon, box as sbox
from .core import *
from .building import Cut
from . import profiles as pf

UP = Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))     # plan frame of an opening: sweep along x, a = outwards, b = up


def resample(P, m):
    """Polyline with exactly m equal segments (even m keeps a pointed apex)."""
    P = arr(P); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = np.linspace(0, L[-1], m + 1); return np.stack([np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])], 1)


def head_path(w, h, head, rise=None, n=24):
    """Head line from the right springing over to the left one."""
    R = opening_ring(w, h, head, rise, n); return R[2:] if head in ('flat', None) else (np.concatenate([R, R[:1]]) if head == 'circle' else R[2:])
def around(w, h, head, rise=None, n=10, foot=0):
    """Path up the right jamb, over the head, down the left: the right-hand side of travel is away from the opening."""
    if head == 'circle': R = circle(0, h / 2, w / 2, 4 * n); return R
    H = head_path(w, h, head, rise, n); return np.concatenate([[(w / 2, foot)], H, [(-w / 2, foot)]])


def rock(g, R, z0, z1, mat, bulge=.035, tint=None, w=None, flat=False):
    """A block with a pitched rock face: sharp margin, broken middle. Only at LOD0, else a plain plate."""
    R = ccw(arr(R)); r = g.rng; t = tone(g, .1) if tint is None else tint
    if g.lod or flat: g.plate(R, z0, z1 + (bulge * .4 if g.lod else 0), mat, tint=t, w=w, bevel=.01); return
    R = np.concatenate([np.stack([a + (b - a) * q for q in np.arange(max(1, int(round(np.linalg.norm(b - a) / .16)))) / max(1, int(round(np.linalg.norm(b - a) / .16)))]) for a, b in seg(R)])
    c = R.mean(0); n = len(R); g.plate(R, z0, z1, mat, front=False, bevel=0, tint=t, w=w); q = c + (R - c) * r.uniform(.62, .86, (n, 1)); hz = r.uniform(.45, 1.1, n) * bulge; P = np.concatenate([np.c_[R, np.full(n, z1)], np.c_[q, z1 + hz], [[*c + r.uniform(-.02, .02, 2), z1 + bulge * r.uniform(.6, 1.15)]]]); i = np.arange(n); j = (i + 1) % n
    I = np.concatenate([np.stack([i, j, n + j], 1), np.stack([i, n + j, n + i], 1), np.stack([n + i, n + j, np.full(n, 2 * n)], 1)]); V = P[I].reshape(-1, 3); fn = unit(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); fn = np.where(fn[:, 2:] < 0, -fn, fn); g.add(V, np.repeat(fn, 3, 0), V[:, :2] + g.uvo(mat), np.arange(len(V)).reshape(-1, 3), mat, t, w)


def tone(g, k=.07): v = 1 + g.rng.uniform(-k, k); return arr([v * (1 + g.rng.uniform(-.02, .02)), v, v * (1 + g.rng.uniform(-.03, .03))])


# ------------------------------------------------------------------ joinery
def panes(R, stile, cols=1, rows=1, bar=.025, bottom=None, top=None):
    """Glass openings of a leaf with outline R."""
    R = ccw(arr(R)); x0, y0, x1, y1 = bbox(R); b = stile if bottom is None else bottom; t = stile if top is None else top; fl = len(R) == 4 and all(min(abs(d)) < 1e-6 for d in seg(R)[:, 1] - seg(R)[:, 0]); X = np.linspace(x0 + stile - bar / 2, x1 - stile + bar / 2, cols + 1); Y = np.linspace(y0 + b - bar / 2, y1 - t + bar / 2, rows + 1) if np.ndim(rows) == 0 else np.concatenate([[y0 + b - bar / 2], y0 + arr(rows), [y1 - t + bar / 2]])
    C = [rect(X[i] + bar / 2, Y[j] + bar / 2, X[i + 1] - bar / 2, Y[j + 1] - bar / 2) for i in range(len(X) - 1) for j in range(len(Y) - 1)]
    if fl: return C
    I = poly(offset(R, -stile)); return [q[0] for c in C for q in polys(poly(c).intersection(I)) if abs(area(q[0])) > .002]


def leaf(g, R, z, th, stile, cols, rows, bar, mat, room, size, org, bottom=None, top=None, frost=0, lit=None, bevel=.004):
    """One sash: frame, glazing bars and its glass."""
    P = panes(R, stile, cols, rows, bar, bottom, top); many = len(P) > 12; S = poly(R).difference(MultiPolygon([Polygon(p) for p in P])); g.plate(S, z - th, z, mat, bevel=0 if many else bevel, hide=None)
    g.glass(offset(ccw(arr(R)), -stile * .6), z - th * .55, size, org=org, lights=None, room=room, frost=frost, lit=lit)


def glazed(g, R, z, kind='sash', lights=(1, 1), fw=.05, bar=.024, mat=None, meet=.5, frost=0, lit=None, size=None, org=None, room=None, transom=None, light_n=None):
    """Fill an outline with joinery and glass at depth z (front of the frame).
    kind: sash (double hung), casement (cols of leaves, transom lights above), fixed, leaded (small quarries drawn by the shader), plate (bare glass)."""
    mat = mat or g.sty['frame']; R = ccw(arr(R)); x0, y0, x1, y1 = bbox(R); size = size or (x1 - x0, y1 - y0); org = org or (x0, y0); cols, rows = lights
    if room is None: g.panes += 1; room = g.panes
    col = mat[1] if isinstance(mat, (tuple, list)) else MATBY[mat]['albedo']
    if g.lod or kind in ('leaded', 'plate'):
        n = (cols, rows if np.ndim(rows) == 0 else len(rows) + 1) if kind != 'sash' else (cols, 2 * max(1, rows)); own = size[0] <= (x1 - x0) * 1.05
        if not own: n = (max(1, round(n[0] * size[0] / (x1 - x0))), max(1, round(n[1] * size[1] / (y1 - y0))))
        if g.lod == 0 and fw: g.plate(poly(R).difference(poly(offset(R, -fw))), z - .05, z, mat, bevel=.004)
        g.glass(R if g.lod or not fw else offset(R, -fw * .6), z - (.02 if g.lod == 0 else 0), size, org=org, lights=n, room=room, bar=0 if kind == 'plate' else bar, frame=(fw if own else bar) if g.lod else 0, color=col if kind != 'leaded' else (.05, .05, .052), frost=frost, lit=lit); return
    if kind == 'sash':
        o = .035; g.plate(poly(R).difference(poly(offset(R, -o))), z - .12, z, mat, bevel=.004); Q = poly(offset(R, -o)); ym = y0 + (y1 - y0) * meet; r = max(1, rows)
        for top, zz in ((True, z - .012), (False, z - .056)):
            q = Q.intersection(sbox(x0, ym - .018, x1, y1) if top else sbox(x0, y0, x1, ym + .018))
            for T in polys(q): leaf(g, tidy(T[0]), zz, .04, .045, cols, r, bar, mat, room, size, org, bottom=.036 if top else .075, top=None if top else .036, frost=frost, lit=lit)
        return
    if kind == 'fixed': leaf(g, R, z, .06, fw, cols, rows, bar, mat, room, size, org, frost=frost, lit=lit); return
    if kind == 'casement':
        m = .055; T = [] if transom is None else [y0 + transom]; X = np.linspace(x0 + fw - m / 2, x1 - fw + m / 2, cols + 1); Y = [y0 + fw - m / 2] + [t for t in T] + [y1 - fw + m / 2]; I = poly(offset(R, -fw)); H = []
        for i in range(cols):
            for j in range(len(Y) - 1): H += [q[0] for q in polys(poly(rect(X[i] + m / 2, Y[j] + m / 2, X[i + 1] - m / 2, Y[j + 1] - m / 2)).intersection(I))]
        g.plate(poly(R).difference(MultiPolygon([Polygon(h) for h in H])), z - .075, z, mat, bevel=.005)
        lc = light_n or (1, max(1, rows))
        for h in H: a = bbox(h); leaf(g, h, z - .014, .04, .036, lc[0], lc[1] if a[3] - a[1] > .45 * (y1 - y0) else max(1, round(lc[1] * (a[3] - a[1]) / (y1 - y0))), bar, mat, room, size, org, frost=frost, lit=lit)
        return
    raise KeyError(f"glazing '{kind}': sash, casement, fixed, leaded, plate")


# ------------------------------------------------------------------ stone round the opening
def sill(g, w, depth, mat=None, h=.13, out=.065, ext=.09, tint=None, y=0):
    """Projecting sill with a weathered top, tucked into the reveal."""
    if g.lod == 2: return
    P = arr([(-depth - .02, -h * .6), (-.02, -h), (out, -h), (out, -.022), (-depth, .012)]) if g.lod == 0 else arr([(0, -h), (out, -h), (out, 0), (-depth, 0)]); g.sweep([(-w / 2 - ext, 0), (w / 2 + ext, 0)], P, mat or g.sty['trim'], F=UP.at(0, 0, y), tint=tint if tint is not None else tone(g), caps=g.lod == 0, wf=lambda X: np.where(X[..., 2] > -.03, .6, .45))


def voussoirs(g, w, h, head, rise=None, d=.3, n=None, mat=None, out=.02, z0=-.06, rough=0, key=0, joint=.006, brick=False):
    """Arch stones (or brick on edge) following the head. key: extra projection of the keystone."""
    H = head_path(w, h, head, rise); L = np.linalg.norm(np.diff(H, axis=0), axis=1).sum(); mat = mat or g.sty['trim']
    if head == 'flat':   # jack arch: splayed joints
        n = n or max(3, int(round(w / .24)) | 1); a = np.linspace(1, -1, n + 1); lo = np.stack([a * w / 2, np.full(n + 1, h)], 1); hi = np.stack([a * (w / 2 + d * .32), np.full(n + 1, h + d)], 1); per = 1
    else:
        n = n or max(3, int(round(L / .3))); n = n | 1 if key or head in ('round', 'segmental') else n + n % 2; per = max(1, int(round(16 / n))) if g.lod == 0 else 1
        if g.lod: n = min(n, 8); n += n % 2 if head == 'pointed' else 0
        lo = resample(H, n * per); hi = offset(lo, d, closed=head == 'circle' and np.allclose(lo[0], lo[-1])) if head != 'circle' else (lo - [0, h / 2]) * (1 + d / (w / 2)) + [0, h / 2]
    if g.lod or brick:
        R = np.concatenate([lo, hi[::-1]]); V, I = tri2d([ccw(tidy(R, colinear=0))]); m = len(lo); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(lo, axis=0), axis=1))]) * (1 + d / max(w, .5))
        if brick:
            S, T = seg(lo, False), seg(hi, False); U = np.stack([s_[:-1], s_[1:]], 1); z = lambda X, q: np.concatenate([X, np.full(X.shape[:2] + (1,), q)], 2); g.quads(z(S, out), z(T, out), (0, 0, 1), (0, 0, 1), np.stack([0 * U, U], 2), np.stack([0 * U + d, U], 2), mat); g.plate(R, z0, out, mat, front=False, bevel=0); return
        g.plate(R, z0, out, mat, bevel=0); return
    for i in range(n):
        a, b = i * per, (i + 1) * per; p, q = lo[a:b + 1].copy(), hi[a:b + 1].copy(); j = joint / 2; t0, t1 = unit(p[1] - p[0]), unit(p[-1] - p[-2]); p[0] += t0 * j; q[0] += t0 * j; p[-1] -= t1 * j; q[-1] -= t1 * j
        k = key and i == n // 2; R = np.concatenate([p, q[::-1]])
        if k: c = (q[0] + q[-1]) / 2 - (p[0] + p[-1]) / 2; R = np.concatenate([p - c * .08, (q + c * .14)[::-1]])
        if rough: rock(g, R, z0, out, mat, rough)
        else: g.plate(R, z0, out + (key if k else 0), mat, bevel=.008, tint=tone(g))


def lintel(g, w, h, mat=None, d=.28, ext=.18, out=.018, z0=-.08, rough=0):
    R = rect(-w / 2 - ext, h, w / 2 + ext, h + d); (rock(g, R, z0, out, mat or g.sty['trim'], rough) if rough else g.plate(R, z0, out, mat or g.sty['trim'], bevel=.01, tint=tone(g)))


def quoins(g, w, h, mat=None, long=.38, short=.22, course=.3, out=.018, z0=-.06, rough=0, y0=0):
    """Long and short blocks up both jambs."""
    if g.lod: [g.plate(rect(*(sorted((sg * w / 2, sg * (w / 2 + (long + short) / 2)))[0], y0), sorted((sg * w / 2, sg * (w / 2 + (long + short) / 2)))[1], h), z0, out, mat or g.sty['trim'], bevel=0) for sg in (-1, 1)]; return
    n = max(1, int(round((h - y0) / course))); c = (h - y0) / n
    for sg in (-1, 1):
        for i in range(n):
            q = long if (i + (sg > 0) * 0) % 2 == 0 else short; a, b = sorted((sg * w / 2, sg * (w / 2 + q))); R = rect(a, y0 + i * c + .003, b, y0 + (i + 1) * c - .003)
            rock(g, R, z0, out, mat or g.sty['trim'], rough) if rough else g.plate(R, z0, out, mat or g.sty['trim'], bevel=.008, tint=tone(g))


class Opening:
    vary = False; w = h = 1.; margin = 0.
    def cuts(s, lod): return []
    def draw(s, g, lod): pass
    def drips(s): return []
    def block(s, v, lo, hi): return (None, None) if hi <= v + .02 or lo >= v + s.h - .02 else (-s.w / 2 - s.margin, s.w / 2 + s.margin)


class Window(Opening):
    """The general window. See the helpers below for the usual kinds."""

    def __init__(s, w, h, head='flat', rise=None, kind='sash', lights=(1, 1), recess=.14, splay=0, frame=None, fw=.05, bar=.024, meet=.5, transom=None, light_n=None, sill=True, surround=None, trim=None, reveal=None, frost=0, lit=None,
                 key=0, arch_d=.3, arch_n=None, rough=0, hood=None, sw=.18, quoin=(.38, .22, .3), sill_h=.13, sill_out=.065, mask=None, brick=None, blind=False):
        s.__dict__.update({k: v for k, v in locals().items() if k not in ('s', 'sill')}); s.sil = sill; s.sur = () if surround is None else (surround,) if isinstance(surround, str) else tuple(surround); s.vary = bool(rough); s.margin = {'architrave': .2, 'stone': sw, 'quoins': quoin[0]}.get(s.sur[0] if s.sur else '', .02)

    def n(s, lod): return (9 if s.w < 2 else 14, 3, 2)[lod]
    def ring(s, lod): return opening_ring(s.w, s.h, s.head, s.rise, s.n(lod))
    def cuts(s, lod):
        rv = s.reveal or ((s.trim or 'trim') if any(k in ('stone', 'quoins', 'ring') for k in s.sur) else None)   # dressed stone round an opening turns into the jamb
        return [Cut(s.ring(lod), s.recess, s.splay, rv, bottom=not s.sil)]
    def drips(s):
        if not s.sil: return []
        e = s.w / 2 + .05; return [(-e, .05, -.12, .8, 1.25), (e, .05, -.12, .8, 1.1), (0, s.w * .4, -.12, .56, .8)]

    def draw(s, g, lod):
        s.fill(g, lod)
        if lod < 2: s.trimwork(g, lod)

    def fill(s, g, lod):
        """What stands in the hole."""
        R = s.ring(lod); R = offset(R, -s.splay) if s.splay and lod < 2 else R; z = -s.recess if lod < 2 else 0
        if s.blind: g.plate(R, z - .05, z, s.trim or g.wallmat, sides=False)
        else: glazed(g, R, z, s.kind, s.lights, s.fw, s.bar, s.frame, s.meet, s.frost, s.lit, transom=s.transom, light_n=s.light_n)

    def trimwork(s, g, lod):
        """Sill and surround."""
        w, h, t = s.w, s.h, s.trim; spring = h - rise_of(s.head, w, s.rise) if s.head != 'circle' else h / 2
        if s.sil: sill(g, w, s.recess, t if s.sil is True else s.sil, s.sill_h, s.sill_out)
        w, h = w - .008, h - (.004 if s.head != 'circle' else 0)   # every surround stands a hair proud of the reveal: no shared planes, and a shadow line
        for k in s.sur:
            if k == 'lintel': lintel(g, w, h, t, rough=s.rough)
            elif k in ('arch', 'jack'): voussoirs(g, w, h, s.head, s.rise, s.arch_d, s.arch_n, t, rough=s.rough, key=s.key)
            elif k == 'brickarch': voussoirs(g, w, h, s.head, s.rise, .216 if s.arch_d == .3 else s.arch_d, None, s.brick or g.wallmat, out=.006, brick=True)
            elif k == 'quoins': quoins(g, w, spring, t, *s.quoin, rough=s.rough)
            elif k == 'stone': P = around(w, h, s.head, s.rise, s.n(lod)); g.plate(np.concatenate([P, offset(P, s.sw, closed=False)[::-1]]), -.05, .016, t, bevel=.01, tint=tone(g))
            elif k == 'architrave':
                pr = pf.architrave(s.sw, .07)[::-1] if lod == 0 else arr([(s.sw, 0), (s.sw, .06), (0, .06), (0, 0)]); g.sweep(around(w, h, s.head, s.rise, s.n(lod)), pr, t, tint=tone(g), turn=40, caps=lod == 0)
                if s.key and lod == 0: g.plate(arr([(-.09, h - .02), (.09, h - .02), (.13, h + s.sw + .08), (-.13, h + s.sw + .08)]), -.02, .07 + s.key, t, bevel=.012, tint=tone(g))
            elif k == 'hood': hood(g, w, h, s.head, s.rise, t, off=s.arch_d if 'arch' in s.sur else s.sw if 'stone' in s.sur else .0)
            elif k == 'cornice': window_cornice(g, w, h, t, s.sw)
            elif k == 'pediment': window_cornice(g, w, h, t, s.sw, ped=True)
            elif k == 'ring':
                C = circle(0, h / 2, w / 2, (int(clamp(28 + w * 10, 36, 80)), 12, 8)[lod]); q = s.sw; g.sweep(C, arr([(q, -.02), (q, .035), (q * .9, .06), (q * .72, .085), (q * .5, .09), (q * .34, .07), (q * .3, .045), (0, .03), (0, -.05)]) if lod == 0 else arr([(q, 0), (q, .05), (0, .05), (0, 0)]), t, closed=True, turn=40, smooth=50, bevel=.004)
            else: raise KeyError(f"surround '{k}': lintel arch jack brickarch quoins stone architrave hood cornice pediment ring")


def hood(g, w, h, head, rise, mat=None, off=.0, d=.1, out=.09, drop=.25, stops=True):
    """Hood mould (label) over the head, with stops."""
    H = head_path(w, h, head, rise, 10 if g.lod == 0 else 3)
    if head == 'flat': H = arr([(w / 2, h - drop), *H, (-w / 2, h - drop)])
    P = offset(H, off + .03, closed=False); pr = arr([(d, 0), (d, .012), (d * .75, out * .8), (d * .4, out), (d * .1, out * .85), (0, out * .3), (0, 0)]) if g.lod == 0 else arr([(d, 0), (d, out), (0, out), (0, 0)]); g.sweep(P, pr, mat or g.sty['trim'], turn=40, tint=tone(g))
    if stops and g.lod == 0:
        for p in (P[0], P[-1]): sg = 1 if p[0] > 0 else -1; g.box(p[0] + (.0 if sg > 0 else -d - .03), p[0] + (d + .03 if sg > 0 else 0), p[1] - .13, p[1] + .005, -.02, out + .02, mat or g.sty['trim'], bevel=.02)


def window_cornice(g, w, h, mat=None, sw=.18, ped=False, y=None):
    """Little cornice on consoles, optionally with a pediment."""
    y = h + sw + (.16 if g.lod == 0 else 0) if y is None else y; W = w / 2 + sw + .05; m = mat or g.sty['trim']; P = pf.classical(.2, .22) if g.lod == 0 else pf.flat(.2, .2)
    if g.lod == 0:
        g.plate(rect(-w / 2 - sw, h + sw - .01, w / 2 + sw, y + .02), -.02, .05, m)
        for sg in (-1, 1): console(g, sg * (w / 2 + sw * .5), y, .12, .42, .15, m)
    g.sweep([(-W, .02), (-W, -.0), (W, 0), (W, .02)], P, m, F=UP.at(0, 0, y))
    if ped: r = W * .36; T = arr([(-W - .14, y + .2), (W + .14, y + .2), (0, y + .2 + r)]); g.plate(T, -.02, .06, m); g.sweep(arr([(W + .16, y + .2), (0, y + .22 + r), (-W - .16, y + .2)]), arr([(0, 0), (0, .1), (.05, .2), (.11, .22), (.11, 0)])[::-1], m)


def console(g, x, y, w, h, d, mat):
    """Scrolled bracket hanging below y."""
    s = arr([(0, 0), (d, 0), (d, -h * .16), (d * .92, -h * .3), (d * .6, -h * .42), (d * .42, -h * .62), (d * .5, -h * .8), (d * .38, -h * .96), (d * .12, -h), (0, -h)]); g.plate(s, -w / 2, w / 2, mat, F=Frame((x, y, 0), (0, 0, 1), (0, 1, 0)), back=True, bevel=.008, smooth=50)


# ------------------------------------------------------------------ usual kinds
def sash(w, h, head='flat', lights=(1, 1), **k):
    """Double-hung wooden sash. lights = panes across and up in EACH sash: (1,1) one over one, (2,2) two-by-two, (3,2) six over six."""
    return Window(w, h, head, kind='sash', lights=lights, **k)
def casement(w, h, cols=2, transom=None, lights=(1, 3), head='flat', **k):
    """Hinged leaves side by side, optional transom lights above height `transom`. lights = panes in each leaf."""
    return Window(w, h, head, kind='casement', lights=(cols, lights[1]), light_n=lights, transom=transom, **k)
def fixed(w, h, cols=1, rows=1, head='flat', **k): return Window(w, h, head, kind='fixed', lights=(cols, rows), **k)
def lancet(w, h, rise=None, **k):
    """Single pointed light with leaded glass and a splayed stone jamb."""
    k = dict(dict(kind='leaded', lights=(max(1, round(w / .16)), max(2, round(h / .22))), bar=.01, fw=.02, splay=.07, recess=.2, surround=('stone',), sw=.16), **k); return Window(w, h, 'pointed', rise, **k)
def round_arch(w, h, **k): k = dict(dict(surround=('arch',), kind='fixed', lights=(2, 4)), **k); return Window(w, h, 'round', **k)
def slit(w, h, **k): k = dict(dict(kind='plate', recess=.3, fw=0, sill=None), **k); return Window(w, h, **k)
def louvre(w, h, head='flat', **k): return Louvre(w, h, head, **k)
def blind(w, h, head='flat', **k): return Window(w, h, head, blind=True, recess=k.pop('recess', .1), sill=k.pop('sill', None), **k)


class Louvre(Window):
    """Sloping blades in a frame: belfries, attic vents."""
    def __init__(s, w, h, head='flat', step=.16, blade=None, **k): super().__init__(w, h, head, **k); s.step, s.blade = step, blade
    def fill(s, g, lod):
        R = s.ring(lod); m = s.blade or s.frame or g.sty['frame']; z = -s.recess if lod < 2 else 0
        if lod == 2: g.plate(R, z - .1, z, m, sides=False); return
        g.plate(R, z - .3, z - .26, ('metal_dark', (.3, .3, .3)), sides=False); g.plate(poly(R).difference(poly(offset(R, -s.fw))), z - .12, z, m, bevel=.005)
        n = max(2, int(s.h / (s.step if lod == 0 else s.step * 3))); I = poly(offset(R, -s.fw * .8)); hh = s.h / n * .62
        for i in range(n):
            y = (i + .5) * s.h / n; c = I.intersection(sbox(-99, y - .01, 99, y + .01))
            if not c.is_empty: g.box(c.bounds[0], c.bounds[2], -hh, hh, -.007, .007, m, F=Frame((0, y, z - .07)).turn(-38, 'x'), bevel=0)


# ------------------------------------------------------------------ stone mullions and tracery
def foil(cx, cy, r, n=4, turn=90):
    """Trefoil, quatrefoil, cinquefoil..."""
    k = r / (1 + math.sin(math.pi / n)) if n > 2 else r / 2; t = np.radians(turn) + np.arange(n) * TAU / n; q = r - k; return shapely.unary_union([Polygon(circle(cx + q * math.cos(a), cy + q * math.sin(a), k * 1.02, 14)) for a in t] + [Polygon(circle(cx, cy, q * .9, 12))])


def light(cx, w, y0, spring, head='pointed', cusp=True):
    """One light of a traceried window: rectangle with a pointed, round, tudor or cusped head."""
    if head == 'flat': return Polygon(rect(cx - w / 2, y0, cx + w / 2, spring))
    if cusp and head == 'pointed':
        r = w * .29; q = [sbox(cx - w / 2, y0, cx + w / 2, spring)] + [Polygon(circle(cx + sg * (w / 2 - r), spring + r * .25, r, 14)) for sg in (-1, 1)]; a = arch(w * .62, spring + r * .62, 'pointed', w * .56, 7) + [cx, 0]; return shapely.unary_union(q + [Polygon(np.concatenate([[(cx - w * .31, spring), (cx + w * .31, spring)], a]))])
    a = arch(w, spring, head, None if head != 'pointed' else w * .8, 8) + [cx, 0]; return Polygon(np.concatenate([[(cx - w / 2, y0), (cx + w / 2, y0)], a]))


def tracery(w, h, head='pointed', rise=None, n=2, style='geometric', bar=.09, cusp=True, transom=(), light_head='pointed', edge=.02):
    """Glass openings between stone bars. style: geometric (circles and foils), perpendicular (upright panels), intersecting, plain."""
    O = poly(opening_ring(w, h, head, rise, 16)); I = O.buffer(-edge - bar * .5, join_style='mitre'); sp = h if head == 'flat' else head_path(w, h, head, rise)[0][1]; W = w - 2 * edge - bar; lw = (W - (n - 1) * bar) / n; X = -W / 2 + lw / 2 + np.arange(n) * (lw + bar); y0 = edge + bar * .5; out = []
    if head == 'flat': top = h - edge - bar * .5 - (lw * .5 if light_head != 'flat' else 0); Ls = [light(x, lw, y0, top, light_head, cusp) for x in X]
    else: lift = {'geometric': -.05, 'perpendicular': .02, 'intersecting': -.02, 'plain': 0}[style] * w; Ls = [light(x, lw, y0, sp + lift + (0 if n < 4 else (1 - abs(x) / (w / 2)) * lw * .3), light_head, cusp) for x in X]
    Ls = [q.intersection(I) for q in Ls]; used = [q.buffer(bar, join_style='mitre') for q in Ls]; rest = I
    if head != 'flat':
        hd = I.intersection(sbox(-w, sp - lw, w, h + 1)); C = []
        if style == 'geometric' and n >= 2:
            free = hd.difference(shapely.unary_union(used)).buffer(0); k = 1 if n < 4 else 3
            for _ in range(k):   # largest circle that fits, then the next
                c = shapely.maximum_inscribed_circle(free, .01); p = arr(c.coords); r = c.length
                if r < lw * .22: break
                C.append(foil(p[0][0], p[0][1], r * .97, 4 if r > lw * .5 else 3)); free = free.difference(Polygon(circle(*p[0], r + bar * .9, 28)))
        if style == 'perpendicular' and n >= 2:
            m = lw / 2 - bar * .35; sup = [x + sg * (lw + bar) / 4 for x in X for sg in (-1, 1)]; base = max(q.bounds[3] for q in Ls) + bar * .2; C = [q.intersection(I) for q in (light(x, m, base, base + lw * .55 + max(0, (1 - abs(x) / (w / 2))) * rise_of(head, w, rise) * .32, 'pointed', False) for x in sup) if q.intersection(I).area > m * lw * .25]
        if style == 'intersecting' and n >= 2:   # every mullion forks and runs on with the sweep of the main arch
            H = head_path(w, h, head, rise, 24); half = H[:len(H) // 2 + 1]; mx = [(X[i] + X[i + 1]) / 2 for i in range(n - 1)]; B = []
            for x in mx: B += [LineString(half + [x - w / 2, 0]), LineString(half * [-1, 1] + [x + w / 2, 0])]
            top = max(q.bounds[3] for q in Ls); bars = shapely.unary_union(B).buffer(bar / 2); G = hd.difference(bars).difference(shapely.unary_union(used)).buffer(-.004); C = [q for q in shapely.get_parts(G) if q.geom_type == 'Polygon' and q.area > .02 and q.bounds[3] > sp]
        used += [q.buffer(bar * .8) for q in C]; out += C
        for q in polys(hd.difference(shapely.unary_union(used)).buffer(-bar * .22).buffer(bar * .16)):
            if abs(area(q[0])) > .012: out.append(Polygon(q[0]).simplify(.006))
    for t in transom: Ls = [z for q in Ls for z in (q.intersection(sbox(-w, -1, w, t - bar / 2)), q.intersection(sbox(-w, t + bar / 2, w, h + 1))) if not z.is_empty]
    return [Polygon(r[0]) for q in Ls + out for r in polys(q)]


def rise_of(head, w, rise): return rise if rise is not None else {'round': w / 2, 'segmental': w * .14, 'pointed': w * .866, 'tudor': w * .28, 'basket': w * .3, 'flat': 0}[head]


class Stone(Window):
    """Window divided by stone: mullions, transoms, tracery. Leaded glass behind."""
    def __init__(s, w, h, head='pointed', rise=None, n=2, style='geometric', mull=.1, cusp=True, transom=(), light_head='pointed', leads=(.16, .2), plate_=.16, **k):
        k = dict(dict(recess=.2, splay=.06, surround=('stone', 'hood'), sw=.17), **k); super().__init__(w, h, head, rise, **k); s.cols, s.style, s.mull, s.cusp, s.trans, s.lh, s.leads, s.plate_ = n, style, mull, cusp, transom, light_head, leads, plate_
        s.P = None
    def ring(s, lod): return opening_ring(s.w, s.h, s.head, s.rise, (14, 4, 2)[lod])
    def holes(s):
        if s.P is None: s.P = tracery(s.w - 2 * s.splay, s.h - (2 if s.head == 'circle' else 1) * s.splay, s.head, None if s.rise is None else s.rise * .96, s.cols, s.style, s.mull, s.cusp, [t - 0 for t in s.trans], s.lh)
        return s.P
    def fill(s, g, lod):
        R = offset(s.ring(lod), -s.splay) if lod < 2 else s.ring(lod); z = -s.recess if lod < 2 else 0; t = s.trim or g.sty['trim']; size = (s.w, s.h); org = (-s.w / 2, 0); g.panes += 1; room = g.panes; n = (max(1, round(s.w / s.leads[0])), max(1, round(s.h / s.leads[1])))
        if lod == 0:
            H = s.holes(); S = poly(R).buffer(.01, join_style='mitre').difference(shapely.unary_union(H)); c = min(.035, s.mull * .34); g.plate(S, z - s.plate_, z, t, chamfer=(c, c * 1.3), w=.4)
            for q in H: g.glass(q.buffer(.01, join_style='mitre'), z - s.plate_ * .7, size, org=org, lights=n, room=room, bar=.009, color=(.05, .05, .052), frost=s.frost, lit=s.lit)
        else: g.glass(R, z, size, org=org, lights=(s.cols, 1 + len(s.trans) + (0 if s.head == 'flat' else 1)), room=room, bar=s.mull, frame=s.mull * .7, color=MATBY[t if isinstance(t, str) else t[0]]['albedo'])


def traceried(w, h, n=2, style='geometric', **k): return Stone(w, h, 'pointed', n=n, style=style, **k)
def mullioned(w, h, n=3, transom=(), head='flat', light_head='tudor', **k):
    """Collegiate window: stone mullions and transoms, square, cusped or tudor lights under a label."""
    return Stone(w, h, head, n=n, transom=transom, light_head=light_head, cusp=k.pop('cusp', False), style=k.pop('style', 'plain'), **k)


class Rose(Stone):
    """Wheel or rose window, w = diameter."""
    def __init__(s, d, petals=8, rings=1, hub=.16, mull=.08, **k): super().__init__(d, d, 'circle', mull=mull, **dict(dict(surround=('ring',), sill=None), **k)); s.petals, s.rings, s.hub = petals, rings, hub
    def holes(s):
        if s.P is None:
            R = s.w / 2 - s.splay; b = s.mull; c = (0, s.h / 2 - s.splay * 0); H = [foil(0, 0, R * s.hub, min(6, s.petals))]; r0 = R * s.hub + b; n = s.petals; edges = np.linspace(r0, R - b * .6, s.rings + 1)
            for k in range(s.rings):
                a, e = edges[k] + b * .5, edges[k + 1] - b * .4; m = n * (k + 1)
                for i in range(m):
                    t = TAU * (i + .5 * (k % 2)) / m; h = math.pi / m; W = Polygon([(a * math.cos(t - h), a * math.sin(t - h)), *[(1.02 * e * math.cos(t + q * h), 1.02 * e * math.sin(t + q * h)) for q in np.linspace(-1, 1, 9)], (a * math.cos(t + h), a * math.sin(t + h))]).intersection(Polygon(circle(0, 0, e, 48))).buffer(-b / 2); H.append(W.buffer(-e * h * .42).buffer(e * h * .42) if W.buffer(-e * h * .42).area > 0 else W)
            s.P = [shapely.affinity.translate(Polygon(q[0]), 0, s.h / 2) for x in H for q in polys(x)]
        return s.P


# ------------------------------------------------------------------ modern glazing
class Curtain(Opening):
    """Grid of glass in metal: ribbon windows, storefronts, whole curtain walls. rows: number, or list of heights of the horizontals. solid: rows filled with a panel."""
    def __init__(s, w, h, cols=None, rows=1, mull=.06, depth=.12, cap=.05, mat=('aluminium', '#b9bcbd'), recess=.1, solid=(), panel=('spandrel_glass', '#3c4a50'), storey=None, module=1.5, reveal=None, tint=None, sill=None, lit=None, vert=True, horiz=True):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.X = np.linspace(-w / 2, w / 2, (cols or max(1, round(w / module))) + 1); s.Y = np.linspace(0, h, rows + 1) if np.ndim(rows) == 0 else np.concatenate([[0], arr(rows), [h]])
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), max(s.recess, .001), 0, s.reveal)]
    def drips(s): return [(0, s.w / 2, -.02, .5, .9)]
    def draw(s, g, lod):
        z = -s.recess if lod < 2 else 0; X, Y, m = s.X, s.Y, s.mull; nr = len(Y) - 1; st = s.storey or 3.6; per = max(1, round(4.2 / (X[1] - X[0]))); col = s.mat[1] if isinstance(s.mat, (tuple, list)) else MATBY[s.mat]['albedo']; groups = []; cur = []
        for j in range(nr):   # rows that belong to one storey share a room
            if j in [q % nr for q in s.solid]:
                if cur: groups.append(cur); cur = []
                g.plate(rect(-s.w / 2, Y[j], s.w / 2, Y[j + 1]), z - .05, z - .01, s.panel, sides=False, bevel=0); continue
            if cur and Y[j + 1] - Y[cur[0]] > st * 1.05: groups.append(cur); cur = []
            cur.append(j)
        if cur: groups.append(cur)
        for G in groups:
            y0, y1 = Y[G[0]], Y[G[-1] + 1]; q = per if lod < 2 else len(X)
            for a in range(0, len(X) - 1, q):
                b = min(len(X) - 1, a + q); g.panes += 1
                g.glass(rect(X[a], y0, X[b], y1), z - .02, (X[b] - X[a], y1 - y0), org=(X[a], y0), lights=(b - a, len(G)), room=g.panes, bar=0 if lod == 0 else m, frame=0 if lod == 0 else m * .5, color=col, lit=s.lit)
        if lod: return
        if s.vert:
            for x in X: a, b = (x, x + m / 2) if x == X[0] else (x - m / 2, x) if x == X[-1] else (x - m / 2, x + m / 2); g.box(a, b, 0, s.h, z - s.depth, z + s.cap, s.mat, bevel=.003, skip='d')
        if s.horiz:
            for y in Y: a, b = (y, y + m / 2) if y == Y[0] else (y - m / 2, y) if y == Y[-1] else (y - m / 2, y + m / 2); g.box(-s.w / 2, s.w / 2, a, b, z - s.depth, z + s.cap * .6, s.mat, bevel=.003, skip='lrd')
        if s.sill: sill(g, s.w, s.recess, s.sill if s.sill is not True else None, .06, .04, 0)


def curtain(w, h, cols=None, rows=1, **k): return Curtain(w, h, cols, rows, **k)
def ribbon(w, h, module=1.5, rows=1, **k): return Curtain(w, h, None, rows, module=module, **k)


# ------------------------------------------------------------------ doors
class Door(Window):
    """Door in its own opening. leaves 1 or 2; style: panel, glazed, plank (gothic, iron straps), metal, flush. over: height of the transom light above the leaves."""
    def __init__(s, w, h, head='flat', leaves=None, style='panel', over=None, leaf_mat=None, step=.0, rows=None, **k):
        k = dict(dict(recess=.28, sill=None, lights=(1, 1), fw=.07), **k); super().__init__(w, h, head, **k); s.leaves = leaves or (2 if w > 1.35 else 1); s.style, s.leaf_mat, s.step, s.rows = style, leaf_mat, step, rows
        spring = h - rise_of(head, w, s.rise) if head != 'flat' else h; s.over = over if over is not None else (spring if head in ('round', 'segmental', 'basket') and h - spring > .35 else None if h < 2.7 else 2.25)
        s.margin = max(s.margin, .04)
    def drips(s): return []
    def fill(s, g, lod):
        R = s.ring(lod); R = offset(R, -s.splay) if s.splay and lod < 2 else R; z = -s.recess if lod < 2 else 0; m = s.leaf_mat or g.sty['door']; fr = s.frame or g.sty['frame']; x0, _, x1, y1 = bbox(R); top = s.over or None
        low = poly(R).intersection(sbox(x0, 0, x1, top or 99)); high = poly(R).intersection(sbox(x0, top, x1, 99)) if top else None
        if lod:
            if s.style in ('glazed', 'metal'): g.glass(low, z, (s.w, s.h), lights=(s.leaves, 1), bar=.1, frame=.1, color=s.colour(m))
            else: g.plate(low, z - .05, z, m, sides=False, bevel=0)
            if top: g.glass(high, z, (s.w, s.h), lights=(s.leaves, 1), bar=.04, frame=.05, color=s.colour(fr))
        else:
            f = s.fw; I = poly(offset(R, -f)); O = shapely.unary_union([I.intersection(sbox(x0, 0, x1, top or 99)), sbox(x0 + f, 0, x1 - f, .3)]); over = I.intersection(sbox(x0, top + .07, x1, 99)) if top else None
            g.plate(poly(R).difference(O if over is None else shapely.unary_union([O, over])), z - .1, z, fr, bevel=.006); W = (x1 - x0 - 2 * f) / s.leaves
            for i in range(s.leaves): a = x0 + f + i * W; s.leaf(g, tidy(polys(O.intersection(sbox(a + .003, .008, a + W - .003, 99)))[0][0]), z - .03, m, i)
            if top:
                for q in polys(over): glazed(g, tidy(q[0]), z - .02, 'fixed', (max(1, s.leaves * s.lights[0]), 1), .035, .024, fr, size=(s.w, s.h), org=(-s.w / 2, 0))
            g.box(-s.w / 2 + .002, s.w / 2 - .002, -.04, .012, z - .1, .014, 'bluestone_smooth')
        if lod < 2 and s.step: g.box(-s.w / 2 - .25, s.w / 2 + .25, -s.step, 0, -s.recess, .35, s.trim or g.sty['trim'])
    def colour(s, m): return m[1] if isinstance(m, (tuple, list)) else MATBY[m]['albedo']
    def leaf(s, g, q, z, m, i):
        x0, y0, x1, y1 = bbox(q); w, h = x1 - x0, y1 - y0; st = .11; hinge_left = i == 0; hx = x1 - .07 if hinge_left else x0 + .07; I = offset(q, -st)
        if s.style in ('glazed', 'metal'):
            P = panes(q, st if s.style == 'glazed' else .06, 1, s.rows or 1, .05, .24 if s.style == 'glazed' else .1); g.plate(poly(q).difference(MultiPolygon([Polygon(p) for p in P])), z - .045, z, m, bevel=.005)
            for p in P: g.glass(offset(p, .01), z - .025, (s.w, s.h), org=(-s.w / 2, 0))
        elif s.style == 'panel':
            rows = s.rows or 3; Y = np.array([0, .3, .5, 1.]) if rows == 3 else np.linspace(0, 1, rows + 1); inner = poly(I); H = []
            for a, b in zip(Y[:-1], Y[1:]):
                ya, yb = y0 + st * 1.5 + (h - st * 2.5) * a, y0 + st * 1.5 + (h - st * 2.5) * b; cols = 2 if w > .75 else 1
                for c in range(cols): cw = (w - 2 * st + .08) / cols; H += [tidy(r[0]) for r in polys(inner.intersection(sbox(x0 + st + c * cw, ya + .04, x0 + st + (c + 1) * cw - .08, yb - .04)))]
            g.plate(poly(q).difference(MultiPolygon([Polygon(p) for p in H])), z - .05, z, m, bevel=.006)
            for p in H: g.plate(offset(p, .004), z - .05, z - .024, m, sides=False, bevel=0); g.plate(offset(p, -.035), z - .03, z - .008, m, chamfer=(.03, .014))
        elif s.style == 'plank':
            n = max(3, round(w / .14)); X = np.linspace(x0, x1, n + 1)
            for a, b in zip(X[:-1], X[1:]):
                for r in polys(poly(q).intersection(sbox(a + .002, -1, b - .002, 99))): g.plate(tidy(r[0]), z - .05, z + g.rng.uniform(-.002, .002), m, bevel=.006, tint=tone(g, .1), uv=(g.rng.uniform(0, 1.5), g.rng.uniform(0, 1.5)))
            for t in (.16, .8): y = y0 + t * min(h, 2.3); a, b = (x0 + .02, x1 - .1) if hinge_left else (x1 - .02, x0 + .1); d = b - a; g.plate(ccw([(a, y - .03), (a + d * .8, y - .022), (a + d * .9, y - .05), (b, y), (a + d * .9, y + .05), (a + d * .8, y + .022), (a, y + .03)]), z, z + .012, 'iron_black', bevel=.003)
        else: g.plate(q, z - .05, z, m, bevel=.006)
        if s.style in ('glazed', 'metal'): g.tube([(hx, 1.0, z), (hx, 1.0, z + .06), (hx, 1.32, z + .06), (hx, 1.32, z)], .012, ('aluminium', '#c9c4b8'), n=6)
        else: g.ball((hx, 1.02, z + .055), .028, 'bronze_patina'); g.box(hx - .025, hx + .025, .93, 1.12, z - .002, z + .008, 'bronze_patina', bevel=.003)


def door(w, h, **k): return Door(w, h, **k)
