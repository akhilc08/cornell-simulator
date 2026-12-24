"""Windows with putty, sub-sill, storm frames, screens, raised sashes, air conditioners, guards. fine.sash(...) takes everything the kit's sash() takes, fine.better(op) turns a kit window into one of these.
The pane shader draws the room and its blinds, so nothing can stand behind glass: things in front of it are real, blinds are a number (blind=0..1)."""
import copy
from .core import *
from kit.openings import Window, panes, rise_of


class FineWindow(Window):
    """open: how far the lower sash is up (0..1 of its height). storm: aluminium storm window. screen: insect screen in the lower half. ac: air conditioner. guard: iron bars. blind: 0 open .. 1 closed, None = chance."""
    open = 0.; storm = False; screen = False; ac = None; guard = False; blind_ = None; subsill = True; light_detail = False

    def __init__(s, w, h, head='flat', open=0., storm=False, screen=False, ac=None, guard=False, blind=None, subsill=True, **k):
        super().__init__(w, h, head, **k); s.open, s.storm, s.screen, s.ac, s.guard, s.blind_, s.subsill = open, storm, screen, ac, guard, blind, subsill

    def fill(s, g, lod):
        if lod or s.blind or s.kind not in ('sash', 'fixed', 'casement'): return super().fill(g, lod)
        R = s.ring(0); R = ccw(offset(R, -s.splay) if s.splay else R); z = -s.recess; m = s.frame or g.sty['frame']; x0, y0, x1, y1 = bbox(R); size = (s.w, s.h); org = (-s.w / 2, 0); g.panes += 1; room = g.panes; cols, rows = s.lights; col = m[1] if isinstance(m, (tuple, list)) else MATBY[m]['albedo']
        G = lambda q, zz, n=None, **k: g.glass(q, zz, size, org=org, lights=n, room=room, frost=s.frost, lit=s.lit, blind=s.blind_, **k)
        if s.subsill and s.head != 'circle' and s.recess > .06: g.sweep([(x0 - .001, 0), (x1 + .001, 0)], arr([(z + .034, -.022), (z + .036, .004), (z + .034, .013), (z - .1, .042)]), m, F=Frame((0, y0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=.002, caps=False); y0 += .018
        low = y0 if s.head != 'circle' else y0 - 1; IN = lambda p: ccw(tidy(polys(poly(p).intersection(sbox(x0 - 1, low, x1 + 1, y1 + 1)))[0][0]))
        if s.kind == 'sash':
            o = .035; J = poly(IN(R)); Q = poly(offset(R, -o)).intersection(sbox(x0, y0 + .006, x1, y1)); g.plate(J.difference(Q), z - .12, z, m, bevel=.003)
            ym = y0 + (y1 - y0) * s.meet; d = clamp(s.open, 0, .92) * (ym - y0 - .1); d = min(.375, ym - y0 - .15) if s.ac else d; r = max(1, rows); up = Q.intersection(sbox(x0, ym - .018, x1, y1)); lo = Q.intersection(sbox(x0, y0 + d, x1, ym + .018)); inside(g, polys(Q)[0][0], z, arr([(.0, 0), (-.006, -.004), (-.0075, -.011)]), m)
            if s.storm: s.storm_(g, Q, ym, z, m, col, cols, 2 * r, G); return
            for q, zz, b, t in ((up, z - .012, .034, None), (lo, z - .056, .078, .034 if d < .02 else .004)):
                for T in polys(q): T = tidy(T[0]); s.leaf(g, T, zz, .046, cols, r, m, b, t); G(offset(ccw(T), -.02), zz - .02, (cols, 2 * r))
            if d > .02:
                G(rect(x0 + o, y0, x1 - o, y0 + d + .03), z - .115, (1, 1))     # the open part: the room itself
            if s.screen: fr = ('aluminium', '#b9b9b4'); q = tidy(polys(Q.intersection(sbox(x0, y0, x1, ym + .012)))[0][0]); g.plate(poly(q).difference(poly(offset(q, -.02))), z - .008, z + .002, fr, bevel=.0015); g.plate(offset(q, -.018), z - .006, z - .003, ('canvas', (.05, .052, .055)), sides=False, bevel=0)
            if s.ac: s.cooler(g, x0 + o, x1 - o, y0, d, z)
        elif s.kind == 'fixed':
            T = IN(R); s.leaf(g, T, z, s.fw, cols, rows, m, None, None); G(offset(T, -s.fw * .6), z - .021, (cols, rows if np.ndim(rows) == 0 else len(rows) + 1))
        else:
            mm = .05; T = [] if s.transom is None else [y0 + s.transom]; f = s.fw; X = np.linspace(x0 + f - mm / 2, x1 - f + mm / 2, cols + 1); Y = [y0 + f - mm / 2] + T + [y1 - f + mm / 2]; I = poly(offset(IN(R), -f)); H = [tidy(p[0]) for i in range(cols) for j in range(len(Y) - 1) for p in polys(poly(rect(X[i] + mm / 2, Y[j] + mm / 2, X[i + 1] - mm / 2, Y[j + 1] - mm / 2)).intersection(I))]
            g.plate(poly(IN(R)).difference(shapely.unary_union([Polygon(h) for h in H])), z - .075, z, m, bevel=.003); n = s.light_n or (1, max(1, rows))
            for h in H: a = bbox(h); hh = a[3] - a[1]; ry = n[1] if hh > .45 * (y1 - y0) else max(1, round(n[1] * hh / (y1 - y0))); s.leaf(g, offset(ccw(h), -.002), z - .012, .036, n[0], ry, m, None, None); G(offset(ccw(h), -.02), z - .032, (cols * n[0], max(1, rows)))
        if s.guard: guard(g, x0, x1, y0, y1, z + .05)

    def leaf(s, g, q, z, st, cols, rows, m, bottom, top):
        P = panes(q, st, cols, rows, s.bar, bottom, top)
        if len(P) > 16 or s.light_detail: S = poly(q).difference(shapely.unary_union([Polygon(p) for p in P])); g.plate(S, z - .038, z, m, bevel=0); return
        frame = poly(q).difference(shapely.unary_union([Polygon(p) for p in P])); g.plate(frame, z - .038, z, m, bevel=0, hide=lambda c: any(Polygon(p).buffer(.001).contains(Point(c)) for p in P)); [inside(g, p, z, PUTTY, m) for p in P]

    def storm_(s, g, Q, ym, z, m, col, cols, rows, G):
        """Triple-track storm window over the whole opening. The sash behind it is drawn on the pane by the shader."""
        a = ('aluminium', '#d3d2cc') if g.rng.random() < .6 else ('paint_smooth', '#d9d6cb'); q = tidy(polys(Q)[0][0]); x0, y0, x1, y1 = bbox(q); g.plate(poly(q).difference(poly(offset(q, -.026))), z - .03, z + .012, a, bevel=.002); g.box(x0 + .02, x1 - .02, ym - .014, ym + .014, z - .014, z + .009, a, bevel=.002, skip='lr'); g.box(x0 + .02, x1 - .02, ym - .034, ym - .014, z - .02, z + .002, a, bevel=.0015, skip='lr'); G(offset(q, -.02), z - .012, (cols, rows), bar=.03, frame=.05, color=col); [g.box(x - .012, x + .012, y0 + .03, y0 + .042, z + .004, z + .014, a, bevel=.001) for x in (x0 + .12, x1 - .12)]

    def cooler(s, g, x0, x1, y0, d, z):
        """Window air conditioner in the raised sash, with folding side panels and a strut."""
        k = s.ac if isinstance(s.ac, (int, float)) and not isinstance(s.ac, bool) else 1.; W = min(x1 - x0 - .06, .5 * k); H = min(d - .005, .37); c = (x0 + x1) / 2; out = .34 + z; ca = ('paint_smooth', '#d8d3c4'); a, e = c - W / 2, c + W / 2; f = lie(Frame((c, y0 + .006, 0)).turn(1.6, 'x')); g.box(-W / 2, W / 2, -out, -z + .02, 0, H, ca, F=f, bevel=.007, skip='b')
        B = Frame(f.p((0, -out, 0)), f.A[0], f.A[2]); g.plate(rect(-W / 2 + .025, .025, W / 2 - .025, H - .025), -.004, .0032, ('metal_dark', (1.1, 1.1, 1.1)), F=B, bevel=0, sides=False); [g.box(-W / 2 + .025, W / 2 - .025, y - .0022, y + .0022, .003, .008, ca, F=B, bevel=0, skip='blr') for y in np.arange(.04, H - .03, .018)]; [g.box(x - .004, x + .004, .02, H - .02, .004, .010, ca, F=B, bevel=0, skip='b') for x in (-W / 6, W / 6)]
        for sg in (-1, 1):
            S = Frame(f.p((sg * W / 2, 0, 0)), f.A[1] * sg, f.A[2]); L0, L1 = (-out + .03, -out + .16) if sg > 0 else (out - .16, out - .03); [g.box(L0, L1, y, y + .006, -.001, .005, ca, F=S, bevel=0, skip='b', tint=arr([.8] * 3)) for y in np.arange(.05, H - .05, .022)]
            q0, q1 = (x0, a) if sg < 0 else (e, x1)
            if q1 - q0 > .02: n = max(2, int((q1 - q0) / .022)); X = np.linspace(q0, q1, n + 1); Z = z - .055 + .007 * (np.arange(n + 1) % 2); g.quads(*[np.stack([np.stack([X[:-1], np.full(n, y), Z[:-1]], 1), np.stack([X[1:], np.full(n, y), Z[1:]], 1)], 1) for y in (y0, y0 + d + .02)], *[unit(np.stack([-(Z[1:] - Z[:-1]), 0 * X[1:], X[1:] - X[:-1]], 1))[:, None]] * 2, np.zeros((n, 2, 2)), np.ones((n, 2, 2)) * .1, ca)
        if g.rng.random() < .6: [pipe(g, [(c + q * W * .32, y0 - .02, .012), (c + q * W * .32, y0 - .01, .30), (c + q * W * .32, y0 - .33, .012)], .011, ('aluminium', '#a9a9a4'), n=4, square=True) for q in (-1, 1)]

    def trimwork(s, g, lod):
        if lod or not s.sil or s.head == 'circle': return super().trimwork(g, lod)
        k = s.sil; s.sil = None
        try: super().trimwork(g, lod)
        finally: s.sil = k
        stone_sill(g, s.w, s.recess, (s.trim if k is True else k) or g.sty['trim'], s.sill_h, s.sill_out, y=.008)

    def drips(s):
        d = super().drips(); return d + ([(0, .12, -.1, .85, 1.6)] if s.ac else [])


def stone_sill(g, w, depth, mat, h=.13, out=.065, ext=.09, y=0., seat=.055, tint=None):
    """One-piece sill: raised seats under the jambs, a sloping wash between them, a drip groove below the nose."""
    t = tone(g) if tint is None else tint; U = Frame((0, y, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)); W = w / 2 + ext; q = w / 2 - .012; r = g.rng; wf = lambda X: np.where(X[..., 2] > -.03, .62, .46); body = arr([(-.02, -h), (out - .028, -h), (out - .024, -h + .009), (out - .016, -h + .009), (out - .012, -h), (out, -h)])
    n = max(2, int(w / .3)); P = np.linspace(-q, q, n + 1); o = np.abs(r.normal(0, .0012, n + 1)); g.sweep([(-q, 0), (q, 0)], np.concatenate([body, [(out, -.030), (out - .004, -.024), (-depth - .02, .006)]]), mat, F=U, bevel=.004, tint=t, caps=False, wf=wf)
    for sg in (-1, 1): a, b = sorted((sg * q, sg * W)); g.sweep([(a, 0), (b, 0)], np.concatenate([body, [(out, -.006), (-.0, .0), (-.02, .0)]]), mat, F=U, bevel=.005, tint=t, wf=wf)


def guard(g, x0, x1, y0, y1, z, step=.115, r=.008, mat='iron_black'):
    """Iron bars in front of a basement window."""
    n = max(2, int(round((x1 - x0) / step))); [pipe(g, [(x, y0 + .02, z), (x, y1 - .02, z)], r, mat, n=6, square=True) for x in np.linspace(x0, x1, n + 1)[1:-1]]
    for y in (y0 + .1, y1 - .1): g.box(x0 + .002, x1 - .002, y - .016, y + .016, z - .005, z + .005, mat, bevel=.001, skip='lr')


def better(op, **k):
    """A kit window as a fine one, same size and trim. Anything else comes back unchanged."""
    if type(op) is not Window and not isinstance(op, FineWindow): return op
    q = FineWindow.__new__(FineWindow); q.__dict__.update(copy.copy(op.__dict__)); q.__dict__.update({'blind_' if a == 'blind' else a: v for a, v in k.items()}); return q


def sash(w, h, head='flat', lights=(1, 1), **k): return FineWindow(w, h, head, kind='sash', lights=lights, **k)
def casement(w, h, cols=2, transom=None, lights=(1, 3), head='flat', **k): return FineWindow(w, h, head, kind='casement', lights=(cols, lights[1]), light_n=lights, transom=transom, **k)
def fixed(w, h, cols=1, rows=1, head='flat', **k): return FineWindow(w, h, head, kind='fixed', lights=(cols, rows), **k)
