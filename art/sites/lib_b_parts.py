"""Repeated things made by sites-b. Same rules as lib_parts.py: x right, y back (the front looks along -y), z up, standing on z = 0, metres; g.lod is 0, 1, 2. Shared by all places.
cafe_table cafe_chair cafe_bench cafe_bin        black strap steel, in front of Goldwin Smith and Olin
bin_trash bin_recycle                            brown steel frame with aggregate panels, all over the quad
post_ball                                        black post with a ball, carries the chains (chains: More.chain in lib_b_things.py)
bike_road_* bike_city_* bike_mtb_*               bicycles; rack_hoop
drain_square drain_round manhole valve_box       iron in the ground"""
from lib import *
BLACK, BROWN, STEEL = ('iron_black', '#ffffff'), ('metal_dark', '#54392b'), ('aluminium', '#b9bbbb')


def ribbon(g, P, side, w, t, mat, tint=None, caps=True):
    """Flat bar of width w along `side` and thickness t following a 3-D line."""
    P = arr(P); s = unit(arr(side)); d = np.gradient(P, axis=0); d = unit(d); n = unit(np.cross(d, s)); a, b = P - s * w / 2, P + s * w / 2; u = n * t / 2; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); k = len(P); i = np.arange(k - 1); I = np.concatenate([np.stack([i, i + 1, k + i + 1], 1), np.stack([i, k + i + 1, k + i], 1)])
    for A, B, N, wd in ((a + u, b + u, n, w), (b - u, a - u, -n, w), (b + u, b - u, np.tile(s, (k, 1)), t), (a - u, a + u, np.tile(-s, (k, 1)), t)): g.add(np.concatenate([A, B]), np.concatenate([N, N]), np.concatenate([np.c_[0 * L, L], np.c_[0 * L + wd, L]]), I, mat, tint)
    if caps:
        for q, sg in ((0, -1), (-1, 1)): g.add([a[q] + u[q], b[q] + u[q], b[q] - u[q], a[q] - u[q]], d[q] * sg, [(0, 0), (w, 0), (w, t), (0, t)], [(0, 1, 2), (0, 2, 3)], mat, tint)
def smooth(P, k=4): return path_of(P)[::max(1, 1)] if k is None else arr([q for i in range(len(P) - 1) for q in [_cr(P, i, t) for t in np.arange(k) / k]] + [P[-1]])
def _cr(P, i, t): P = arr(P); n = len(P); a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


# ------------------------------------------------------------------ cafe furniture: 1 1/2 inch straps, one sweep from the seat into the back
SEAT = arr([(-.315, .335), (-.31, .385), (-.285, .422), (-.24, .435), (-.12, .425), (.03, .408), (.125, .412), (.185, .45), (.215, .53), (.245, .68), (.28, .845), (.298, .87), (.322, .865)])
def seating(g, w, n, arms=True, legs=2):
    lod = g.lod; M = BLACK; k = [3, 1, 1][lod]; Q = smooth(SEAT, k) if lod < 2 else SEAT[[0, 3, 6, 8, 11]]; m = [n, max(3, n // 3), 1][lod]; pw = [.038, w / m * .72, w][lod]
    for i in range(m): x = -w / 2 + (i + .5) * w / m; ribbon(g, np.c_[np.full(len(Q), x), Q], (1, 0, 0), pw, .005, M, caps=lod == 0)
    if lod == 2: g.box(-w / 2, w / 2, -.24, .22, .0, .4, M, bevel=0, skip='ud') if False else None; return
    for y, z in ((-.305, .39), (.0, .402), (.255, .74)): g.tube([(-w / 2, y, z), (w / 2, y, z)], .011, M, n=[8, 4][lod], caps=False) if lod == 0 else None
    for sg in (-1, 1):
        x = sg * (w / 2 + .012); r = .0135; c = [6, 2][lod]; bend = lambda P: smooth(P, c)
        g.tube(bend([(x, -.335, 0), (x, -.318, .20), (x, -.292, .40), (x, -.275, .56), (x, -.235, .635), (x, -.12, .655), (x, .06, .648), (x, .20, .635), (x, .238, .65)]), r, M, n=[9, 4][lod]); g.tube(bend([(x, .315, 0), (x, .255, .2), (x, .20, .42), (x, .235, .62), (x, .275, .82)]), r, M, n=[9, 4][lod])
        if lod == 0: g.tube([(x, -.30, .345), (x, -.1, .398), (x, .19, .40)], .009, M, n=6); [g.lathe([(0, -.002), (.02, -.002), (.02, .012), (.014, .02)], ('metal_dark', '#2a2a2a'), Frame((x, y, 0)), seg_=8) for y in (-.335, .315)]
@part('cafe_chair', 12, 38, 110)
def _(g): seating(g, .56, 12)
@part('cafe_bench', 12, 40, 130, solids=[(rect(-.75, -.3, .75, .3), .45)])
def _(g): seating(g, 1.48, 31)
@part('cafe_table', 12, 40, 120, solids=[(circle(0, 0, .42, 8), .74)])
def _(g):
    """Round strap top, 91 cm, on four bowed legs with a ring."""
    lod = g.lod; R = .455; M = BLACK; z = .735
    if lod == 0:
        n = 19
        for i in range(n):
            x = -R + (i + .5) * 2 * R / n; h = math.sqrt(max(0, (R - .012) ** 2 - x * x))
            if h > .03: ribbon(g, [(x, -h, z), (x, h, z)], (1, 0, 0), .038, .005, M, caps=False)
        for y in (-.2, .2): h = math.sqrt(R * R - y * y) - .01; ribbon(g, [(-h, y, z - .008), (h, y, z - .008)], (0, 1, 0), .03, .005, M)
    else: g.plate(circle(0, 0, R, [0, 14, 8][lod]), z - .006, z, M, bevel=0, back=lod == 1)
    if lod < 2: t = np.linspace(0, TAU, [33, 13][lod]); ring = np.stack([R * np.cos(t), R * np.sin(t), 0 * t + z - .008], 1); g.tube(ring[:-1], .0145, M, n=[8, 4][lod], closed=True)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; e = arr([math.cos(a), math.sin(a), 0]); P = [e * .40 + [0, 0, z - .02], e * .30 + [0, 0, .60], e * .235 + [0, 0, .42], e * .27 + [0, 0, .2], e * .385 + [0, 0, 0]]
        if lod < 2: g.tube(smooth(P, [6, 1][lod]), .0125, M, n=[8, 3][lod])
        else: g.tube([P[0], P[-1]], .014, M, n=3, caps=False)
    if lod == 0: t = np.linspace(0, TAU, 21)[:-1]; g.tube(np.stack([.236 * np.cos(t), .236 * np.sin(t), 0 * t + .42], 1), .008, M, n=6, closed=True)
@part('cafe_bin', 12, 40, 140, solids=[(circle(0, 0, .33, 8), .9)])
def _(g):
    """Round litter bin of vertical straps, flared rim, steel liner."""
    lod = g.lod; M = BLACK; n = [30, 12, 0][lod]; prof = arr([(.27, .06), (.285, .2), (.292, .5), (.30, .72), (.335, .84), (.35, .86)])
    if lod < 2:
        for k in range(n): a = TAU * k / n; e = arr([math.cos(a), math.sin(a)]); ribbon(g, np.c_[np.outer(prof[:, 0], e), prof[:, 1]], (-e[1], e[0], 0), [.038, .1][lod], .005, M, caps=False)
        for r, z in ((.272, .07), (.294, .5), (.35, .86)): t = np.linspace(0, TAU, [29, 11][lod])[:-1]; g.tube(np.stack([r * np.cos(t), r * np.sin(t), 0 * t + z], 1), .012, M, n=[7, 3][lod], closed=True)
        g.lathe([(.0, .1), (.235, .1), (.25, .82), (.262, .83), (.25, .815)], ('metal_dark', '#3b3c3b'), seg_=[22, 10][lod]); [g.tube([(q * .2, 0, .07), (q * .24, 0, 0)], .014, M, n=5) for q in (-1, 1)]
    else: g.lathe([(.27, .0), (.29, .5), (.35, .86), (.25, .84)], M, seg_=8)


# ------------------------------------------------------------------ the brown bins of the quad: 57 cm square, 1.03 m high, tan aggregate in a brown steel frame
def aggregate_bin(g, recycle):
    lod = g.lod; a = .285; M = BROWN; T = ('gravel', (1.35, 1.12, .82)); H = 1.03; leg = .05
    if lod == 2: g.box(-a, a, -a, a, .05, .72, T, bevel=0, skip='d'); g.box(-a, a, -a, a, .72, H, M, bevel=0, skip='d'); return
    for sx in (-1, 1):
        for sy in (-1, 1): x0, x1 = sorted((sx * (a - leg), sx * a)); y0, y1 = sorted((sy * (a - leg), sy * a)); g.box(x0, x1, y0, y1, .03, H - .03, M, bevel=.004); g.box(x0 + .008, x1 - .008, y0 + .008, y1 - .008, 0, .03, ('metal_dark', '#2b2623'), bevel=.002, skip='u') if lod == 0 else None
    for k in range(4):
        F = Frame().turn(90 * k).at(0, 0, 0); i = a - leg + .001; f = lambda x0, x1, z0, z1, y0, y1, m: g.box(x0, x1, y0, y1, z0, z1, m, F=F, bevel=.003 if lod == 0 else 0)
        f(-i, i, .03, .115, -a, -a + .045, M); f(-i, i, .715, .80, -a, -a + .045, M); f(-i, i, .115, .715, -a + .012, -a + .04, T)
        if recycle:
            R = Polygon(rect(-i, .80, i, H - .03)); W = Frame((0, -a + .008, 0), (1, 0, 0), (0, 0, 1)).turn(0) if False else None; P = R.difference(Polygon(circle(0, .925, .062, 20 if lod == 0 else 8))); Fw = Frame.wall(rot2([(-1, -a + .006)], 90 * k)[0], rot2([(1, -a + .006)], 90 * k)[0]).at(1, 0, 0); g.plate(P, -.02, 0, M, F=Fw, bevel=.002 if lod == 0 else 0); g.plate(circle(0, .925, .07, 12), -.09, -.05, ('metal_dark', '#0d0c0c'), F=Fw, sides=False, bevel=0)
            if lod == 0: g.prints.append((Fw.p(arr([(-.15, .825, .0015), (.15, .825, .0015), (.15, .853, .0015), (-.15, .853, .0015)])), Fw.v(arr([0, 0, 1.])), PR['recycle'], (1, 1, 1)))
        else: f(-i, i, H - .075, H - .03, -a, -a + .045, M); g.box(-i, i, -a + .02, -a + .03, .80, .83, M, F=F, bevel=.002, skip='d') if lod == 0 else None
    # lid: a shallow hipped tray with a rolled edge
    e = a + .012; g.box(-e, e, -e, e, H - .032, H - .008, M, bevel=.008); t = [(-e + .02, -e + .02, H - .008), (e - .02, -e + .02, H - .008), (e - .02, e - .02, H - .008), (-e + .02, e - .02, H - .008)]
    for i in range(4): g.face([t[i], t[(i + 1) % 4], (0, 0, H + .02)], M)
    if not recycle: g.box(-a + .055, a - .055, -a + .055, a - .055, .12, .79, ('metal_dark', '#191817'), bevel=0, skip='d')
from lib_b_prints import RECTS as PR, ATLAS
@part('bin_trash', 14, 45, 170, solids=[(rect(-.29, -.29, .29, .29), 1.03)])
def _(g): aggregate_bin(g, False)
@part('bin_recycle', 14, 45, 170, solids=[(rect(-.29, -.29, .29, .29), 1.03)], print=ATLAS)
def _(g): aggregate_bin(g, True)


@part('post_ball', 14, 45, 140, solids=[(circle(0, 0, .05, 6), .9)])
def _(g):
    """Post of the chain fences: 7 cm black pipe, collar, ball. Rings for two chains."""
    lod = g.lod; M = BLACK; n = [14, 7, 4][lod]
    if lod == 2: g.lathe([(.036, -.1), (.036, .84), (.03, .92), (0, .94)], M, seg_=4); return
    g.lathe([(.036, -.15), (.036, .80), (.044, .803), (.046, .815), (.044, .827), (.03, .832), (.018, .84), (.018, .848)], M, seg_=n); t = np.linspace(-1.2, math.pi / 2, [8, 4][lod]); g.lathe(np.stack([.044 * np.cos(t), .888 + .044 * np.sin(t)], 1), M, seg_=n, smooth=80, bevel=0)
    if lod == 0:
        g.lathe([(.055, -.02), (.055, .004), (.037, .012)], M, seg_=n)
        for z in (.755, .43):
            for sg in (-1, 1): a = np.linspace(0, TAU, 11)[:-1]; g.tube(np.stack([sg * (.047 + .013 * np.cos(a)), 0 * a, z + .013 * np.sin(a)], 1), .0035, M, n=5, closed=True)


# ------------------------------------------------------------------ bicycles
def wheel(g, x, r, tyre, rim, lod, spokes=28, disc=None):
    """Wheel in the xz plane at (x, 0, r)."""
    F = Frame((x, 0, r), (1, 0, 0), (0, 0, 1)); n = [30, 12, 8][lod]; t = np.linspace(0, TAU, n + 1)[:-1]; ring = lambda q: np.stack([q * np.cos(t), q * np.sin(t), 0 * t], 1)
    g.tube(ring(r - tyre), tyre, ('metal_dark', '#1c1b1a'), F=F, n=[8, 4, 3][lod], closed=True)
    if lod == 2: return
    rr = r - 2 * tyre - .006; g.tube(ring(rr), .0085, rim, F=F, n=[6, 3][lod], closed=True); g.tube([(0, 0, -.045), (0, 0, .045)], .013, STEEL, F=F, n=[8, 4][lod])
    m = [spokes, 8][lod]
    for k in range(m): a = TAU * k / m; sg = (-1) ** k; c = a + sg * .35 * (1 if k % 4 < 2 else -1); g.tube([(.017 * math.cos(c), .017 * math.sin(c), sg * .028), (rr * math.cos(a), rr * math.sin(a), 0)], [.0011, .0016][lod], STEEL, F=F, n=3, caps=False)
def bicycle(g, kind, col, seed=0, fender=False, basket=False, rack=False, lean=0.):
    """A real frame: 54 cm, front wheel towards +x, standing upright, wheels on z = 0."""
    lod = g.lod; r = np.random.default_rng(seed); wr, ty = dict(road=(.34, .0125), city=(.345, .0175), mtb=(.335, .026))[kind]; C = ('paint_smooth', col); K = ('metal_dark', '#262524'); S = STEEL; rim = S if kind != 'mtb' else K; bb = arr([-.005, 0, .275]); rear, front = arr([-.43, 0, wr]), arr([.575, 0, wr])
    head1 = arr([.395, 0, .80]) if kind != 'mtb' else arr([.38, 0, .82]); hd = unit(arr([-.31, 0, .95])); head0 = head1 - hd * .13; st = arr([-.17, 0, .78]) if kind != 'city' else arr([-.165, 0, .75]); sd = unit(st - bb); T = lambda P, q, m=C, n=None: g.tube(P, q, m, n=n or [8, 4, 3][lod], caps=lod == 0)
    wheel(g, rear[0], wr, ty, rim, lod); wheel(g, front[0], wr, ty, rim, lod); low = head0 + (bb - head0) * .02
    if kind == 'city': T(smooth([head1 - hd * .03, (head1 + bb) / 2 + [-.02, 0, -.09], bb + sd * .22], [5, 2, 1][lod]), .0135)
    else: T([head1 - hd * .025, st - sd * .03], .0135)
    T([low, bb], .016); T([bb, st], .0135); T([head0, head1], .018)
    for sg in (-1, 1):
        a = arr([0, sg, 0]); T([bb + a * .02, rear + a * .055 + [.03, 0, 0], rear + a * .055], .0075, C); T([st + a * .012 - sd * .03, rear + a * .055], .0065, C); fork = [head0 - hd * .02 + a * .038, head0 - hd * .20 + a * .046, front + a * .048 + [-.03, 0, .06], front + a * .048]; T(smooth(fork, [3, 1, 1][lod]) if lod == 0 else fork, .0095 if kind != 'mtb' else .015, C if kind != 'mtb' else K)
    if lod == 2: T([st, st + sd * .14], .012, K); g.box(-.36, -.09, -.05, .05, .93, .97, K, bevel=0, skip='d'); T([(head1 + hd * .08) + [0, -.26, 0], (head1 + hd * .08) + [0, .26, 0]], .013, K); return
    T([head0 - hd * .02 + [0, -.045, 0], head0 - hd * .02 + [0, .045, 0]], .012, C if kind != 'mtb' else K); post = st + sd * (.16 if kind != 'road' else .19); T([st - sd * .01, post], .0125, S)
    # saddle
    k = [7, 4][lod]; u = np.linspace(0, 1, k); L = .27; W = .072 * np.interp(u, [0, .25, .6, 1], [.9, 1.05, .42, .3]); zc = .035 + .012 * np.cos(u * TAU) + .012 * (u < .15); R = []
    for i in range(k): a = np.linspace(0, math.pi, 7); R.append(np.stack([np.full(7, post[0] - .13 + u[i] * L), W[i] * np.cos(a), post[2] + zc[i] - .022 + .03 * np.sin(a) ** .7], 1))
    g.skin(arr(R).transpose(0, 1, 2), K, closed=False, smooth=80); g.face(np.concatenate([arr(R)[:, 0], arr(R)[::-1, -1]]), K) if lod == 0 else None
    # bars
    s1 = head1 + hd * .045; T([head1, s1], .014, K); hb = s1 + ([.09, 0, .02] if kind != 'city' else [.03, 0, .07]); T([s1, hb], .0125, K)
    if kind == 'road':
        for sg in (-1, 1): T(smooth([hb, hb + [0, sg * .17, 0], hb + [.03, sg * .21, -.002], hb + [.085, sg * .212, -.03], hb + [.075, sg * .215, -.10], hb + [.0, sg * .22, -.13]], [4, 2][lod]), .0125, K); T(smooth([hb + [.07, sg * .212, -.02], hb + [.105, sg * .212, .02], hb + [.11, sg * .212, -.08]], [3, 1][lod]), .008, K)
    else:
        for sg in (-1, 1): q = [hb, hb + [-.005, sg * .12, .01 if kind == 'mtb' else .05], hb + [-.03 if kind == 'mtb' else -.12, sg * .29, .015 if kind == 'mtb' else .06]]; T(smooth(q, [4, 2][lod]), .011, S if kind == 'city' else K); e = arr(q[-1]); f = unit(e - arr(q[1])); T([e - f * .11, e + f * .005], .016, K); T([e - f * .11 + [.02, 0, -.005], e - f * .02 + [.045, 0, -.02]], .005, S, 4) if lod == 0 else None
    # drive: chainring, cranks, pedals, chain, sprockets
    F = Frame(bb + [0, -.045, 0], (1, 0, 0), (0, 0, 1)); g.plate(Polygon(circle(0, 0, .092, [26, 9][lod])).difference(Polygon(circle(0, 0, .07, [18, 7][lod]))), -.0015, .0015, K if kind != 'road' else S, F=F, back=True, bevel=0); a0 = float(r.uniform(0, TAU))
    for sg in (1, -1): e = arr([math.cos(a0), 0, math.sin(a0)]) * sg; o = arr([0, -sg * .062, 0]); T([bb + o * .8, bb + o + e * .17], .0085, S, 5); c = bb + o * 1.75 + e * .17; g.box(c[0] - .045, c[0] + .045, c[1] - .042, c[1] + .042, c[2] - .012, c[2] + .012, K, bevel=.004 if lod == 0 else 0)
    if lod == 0:
        for a in np.arange(5) * TAU / 5 + a0: g.tube([bb + [0, -.045, 0], bb + [.08 * math.cos(a), -.045, .08 * math.sin(a)]], .006, S, n=4)
        q = [bb + [0, -.045, .092], rear + [0, -.04, .036], rear + [-.036, -.04, 0], rear + [0, -.04, -.036], rear + [.03, -.04, -.10], bb + [0, -.045, -.092], bb + [.08, -.045, -.045], bb + [.08, -.045, .045]]; ribbon(g, q + [q[0]], (0, 1, 0), .008, .006, ('metal_dark', '#4a4540'), caps=False); [g.lathe([(0, 0), (rad_, 0), (rad_, .002), (0, .002)], S, Frame(rear + [0, -.034 - .004 * i, 0], (1, 0, 0), (0, 0, 1)), seg_=14, bevel=0) for i, rad_ in enumerate((.045, .036, .028))]
        cab = lambda *P: g.tube(smooth([arr(p) for p in P], 5), .0022, K, n=4, caps=False); cab(hb + [.03, .1, 0], hb + [.09, .04, -.06], head0 + [.05, .02, -.02], head0 - hd * .06 + [.02, .01, 0]); cab(hb + [.03, -.1, 0], hb + [.08, -.05, -.05], head1 + [.0, -.03, -.05], (head1 + st) / 2 + [0, -.018, -.01], st + [.02, -.018, -.02]); T([st - sd * .1 + [0, -.02, 0], st - sd * .22 + [.02, -.02, 0]], .012, K)
        g.box(front[0] - .02, front[0] + .02, -.004, .004, wr * 2 + .0, wr * 2 + .03, K, bevel=0); [g.box(rear[0] - .02, rear[0] - .005, -.02, .02, wr * 2 + .0, wr * 2 + .03, ('enamel_panel', '#b3231d'), bevel=.002)]
    if fender:
        for w in (rear, front): t = np.radians(np.linspace(-5, 190, [15, 6][lod]) if w is rear else np.linspace(20, 170, [13, 5][lod])); ribbon(g, np.stack([w[0] + (wr + .014) * np.cos(t), 0 * t, w[2] + (wr + .014) * np.sin(t)], 1), (0, 1, 0), .048, .003, C if fender == 1 else S)
    if rack: z = wr * 2 + .05; [T([rear + [.12, s * .06, z - wr], rear + [-.2, s * .06, z - wr]], .005, K, 5) for s in (-1, 0, 1)]; [T([rear + [-.02, s * .06, z - wr], rear + [0, s * .06, .02]], .005, K, 5) for s in (-1, 1)]
    if basket:
        c = hb + [.17, 0, -.06]; w, d, h = .17, .13, .2
        for z in np.linspace(-h / 2, h / 2, [6, 3][lod]): k = 1 - .15 * (.5 - z / h); T([c + [-d * k, -w * k, z], c + [d * k, -w * k, z], c + [d * k, w * k, z], c + [-d * k, w * k, z], c + [-d * k, -w * k, z]], .0028, S, 3)
        for x, y in [(sx * d, y) for sx in (-1, 1) for y in np.linspace(-w, w, [7, 3][lod])] + [(x, sy * w) for sy in (-1, 1) for x in np.linspace(-d, d, [5, 2][lod])]: T([c + [x * .85, y * .85, -h / 2], c + [x, y, h / 2]], .0022, S, 3)
BIKES = dict(bike_road_blue=dict(kind='road', col='#2c5a93', seed=1), bike_road_white=dict(kind='road', col='#e3e1da', seed=2), bike_road_green=dict(kind='road', col='#2f6b4c', seed=3), bike_city_red=dict(kind='city', col='#9c2620', seed=4, fender=1, rack=True), bike_city_cream=dict(kind='city', col='#d8caa6', seed=5, fender=1, basket=True),
             bike_mtb_black=dict(kind='mtb', col='#2b2c2f', seed=6), bike_mtb_silver=dict(kind='mtb', col='#a9adb0', seed=7), bike_mtb_orange=dict(kind='mtb', col='#b5561d', seed=8, rack=True))
for n_, k_ in BIKES.items(): part(n_, 9, 26, 90)(lambda g, k_=k_: bicycle(g, **k_))
@part('rack_hoop', 14, 40, 120, solids=[(rect(-.03, -.36, .03, .36), .9)])
def _(g):
    """Upside-down U for two bicycles: 48 mm pipe, 76 cm across (along y), 86 cm high, on two plates."""
    lod = g.lod; a = np.linspace(0, math.pi, [13, 5, 3][lod]); P = [(0, -.33, 0)] + [(0, -.33 + .16 - .16 * math.cos(t), .70 + .16 * math.sin(t)) for t in a[: len(a) // 2 + 1]] + [(0, .17 + .16 * math.sin(t), .70 + .16 * math.cos(t)) for t in np.linspace(0, math.pi / 2, [7, 3, 2][lod])] + [(0, .33, 0)]; g.tube(P, .024, BLACK, n=[10, 5, 3][lod])
    if lod == 0: [(g.lathe([(0, 0), (.075, 0), (.075, .008), (.028, .012)], BLACK, Frame((0, y, 0)), seg_=16), [g.lathe([(.009, .008), (.009, .018), (0, .02)], STEEL, Frame((.052 * math.cos(q), y + .052 * math.sin(q), 0)), seg_=6) for q in (.7, 2.3, 3.9, 5.5)]) for y in (-.33, .33)]


@part('rack_staple', 14, 40, 130, solids=[(rect(-.42, -.03, .42, .03), .88)])
def _(g):
    """Square hoop between the libraries: 5 cm black square tube, 84 cm across (along x), 88 cm high, set in the paving."""
    lod = g.lod; a = .025; b_ = .003 if lod == 0 else 0
    for sg in (-1, 1): x0, x1 = sorted((sg * .42, sg * .37)); g.box(x0, x1, -a, a, -.1, .83, BLACK, bevel=b_, skip='d'); g.box(x0 - .01, x1 + .01, -a - .01, a + .01, 0, .006, BLACK, bevel=0) if lod == 0 else None
    g.box(-.42, .42, -a, a, .83, .88, BLACK, bevel=b_)


# ------------------------------------------------------------------ iron in the ground. Their top is at z = 0: put them with up=.016 on paving
IRON = ('metal_dark', '#4a443e')
@part('drain_square', 16, 45, 60)
def _(g):
    """Catch basin grate, 60 cm, bars across, in a rim."""
    lod = g.lod; a = .305; 
    if lod: g.plate(rect(-a, -a, a, a), -.02, .002, IRON, bevel=0, sides=False); return
    g.plate(Polygon(rect(-a, -a, a, a)).difference(Polygon(rect(-a + .03, -a + .03, a - .03, a - .03))), -.05, .003, IRON, bevel=.003); g.plate(rect(-a, -a, a, a), -.13, -.12, ('metal_dark', '#0c0b0a'), sides=False, bevel=0); n = 12; w = 2 * (a - .036) / n
    for i in range(n): x = -a + .036 + (i + .5) * w; g.box(x - w * .28, x + w * .28, -a + .03, a - .03, -.06, .001, IRON, bevel=.003, skip='d')
    for y in (-.1, .1): g.box(-a + .03, a - .03, y - .012, y + .012, -.06, -.001, IRON, bevel=.002, skip='d')
def lid(g, R, teeth, words=False):
    lod = g.lod
    if lod: g.plate(circle(0, 0, R + .03, 14), -.02, .002, IRON, bevel=0, sides=False); return
    g.plate(Polygon(circle(0, 0, R + .035, 40)).difference(Polygon(circle(0, 0, R + .004, 40))), -.05, .003, IRON, bevel=.003); g.plate(circle(0, 0, R + .01, 32), -.05, -.012, ('metal_dark', '#15130f'), sides=False, bevel=0); g.plate(circle(0, 0, R, 40), -.03, -.003, IRON, bevel=.002)
    s = teeth; k = int(R / s) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            x, y = i * s, j * s
            if math.hypot(x, y) < R - s * .75: g.box(x - s * .31, x + s * .31, y - s * .31, y + s * .31, -.004, .0015, IRON, bevel=.0015, skip='d')
    for sg in (-1, 1): g.plate(circle(0, sg * (R - .05), .014, 8), -.004, .0022, ('metal_dark', '#0c0b0a'), sides=False, bevel=0)
@part('manhole', 16, 45, 70)
def _(g): lid(g, .30, .052)
@part('manhole_small', 14, 35, 50)
def _(g): lid(g, .125, .034)
@part('valve_box', 10, 22, 30)
def _(g): lid(g, .066, .03)
@part('drain_round', 14, 35, 50)
def _(g):
    """Yard drain, 30 cm, radial slots."""
    lod = g.lod; R = .15
    if lod: g.plate(circle(0, 0, R + .02, 12), -.02, .002, IRON, bevel=0, sides=False); return
    P = Polygon(circle(0, 0, R + .02, 30))
    for k in range(12): a = TAU * k / 12; e, n = arr([math.cos(a), math.sin(a)]), arr([-math.sin(a), math.cos(a)]) * .007; P = P.difference(Polygon([e * .05 - n, e * .13 - n * 1.5, e * .13 + n * 1.5, e * .05 + n]))
    g.plate(P, -.025, .002, IRON, bevel=.0015); g.plate(circle(0, 0, R + .01, 16), -.09, -.08, ('metal_dark', '#0c0b0a'), sides=False, bevel=0)
