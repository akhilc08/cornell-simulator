"""Things that hang on walls: vents, louvres, conduits, meters, taps, fire-department connections, bells, lamps, cameras, plates and signs.
All take (wall, u, v): u metres from the wall's left end seen from outside, v height above the building's datum. Sizes from US makers' sheets."""
from .core import *
from kit.parts import glyphs
from .doors import stud

RED, GALV, CONDUIT = ('paint_smooth', '#a81f1b'), ('aluminium', '#a7a9a8'), ('aluminium', '#9c9d9b')


def skip(b, least=0): return b.lod > least


def plate_(g, w, h, t, mat, F, screws=True, corner=.004):
    g.plate(rect(-w / 2, -h / 2, w / 2, h / 2), 0, t, mat, F=F, bevel=min(.002, t * .4), corner=corner)
    if screws: [screw(g, x, y, t, .004, mat, F) for x in (-w / 2 + .012, w / 2 - .012) for y in (-h / 2 + .012, h / 2 - .012)]


# ------------------------------------------------------------------ air
def vent(w, u, v, kind='brick', W=None, H=None, mat=None):
    """brick (cast iron air brick 215 x 140), grille (bar grille), hood (dryer or fan hood), round (louvred disc), crawl (foundation vent 400 x 200)."""
    b = w.b
    if skip(b): return w
    F = w.F.at(u, v, 0); W0, H0 = {'brick': (.215, .14), 'grille': (.35, .25), 'hood': (.16, .16), 'round': (.16, .16), 'crawl': (.40, .20)}[kind]; W, H = W or W0, H or H0; m = mat or {'brick': 'iron_black', 'crawl': GALV, 'grille': ('paint_smooth', '#b9b4a4'), 'hood': GALV, 'round': ('paint_smooth', '#c9c5b8')}[kind]
    def make(g):
        dark = ('metal_dark', (.35, .35, .35))
        if kind in ('brick', 'grille', 'crawl'):
            f = .014 if kind == 'brick' else .022; g.plate(sbox(-W / 2, -H / 2, W / 2, H / 2).difference(sbox(-W / 2 + f, -H / 2 + f, W / 2 - f, H / 2 - f)), -.01, .009, m, bevel=.002); g.plate(rect(-W / 2 + f * .8, -H / 2 + f * .8, W / 2 - f * .8, H / 2 - f * .8), .001, .0036, dark, sides=False, bevel=0)
            if kind == 'brick':
                for x in np.linspace(-W / 2 + f, W / 2 - f, 8)[1:-1]: g.box(x - .0035, x + .0035, -H / 2 + f, H / 2 - f, .0034, .0085, m, bevel=0, skip='bdu')
                g.box(-W / 2 + f, W / 2 - f, -.0035, .0035, .0034, .009, m, bevel=0, skip='blr')
            else: [g.box(-W / 2 + f, W / 2 - f, -.0075, .0075, -.0008, .0008, m, F=Frame((0, y, .0075)).turn(-38, 'x'), bevel=0, skip='lr') for y in np.arange(-H / 2 + f + .008, H / 2 - f, .016)]
        elif kind == 'hood':
            plate_(g, W, H, .003, m, WORLD); X = W * .4; q = lambda y, z: [(-X, y, z), (X, y, z)]; rows = [q(H * .42, .003), q(H * .40, .035), q(H * .1, .075), q(-H * .34, .088)]; g.skin(rows, m, closed=False); [g.face([(s * X, H * .42, .003), (s * X, H * .40, .035), (s * X, H * .1, .075), (s * X, -H * .34, .088), (s * X, -H * .34, .003)], m, n=(s, 0, 0)) for s in (-1, 1)]; g.plate(rect(-X + .004, -H * .34, X - .004, H * .3), .003, .0045, dark, sides=False, bevel=0); g.box(-X + .006, X - .006, -H * .3, H * .2, .03, .032, m, F=Frame((0, 0, 0)).turn(-14, 'x'), bevel=0)
        else: g.lathe([(W / 2, 0), (W / 2, .006), (W / 2 - .008, .012), (W / 2 - .014, .008), (W / 2 - .014, .002)], m, seg_=20, bevel=0); g.lathe([(W / 2 - .012, .003), (0, .003)], dark, seg_=20, bevel=0); [g.box(-math.sqrt(max(0, (W / 2 - .014) ** 2 - y * y)), math.sqrt(max(0, (W / 2 - .014) ** 2 - y * y)), -.007, .007, -.0008, .0008, m, F=Frame((0, y, .006)).turn(-38, 'x'), bevel=0) for y in np.arange(-W / 2 + .025, W / 2 - .02, .016)]
    place(b, ('vent', kind, round(W, 2), round(H, 2), str(m)), make, F); return w


def louvre(w, u, v, W=1.2, H=.9, mat=('paint_smooth', '#8d8f8b'), pitch=.1, sill=True):
    """Drainable plant-room louvre let into the wall: frame, blades at 40 degrees, bird mesh behind, small sill. v = its foot."""
    b = w.b; F = w.F.at(u, v, 0)
    if b.lod == 2: return w
    if b.lod: b.g.plate(rect(-W / 2, 0, W / 2, H), 0, .02, mat, F=F, bevel=0, tint=arr([.45] * 3)); return w
    def make(g):
        f = .045; g.plate(sbox(-W / 2, 0, W / 2, H).difference(sbox(-W / 2 + f, f, W / 2 - f, H - f)), -.02, .022, mat, bevel=.003); g.plate(rect(-W / 2 + f * .8, f * .8, W / 2 - f * .8, H - f * .8), .001, .0036, ('metal_dark', (.3, .3, .3)), sides=False, bevel=0); n = max(2, int(round((H - 2 * f) / pitch))); p = (H - 2 * f) / n
        P = arr([(.0045, .0), (.017, -p * .50), (.0205, -p * .52), (.0205, -p * .60), (.019, -p * .60), (.0155, -p * .54), (.0045, -.0035)])
        for i in range(n): g.sweep([(-W / 2 + f, 0), (W / 2 - f, 0)], P[::-1], mat, F=Frame((0, f + (i + 1) * p, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=0, caps=False, smooth=20)
        for x in np.linspace(-W / 2, W / 2, max(2, int(W / 1.2) + 1))[1:-1]: g.box(x - .012, x + .012, f, H - f, .001, .021, mat, bevel=.002, skip='bdu')
        if sill: g.sweep([(-W / 2 - .02, 0), (W / 2 + .02, 0)], arr([(0, -.012), (.045, -.02), (.047, -.016), (.0, .0)]), GALV, F=Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=0)
    place(b, ('louvre', round(W, 2), round(H, 2), str(mat), pitch, sill), make, F); return w


# ------------------------------------------------------------------ pipes and wires
def conduit(w, pts, r=.0105, mat=CONDUIT, box=True, out=.012, strap=1.8):
    """Conduit on the wall through (u, v) points, with straps, couplings and a junction box where it ends."""
    b = w.b; g = b.g
    if skip(b): return w
    P = arr(pts); z = out + r; S = [P[0]]
    for i in range(1, len(P) - 1):   # swept bends
        a, c, d = P[i - 1], P[i], P[i + 1]; ra = min(.11, .45 * np.linalg.norm(c - a), .45 * np.linalg.norm(d - c)); p, q = c - unit(c - a) * ra, c + unit(d - c) * ra; S += [(1 - t) ** 2 * p + 2 * t * (1 - t) * c + t * t * q for t in (0, .25, .5, .75, 1)]
    S.append(P[-1]); pipe(g, [(x, y, z) for x, y in S], r, mat, w.F, n=7)
    for a, c in zip(P[:-1], P[1:]):
        L = np.linalg.norm(c - a); d = unit(c - a); hz = abs(d[0]) > abs(d[1])
        for t in spots(L, strap, .22): p = a + d * t; F = w.F.at(*p, 0).turn(0 if hz else 90); g.box(-.011, .011, -r * 2.6, r * 2.6, -.002, .003, mat, F=F, bevel=.0008, skip='b'); g.lathe([(r + .0025, -.011), (r + .0025, .011)], mat, Frame(F.p((0, 0, z)), F.A[2], F.A[1] * -1), seg_=8, a0=0, a1=360, bevel=0); [screw(g, 0, q * r * 2.05, .003, .0032, STEEL, F) for q in (-1, 1)]
    if box: jbox(w, *P[-1])
    return w


def jbox(w, u, v, s=.11, mat=GALV):
    b = w.b
    if skip(b): return w
    place(b, ('jbox', s, str(mat)), lambda g: (g.box(-s / 2, s / 2, -s / 2, s / 2, 0, .052, mat, bevel=.003, skip='b'), plate_(g, s * 1.04, s * 1.04, .055, mat, WORLD)), w.F.at(u, v, 0)); return w


def meter(w, u, v, kind='electric', riser=2.2):
    """electric (socket with glass dome and riser), gas (diaphragm meter with regulator on pipes; v = ground)."""
    b = w.b; g = b.g
    if skip(b): return w
    F = w.F.at(u, v, 0)
    if kind == 'electric':
        def make(p):
            p.box(-.105, .105, -.18, .14, 0, .1, ('metal_panel_grey', '#a5a8a6'), bevel=.005, skip='b'); C = Frame((0, .03, .1)); p.lathe([(.093, 0), (.093, .014), (.086, .018), (.086, .02)], GALV, C, seg_=22, bevel=0); p.lathe([(.082, .015), (.084, .055), (.076, .078), (.05, .09), (0, .094)], ('spandrel_glass', (2.6, 2.6, 2.7)), C, seg_=22, bevel=0, smooth=60); p.box(-.012, .012, -.172, -.15, .1, .108, STEEL, bevel=.001)
        place(b, ('emeter',), make, F); conduit(w, [(u, v + .14), (u, v + riser)], r=.024, box=False, out=.02); conduit(w, [(u, v - .18), (u, v - 1.1)], r=.02, box=False, out=.02)
    else:
        def make(p):
            c = ('paint_smooth', '#8f9391'); pp = ('paint_smooth', '#7d807e'); p.box(-.15, .15, .42, .74, .10, .30, c, bevel=.03); p.box(-.14, .14, .74, .80, .11, .29, c, bevel=.015); p.box(-.07, .07, .60, .70, .298, .306, ('paint_smooth', '#d9d9d2'), bevel=.002); pipe(p, [(-.11, .80, .2), (-.11, .93, .2), (-.36, .93, .2), (-.36, 0, .2)], .021, pp, n=8); pipe(p, [(.11, .80, .2), (.11, .93, .2), (.34, .93, .2), (.34, .70, .2), (.34, .70, -.05)], .021, pp, n=8)
            R = Frame((-.36, .62, .2), (1, 0, 0), (0, 1, 0)); p.lathe([(.03, -.05), (.03, -.02), (.085, -.012), (.085, .012), (.06, .02), (.055, .05), (.02, .06), (0, .06)], pp, R, seg_=18, bevel=0); pipe(p, [(-.36, .30, .2), (-.36, .36, .2)], .03, ('aluminium', '#8a7a4a'), n=8); p.box(-.40, -.32, .325, .335, .225, .235, ('paint_smooth', '#c8a11d'), bevel=.001); [p.lathe([(.029, 0), (.029, .02), (.025, .024)], pp, Frame((x, y, .2), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=8, bevel=0) for x, y in ((-.36, .85), (-.36, .1), (.34, .85), (-.2, .92))]
        place(b, ('gmeter',), make, F)
    return w


def tap(w, u, v=None, box=False):
    """Hose bib about half a metre above the ground, or a recessed wall hydrant (box=True)."""
    b = w.b
    if skip(b): return w
    v = b.ground(*w.xy(u, .2)) + .5 if v is None else v; F = w.F.at(u, v, 0)
    def make(g):
        if box: g.plate(rect(-.085, -.095, .085, .095), -.004, .006, STEEL, bevel=.002, corner=.006); g.plate(rect(-.07, -.08, .07, .08), .006, .009, STEEL, bevel=.0015); g.lathe([(.012, 0), (.012, .006), (0, .007)], 'metal_dark', Frame((.045, 0, .009)), seg_=10, bevel=0); return
        g.lathe([(.032, 0), (.032, .004), (.014, .008), (.012, .02), (.012, .05), (.017, .055), (.017, .085), (.011, .09), (.0085, .118), (.0085, .125)], BRASS, seg_=12, bevel=0); pipe(g, [(0, 0, .06), (0, -.03, .085), (0, -.062, .09)], .0115, BRASS, n=8); g.lathe([(.0145, 0), (.0145, .016), (.012, .018)], BRASS, Frame((0, -.08, .09), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=12, bevel=0)
        W = Frame((0, 0, .125)); t = np.linspace(0, TAU, 19)[:-1]; pipe(g, [(.027 * math.cos(a) * (1 + .09 * math.cos(6 * a)), .027 * math.sin(a) * (1 + .09 * math.cos(6 * a)), 0) for a in t], .0042, ('paint_smooth', '#9c2a20'), W, n=5, closed=True); [g.box(-.026, .026, -.0025, .0025, -.0015, .0015, ('paint_smooth', '#9c2a20'), F=W.turn(a), bevel=0) for a in (0, 90)]; screw(g, 0, 0, .0015, .006, STEEL, W)
    place(b, ('tap', box), make, F); return w


# ------------------------------------------------------------------ fire
def fdc(w, u, v=None, sign='AUTO SPKR', mat=BRASS):
    """Fire-department connection: two 65 mm inlets with caps and chains on a wall plate, lettered sign above. About 0.9 m up."""
    b = w.b
    if skip(b): return w
    v = b.ground(*w.xy(u, .4)) + .95 if v is None else v; F = w.F.at(u, v, 0)
    def make(g):
        g.lathe([(.165, 0), (.165, .006), (.158, .012), (.12, .016), (.085, .018), (.075, .03), (.07, .07), (.0, .075)], mat, seg_=28, bevel=0, smooth=30)
        for sg in (-1, 1):
            A = Frame((sg * .03, 0, .05), (math.cos(rad(32 * sg)), 0, -math.sin(rad(32 * sg))), (0, 1, 0)); g.lathe([(.048, 0), (.046, .06), (.055, .064), (.055, .09), (.05, .093)], mat, A, seg_=18, bevel=0, smooth=30); g.lathe([(.052, .093), (.0525, .112), (.046, .118), (.022, .12), (.018, .134), (0, .136)], mat, A, seg_=18, bevel=0, smooth=30); [g.box(-.006, .006, .048, .064, .070, .084, mat, F=A.turn(120 * k), bevel=.001) for k in range(3)]
            p, q = A.p((0, -.02, .134)), arr([sg * .10, -.13, .014]); pipe(g, [p + (q - p) * t + [0, -.11 * math.sin(math.pi * t), .02 * math.sin(math.pi * t)] for t in np.linspace(0, 1, 9)], .0028, mat, n=4)
        if sign: S = Frame((0, .26, 0)); g.plate(rect(-.15, -.04, .15, .04), 0, .004, RED, F=S, bevel=.001); [g.plate(p.simplify(.0008), .004, .0055, ('paint_smooth', '#efece4'), F=S, bevel=0) for p in glyphs(sign, .034, 'grotesk')[0]]
    place(b, ('fdc', sign, str(mat)), make, F); return w


def bell(w, u, v=None, sign=True, strobe=False):
    """Red sprinkler gong with its sign, about 2.7 m up. strobe: horn and strobe box instead."""
    b = w.b
    if skip(b): return w
    v = b.ground(*w.xy(u, .4)) + 2.75 if v is None else v; F = w.F.at(u, v, 0)
    def make(g):
        if strobe: g.box(-.06, .06, -.06, .06, 0, .05, RED, bevel=.004, skip='b'); g.box(-.05, .05, .005, .035, .05, .066, ('spandrel_glass', (9, 9, 9)), bevel=.004, skip='b'); [g.box(-.045, .045, y, y + .004, .05, .052, 'metal_dark', bevel=0, skip='b') for y in (-.045, -.035, -.025)]; return
        g.lathe([(.05, 0), (.05, .035), (.03, .04)], 'metal_dark', seg_=14, bevel=0); g.lathe([(.119, .024), (.125, .026), (.125, .034), (.112, .055), (.075, .068), (.022, .072), (.02, .08), (0, .081)], RED, seg_=28, bevel=0, smooth=50)
        if sign: S = Frame((0, -.22, 0)); g.plate(rect(-.115, -.075, .115, .075), 0, .003, RED, F=S, bevel=.0008); c = ('paint_smooth', '#efece4'); [g.plate(p.simplify(.0006), .003, .004, c, F=S.at(0, y, 0), bevel=0, sides=False) for t, h, y in (('SPRINKLER', .017, .046), ('FIRE ALARM', .017, .018), ('WHEN BELL RINGS', .0105, -.012), ('CALL FIRE DEPT', .0105, -.034), ('OR POLICE', .0105, -.056)) for p in glyphs(t, h, 'grotesk')[0]]
    place(b, ('bell', sign, strobe), make, F); return w


def knox(w, u, v=None):
    """Key box for the fire service."""
    b = w.b
    if skip(b): return w
    v = b.ground(*w.xy(u, .4)) + 1.65 if v is None else v; place(b, ('knox',), lambda g: (g.box(-.0635, .0635, -.05, .05, 0, .05, 'iron_black', bevel=.004, skip='b'), g.lathe([(.017, .05), (.017, .056), (.012, .058), (0, .058)], STEEL, seg_=14, bevel=0)), w.F.at(u, v, 0)); return w


# ------------------------------------------------------------------ light and watch
GLOW = ('paint_smooth', '#f3efe2')
def lamp(w, u, v, kind='lantern', size=1., mat=None, power=.6, arm=.16):
    """lantern (old iron and glass on a scroll arm), globe (white ball on a bracket), pack (modern cut-off box), cylinder (up and down light), jar (jelly jar in a cage), goose (gooseneck with shade), bulkhead (oval)."""
    b = w.b; F = w.F.at(u, v, 0); m = mat or ('iron_black' if kind in ('lantern', 'globe', 'goose') else ('metal_dark', (1.6, 1.4, 1.2)))
    d = {'lantern': (0, -.12, arm + .10), 'globe': (0, .02, arm + .06), 'pack': (0, -.06, .12), 'cylinder': (0, -.16, .09), 'jar': (0, -.02, .09), 'goose': (0, -.10, .42), 'bulkhead': (0, 0, .08)}[kind]; p = F.p(arr(d) * size); b.lamp(*p, power)
    if skip(b): return w
    def make(g):
        s = size; W = WORLD
        if kind == 'lantern':
            g.plate(shapely.unary_union([sbox(-.045 * s, -.13 * s, .045 * s, .13 * s), Point(0, .13 * s).buffer(.045 * s), Point(0, -.13 * s).buffer(.045 * s)]), 0, .012, m, bevel=.003); z = (arm + .10) * s; a = np.linspace(0, 1, 12); pipe(g, [(0, (.02 + .17 * math.sin(math.pi * t * .92)) * s, .01 + (z - .01) * t) for t in a], .0085 * s, m, n=7); pipe(g, [(0, (-.09 + .05 * (1 - math.cos(TAU * .8 * t)) * (1 - .4 * t)) * s, (.012 + .09 * math.sin(TAU * .42 * t) + .02 * t) * s) for t in a], .006 * s, m, n=6)
            C = Frame((0, 0, z), (1, 0, 0), (0, 0, -1), (0, 1, 0)); n = 6; T = [(k + .5) * TAU / n for k in range(n)]; y0, y1 = -.30 * s, -.02 * s; r0, r1 = .068 * s, .105 * s
            g.lathe([(0, y0 - .055 * s), (.012 * s, y0 - .05 * s), (.016 * s, y0 - .036 * s), (.008 * s, y0 - .03 * s), (r0 * .7, y0 - .012 * s), (r0 * 1.12, y0 - .008 * s), (r0 * 1.12, y0 + .006 * s), (r0, y0 + .008 * s)], m, C, seg_=n, bevel=0, smooth=20); g.lathe([(r1, y1 - .004 * s), (r1 * 1.22, y1), (r1 * 1.22, y1 + .010 * s), (r1 * .95, y1 + .03 * s), (r1 * .42, y1 + .085 * s), (r1 * .42, y1 + .10 * s), (r1 * .5, y1 + .105 * s), (r1 * .2, y1 + .125 * s), (.007 * s, y1 + .13 * s), (.012 * s, y1 + .15 * s), (0, y1 + .165 * s)], m, C, seg_=n, bevel=0, smooth=20)
            R = lambda r, k: (r * math.cos(k), r * math.sin(k))
            for k in range(n): a0, a1 = T[k] - TAU / n / 2, T[k] + TAU / n / 2; pipe(g, [(*R(r0, a0), y0), (*R(r1, a0), y1)], .0045 * s, m, C, n=4, square=True, caps=False); q = [(*R(r0 * .97, a0), y0), (*R(r0 * .97, a1), y0), (*R(r1 * .97, a1), y1), (*R(r1 * .97, a0), y1)]; g.face(q, ('paint_smooth', '#d8d2bd'), F=C, n=(math.cos(T[k]), math.sin(T[k]), -.1)); [pipe(g, [(*R(lerp(r0, r1, f) * .985, a0), lerp(y0, y1, f)), (*R(lerp(r0, r1, f) * .985, a1), lerp(y0, y1, f))], .0028 * s, m, C, n=4, square=True, caps=False) for f in (.5,)]
        elif kind == 'globe':
            g.lathe([(.05, 0), (.05, .006), (.03, .014), (.014, .02)], m, seg_=14, bevel=0); z = (arm + .06) * s; pipe(g, [(0, 0, .01), (0, -.03 * s, z * .55), (0, -.10 * s, z), (0, -.085 * s, z)], .011, m, n=8); C = Frame((0, 0, z), (1, 0, 0), (0, 0, -1), (0, 1, 0)); g.lathe([(.02, -.12 * s), (.052 * s, -.105 * s), (.055 * s, -.085 * s), (.045 * s, -.08 * s)], m, C, seg_=14, bevel=0); g.ball((0, .02 * s, z), .11 * s, GLOW, n=16)
        elif kind == 'pack':
            X, Y, Z = .18 * s, .115 * s, .165 * s; P = arr([(0, Y), (Z * .75, Y), (Z, Y * .55), (Z, -Y * .15), (Z * .9, -Y * .3), (0, -Y)]); g.plate(P, -X, X, m, F=Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)), back=True, bevel=.004); g.face([(-X * .9, -Y * .34, Z * .86), (X * .9, -Y * .34, Z * .86), (X * .9, -Y * .93, .012), (-X * .9, -Y * .93, .012)], GLOW, n=(0, -.8, .6))
        elif kind == 'cylinder': C = Frame((0, 0, .09 * s), (1, 0, 0), (0, 0, -1), (0, 1, 0)); g.box(-.03, .03, -.05, .05, 0, .03, m, bevel=.003, skip='b'); g.lathe([(0, -.146 * s), (.044 * s, -.146 * s), (.05 * s, -.15 * s), (.055 * s, -.15 * s), (.055 * s, .15 * s), (.05 * s, .15 * s), (.044 * s, .146 * s), (0, .146 * s)], m, C, seg_=20, bevel=0, smooth=20); [g.lathe([(0, y), (.043 * s, y)][::k], GLOW, C, seg_=16, bevel=0) for y, k in ((-.1465 * s, 1), (.1465 * s, -1))]
        elif kind == 'jar':
            g.lathe([(.055, 0), (.055, .03), (.045, .04)], GALV, seg_=16, bevel=0); C = Frame((0, 0, .075), (1, 0, 0), (0, 0, -1), (0, 1, 0)); g.box(-.03, .03, .03, .07, .02, .11, GALV, bevel=.004); g.lathe([(0, -.1), (.02, -.098), (.036, -.08), (.04, -.04), (.04, .03)], GLOW, C, seg_=14, bevel=0, smooth=60); [pipe(g, [(.048 * math.cos(a), .048 * math.sin(a), .03), (.05 * math.cos(a), .05 * math.sin(a), -.07), (.028 * math.cos(a), .028 * math.sin(a), -.108), (0, 0, -.115)], .0028, GALV, C, n=4) for a in np.arange(4) * TAU / 4 + .4]; t = np.linspace(0, TAU, 17)[:-1]; [pipe(g, [(q * math.cos(a), q * math.sin(a), y) for a in t], .0028, GALV, C, n=4, closed=True) for q, y in ((.0495, -.02), (.05, -.065))]
        elif kind == 'goose':
            g.lathe([(.055, 0), (.055, .006), (.03, .016), (.0125, .02)], m, seg_=16, bevel=0); a = np.linspace(0, 1, 14); Q = [(0, .30 * math.sin(math.pi * .76 * t) - .02 * t, .42 * (t ** 1.15)) for t in a]; pipe(g, [arr(q) * s for q in Q], .0105 * s, m, n=8); e = arr(Q[-1]) * s; C = Frame(tuple(e), (1, 0, 0), (0, 0, -1), (0, 1, 0)); g.lathe([(.15 * s, -.19 * s), (.155 * s, -.185 * s), (.14 * s, -.13 * s), (.075 * s, -.085 * s), (.032 * s, -.07 * s), (.028 * s, .0), (.012 * s, .012 * s)], m, C, seg_=22, bevel=0, smooth=40); g.lathe([(.03 * s, -.075 * s), (.07 * s, -.09 * s), (.135 * s, -.133 * s), (.149 * s, -.188 * s)], ('paint_smooth', '#e9e6dc'), C, seg_=22, bevel=0, smooth=40); g.ball((e[0], e[1] - .13 * s, e[2]), .03 * s, GLOW, n=8)
        else: g.lathe([(.12, 0), (.12, .03), (.105, .045), (.1, .05)], m, seg_=22, bevel=0); g.lathe([(.1, .045), (.085, .075), (.05, .092), (0, .097)], GLOW, seg_=22, bevel=0, smooth=60); g.box(-.108, .108, -.008, .008, .04, .104, m, bevel=.003); g.box(-.008, .008, -.108, .108, .04, .103, m, bevel=.003)
    place(b, ('lamp', kind, size, str(m), arm), make, F); return w


def camera(w, u, v, kind='dome'):
    """dome or bullet camera on its box."""
    b = w.b
    if skip(b): return w
    c = ('paint_smooth', '#dcdcd7')
    def make(g):
        if kind == 'dome': C = Frame((0, 0, .1), (1, 0, 0), (0, 0, -1), (0, 1, 0)); g.box(-.035, .035, -.02, .06, 0, .03, c, bevel=.004, skip='b'); pipe(g, [(0, .03, .02), (0, .03, .1), (0, .0, .1)], .018, c, n=10); g.lathe([(.056, -.052), (.066, -.05), (.066, -.02), (.05, 0), (.018, .008)], c, C, seg_=20, bevel=0, smooth=30); g.lathe([(0, -.096), (.03, -.09), (.05, -.07), (.055, -.05)], ('spandrel_glass', (.7, .7, .75)), C, seg_=20, bevel=0, smooth=60)
        else: g.box(-.045, .045, -.045, .045, 0, .04, c, bevel=.004, skip='b'); pipe(g, [(0, 0, .03), (0, -.01, .08), (0, -.04, .1)], .012, c, n=8); B = Frame((0, -.055, .12)).turn(16, 'x').turn(18, 'y'); g.lathe([(.032, -.09), (.034, -.08), (.034, .07), (.03, .075)], c, B, seg_=16, bevel=0); g.lathe([(.029, .073), (0, .073)], ('spandrel_glass', (.7, .7, .75)), B, seg_=16, bevel=0); g.box(-.038, .038, .026, .037, -.085, .105, c, F=B, bevel=.003)
    place(b, ('cam', kind), make, w.F.at(u, v, 0)); return w


def reader(w, u, v, button=False):
    """Card reader with its light; button: the square push plate for the automatic door."""
    b = w.b
    if skip(b): return w
    def make(g):
        if button:
            g.box(-.0575, .0575, -.0575, .0575, 0, .018, STEEL, bevel=.003, skip='b'); g.plate(rect(-.05, -.05, .05, .05), .018, .024, STEEL, bevel=.002, corner=.004); c = ('paint_smooth', '#2b4f8e'); g.plate(Point(.003, .027).buffer(.0052, 6), .024, .0248, c, bevel=0, sides=False); W = shapely.unary_union([LineString([(0, .02), (0, -.001), (.014, -.001), (.021, -.019), (.026, -.017)]).buffer(.0028), LineString([(0, .011), (.012, .011)]).buffer(.0024), Point(-.001, -.012).buffer(.0155, 10).difference(Point(-.001, -.012).buffer(.0115, 10)).difference(sbox(0, -.003, .02, .02))]); [g.plate(tidy(p[0], colinear=0) if len(p) == 1 else Polygon(p[0], p[1:]), .024, .0248, c, bevel=0, sides=False) for p in polys(W)]; return
        g.box(-.038, .038, -.061, .061, 0, .019, BLACK_, bevel=.004, skip='b'); g.box(-.012, .012, .040, .045, .0185, .0205, ('paint_smooth', '#c0392b'), bevel=.0005, skip='b'); g.plate(rect(-.02, -.045, .02, -.035), .019, .0196, ('paint_smooth', '#8a8d8f'), bevel=0, sides=False)
    place(b, ('reader', button), make, w.F.at(u, v, 0)); return w


# ------------------------------------------------------------------ words
def plaque(w, u, v, lines, W=None, H=None, kind='bronze', size=.05, font='serif', out=0.):
    """bronze (cast plate with border and rosette bolts), stone (panel with cut letters), sign (painted building sign), room (small number plate), enamel. lines: text or list, first one larger."""
    b = w.b; g = b.g
    if b.lod == 2: return w
    L = [lines] if isinstance(lines, str) else list(lines); F = w.F.at(u, v, out); sz = [size * (1 if i == 0 else .62) for i in range(len(L))]; Gs = [glyphs(t, s, font) for t, s in zip(L, sz)]; W = W or max(q[1] for q in Gs) + size * 2.6; H = H or sum(s * 1.75 for s in sz) + size * 1.7; room = W - size * 2.4; wide = max(q[1] for q in Gs)
    if wide > room > 0: sz = [q * room / wide for q in sz]; Gs = [glyphs(t, s, font) for t, s in zip(L, sz)]      # a given width is the plate's: the lettering has to stay inside its border
   
    back, ink = {'bronze': (BRONZE_, ('aluminium', '#8d7341')), 'stone': (b.sty['trim'], b.sty['trim']), 'sign': (('paint_smooth', '#2c2d2e'), ('paint_smooth', '#ece9e1')), 'room': (('paint_smooth', '#3b3d3e'), ('paint_smooth', '#ece9e1')), 'enamel': (('enamel_panel', '#23407a'), ('paint_smooth', '#ece9e1'))}[kind]; t = {'bronze': .014, 'stone': .02, 'sign': .025, 'room': .006, 'enamel': .003}[kind]
    if out: [g.box(x - .015, x + .015, -H / 2 + .02, H / 2 - .02, -out - .03, 0, 'iron_black', F=F, bevel=0) for x in (-W / 2 + .06, W / 2 - .06)]      # on rails, in front of rough stone
    if b.lod: g.plate(rect(-W / 2, -H / 2, W / 2, H / 2), 0, t, back, F=F, bevel=0); return w
    g.plate(rect(-W / 2, -H / 2, W / 2, H / 2), 0, t, back, F=F, bevel=.003, corner=.004 if kind != 'stone' else 0); y = sum(q * 1.75 for q in sz) / 2      # in the middle of the plate
    if kind == 'bronze': e = size * .42; g.sweep(rect(-W / 2 + e, -H / 2 + e, W / 2 - e, H / 2 - e), [(.005, 0), (.004, .003), (-.001, .003), (-.002, 0)], BRASS, F=F, z=t - .0002, closed=True, bevel=0); [stud_(g, F, x, q, t) for x in (-W / 2 + e * 1.9, W / 2 - e * 1.9) for q in (-H / 2 + e * 1.9, H / 2 - e * 1.9)]
    for (P, _), s in zip(Gs, sz):
        y -= s * .5
        for p in P:
            if kind == 'stone': g.plate(p.simplify(.0008), t - .0002, t + .0012, back, F=F.at(0, y, 0), sides=False, bevel=0, tint=arr([.5] * 3), w=.7)
            else: g.plate(p.simplify(s * .012), t, t + (.004 if kind == 'bronze' else .0012), ink, F=F.at(0, y, 0), bevel=.0008 if kind == 'bronze' else 0)
        y -= s * 1.25
    return w


def stud_(g, F, x, y, t): g.lathe([(.009, 0), (.0085, .004), (.004, .007), (0, .0075)], BRASS, F.at(x, y, t), seg_=8, bevel=0, smooth=60)


def cable(w, u, v0, v1, mat=('copper_brown', None), r=.006, clip=.9):
    """Lightning-rod down conductor: braided cable with clips."""
    b = w.b; g = b.g; m = mat[0] if mat[1] is None else mat
    if skip(b): return w
    n = max(3, int(abs(v1 - v0) / 1.6)); V = np.linspace(v0, v1, n + 1); pipe(g, [(u + g.rng.uniform(-.006, .006), y, r + .004) for y in V], r, m, w.F, n=5)
    for y in np.arange(min(v0, v1) + .4, max(v0, v1), clip): g.box(u - .022, u + .022, y - .008, y + .008, -.001, r * 2 + .006, m, F=w.F, bevel=.002, skip='b')
    return w
