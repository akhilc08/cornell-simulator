"""Small real things of the Arts Quad that no place had: skylights on Stimson's lawn, seat circle south of Lincoln, bus shelter, bicycles at Goldwin Smith's north-west corner,
Stimson's east walk with its benches, steps and chains, recycling carts, sign posts, the bench at Olin. State of 2025.
Where: flights of 2018 and 2023 (30 cm), lidar of 2020, and photographs whose cameras were solved against measured building corners (docs/notes/quad/small-things.md). Lanterns: geo/props/place.py."""
from lib_b_core import *
import lib_b_parts
from lib_parts import cart
INFO = dict(slug='quad-things', name='Arts Quad, small things', box=(-24, 2, 178, 262))
TEAK = arr([.66, .285, .215])


def build(s):
    b = More(s); skylights(s); circle_(s, b); shelter(s); bicycles(s); stimson_walk(s, b)
    for i, (x, y) in enumerate([(-17.4, 89.75), (-18.12, 89.8)]): s.put('cart_blue', x, y, 2 + 5 * i)                  # roll-out carts by the south wall of Morrill (2021 and 2025)
    for i, (x, y) in enumerate([(-19.0, 89.8), (-19.7, 89.7), (-20.42, 89.8)]): s.put('cart_dark', x, y, -3 + 4 * i)
    s.put('sign_access', -9.0, 114.95, 92)                                                                             # at Morrill's middle door. Tjaden's stands in arts-quad.py
    s.put('bench_arms', 27.9, 63.1, 178)                                                                                # Olin, by the path (2021)
    b.done()


# ------------------------------------------------------------------ Stimson
def skylights(s):
    for x, y, z in ((124.2, 50.2, None), (130.6, 50.5, None), (147.2, 51.05, None), (153.6, 51.25, 252.48)):      # the last one: terrain/fills.ts takes away the hump the lidar left there
        z = z or max(s.z(x + a, y + c) for a in (-1.7, 1.7) for c in (-1.7, 1.7)); s.put('skylight', x, y, 2.2, z=z)


def stimson_walk(s, b):
    """East walk: teak benches face to face, chains behind them, steps at the north end (photograph of June 2025)."""
    X0, X1, Y0, Y1 = 168.95, 172.3, 8.3, 23.0; z0 = s.z(170.6, 22.0) ; z1 = s.z(170.6, 24.9); n = 3; rise = (z1 - z0) / n; d = .36
    for i in range(n):
        y = Y1 + d * i; s.g.box(X0, X1, y, y + d + .05, z0 - .4, z0 + rise * (i + 1), ('concrete_smooth', (.93, .92, .90)), bevel=.012, skip='d', w=.8)
        s.card(rect(X0, y, X1, y + d + .02), 'bluestone_smooth', z=z0 + rise * (i + 1))
    s.cut(rect(X0, Y1, X1, Y1 + d * n), inset=.0)
    for y in (9.05, 13.85): s.put('bench_teak', 169.5, y, 91)           # their backs to the building
    for y in (9.55, 12.95, 16.35): s.put('bench_teak', 172.02, y, -89)
    b.chain([(168.98, y) for y in (7.3, 10.2, 13.0, 16.0, 19.4, 22.6)], heights=(.755,), sag=(.12,), last=False); b.chain([(172.62, y) for y in (7.5, 10.4, 13.2, 16.5, 19.6, 22.8)], heights=(.755,), sag=(.12,), last=False)
    s.solid(rect(168.94, 7.3, 169.02, 22.6), s.z(169, 15) - .3, s.z(169, 15) + .8); s.solid(rect(172.58, 7.5, 172.66, 22.8), s.z(172.6, 15) - .3, s.z(172.6, 15) + .8)


# ------------------------------------------------------------------ south of Lincoln
def circle_(s, b):
    pad = Polygon([(123.75, 244.95), (129.75, 244.95), (129.75, 248.3), (131.0, 250.2), (130.4, 251.25), (123.75, 250.9)]); way = strip(path_of([(125.45, 241.0), (125.75, 245.0), (126.5, 247.3), (128.0, 249.0), (129.9, 250.4), (131.5, 252.2), (132.4, 255.0)]), -1.0, 1.0)
    P = pad.difference(way).buffer(-.05).buffer(.045).simplify(.012); s.cast(P, (1.5, 1.5), 2.2, (123.75, 244.95), colour=palette((3, '#c9c5b9', .03), (1, '#c1bcb0', .03)), dirt=.8)
    bed = Polygon(path_of([(127.0, 237.9), (127.15, 241.5), (127.2, 244.75), (129.9, 244.8), (130.2, 248.0), (132.6, 250.9), (134.6, 251.7), (136.5, 249.8), (137.2, 247.2), (134.6, 243.6), (131.2, 240.4), (128.4, 238.2)], True)).difference(pad.buffer(.03)); g = crumble(bed, .05, step=.2, seed=4)
    s.sheet(g, 'mulch', None, .02, .8); s.card(g, 'mulch', lift=.02); s.cut(g)
    for n, x, y, a in (('cafe_bench', 124.35, 248.9, 90), ('cafe_bench', 125.6, 250.45, 3), ('cafe_bench', 124.45, 246.2, 118), ('cafe_bench', 129.2, 246.7, -88), ('cafe_bench', 128.35, 245.45, 182)): s.put(n, x, y, a)
    for x, y, a in ((126.0, 248.9, 40), (127.2, 250.6, -20), (128.7, 247.9, -130)): s.put('cafe_chair', x, y, a)
    s.put('cafe_bin', 124.2, 250.45, 0)
    c = (121.3, 234.2); t = np.linspace(0, TAU, 22, endpoint=False); r = 1 + .1 * np.sin(3 * t) + .06 * np.sin(5 * t + 1); ring = Polygon(np.c_[c[0] + 1.55 * r * np.cos(t), c[1] + 1.15 * r * np.sin(t)]); s.sheet(ring, 'mulch', None, .02, .6); s.card(ring, 'mulch', lift=.02); s.cut(ring)
    s.put('stone_memorial', 122.15, 233.85, 25)


def shelter(s): s.put('bus_shelter', 168.35, 256.4, 90)                 # open towards East Avenue; roof 1.5 x 3.1 m in both flights


def bicycles(s):
    """Row in the corner north of Goldwin Smith's north-west pavilion (photograph of March 2019; dark row in the flight of 2018)."""
    r = s.rng; names = list(lib_b_parts.BIKES)
    for i in range(5):
        x = 111.7 + .86 * i; s.put('rack_hoop', x, 227.75, 2.2)
        for sg in ([1], [1, -1], [], [-1], [1])[i]: s.put(names[int(r.integers(len(names)))], x + .09 * sg, 227.7 + r.normal(0, .06), 2.2 + 90 * sg + r.normal(0, 3))


# ------------------------------------------------------------------ the things themselves. x right, y back, z up; people look towards -y
@part('skylight', 22, 70, 320, solids=[(rect(-1.74, -1.74, 1.74, 1.74), .55)])
def _(g):
    """Low glass pyramid over the reading room below: concrete curb cast in boards, 3.4 m square, black angle frame, eight black bars across every face over the glass."""
    lod = g.lod; a = 1.70; top = .34; C = ('concrete_board', (.80, .83, .86)); K = ('metal_dark', (.62, .60, .58)); H = .74; e = a + .045; z0 = top + .055
    if lod == 0:
        for i in range(4):
            F = WORLD.turn(90 * i); g.box(-a, a - .14, -a, -a + .14, -1.1, top, C, F=F, bevel=.012, w=.75, skip='d'); g.box(-e, e, -e, -e + .07, top, z0, K, F=F, bevel=.005)
            for x in (-.86, .02, .9): g.box(x - .004, x + .004, -a - .002, -a + .004, -.3, top - .01, ('concrete_board', (.45, .46, .47)), F=F, bevel=0)
    else: g.box(-a, a, -a, a, -1.1, top, C, skip='d', w=.75); g.box(-e, e, -e, e, top, z0, K, skip='d')
    P = lambda u, t: arr([u * e * (1 - t), -e * (1 - t), z0 + H * t])       # on the front face: u -1..1 along, t 0..1 up
    for i in range(4):
        F = WORLD.turn(90 * i); n = unit(arr([0, -H, e])); g.face([F.p(P(-1, 0) * [1, 1, 1] - [0, 0, .03]), F.p(P(1, 0) - [0, 0, .03]), F.p(P(0, 1) - [0, 0, .03])], ('spandrel_glass', (.30, .33, .36)), n=F.v(n))
        if lod == 2: continue
        m = 9 if lod == 0 else 5
        for k in range(m):                                          # flat bars lying on edge, a hand apart
            t = (k + .45) / (m + .3); L = e * (1 - t) - .02; c = P(0, t); B = Frame(F.p(c), F.v((1, 0, 0)), F.v(n), F.v(unit(np.cross(arr([1., 0, 0]), n)))); g.box(-L, L, .0, .045 if lod == 0 else .03, -.012, .012, K, F=B, bevel=.002 if lod == 0 else 0)
        for u in (-.5, 0, .5) if lod == 0 else (0,):                                             # three ribs a side, running up to the hips
            tt = 1 - abs(u) if u else .97; p, q = P(u, 0), arr([u * e, -e * (1 - tt), z0 + H * tt]); g.tube([F.p(p + n * .05), F.p(q + n * .05)], .019, K, square=True, n=4)
        g.tube([F.p(P(-1, .0) + [0, 0, .05]), F.p(P(-1, 1.) + [0, 0, .06])], .030 if lod == 0 else .035, K, square=True, n=4)
    g.lathe([(.075, z0 + H - .02), (.06, z0 + H + .07), (0, z0 + H + .085)], K, seg_=[10, 6, 4][lod], bevel=0)


@part('bus_shelter', 26, 80, 420, solids=[(rect(-1.5, .56, 1.5, .70), 2.4), (rect(-1.5, -.45, -1.42, .66), 2.4), (rect(1.42, -.45, 1.5, .66), 2.4), (rect(-1.1, .12, 1.1, .52), .48)])
def _(g):
    """Shelter of slim bronze tube with a flat white-edged roof, three bays across the back, a bench and a timetable. The panes are left out but for their frit dots and edges."""
    lod = g.lod; K = ('metal_dark', (1.35, 1.15, .95)); W, D, H = 1.5, .68, 2.42; T = .03
    g.box(-W - .05, W + .05, -D - .08, D + .07, H, H + .10, ('paint_smooth', '#d9d9d4'), bevel=.012 if lod == 0 else 0); g.box(-W, W, -D - .03, D + .02, H - .05, H, K, bevel=.004 if lod == 0 else 0)
    xs = np.linspace(-W + T, W - T, 4)
    for x in xs: g.box(x - T, x + T, D - 2 * T, D, 0, H - .05, K, bevel=.004 if lod == 0 else 0, skip='d')
    for x in (xs[0], xs[-1]): g.box(x - T, x + T, -D + .22, -D + .22 + 2 * T, 0, H - .05, K, bevel=.004 if lod == 0 else 0, skip='d')
    if lod == 2: return
    for z in (.14, 2.05): g.box(-W, W, D - .05, D - .015, z, z + .045, K, bevel=.003); [g.box(x - .018, x + .018, -D + .25, D - .05, z, z + .045, K, bevel=.003) for x in (xs[0], xs[-1])]
    g.box(-1.08, 1.08, .14, .50, .43, .47, ('wood_door', (1.1, .9, .75)), bevel=.008); [g.box(x - .025, x + .025, .2, .46, 0, .43, K, bevel=.004) for x in (-.8, .8)]
    P = ('enamel_panel', '#e8e8e2'); g.box(xs[2] + .06, xs[3] - .06, D - .075, D - .055, .95, 1.85, K, bevel=.004); g.box(xs[2] + .085, xs[3] - .085, D - .080, D - .074, .985, 1.815, P, bevel=0)
    if lod: return
    for i in range(18): z = 1.75 - .038 * i; g.box(xs[2] + .11, xs[2] + .11 + g.rng.uniform(.25, .62), D - .0812, D - .0802, z, z + .012, ('paint_smooth', '#3a4048'), bevel=0)
    g.box(xs[2] + .085, xs[3] - .085, D - .0812, D - .0802, 1.775, 1.815, ('paint_smooth', '#1d6f8c'), bevel=0)
    for z in (1.02, 1.55):                                                                                      # rows of frit that keep people from walking into the glass
        for x in np.arange(-W + .12, W - .1, .085): g.plate(circle(0, 0, .011, 8), 0, .0008, ('enamel_panel', '#dfe4e4'), F=Frame((x, D - .034, z), (1, 0, 0), (0, 0, 1)), back=True, bevel=0) if not xs[2] < x < xs[3] else None
    for x in (*xs, ): g.box(x - .06, x + .06, D - .09, D + .03, 0, .012, K, bevel=.002)


@part('bench_teak', 13, 42, 170, solids=[(rect(-1.23, -.32, 1.23, .32), .45), (rect(-1.23, .2, 1.23, .34), .9)])
def _(g): teak(g)
def teak(g):
    """The red oiled teak bench of the quad, 2.45 m: three frames, two arms, upright slats in two panels (Morrill and Stimson, 2025)."""
    r = g.rng; L = 1.225; m = 'wood_door'; lod = g.lod; T = lambda: TEAK * math.exp(r.normal(0, .09))
    def bar(x0, x1, y0, y1, z0, z1, F=None):
        o = r.uniform(0, 1.4, 2); V = [x1 - x0, y1 - y0, z1 - z0]; ax = int(np.argmax(V)); c = arr([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); h = arr(V) / 2; A = {0: Frame(c, (0, 1, 0), (1, 0, 0)), 1: Frame(c, (1, 0, 0), (0, 1, 0)), 2: Frame(c, (1, 0, 0), (0, 0, 1))}[ax]; q = {0: (h[1], h[0], h[2]), 1: (h[0], h[1], h[2]), 2: (h[0], h[2], h[1])}[ax]
        g.box(-q[0], q[0], -q[1], q[1], -q[2], q[2], m, F=(F or WORLD) * A, bevel=.005 if lod == 0 else 0, tint=T(), uv=o, w=.35)
    if lod == 2: bar(-L, L, -.26, .22, .39, .43); bar(-L, L, .24, .28, .5, .90); [bar(x - .03, x + .03, -.26, .26, 0, .62 if abs(x) > .1 else .4) for x in (-L + .035, 0, L - .035)]; return
    B = Frame((0, .235, .40)).turn(-11, 'x'); X = (-L + .035, 0, L - .035)
    for x in X:
        bar(x - .035, x + .035, -.27, -.20, 0, .63 if x else .39); bar(x - .035, x + .035, -.035, .035, -.03, .52, B); bar(x - .035, x + .035, .20, .27, 0, .42); bar(x - .022, x + .022, -.2, .2, .33, .395)
        if x: bar(x - .022, x + .022, -.2, .2, .10, .145); bar(x - .045, x + .045, -.31, .28, .63, .657)
    for i in range(6 if lod == 0 else 3): n = 6 if lod == 0 else 3; w = .50 / n; y = -.27 + w * i; bar(-L + .01, L - .01, y + .004, y + w - .006, .395, .42)
    bar(-L + .07, L - .07, -.255, -.225, .32, .395); bar(-L, L, -.028, .028, .475, .545, B); bar(-L + .07, L - .07, -.02, .02, .06, .11, B)
    if lod == 0: [bar(x - .021, x + .021, -.011, .011, .11, .478, B) for h in (-1, 1) for x in h * np.linspace(.09, L - .12, 12)]; [g.lathe([(.0065, 0), (.0055, .002), (0, .0025)], ('wood_door', TEAK * .55), Frame((x, y, .42)), seg_=8, bevel=0) for x in X for y in (-.225, -.14, -.06, .02, .11, .19)]
    else: [bar(h * L * .5 - .52, h * L * .5 + .52, -.008, .008, .11, .478, B) for h in (-1, 1)]


@part('bench_arms', 13, 42, 160, solids=[(rect(-.92, -.33, .92, .33), .45), (rect(-.92, .2, .92, .36), .85)])
def _(g):
    """Bench with planks of greyed wood on frames of pale cast metal, curved arms (path north-west of Olin, August 2021)."""
    lod = g.lod; A = ('aluminium', (.88, .89, .90)); W_ = 'wood_weathered'; r = g.rng; n = [9, 5, 3][lod]
    for x in (-.84, .84):
        g.tube([(x, -.30, 0), (x, -.265, .22), (x, -.25, .40), (x, -.05, .405), (x, .16, .395), (x, .235, .50), (x, .30, .70), (x, .335, .82)], .019, A, n=n); g.tube([(x, .33, 0), (x, .25, .22), (x, .17, .40)], .019, A, n=n)
        if lod < 2: g.tube([(x, -.255, .36), (x, -.275, .52), (x, -.255, .625), (x, -.15, .655), (x, .10, .65), (x, .265, .61)], .017, A, n=n)
    for y in ((-.225, -.10, .025) if lod < 2 else (-.1,)): w = .115 if lod < 2 else .36; g.box(-.92, .92, y - w / 2 + .06, y + w / 2 + .055, .418, .448, W_, bevel=.006 if lod == 0 else 0, tint=arr([1, 1, 1]) * math.exp(r.normal(0, .08)), w=.5)
    B = Frame((0, .235, .52)).turn(-17, 'x')
    for z in ((.0, .135, .27) if lod < 2 else (.13,)): h = .115 if lod < 2 else .38; g.box(-.92, .92, -.032, -.004, z - .02, z - .02 + h, W_, F=B, bevel=.006 if lod == 0 else 0, tint=arr([1, 1, 1]) * math.exp(r.normal(0, .08)), w=.5)
    if lod == 0: [g.lathe([(.034, 0), (.034, .007), (.02, .012)], A, Frame((x, y, 0)), seg_=12, bevel=.001) for x in (-.84, .84) for y in (-.30, .33)]; [g.lathe([(.008, 0), (.007, .0025), (0, .003)], A, Frame((x, y + .06, .448)), seg_=8, bevel=0) for x in (-.84, .84) for y in (-.255, -.195, -.13, -.07, -.005, .055)]


@part('stone_memorial', 14, 40, 110, solids=[(rect(-.36, -.2, .36, .2), .3)])
def _(g):
    """White boulder, 75 cm, with a small dark plate on its sloping face."""
    n, m = [(22, 9), (10, 5), (6, 3)][g.lod]; r = np.random.default_rng(3); R = []; t = np.linspace(0, TAU, n, endpoint=False)
    for j in range(m): v = j / (m - 1); k = math.sqrt(max(0, 1 - (v * .94) ** 3.2)); q = k * (1 + .10 * np.sin(2 * t + 1.1) + .07 * np.sin(3 * t + 4 * v) + .035 * np.sin(7 * t + 9 * v)); R.append(np.c_[.39 * q * np.cos(t), .23 * q * np.sin(t), np.full(n, -.06 + .36 * v) + .05 * np.cos(t - .5) * v])
    M = ('marble_white', (.93, .93, .90)); g.skin(R, M, smooth=35, w=.4); g.face(R[-1], M)
    if g.lod < 2: F = Frame((.02, -.105, .245), (1, 0, 0), (0, .80, .60)); g.plate(rect(-.15, -.065, .15, .065), -.03, .012, ('bronze_patina', (.55, .5, .45)), F=F, bevel=.003); g.lod or [g.box(-.12, .12 - g.rng.uniform(0, .06), .035 - .022 * i, .042 - .022 * i, .012, .0127, ('bronze_patina', (1.7, 1.5, 1.1)), F=F, bevel=0) for i in range(4)]


@part('sign_access', 12, 36, 110, solids=[(circle(0, 0, .05, 6), 1.2)])
def _(g):
    """Slim black post with a black sign, red along the top and one side: the way to the accessible entrance (Morrill and Tjaden, 2025)."""
    lod = g.lod; K = 'iron_black'; W_ = ('enamel_panel', '#e9e9e6'); R = ('enamel_panel', '#b3231d'); g.box(-.032, .032, -.016, .016, -.2, 1.22, K, bevel=.004 if lod == 0 else 0)
    g.box(-.105, .105, -.030, -.017, .93, 1.24, R, bevel=.002 if lod == 0 else 0); g.box(-.105, .085, -.032, -.029, .93, 1.215, K, bevel=0)
    if lod: return
    F = Frame((-.045, -.032, 1.15), (1, 0, 0), (0, 0, 1)); g.plate([(-.03, .005), (.005, .005), (.005, .02), (.032, 0), (.005, -.02), (.005, -.005), (-.03, -.005)], 0, .0008, W_, F=F, bevel=0)                                                              # arrow
    F = Frame((.03, -.032, 1.145), (1, 0, 0), (0, 0, 1)); g.plate(Polygon(circle(-.004, -.014, .021, 20)).difference(Polygon(circle(-.004, -.014, .016, 20))).difference(sbox(.002, -.004, .05, .05)), 0, .0008, W_, F=F, bevel=0); g.plate(circle(-.006, .032, .006, 10), 0, .0008, W_, F=F, bevel=0)
    g.plate([(-.010, .024), (-.003, .024), (-.001, .006), (.014, .006), (.022, -.022), (.029, -.019), (.018, .012), (-.010, .012)], 0, .0008, W_, F=F, bevel=0)
    for i, (z, w) in enumerate(((1.075, .14), (1.05, .11), (1.01, .13), (.985, .09))): g.box(-.085, -.085 + w, -.0328, -.032, z, z + .011, W_, bevel=0)


for n_, c_ in (('cart_blue', '#1f56a8'), ('cart_dark', '#3b3d3e')): part(n_, 13, 40, 150, solids=[(rect(-.31, -.37, .31, .40), 1.1)])(lambda g, c_=c_: cart(g, c_))
