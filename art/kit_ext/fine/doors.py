"""Doors with everything on them. fine.door(w, h, style=...) goes on a wall with w.put(), like the kit's own.
Sizes: leaves 44 mm thick, butts 114 mm, pulls 0.9 to 1.05 m up, kick plates 200 to 250 mm, saddles 127 x 13 mm (US hardware standards)."""
from .core import *
from kit.openings import Door, Window, panes, rise_of
from kit.parts import glyphs

EDGE = lambda th, c=.003: arr([(0, -th), (0, -c), (-c, 0)])


def frame_leaf(g, q, z, th, holes, mat, tint=None):
    """Stiles and rails: the face with its holes, rounded outer edge."""
    q = ccw(arr(q)); g.plate(poly(offset(q, -.003)).difference(shapely.unary_union([Polygon(h) for h in holes]) if holes else Polygon()), z - th, z, mat, sides=False, bevel=0, tint=tint); g.sweep(q, EDGE(th), mat, closed=True, bevel=0, z=z, smooth=60, tint=tint)


STACK = {'4': [('p', .40, 2), ('p', .60, 2)], '6': [('p', .30, 2), ('p', .47, 2), ('p', .23, 2)], '2': [('p', .42, 1), ('p', .58, 1)], '3': [('p', .30, 1), ('p', .18, 1), ('p', .52, 1)], '8': [('p', .25, 2)] * 4, '5': [('p', .2, 1)] * 5, 'half': [('p', .40, 2), ('g', .60, 1, 1)], 'half9': [('p', .40, 2), ('g', .60, 3, 3)], 'half6': [('p', .38, 1), ('g', .62, 2, 3)], 'cross': [('p', .36, 2), ('p', .20, 2), ('p', .44, 2)]}


class FineDoor(Door):
    """style: glazed (lights = (across, up) per leaf), panel (stack '4' '6' '2' '3' '8' '5' 'half' 'half9' 'half6' or your own list from the bottom: ('p', share, columns), ('g', share, across, up)),
    steel (lite: none narrow half full), storefront, plank (boards, straps, studs)."""

    def __init__(s, w, h, head='flat', style='glazed', leaves=None, lights=(1, 5), stack='half', lite='none', over=None, over_lights=None, leaf_mat=None, frame=None, pull='auto', metal=None, hinges=True, swing='out', closer=None, kick=None, stile=None, rail=None, top_rail=None, bar=.036,
                 threshold='bluestone_smooth', saddle=True, mat=False, notice=None, panel_kind='raised', casing=True, reader=False, astragal=True, **k):
        k = dict(dict(recess=.2), **k); super().__init__(w, h, head, leaves=leaves, style='glazed' if style in ('glazed', 'storefront') else 'panel' if style != 'steel' else 'flush', over=over, leaf_mat=leaf_mat, frame=frame, **k)
        s.fine, s.gl, s.stack, s.lite, s.ovl, s.pull, s.metal, s.hinges, s.swing, s.closer, s.kick, s.bar_, s.threshold, s.saddle, s.matt, s.notice, s.pk, s.casing, s.astragal, s.reader = style, lights, STACK.get(stack, stack), lite, over_lights, pull, metal, hinges, swing, closer, kick, bar, threshold, saddle, mat, notice, panel_kind, casing, astragal, reader
        s.st = stile or {'glazed': .115, 'panel': .115, 'steel': .13, 'storefront': .055, 'plank': .1}[style]; s.rl = rail or {'glazed': .27, 'panel': .24, 'steel': .25, 'storefront': .16, 'plank': .1}[style]; s.tr = top_rail or {'storefront': .07}.get(style, .125); s.vary = notice is not None or style == 'plank'

    # ---- opening
    def fill(s, g, lod):
        if lod: return super().fill(g, lod)
        R = s.ring(0); R = offset(R, -s.splay) if s.splay else R; z = -s.recess; m = s.leaf_mat or (g.sty['door'] if s.fine not in ('steel', 'storefront') else ('paint_smooth', '#5a5d5c') if s.fine == 'steel' else ('metal_dark', (1.2, 1.1, 1.))); fr = s.frame or (g.sty['frame'] if s.fine not in ('steel', 'storefront') else m); hw = s.metal or (STEEL if s.fine in ('steel', 'storefront') else BLACK_ if s.fine in ('glazed', 'plank') else BRASS); x0, _, x1, y1 = bbox(R); top = s.over; f = s.fw; g.panes += 1; s.room = g.panes; s.size = (s.w, s.h)
        I = poly(offset(R, -f)); O = shapely.unary_union([I.intersection(sbox(x0, 0, x1, top or 99)), sbox(x0 + f, -.02, x1 - f, .3)]); ov = I.intersection(sbox(x0, top + .07, x1, 99)) if top else None
        F_ = poly(R).difference(O if ov is None else shapely.unary_union([O, ov])); g.plate(F_, z - .1, z, fr, bevel=.004)                                 # frame with its stop
        lw = (x1 - x0 - 2 * f) / s.leaves; zl = z - .012 if s.swing == 'out' else z - .05
        if s.swing != 'out' or s.fine in ('glazed', 'panel'):                                                                                            # moulding where frame meets leaf
            P = arr(polys(O)[0][0]); lo = P[:, 1] < .05; H = head_run(P)
            if s.casing and len(H) > 1: g.sweep(H, arr([(0, .0), (-.004, .003), (-.010, -.002), (-.012, -.011)]), fr, closed=False, bevel=0, z=z, smooth=60, caps=False)
        for i in range(s.leaves):
            a = x0 + f + i * lw; L = polys(O.intersection(sbox(a + .003, .010, a + lw - .003, 99)))
            if L: s.one(g, tidy(L[0][0]), zl, m, hw, i)
        if s.leaves == 2 and s.astragal and s.fine != 'storefront': xm = x0 + f + lw; yt = bbox(polys(O)[0][0])[3] - .02; g.box(xm - .004, xm + .024, .02, yt, zl - .002, zl + .007, m, bevel=.002, skip='b')       # astragal over the gap
        if top:
            for q in polys(ov): s.light(g, tidy(q[0]), z - .012, s.ovl or (max(1, s.leaves), 1), fr, .03, .03)
        s.foot(g, x0, x1, z, zl, hw)

    def light(s, g, R, z, n, mat, st, bar):
        """A fixed light with sticking round every pane."""
        P = panes(R, st, *n, bar); frame_leaf(g, R, z, .04, P, mat)
        for p in P: inside(g, p, z, PUTTY, mat)
        g.glass(offset(ccw(R), -st * .6), z - .021, s.size, org=(-s.w / 2, 0), lights=(n[0], max(n[1], 1) + 2), room=s.room)

    def foot(s, g, x0, x1, z, zl, hw):
        if s.threshold: g.box(-s.w / 2 + .002, s.w / 2 - .002, -.045, .004, z - .12, .012, s.threshold, bevel=.004)
        if s.saddle:   # fluted metal saddle
            p = arr([(0, 0), (0, .004), (-.012, .010), (-.03, .013), (-.036, .0112), (-.042, .013), (-.055, .013), (-.061, .0112), (-.067, .013), (-.08, .013), (-.086, .0112), (-.092, .013), (-.112, .010), (-.127, .003), (-.127, 0)]) + [0, .0042]
            g.sweep([(x0 + .004, -zl - .075), (x1 - .004, -zl - .075)], p, ('aluminium', '#9b9a94') if s.fine != 'plank' else 'iron_black', F=Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=0, smooth=20)
        if s.matt: w = min(1.8, s.w * .92); g.box(-w / 2, w / 2, .0125, .022, .06, .98, RUBBER, bevel=.004); [g.box(-w / 2 + .05 + i * .035, -w / 2 + .063 + i * .035, .0215, .0245, .10, .94, RUBBER, bevel=0, skip='d', tint=arr([1.5] * 3)) for i in range(int((w - .1) / .035))]

    # ---- one leaf
    def one(s, g, q, z, m, hw, i):
        x0, y0, x1, y1 = bbox(q); w, h = x1 - x0, y1 - y0; th = .044; left = i == 0; hx = x0 if left else x1; lx = x1 if left else x0; sg = 1 if left else -1; st = min(s.st, w * .24); k = s.fine
        if k == 'plank': super_plank(g, q, z, m, left, h, w)
        elif k == 'steel':
            H = {'none': [], 'narrow': [rect(lx - sg * .24 - .05, y0 + 1.05, lx - sg * .24 + .05, y0 + 1.85)], 'half': [rect(x0 + .15, y0 + 1.05, x1 - .15, min(y1 - .16, y0 + 1.95))], 'full': [rect(x0 + .13, y0 + .28, x1 - .13, y1 - .14)]}[s.lite]; frame_leaf(g, q, z, th, H, m)
            for p in H:
                g.sweep(p, arr([(.024, 0), (.024, .006), (.021, .009), (.002, .009), (0, .006), (0, -.03)]), m, closed=True, bevel=0, z=z, smooth=20); g.glass(offset(p, .004), z - .022, s.size, org=(-s.w / 2, 0), room=s.room, lights=(1, 1)); a = bbox(p); [screw(g, x, y, z + .009, .0032, m) for y in np.linspace(a[1] + .06, a[3] - .06, 3) for x in (a[0] - .012, a[2] + .012)]
        else:
            rows = [('g', 1., *s.gl)] if k in ('glazed', 'storefront') else s.stack; ya, yb = y0 + s.rl, y1 - s.tr; lock = .12 if len(rows) < 4 else .09; tot = yb - ya - lock * (len(rows) - 1); y = ya; H = []; G = []; I = poly(offset(ccw(q), -st)); flat = len(q) == 4
            for r_ in rows:
                hh = tot * r_[1] / sum(t[1] for t in rows); Rr = [tidy(p[0]) for p in polys(I.intersection(sbox(x0 + st, y, x1 - st, y + hh)))]; y += hh + lock
                for R in Rr:
                    if r_[0] == 'g': P = panes(R, 0, r_[2], r_[3], s.bar_) if (r_[2] > 1 or r_[3] > 1) else [R]; H += P; G.append((R, P))
                    else:
                        c = r_[2]; a = bbox(R); X = np.linspace(a[0] - .045, a[2] + .045, c + 1)
                        for u, v in zip(X[:-1], X[1:]):
                            for p in polys(poly(R).intersection(sbox(u + .045, -9, v - .045, 99))): p = tidy(p[0]); H.append(p); G.append((p, None))
            frame_leaf(g, q, z, th, H, m)
            for R, P in G:
                if P is None: panel(g, R, z, m, s.pk); continue
                for p in P: inside(g, p, z, OVOLO if k != 'storefront' else arr([(0, 0), (-.001, -.001), (-.0015, -.016)]), m)
                g.glass(offset(ccw(R), .004), z - .0225, s.size, org=(-s.w / 2, 0), lights=(s.leaves * s.gl[0], max(1, s.gl[1])) if k == 'glazed' else (s.leaves, 1), room=s.room)
        g.box(x0 + .01, x1 - .01, y0 - .008, y0 + .012, z - .03, z - .012, RUBBER, bevel=0, skip='db')     # sweep under the leaf
        if s.hinges and k != 'plank' and s.swing == 'out':
            n = 2 if h < 1.6 else 3 if h < 2.35 else 4; ys = np.linspace(y0 + .24, y1 - .24, n)
            for y in ys: butt(g, hx, y, z, sg, hw if s.fine != 'steel' else m)
        zz = z + .0005; px = lx - sg * (st * .5 if k != 'steel' else .07); kind = s.pull if s.pull != 'auto' else {'glazed': 'bar', 'panel': 'thumb', 'steel': 'lever', 'storefront': 'bar'}.get(k)
        if k == 'plank': kind = kind or 'ring'; px = lx - sg * .11
        if s.leaves == 2 and i == 1 and kind in ('lever', 'thumb', 'knob', 'ring') and s.pull == 'auto': kind = None
        if kind: pull(g, kind, px, 1.0, zz, hw, -sg)
        if s.kick or (s.kick is None and k in ('steel',)): kh = .25 if s.rl >= .26 or k == 'steel' else s.rl - .03; g.box(x0 + .025, x1 - .025, y0 + .012, y0 + .012 + kh, z - .001, z + .0032, STEEL if hw in (STEEL, BLACK_) else hw, bevel=.0006, skip='b'); [screw(g, x, y, z + .0032, .0036, STEEL if hw in (STEEL, BLACK_) else hw) for x in np.linspace(x0 + .045, x1 - .045, 5) for y in (y0 + .03, y0 + kh - .006)]
        if s.closer or (s.closer is None and s.swing == 'in' and k in ('steel', 'storefront')): closer(g, hx + sg * .2, y1 - .1, z, sg, hw)
        if s.notice and i == 0:
            glass_ = sorted((p for p in H if k in ('glazed', 'storefront', 'steel') or any(P is not None and any(p is e for e in P) for _, P in G)), key=lambda p: abs(p[:, 1].mean() - 1.5)) if k != 'plank' else []; L = [s.notice] if isinstance(s.notice, str) else list(s.notice)
            if glass_ and k != 'steel':
                for t, p in zip(L, glass_): a = bbox(p); notices(g, t, (a[0] + a[2]) / 2 + g.rng.uniform(-.06, .06) * (a[2] - a[0]), None, z - .0215, within=a)
            else: notices(g, L, (x0 + x1) / 2 - (sg * .1 if k == 'steel' else 0), y0 + 1.56, z)


def head_run(P):
    """Open path up the right side of an outline, over its head and down the left (for mouldings that stop at the floor)."""
    P = ccw(arr(P)); i = int(np.argmin(P[:, 1] - P[:, 0] * 1e-3)); Q = np.roll(P, -i, 0); return Q if len(Q) > 2 else P


def super_plank(g, q, z, m, left, h, w):
    """Boards with V joints, wrought straps, rows of studs."""
    x0, y0, x1, y1 = bbox(q); n = max(4, int(round(w / .135))); X = np.linspace(x0, x1, n + 1); from_ = poly(q)
    for a, b in zip(X[:-1], X[1:]):
        for r in polys(from_.intersection(sbox(a + .0008, -1, b - .0008, 99))): g.plate(tidy(r[0]), z - .044, z + g.rng.uniform(-.0015, .001), m, bevel=.005, tint=tone(g, .09), uv=(g.rng.uniform(0, 1.5), g.rng.uniform(0, 1.5)))
    hx, d = (x0, 1) if left else (x1, -1); L = w * .86
    for t in ((.13, .82) if h < 2.6 else (.10, .47, .84)):
        y = y0 + t * min(h, 2.7); T = arr([(0, -.032), (.62, -.022), (.70, -.024), (.74, -.055), (.80, -.05), (.82, -.018), (.88, -.02), (1., 0)]) * [L, 1.15]; S = np.concatenate([T, (T * [1, -1])[-2::-1]]); g.plate(ccw(S * [d, 1] + [hx + d * .006, y]), z - .002, z + .0065, 'iron_black', bevel=.0022)
        for u in (.06, .2, .36, .52, .66): stud(g, hx + d * L * u, y, z + .006, .012)
        g.lathe([(.0125, -.045), (.0125, .045), (.006, .055), (0, .056)], 'iron_black', Frame((hx, y, z + .008), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=10, bevel=0)
    for y in np.arange(y0 + .28, y1 - .1, .3):
        for a, b in zip(X[:-1], X[1:]):
            if from_.contains(Point((a + b) / 2, y + .02)): stud(g, (a + b) / 2, y, z, .009)


def stud(g, x, y, z, r, mat='iron_black'): g.lathe([(r, 0), (r * .92, r * .35), (r * .55, r * .7), (0, r * .85)], mat, Frame((x, y, z)), seg_=8, bevel=0, smooth=70)


# ------------------------------------------------------------------ hardware. x, y on the door, z its face, d = +1 or -1: which way the free side of the grip points
def butt(g, x, y, z, sg, mat, h=.114):
    """Hinge: five knuckles on a pin, a sliver of each leaf."""
    F = Frame((x - sg * .004, y - h / 2, z + .006), (1, 0, 0), (0, 0, -1), (0, 1, 0)); k = h / 5; P = [(0, -.004), (.006, -.003), (.0065, 0)]
    for i in range(5): P += [(.0085, i * k + .0008), (.0085, (i + 1) * k - .0008), (.0074, (i + 1) * k)]
    g.lathe(P + [(.006, h + .003), (0, h + .004)], mat, F, seg_=8, bevel=0, smooth=30); g.box(x + sg * .003, x + sg * .024, y - h / 2, y + h / 2, z - .001, z + .0022, mat, bevel=.0006, skip='b'); g.box(x - sg * .028, x - sg * .011, y - h / 2, y + h / 2, z + .008, z + .0112, mat, bevel=.0006)


def pull(g, kind, x, y, z, mat, d=1):
    F = Frame((x, y, z)); up = lie(F); r = .0125
    if kind == 'bar':      # offset pull on two posts, bolted through
        L = .46; [g.lathe([(.019, 0), (.019, .004), (r * .9, .007), (r * .9, .062)], mat, F.at(0, q * L * .5 - q * .03, 0), seg_=10, bevel=0) for q in (-1, 1)]; g.lathe([(0, -L / 2 - .001), (r, -L / 2), (r, L / 2), (0, L / 2 + .001)], mat, up.at(0, -.062, 0), seg_=12, bevel=.002)
    elif kind == 'tube':   # long ladder pull
        L = 1.2; [pipe(g, [(0, q * .45, 0), (0, q * .45, .06)], .009, mat, F, n=8, caps=False) for q in (-1, 1)]; g.lathe([(0, -L / 2), (.016, -L / 2), (.016, L / 2), (0, L / 2)], mat, up.at(0, -.066, 0), seg_=14, bevel=.002)
    elif kind == 'lever':
        g.lathe([(.027, 0), (.027, .006), (.024, .0095), (.012, .0105), (.011, .046), (0, .047)], mat, F, seg_=16, bevel=0); pipe(g, [(0, 0, .042), (d * .02, 0, .047), (d * .095, -.001, .047), (d * .12, -.002, .040), (d * .124, -.002, .030)], .0088, mat, F, n=8); c = F.at(0, .085, 0); g.lathe([(.022, 0), (.022, .006), (.0165, .013), (0, .0135)], mat, c, seg_=14, bevel=0); g.box(-.0016, .0016, -.006, .004, .0134, .0141, 'metal_dark', F=c, bevel=0, skip='b')
    elif kind == 'knob':
        g.plate(rect(-.028, -.11, .028, .11), 0, .003, mat, F=F, bevel=.001, corner=.01); g.lathe([(.013, .002), (.011, .03), (.021, .036), (.0275, .048), (.026, .060), (.016, .067), (0, .069)], mat, F, seg_=16, bevel=0, smooth=60); g.box(-.003, .003, -.075, -.055, .003, .0036, 'metal_dark', F=F, bevel=0, skip='b')
    elif kind == 'thumb':  # cast grip with thumb latch, the usual one on old campus doors
        g.plate(shapely.unary_union([sbox(-.026, -.15, .026, .17), Point(0, .17).buffer(.026), Point(0, -.15).buffer(.026)]), 0, .0035, mat, F=F, bevel=.0012)
        a = np.linspace(0, math.pi, 9); pipe(g, [(0, -.125 + .2 * (1 - math.cos(t)) / 2, .003 + .052 * math.sin(t) ** .55) for t in a], .0092, mat, F, n=8); pipe(g, [(0, .1, .002), (0, .1, .022), (0, .094, .044), (0, .099, .056)], .006, mat, F, n=6); g.plate(Point(0, 0).buffer(.0145, 6), .052, .056, mat, F=F.at(0, .1, 0).turn(-14, 'x'), bevel=.001, back=True); g.lathe([(.0175, 0), (.0175, .006), (.013, .011), (0, .0115)], mat, F.at(0, .165, .0035), seg_=12, bevel=0)
    elif kind == 'ring':
        g.lathe([(.055, 0), (.055, .003), (.04, .008), (.022, .012), (0, .018)], mat, F, seg_=16, bevel=0); t = np.linspace(0, TAU, 21)[:-1]; pipe(g, [(.052 * math.sin(a), -.05 - .052 * math.cos(a), .017 + .004 * math.cos(a)) for a in t], .0075, mat, F, n=7, closed=True)
    elif kind == 'plate': g.box(-.045, .045, -.18, .18, 0, .0016, mat, F=F, bevel=.0006, skip='b'); [screw(g, a, b, .0016, .0036, mat, F) for a in (-.036, .036) for b in (-.168, .168)]
    elif kind == 'push':   # crash bar across the leaf; x is the free side
        L = .62; [g.box(-d * q - .02, -d * q + .02, -.035, .035, 0, .05, mat, F=F, bevel=.004, skip='b') for q in (0, L)]; g.box(min(0, -d * L), max(0, -d * L), -.017, .017, .034, .062, mat, F=F, bevel=.005)
    else: raise KeyError(f"pull '{kind}': bar tube lever knob thumb ring plate push")


def closer(g, x, y, z, sg, mat):
    """Surface closer and its arm."""
    F = Frame((x, y, z)); g.box(-.155, .155, -.032, .032, 0, .058, ('metal_dark', (2., 1.9, 1.8)) if mat != STEEL else ('aluminium', '#a9aaa8'), F=F, bevel=.005, skip='b'); g.lathe([(.012, 0), (.012, .012), (0, .013)], 'metal_dark', F.at(sg * .05, .03, .03) * Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=8, bevel=0); pipe(g, [(sg * .05, .041, .03), (sg * .27, .055, .15), (sg * .02, .075, .035)], .006, ('aluminium', '#a9aaa8'), F, n=6, square=True)


NOTES = {'hours': ('BUILDING HOURS', 9, .216, .279), 'smoke': ('NO SMOKING', 3, .15, .15), 'pull': ('PULL', 0, .11, .045), 'push': ('PUSH', 0, .11, .045), 'exit': ('NOT AN EXIT', 1, .2, .12), 'poster': ('CONCERT', 6, .28, .43), 'alarm': ('ALARM WILL SOUND', 1, .24, .08)}
def notices(g, what, x, y, z, F=None, within=None):
    """Paper and stickers. what: one name or a list of hours smoke pull push exit poster alarm. within: a pane (x0, y0, x1, y1) that must hold it."""
    F0 = F or WORLD; yy = 0
    for k in [what] if isinstance(what, str) else what:
        t, n, w, h = NOTES[k]
        if within is not None: q = min(1, (within[2] - within[0] - .02) / w, (within[3] - within[1] - .02) / h); w, h = w * q, h * q; y = within[1] + (within[3] - within[1] - h) * g.rng.uniform(.3, .8) + h
        F = F0.at(x, y, z); c = {'smoke': '#f2efe8', 'poster': '#20394f', 'alarm': '#a3201c'}.get(k, '#efece3'); ink = '#e9e6dd' if k in ('poster', 'alarm') else '#20201f'; f = F.at(g.rng.uniform(-.01, .01), yy, 0).turn(g.rng.uniform(-1.2, 1.2)); g.plate(rect(-w / 2, -h, w / 2, 0), 0, .003, ('paint_smooth', c), F=f, bevel=0); cap = min(.03, h * .5, .03 * w * .84 / glyphs(t, .03, 'grotesk')[1]); P, _ = glyphs(t, cap, 'grotesk'); [g.plate(p.simplify(.0006), .003, .0036, ('paint_smooth', ink), F=f.at(0, -.012 - cap / 2 - (h * .5 - .012 - cap / 2 if n == 0 else 0), 0), bevel=0, sides=False) for p in P]
        top = -.03 - cap
        for i in range(n): yl = top - (h + top - .02) * (i + .5) / n; l = w * g.rng.uniform(.5, .82); g.plate(rect(-w * .41, yl - .003, -w * .41 + l, yl + .003), .003, .0035, ('paint_smooth', ink), F=f, bevel=0, sides=False, tint=arr([1.6] * 3) if k != 'poster' else None)
        yy -= h + .05


def door(w, h, **k): return FineDoor(w, h, **k)
