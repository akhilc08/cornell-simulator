"""Repeated things for all places. @part(name, near, mid, reach metres, solids=[(outline, height)]): draw into g, a kit Geo in the part's own metres: x right, y back, z up, standing on z = 0. g.lod is 0, 1, 2.
Anyone may define parts in a place's own file too; names are shared by all places, so make them telling."""
from lib import *

IRON = ('iron_black', '#ffffff')
def ring3(r, n=24, z=0., c=(0, 0), a0=0, a1=360): q = circle(c[0], c[1], r, n, a0, a1); return np.c_[q, np.full(len(q), z)]
def hoop(g, r, t, F, n, m, mat, tint=None): """Ring of round bar: r to the bar's middle, t its radius, in the xy plane of F."""; g.tube(ring3(r, n), t, mat, F, n=m, closed=True, tint=tint)


@part('bollard_granite', 14, 45, 170, solids=[(rect(-.165, -.165, .165, .165), .8)])
def _(g):
    """Ho Plaza: square post of light grey granite, 33 cm, sawn top with a chamfer, thermal finish."""
    g.box(-.165, .165, -.165, .165, -.12, .80, 'granite_grey', bevel=.018, skip='d')


@part('marble_bowl', 16, 50, 220, solids=[(circle(0, 0, .46, 10), 1.1)])
def _(g):
    """The carved white marble bowl on the lawn in front of McGraw Hall (photographs of March 2010: 0.90 m across, 1.10 m high on a grey broached block)."""
    M = ('marble_white', (.98, .97, .93)); G = ('granite_grey', (.62, .62, .62)); n = [40, 16, 8][g.lod]
    g.box(-.68, .68, -.68, .68, -.08, .045, 'bluestone_smooth', bevel=.012, skip='d', w=.6)
    sq = arr([(-.30, -.30), (.30, -.30), (.30, .30), (-.30, .30)]); o = ngon(0, 0, .275, 8)      # square below, eight sides above, a small pyramid on every corner
    if g.lod == 2: g.box(-.29, .29, -.29, .29, .04, .36, G, skip='d', w=.5)
    else:
        g.prism(o, .04, .36, G, corner=.006, w=.5); g.box(-.30, .30, -.30, .30, .04, .15, G, bevel=.008, skip='du', w=.7)
        for i in range(4):
            c = sq[i]; a = unit(c); p = arr([c - a[0] * arr([2, 0]) * .13, c, c - a[1] * arr([0, 2]) * .13]); t = arr([*(a * .272), .335])
            for u, v in ((p[0], p[1]), (p[1], p[2])): q = arr([(*u, .15), (*v, .15), t]); m = np.cross(q[1] - q[0], q[2] - q[0]); m = m if m[:2] @ a > 0 else -m; g.face(q, G, n=m, w=.6)
        g.add([(*q, .15) for q in sq], (0, 0, 1), sq, [(0, 1, 2), (0, 2, 3)], G, None, .6)
    from kit.profiles import curve
    P = np.concatenate([[(.262, .36), (.272, .37)], curve((.272, .37), (.272, .425), .55, 5), [(.25, .43), (.25, .442)], curve((.25, .442), (.222, .485), -.35, 4), [(.226, .49), (.226, .51), (.2, .512)]]); g.lathe(P if g.lod < 2 else P[[0, 3, -1]], G, seg_=n, bevel=.002, w=.55)
    B = np.concatenate([[(.2, .512), (.208, .52), (.208, .545)], curve((.208, .545), (.192, .575), -.3, 3), [(.192, .58), (.2, .59), (.2, .715), (.214, .722)], curve((.214, .722), (.214, .756), .6, 4), [(.196, .762), (.19, .775)], curve((.19, .775), (.418, 1.0), .30, 9), [(.424, 1.004), (.424, 1.014), (.418, 1.018), (.428, 1.075), (.44, 1.082), (.445, 1.095), (.436, 1.108), (.395, 1.108), (.385, 1.095)], curve((.383, 1.09), (.0, .885), .34, 7)])
    g.lathe(B if g.lod < 2 else B[[0, 6, 12, 18, -10, -7, -1]], M, seg_=n, bevel=.0015, smooth=40, w=.5)
    g.lathe([(.352, 1.028), (0, 1.03)] if g.lod < 2 else [(.36, 1.03), (0, 1.03)], ('leaf_litter', (.55, .5, .45)), seg_=n, bevel=0)
    if g.lod: return
    for i in range(14):      # the carved band: leaves with a rib, and a small palmette between
        a = 360 * i / 14; F = WORLD.turn(a) * Frame((.2, 0, .594), (0, 1, 0), (0, 0, 1)); h, w = .118, .040; t = np.linspace(0, 1, 7); half = np.stack([w * np.sin(np.pi * np.clip(t * .86 + .14, 0, 1)) ** .75 * (1 - .3 * t), t * h], 1); half[-1, 0] = 0; R = np.concatenate([half, half[-2::-1] * [-1, 1]]); g.plate(R, -.012, .009, M, F=F, bevel=.005, w=.7); g.plate(R * [.22, .8] + [0, .006], 0, .0145, M, F=F, bevel=.003, w=.5)
        f = F.turn(0); F2 = WORLD.turn(a + 360 / 28) * Frame((.2, 0, .655), (0, 1, 0), (0, 0, 1)); g.plate(circle(0, 0, .015, 10), -.01, .010, M, F=F2, bevel=.005, w=.7); g.plate(circle(0, .034, .009, 8), -.01, .008, M, F=F2, bevel=.003, w=.7)
    for i in range(36): F = WORLD.turn(10 * i) * Frame((.4225, 0, 1.046), (0, 1, 0), (-.17, 0, 1)); g.plate(arr([(-.026, 0), (0, -.019), (.026, 0), (0, .019)]), -.01, .005, M, F=F, bevel=.0035, w=.7)


def cover(g, r=.33, ring=.045, mat=None, tint=None):
    """Cast iron cover: raised lugs in rings between ribs, two pick holes, its frame let into the ground."""
    M = mat or ('iron_black', (1, 1, 1)); T = rgb('#4a443f') / rgb('#2e2e2f') if tint is None else tint; m = 'granite_grey'; K = lambda c: tint_for(m, rgb(c)); D, L = K('#55504a'), K('#6d6760'); n = [40, 20, 10][g.lod]
    if g.lod: g.lathe([(r + ring, -.02), (r + ring, .006), (0, .006)], m, seg_=n, bevel=0, tint=D); return
    g.lathe([(r + ring, -.05), (r + ring, .006), (r + .006, .006), (r + .004, -.012)], m, seg_=n, bevel=.003, tint=L); g.lathe([(r - .002, -.012), (r - .002, .002), (r - .022, .002), (r - .023, -.0035), (0, -.0035)], m, seg_=n, bevel=.0015, tint=D)
    for k, q in enumerate(np.arange(.05, r - .05, .043)):
        c = max(6, int(TAU * q / .052)); 
        for i in range(c):
            a = TAU * (i + .5 * (k % 2)) / c; x, y = q * math.cos(a), q * math.sin(a)
            if abs(y) < .03 and abs(abs(x) - r * .62) < .04: continue
            F = Frame((x, y, -.0035)).turn(math.degrees(a)); g.box(-.0135, .0135, -.017, .017, 0, .0058, m, F=F, bevel=.0028, skip='d', tint=L)
    for sx in (-1, 1): g.plate(circle(sx * r * .62, 0, .015, 12), -.004, -.0028, m, tint=K('#0d0c0b'), bevel=0)
@part('cover_round', 12, 40, 90)
def _(g): cover(g)
@part('cover_round_large', 12, 40, 110)
def _(g): cover(g, .43, .05)
@part('cover_valve', 9, 25, 60)
def _(g): cover(g, .10, .022)
@part('cover_box', 10, 30, 80)
def _(g):
    """Green plastic lid of an irrigation valve box, let into a lawn."""
    m = 'paint_smooth'; T = tint_for(m, rgb('#4a5d4c')); R = lambda a, b: soft_rect(a, b, .05, 5 if g.lod == 0 else 2)
    g.plate(R(.27, .19), -.05, .004, m, tint=T * .8, bevel=.003); 
    if g.lod == 0: g.plate(R(.245, .165), .001, .0085, m, tint=T, bevel=.003); [g.box(-.20, .20, y - .004, y + .004, .008, .0105, m, bevel=.001, skip='d', tint=T) for y in np.arange(-.12, .13, .03)]; g.plate(circle(.19, 0, .013, 10), .008, .0092, 'iron_black', bevel=0)
def soft_rect(a, b, r, n=4): """Rectangle 2a by 2b with round corners."""; return np.concatenate([circle(sx * (a - r), sy * (b - r), r, n, a0, a0 + 90) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))])


def bin_(g, hole):
    """The square campus bin: brown steel frame, panels of pea gravel in concrete, a brown hood. hole: round for bottles, slot for the rest."""
    a, h = .29, .80; B = 'paint_smooth'; T = tint_for(B, rgb('#5a4036')); D = T * .75; A = ('gravel', (1, .98, .9))
    if g.lod == 2: g.box(-a, a, -a, a, .05, h, A[0], tint=arr(A[1]), skip='d'); g.box(-a, a, -a, a, h, 1.02, B, tint=T, skip='d'); return
    for sx in (-1, 1):
        for sy in (-1, 1): g.box(sx * a - .022, sx * a + .022, sy * a - .022, sy * a + .022, .0, h + .02, B, tint=T, bevel=.004)
    for z in (.055, h - .03): g.box(-a, a, -a, a, z, z + .05, B, tint=T, bevel=.004)
    g.box(-a + .012, a - .012, -a + .012, a - .012, .08, h - .02, A[0], tint=arr(A[1]), bevel=.004, skip='du')
    g.box(-a - .03, a + .03, -a - .03, a + .03, h + .02, h + .045, B, tint=D, bevel=.006)
    from kit.profiles import curve
    for sx, sy, F in ((0, -1, Frame((0, -a - .012, h + .045), (1, 0, 0), (0, 0, 1))), (0, 1, Frame((0, a + .012, h + .045), (-1, 0, 0), (0, 0, 1))), (1, 0, Frame((a + .012, 0, h + .045), (0, 1, 0), (0, 0, 1))), (-1, 0, Frame((-a - .012, 0, h + .045), (0, -1, 0), (0, 0, 1)))):
        W = a + .012; R = rect(-W, 0, W, .185); H = (circle(0, .095, .062, 20 if g.lod == 0 else 8) if hole == 'round' else soft_rect(.155, .05, .02, 3) + [0, .10]) if sy or hole != 'round' else None
        P = Polygon(R, [H]) if H is not None else Polygon(R); g.plate(P, -.012, 0, B, F=F, tint=T, bevel=.004)
        if H is not None: g.plate(Polygon(R), -.16, -.15, B, F=F, tint=T * .12, bevel=0, sides=False)
        if hole == 'round' and sy and g.lod == 0: g.tube(np.c_[circle(0, .095, .066, 20), np.full(20, .002)], .006, B, F, n=6, closed=True, tint=D)
    t = np.linspace(0, 1, 5); W = a + .02; Z = h + .23
    g.skin([np.c_[rect(-W + d, -W + d, W - d, W - d), np.full(4, z)] for d, z in ((0, Z), (.0, Z + .012), (.03, Z + .03), (.12, Z + .042))], B, tint=T, smooth=60) if g.lod == 0 else g.box(-W, W, -W, W, Z, Z + .035, B, tint=T)
    g.box(-W + .11, W - .11, -W + .11, W - .11, Z + .02, Z + .042, B, tint=T, bevel=.003, skip='d')
    if g.lod == 0:
        F = Frame((0, -a - .0125, h + .045), (1, 0, 0), (0, 0, 1)); L = .06; g.plate(soft_rect(.075, .018, .005, 3) + [0, .165 + .0], -.001, .0012, B, F=F, tint=tint_for(B, rgb('#dfe3dc' if hole == 'round' else '#c9c4b8')), bevel=0)
        for sx in (-1, 1):
            for z in (.075, h - .012): [g.lathe([(.007, 0), (.006, .004), (0, .005)], B, Frame((sx * a, sy * (a + .022), z), (1, 0, 0), (0, 0, 1)) if sy < 0 else Frame((sx * a, sy * (a + .022), z), (-1, 0, 0), (0, 0, 1)), seg_=8, tint=D, bevel=0) for sy in (-1, 1)]
@part('bin_litter', 13, 40, 150, solids=[(rect(-.31, -.31, .31, .31), 1.05)])
def _(g): bin_(g, 'slot')
@part('bin_bottles', 13, 40, 150, solids=[(rect(-.31, -.31, .31, .31), 1.05)])
def _(g): bin_(g, 'round')


@part('rack_ring', 12, 40, 130, solids=[(rect(-.05, -.05, .05, .05), .9)])
def _(g):
    """Post with a ring at the top, one of a row: the black racks at the north end of Morrill Hall."""
    n = [12, 6, 4][g.lod]; g.lathe([(.024, -.05), (.024, .735), (.016, .75), (0, .75)] if g.lod < 2 else [(.024, 0), (.024, .75)], 'iron_black', seg_=n, bevel=.002); hoop(g, .1, .0125, Frame((0, 0, .85), (1, 0, 0), (0, 0, 1)), [28, 12, 8][g.lod], [8, 5, 3][g.lod], 'iron_black')
    if g.lod == 0: g.lathe([(.062, -.01), (.062, .008), (.03, .012), (.024, .02)], 'iron_black', seg_=16, bevel=.002); [g.lathe([(.009, 0), (.009, .008), (0, .009)], 'aluminium', Frame((.045 * math.cos(a), .045 * math.sin(a), .008)), seg_=6, bevel=0) for a in (.8, 2.4, 3.9, 5.5)]


@part('rack_u', 12, 40, 130, solids=[(rect(-.40, -.04, .40, .04), .86)])
def _(g):
    """Inverted U of 48 mm tube on two feet, 76 cm wide, 86 cm high, black powder coat worn to grey where locks rub."""
    n = [12, 6, 4][g.lod]; k = [7, 4, 2][g.lod]; a = np.linspace(0, math.pi / 2, k); R = .11; W, H = .38, .86; p = [(-W, 0, -.04)] + [(-W + R - R * math.cos(t), 0, H - R + R * math.sin(t)) for t in a] + [(W - R + R * math.sin(t), 0, H - R + R * math.cos(t)) for t in a] + [(W, 0, -.04)]; g.tube(arr(p), .024, 'iron_black', n=n, caps=False)
    for x in (-W, W):
        if g.lod == 0: g.lathe([(.075, 0), (.075, .009), (.03, .012), (.025, .02)], 'iron_black', Frame((x, 0, 0)), seg_=18, bevel=.002); [g.lathe([(.01, 0), (.01, .008), (0, .010)], 'aluminium', Frame((x + .055 * math.cos(t), .055 * math.sin(t), .009)), seg_=6, bevel=0) for t in (.8, 2.4, 3.9, 5.5)]
        if g.lod == 0: g.tube([(x, 0, .43), (x, 0, .53)], .0246, 'aluminium', n=n, caps=False, tint=arr([.5, .5, .5]))


@part('bench_wood', 13, 42, 160, solids=[(rect(-.92, -.32, .92, .32), .45), (rect(-.92, .2, .92, .32), .9)])
def _(g):
    """The red-brown garden bench of the Stone Row (photographs of 2010 and 2013): 1.83 m, three frames, upright slats in the back. Sitters look towards -y."""
    M = ('wood_door', (1.35, 1.05, .95)); r = g.rng; L = .915; T = lambda: arr([1.35, 1.05, .95]) * math.exp(r.normal(0, .10)); m = 'wood_door'; lod = g.lod
    def bar(x0, x1, y0, y1, z0, z1, F=None, along='x'):
        o = r.uniform(0, 1.4, 2); V = [x1 - x0, y1 - y0, z1 - z0]; ax = int(np.argmax(V)); c = arr([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); h = arr(V) / 2; A = {0: Frame(c, (0, 1, 0), (1, 0, 0)), 1: Frame(c, (1, 0, 0), (0, 1, 0)), 2: Frame(c, (1, 0, 0), (0, 0, 1))}[ax]; q = {0: (h[1], h[0], h[2]), 1: (h[0], h[1], h[2]), 2: (h[0], h[2], h[1])}[ax]   # grain along the bar
        g.box(-q[0], q[0], -q[1], q[1], -q[2], q[2], m, F=(F or WORLD) * A, bevel=.005, tint=T(), uv=o, w=.35)
    if lod == 2: bar(-L, L, -.26, .22, .39, .43); bar(-L, L, .22, .26, .5, .88); [bar(x - .03, x + .03, -.26, .26, 0, .6 if abs(x) > .1 else .4) for x in (-L + .035, 0, L - .035)]; return
    B = Frame((0, .235, .40), (1, 0, 0), (0, -math.sin(rad(11)), 0)).turn(0); B = Frame((0, .235, .40)).turn(-11, 'x')      # the back leans 11 degrees
    for x in (-L + .035, 0, L - .035):
        bar(x - .035, x + .035, -.27, -.20, 0, .63 if x else .39); bar(x - .035, x + .035, -.0, .0 + .07, 0, .50, B * Frame((0, 0, 0))) if False else bar(x - .035, x + .035, -.035, .035, -.03, .50, B); bar(x - .035, x + .035, .20, .27, 0, .42); bar(x - .022, x + .022, -.2, .2, .33, .395); bar(x - .022, x + .022, -.2, .2, .10, .145) if x else 0
        if x: bar(x - .04, x + .04, -.30, .27, .63, .655)
    for i in range(6 if lod == 0 else 3): n = 6 if lod == 0 else 3; w = .50 / n; y = -.27 + w * i; bar(-L + .01, L - .01, y + .004, y + w - .006, .395, .42)
    bar(-L + .07, L - .07, -.255, -.225, .32, .395); bar(-L, L, -.028, .028, .455, .525, B); bar(-L + .07, L - .07, -.02, .02, .06, .11, B)
    if lod == 0: [bar(x - .021, x + .021, -.011, .011, .11, .456, B) for h in (-1, 1) for x in h * np.linspace(.085, L - .12, 9)]
    else: [bar(h * .46 - .36, h * .46 + .36, -.008, .008, .11, .456, B) for h in (-1, 1)]
    if lod == 0: [g.lathe([(.006, 0), (.005, .002), (0, .0025)], 'aluminium', Frame((x, y, .42)), seg_=8, bevel=0, tint=arr([.6, .6, .58])) for x in (-L + .035, 0, L - .035) for y in (-.225, -.14, -.06, .02, .11, .19)]


@part('bench_steel', 13, 42, 160, solids=[(rect(-.92, -.33, .92, .33), .45), (rect(-.92, .2, .92, .36), .85)])
def _(g):
    """The silver bench in front of White Hall (2025): perforated sheet rolled into seat and back on a frame of bent tube with arms. Sitters look towards -y."""
    lod = g.lod; n = [10, 5, 4][lod]; A = 'aluminium'; T = arr([.86, .87, .88]); L = .90; from kit.profiles import curve
    P = np.concatenate([curve((-.255, .405), (-.22, .435), -.4, 4), [(-.1, .43), (.05, .418), (.14, .425)], curve((.15, .43), (.235, .53), -.30, 5), [(.262, .62), (.285, .72)], curve((.292, .75), (.325, .80), .4, 4)])
    if lod: P = P[[0, 3, 6, 10, 13, -1]] if lod == 1 else P[[1, 6, 11, -1]]
    N = offset(P, .004, False) - P; h = 5 if lod == 0 else 1
    for x0, x1 in ((-L + .03, -.012), (.012, L - .03)) if lod < 2 else ((-L, L),):
        for sg in (1, -1):
            q = P + N * sg; R = [np.c_[np.full(len(q), x), q] for x in np.linspace(x0, x1, h + 1)]; g.skin(R if sg < 0 else R[::-1], 'metal_perforated' if lod == 0 else A, closed=False, smooth=60, tint=T * 1.0 if lod else arr([1, 1, 1]))
        if lod == 0: [g.tube(np.c_[np.linspace(x0, x1, 2), np.tile(P[i], (2, 1))], .007, A, n=6, tint=T) for i in (0, -1)]
    for x in (-L, 0, L) if lod < 2 else (-L, L):
        f = [(x, -.27, 0), (x, -.255, .41), (x, -.24, .43), (x, .1, .41), (x, .2, .47), (x, .285, .74)] if x == 0 else [(x, -.27, 0), (x, -.262, .40), (x, -.262, .60), (x, -.24, .635), (x, .17, .645), (x, .235, .63)]
        g.tube(arr(f), .015, A, n=n, tint=T); g.tube(arr([(x, .33, 0), (x, .235, .43), (x, .235, .52), (x, .285, .74), (x, .30, .77)]), .015, A, n=n, tint=T); g.tube(arr([(x, -.26, .41), (x, .235, .40)]), .012, A, n=n, tint=T)
        if lod == 0: [g.lathe([(.03, 0), (.03, .006), (.016, .009)], A, Frame((x, y, 0)), seg_=14, bevel=.001, tint=T * .9) for y in (-.27, .33)]


@part('cover_drain', 12, 40, 90)
def _(g):
    """Round cast grate, 50 cm, slots across."""
    m = 'granite_grey'; D, L = tint_for(m, rgb('#4c4844')), tint_for(m, rgb('#66605a')); r = .24; n = [36, 16, 10][g.lod]
    if g.lod: g.lathe([(r + .04, -.02), (r + .04, .006), (0, .006)], m, seg_=n, bevel=0, tint=D); return
    g.lathe([(r + .04, -.05), (r + .04, .006), (r + .004, .006), (r + .002, -.05)], m, seg_=n, bevel=.003, tint=L); g.lathe([(r, -.06), (0, -.06)], m, seg_=n, bevel=0, tint=D * .1); g.lathe([(r - .002, -.05), (r - .002, .004), (r - .03, .004), (r - .03, -.05)], m, seg_=n, bevel=.002, tint=L)
    for y in np.arange(-r + .045, r - .04, .036): x = math.sqrt(max(0, (r - .025) ** 2 - y * y)); g.box(-x, x, y - .008, y + .008, -.045, .003, m, bevel=.003, tint=L)
    g.box(-.012, .012, -r + .02, r - .02, -.04, .002, m, bevel=.002, tint=L)


@part('hydrant', 12, 40, 150, solids=[(circle(0, 0, .16, 8), .85)])
def _(g): hydrant_(g)
@part('hydrant_black', 12, 40, 150, solids=[(circle(0, 0, .16, 8), .85)])
def _(g): hydrant_(g, '#1d1d1e')
def hydrant_(g, colour='#8c2b22'):
    """Two-way hydrant with a steamer nozzle and chains (in front of McGraw Hall, 2013)."""
    P = 'paint_smooth'; T = tint_for(P, rgb(colour)); D = T * .8; n = [20, 10, 6][g.lod]; from kit.profiles import curve
    g.lathe(np.concatenate([[(.155, -.05), (.155, .03), (.105, .035), (.1, .05), (.1, .30), (.148, .305), (.148, .33), (.105, .335), (.098, .35), (.098, .60), (.135, .605), (.135, .63)], curve((.125, .635), (.04, .745), .35, 5), [(.03, .75), (.03, .765), (0, .765)]]) if g.lod < 2 else [(.13, 0), (.1, .05), (.1, .62), (0, .76)], P, seg_=n, bevel=.004, tint=T, w=.5)
    W_ = tint_for(P, rgb('#cfccc2')); g.lathe(np.concatenate([[(.137, .604), (.137, .632), (.127, .637)], curve((.127, .637), (.042, .747), .35, 5), [(.032, .752), (.032, .767), (0, .767)]]) if g.lod < 2 else [(.13, .6), (0, .765)], P, seg_=n, bevel=.003, tint=W_, w=.45)
    if g.lod == 2: return
    g.lathe([(.02, .76), (.018, .80), (0, .80)], P, seg_=5, bevel=.002, tint=W_ * .85)
    for a, r, z in ((0, .075, .50), (90, .055, .47), (-90, .055, .47)): F = WORLD.turn(a) * Frame((0, -.085, z), (1, 0, 0), (0, 0, 1)); g.lathe([(r * .85, -.02), (r * .85, .05), (r, .052), (r, .10), (r * .8, .108), (.018, .11), (.016, .135), (0, .135)], P, F, seg_=[16, 8][g.lod], bevel=.003, tint=T, w=.4)
    if g.lod == 0:
        for q, rr, z0, k in ((.13, .012, .02, 8), (.13, .012, .315, 8), (.12, .009, .617, 8)): [g.lathe([(rr, -.012), (rr, .022), (0, .024)], P, Frame((q * math.cos(a), q * math.sin(a), z0)), seg_=6, bevel=.001, tint=D) for a in np.arange(k) * TAU / k]
        for s in (-1, 1): t = np.linspace(0, 1, 9); c = np.stack([s * (.12 + .05 * np.sin(math.pi * t)), -.02 - .0 * t, .47 - .13 * np.sin(math.pi * t) + .06 * t], 1); g.tube(c, .0035, 'iron_black', n=4)


def cart(g, colour):
    """Roll-out cart, 95 gallons: tapered body with ribs, domed lid hinged at the back, axle with two wheels, a grip."""
    lod = g.lod; P = 'paint_smooth'; T = tint_for(P, rgb(colour)); D = T * .72; K = ('paint_smooth', '#161616'); Q = lambda a, b, y, z, r=.06: np.c_[soft_rect(a, b, r, 4 if lod == 0 else 1) + [0, y], np.full(len(soft_rect(a, b, r, 4 if lod == 0 else 1)), z)]
    g.skin([Q(.235, .255, .015, .05), Q(.24, .26, .015, .08), Q(.285, .335, -.005, .92), Q(.30, .355, -.005, .925), Q(.30, .355, -.005, .965)], P, tint=T, smooth=35); g.skin([Q(.312, .375, -.01, .962), Q(.312, .375, -.01, .985), Q(.29, .35, .0, 1.03), Q(.20, .24, .01, 1.062), Q(.02, .03, .01, 1.07)], P, tint=D if lod else D * 1.08, smooth=50)
    for sx in (-1, 1): g.lathe([(0, -.03), (.13, -.03), (.14, -.02), (.14, .02), (.13, .03), (0, .03)], K[0], Frame((sx * .27, .27, .14), (0, 1, 0), (0, 0, 1)), seg_=[22, 10, 6][lod], bevel=0, tint=tint_for(K[0], rgb(K[1])))
    if lod == 2: return
    g.tube([(-.25, .27, .14), (.25, .27, .14)], .012, 'aluminium', n=6); g.tube([(-.2, .34, .95), (-.2, .425, .985), (.2, .425, .985), (.2, .34, .95)], .015, P, n=[8, 4][lod], tint=D)
    if lod == 0:
        for x in (-.12, .0, .12): g.box(x - .012, x + .012, -.302, -.27, .16, .80, P, F=Frame().turn(0), bevel=.004, tint=T)
        g.box(-.09, .09, -.334, -.318, .72, .86, P, bevel=.003, tint=tint_for(P, rgb('#d8dcd6')), F=Frame().at(0, 0, 0))


def bike(g, colour='#2d4f86', kind='hybrid', bars='flat', extras=(), tyre='#26241f', wear=0.):
    """A bicycle standing along x, front wheel at +x, tyres on z = 0. kind: road, hybrid, mtb, city."""
    P = 'paint_smooth'; T = tint_for(P, rgb(colour)); A = 'aluminium'; K = 'iron_black'; RUB = ('paint_smooth', tuple(tint_for('paint_smooth', rgb(tyre)))); lod = g.lod; R = dict(road=.335, hybrid=.342, mtb=.34, city=.345)[kind]; tw = dict(road=.012, hybrid=.018, mtb=.027, city=.020)[kind]; wb = 1.02 if kind != 'road' else .985
    S = lambda p, r, m=P, t=T, n=None: g.tube(arr(p), r, m, n=n or [9, 4, 3][lod], tint=t)
    up = Frame((0, 0, R), (1, 0, 0), (0, 0, 1)); bb = arr([.435, 0, .275]); rear = arr([0, 0, R]); front = arr([wb, 0, R]); ang = rad(72); seat = bb + arr([-math.cos(ang), 0, math.sin(ang)]) * (.52 if kind != 'mtb' else .44); hd = arr([wb - .165, 0, R + .315]); ht = hd + arr([-.045, 0, .135 if kind != 'city' else .17]); low = bb
    for c in (rear, front):
        F = Frame(c, (1, 0, 0), (0, 0, 1)).turn(g.rng.uniform(0, 360)); hoop(g, R - tw, tw, F, [44, 18, 10][lod], [8, 4, 3][lod], *RUB)
        if lod < 2: hoop(g, R - 2 * tw - .006, .0085, F, [44, 18][lod], [6, 3][lod], A)
        if lod == 0:
            for i in range(28): a = TAU * i / 28; b = a + (.42 if i % 4 < 2 else -.42); s = 1 if i % 2 else -1; g.tube([(.02 * math.cos(b), .02 * math.sin(b), s * .026), ((R - 2 * tw - .008) * math.cos(a), (R - 2 * tw - .008) * math.sin(a), 0)], .0011, A, F, n=3, caps=False)
            g.lathe([(.006, -.05), (.012, -.045), (.022, -.032), (.022, -.026), (.013, -.02), (.013, .02), (.022, .026), (.022, .032), (.012, .045), (.006, .05)], A, F, seg_=12, bevel=0)
            if g.rng.random() < .7: g.plate(rect(R - .12, -.02, R - .07, .02), -.004, .004, ('paint_smooth', '#e8a11c'), F=F, back=True, bevel=.002)
        elif lod == 1: g.lathe([(.02, -.035), (.02, .035)], A, F, seg_=5, bevel=0); [g.tube([(-(R - .05) * math.cos(a), -(R - .05) * math.sin(a), 0), ((R - .05) * math.cos(a), (R - .05) * math.sin(a), 0)], .0016, A, F, n=3, caps=False) for a in np.arange(5) * math.pi / 5]
    step = 'step' in extras; top0 = seat + (bb - seat) * (.42 if step else .03); r = .0155 if kind == 'road' else .0175
    S([low, seat], r * .93); S([low, hd + (ht - hd) * .1], r * 1.15); S([top0, ht - (ht - hd) * (.72 if step else .12)], r); S([hd - (ht - hd) * .05, ht + (ht - hd) * .05], .021)
    for y in (-1, 1): S([bb + [0, y * .02, 0], bb + [-.12, y * .045, .02], rear + [.03, y * .062, 0], rear + [0, y * .062, 0]], .0085); S([seat + [.004, y * .012, -.02], rear + [.02, y * .06, .04], rear + [0, y * .062, 0]], .0072); S([hd + [.006, y * .03, -.03], hd + [.03, y * .05, -.06], front + [-.012, y * .055, .06], front + [0, y * .055, 0]], .0105 if kind != 'mtb' else .016)
    S([hd + [.004, -.045, -.03], hd + [.004, .045, -.03]], .014)
    sp = seat + arr([-math.cos(ang), 0, math.sin(ang)]) * .15; S([seat, sp], .0128, A, None)
    # saddle
    if lod < 2:
        q = []; 
        for t in np.linspace(0, 1, 9 if lod == 0 else 4): w = .074 * (1 - t) ** 1.25 + .019; x = -.135 + .27 * t; z = .012 * (1 - t) ** 2 - .006 * math.sin(math.pi * t); k = 11 if lod == 0 else 5; a = np.linspace(0, math.pi, k); q.append(np.c_[np.full(k, x), w * np.cos(a), z + .022 * np.sin(a) ** .6 - .018 * np.abs(np.cos(a)) ** 6])
        g.skin(q, K, Frame(sp + [0, 0, .035]), closed=False, tint=arr([1.3, 1.25, 1.2]) if kind != 'city' else arr([2.6, 1.7, 1.1])); g.skin([p[::-1] - [0, 0, .012] for p in q], K, Frame(sp + [0, 0, .035]), closed=False)
        if lod == 0: [g.tube([sp + [-.1, y * .022, .03], sp + [-.03, y * .02, .012], sp + [.03, y * .02, .012], sp + [.11, y * .008, .03]], .0035, A, n=5) for y in (-1, 1)]; g.box(sp[0] - .018, sp[0] + .018, -.026, .026, sp[2] + .0, sp[2] + .02, A, bevel=.003)
    else: g.box(sp[0] - .13, sp[0] + .13, -.06, .06, sp[2] + .03, sp[2] + .055, K)
    # stem and bars
    st = ht + (ht - hd) * .2; e = st + arr([.09 if kind != 'city' else .03, 0, .02 if kind == 'road' else .05]); S([ht, st, e], .0135, A if kind != 'city' else A, None); hb = .0118; Kt = dict(m=A, t=None) if bars != 'black' else dict(m=K, t=None)
    if bars == 'drop':
        for y in (-1, 1): S([e, e + [0, y * .17, 0], e + [.02, y * .2, 0], e + [.075, y * .205, -.005], e + [.095, y * .207, -.05], e + [.07, y * .21, -.105], e + [.01, y * .212, -.13], e + [-.05, y * .213, -.13]], .0155 if lod == 0 else hb, K, None); 
        if lod == 0: [g.box(e[0] + .075, e[0] + .125, y * .205 - .012, y * .205 + .012, e[2] - .015, e[2] + .035, K, bevel=.007) or S([e + [.112, y * .206, .01], e + [.125, y * .208, -.04], e + [.1, y * .21, -.1]], .005, A, None, 5) for y in (-1, 1)]
    elif bars == 'sweep':
        for y in (-1, 1): S([e, e + [.02, y * .06, .01], e + [.03, y * .14, .05], e + [-.05, y * .25, .06], e + [-.17, y * .28, .05]], hb, A, None); S([e + [-.07, y * .258, .06], e + [-.175, y * .281, .05]], .0165, K, arr([2.2, 1.5, 1.]))
    else:
        for y in (-1, 1): S([e, e + [0, y * .1, .004], e + [-.02, y * .29, .012]], hb, A if bars == 'flat' else K, None); S([e + [-.012, y * .2, .009], e + [-.021, y * .3, .0125]], .0165, K, None)
        if lod == 0: [S([e + [.012, y * .17, .0], e + [.045, y * .2, -.012], e + [.04, y * .275, -.018]], .0048, A, None, 5) for y in (-1, 1)]
    if lod == 0:   # cables
        for y in (-1, 1): S([e + [.03, y * .15, -.005], e + [.09, y * .06, .0], hd + [.07, y * .02, .05], hd + [.02, y * .02, -.02]], .0024, K, None, 4)
        S([e + [.03, .13, 0], e + [.08, .02, .03], ht + [.02, -.022, 0], ht + [-.1, -.016, .012], seat + [.05, -.014, .0]], .0024, K, None, 4)
    # cranks, chain, gears (right side is -y)
    a = g.rng.uniform(.2, 2.8); d = arr([math.cos(a), 0, math.sin(a)]); cr = .172
    if lod < 2:
        C = Frame(bb + [0, -.045, 0], (1, 0, 0), (0, 0, 1)); g.lathe([(0, -.004), (.088, -.004), (.092, 0), (.088, .004), (0, .004)], A, C, seg_=[30, 12][lod], bevel=0); g.lathe([(.02, -.09), (.02, .09)], A, Frame(bb, (1, 0, 0), (0, 0, 1)), seg_=[12, 6][lod], bevel=0)
        for y, s in ((-.075, 1), (.075, -1)):
            tip = bb + d * cr * s + [0, y * 1.05, 0]; S([bb + [0, y, 0], tip], .0095, A, None, 6 if lod == 0 else 4); w = y / abs(y); g.box(tip[0] - .045, tip[0] + .045, tip[1] + w * .012, tip[1] + w * .095, tip[2] - .011, tip[2] + .011, K, bevel=.004)
        for z in (-1, 1): S([bb + [0, -.045, z * .088], rear + [0, -.045, z * (.042 if z > 0 else .045)]], .0042, K, arr([1.8, 1.6, 1.3]), 4)
        C = Frame(rear + [0, -.045, 0], (1, 0, 0), (0, 0, 1)); g.lathe([(.05, -.02), (.05, -.016), (.028, .018), (0, .018)], A, C, seg_=[20, 8][lod], bevel=0, tint=arr([.7, .68, .64]))
        if lod == 0: S([rear + [.01, -.055, -.02], rear + [.03, -.055, -.09], rear + [.065, -.05, -.13]], .009, K, None, 5); g.lathe([(.024, -.005), (.024, .005)], K, Frame(rear + [.06, -.045, -.125], (1, 0, 0), (0, 0, 1)), seg_=10, bevel=0)
    if 'fenders' in extras and lod < 2:
        for c, a0, a1 in ((rear, 20, 200), (front, 55, 190)): th = np.radians(np.linspace(a0, a1, [18, 8][lod])); q = R + .022; w = .026; g.skin([np.c_[c[0] + q * np.cos(th), np.full(len(th), y), c[2] + q * np.sin(th) - abs(y) * .25] for y in (-w, 0, w)], P, closed=False, tint=T if kind == 'city' else tint_for(P, rgb('#1d1d1e')))
    if 'rack' in extras and lod < 2:
        z = R * 2 + .035; [S([rear + [0, y * .06, 0], rear + [-.03, y * .062, R + .03], [seat[0] - .02, y * .06, z], [-.2, y * .06, z], [-.2, 0, z]], .005, K, None, 5 if lod == 0 else 3) for y in (-1, 1)]; [g.box(-.19, seat[0] - .04, y - .005, y + .005, z, z + .008, K) for y in (-.03, 0, .03)]
    if 'basket' in extras and lod < 2:
        F = Frame(e + [.16, 0, -.02]); W, D, H = .17, .12, .2; [g.tube(np.c_[soft_rect(D * k, W * k, .03, 3), np.full(16, z)], .003, K, F, n=4, closed=True) for z, k in ((0, .8), (H * .5, .9), (H, 1.))]
        if lod == 0: [g.tube([(*(p * .8), 0), (*p, H)], .0016, K, F, n=3, caps=False) for p in np.concatenate([np.stack([np.linspace(-D, D, 7), np.full(7, s * W)], 1) for s in (-1, 1)] + [np.stack([np.full(9, s * D), np.linspace(-W, W, 9)], 1) for s in (-1, 1)])]
    if 'bottle' in extras and lod == 0: q = bb + (hd - bb) * .42; n_ = unit(np.cross(hd - bb, (0, 1, 0))); F = Frame(q + n_ * .052 * (1 if n_[2] > 0 else -1), np.cross((0, 1, 0), hd - bb), (0, 1, 0), hd - bb); g.lathe([(0, -.08), (.036, -.08), (.036, .03), (.03, .045), (.036, .06), (.036, .085), (.016, .1), (.012, .125), (0, .125)], P, F, seg_=14, bevel=.003, tint=tint_for(P, rgb('#c8d4d8')))
    if 'lock' in extras and lod < 2: q = rear + [.09, 0, .3]; g.tube([q + [0, -.05, 0], q + [0, -.05, .17], q + [.02, -.03, .2], q + [.02, .03, .2], q + [0, .05, .17], q + [0, .05, 0]], .0075, K, n=6 if lod == 0 else 3, tint=arr([1.2, 1.2, 1.4])); g.tube([q + [0, -.07, -.005], q + [0, .07, -.005]], .014, K, n=8 if lod == 0 else 4)


BIKES = {'bike_blue': dict(colour='#2f5a93', kind='hybrid', extras=('bottle', 'lock')), 'bike_road': dict(colour='#c9c7c2', kind='road', bars='drop', extras=('bottle',)), 'bike_red': dict(colour='#8e2a22', kind='mtb', bars='black', extras=('lock',)), 'bike_city': dict(colour='#3f6b5a', kind='city', bars='sweep', extras=('step', 'fenders', 'rack', 'basket', 'lock')), 'bike_black': dict(colour='#26272a', kind='hybrid', bars='black', extras=('fenders', 'rack', 'lock')), 'bike_orange': dict(colour='#b4581e', kind='road', bars='drop', extras=('lock',))}
for _n, _k in BIKES.items(): part(_n, 11, 32, 120, solids=[(rect(-.3, -.12, 1.3, .12), 1.0)])(lambda g, k=_k: bike(g, **k))
