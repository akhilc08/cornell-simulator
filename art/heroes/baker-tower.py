"""Baker Tower, 1913 to 1916, Day and Klauder. Gate tower of the Baker Court with two ranges and four wings, on a slope:
the north-east side stands 3 m higher than the court. Local axes: x = south-east, y = north-east ('N' = NE front, 'S' = SW court side), z above 212.16.
The plan is symmetrical about x = 0 (lidar: ridges at -17.55 and 17.50, front gables at -6.42 and 6.43); only the SE wing is a storey higher.

Counted from photographs 01 to 07, an architect's scan seen from NE, W and SW, the lidar and the aerials
  Tower, NE     3 bays between two stepped shafts. Centre from the top: 5 lights (1+3+1), 3, 4 (2+2), inscription, 3 pointed lights behind
                the pierced battlement of the porch, four-centred arch. Each side: pairs at three levels, door and slit window beside the porch.
  Tower, SW     centre: 5 lights, 3, 4 over a carved apron, tall 3, porch with the stair in it. Sides: pairs at three levels. A third string course.
  Tower, NW SE  two columns of pairs between the corner turrets, tall 2 x 3 stair window, pairs on the turrets. The walls step in at every string.
  Top           4 square corner turrets with battlements, 4 stone stacks (25.9 over the court, 25.2 over the street), black deck, lean-to penthouse.
  NE ranges     low eaves (5.7): pointed door, 3 lights, gabled stone dormer with a pair, two-storey gabled bay with pairs, then the great chimney.
  Front wings   gable: 3 lights with a label, 5 lights, loop. Corner buttresses end in gabled niches. BAKER HALLS RESIDENCE 356 on the east one. Brick stack on the inner side.
  NW wing       3 storeys to the west: 2+2, door with a pair over it, 3 over 3 lights; stair gable; 2 slated roof vents. SW gable 7 openings.
  SE wing       ridge 14.5. Court side: gabled bay of threes, door, slits, threes. SE side from the Sun photograph of 2023.
Guessed: inside of the passage, the feet of walls behind shrubs, SE side below the ivy, the inner sides of the front wings."""
from kit import *
from kit_ext import west_b as W
from kit.roofs import Roof, Face
from kit.core import TAU
from shapely.geometry import LineString

INFO = dict(slug='baker-tower', name='Baker Tower', osm=[216697006], year=1915, old=True, landmark=True, rotation=46.27, corner='ne', eye='3,34,0,6,9')

NE, SW = 2.5, -.69                    # ground in front of the two porches
TAN = math.tan(rad(50))               # every roof of the group
ZR, YR, XW = 11.55, 1.94, 17.53       # ridge of the ranges, its line, ridge line of the wings
S2 = math.sqrt(.5)
DARK = ('roof_membrane', (.085, .088, .095))
SHADE = ('limestone_smooth', (.36, .33, .28))      # joints drawn as thin lines
A1, A2 = 13.3, 19.46                  # the two upper string courses


def build(b):
    W.style(b); w = windows(); tower(b, w); shafts(b); porches(b); passage(b)
    for sg in (-1, 1): street(b, w, sg); front(b, w, sg)
    wing_nw(b, w); wing_se(b, w); W.finish(b)


def windows():
    k = W.win; return dict(p=k(2), p5=k(2, 5), t=k(3), t5=k(3, 5), t4=k(3, 4), f=k((2, 2)), f4=k(4), five=k((1, 3, 1)), v=k(5), one=k(1), one5=k(1, 5), one7=k(1, 7), cusp=k(3, 9, heads='pointed', label=True, head_h=.16), tall=k(3, 8), stair=k(2, 14, tiers=(4, 9)),
        lab=k(3, label=True), lab_ac=k(3, label=True, ac=True), over=k(3, 9, tiers=(5,)), door2=k(2, 3), base=k(2, 2, ajar=0), slit=W.Slit(), st1=k(1, 8, tiers=(4,)), p4=k(2, 4))


def span(sg, a, c): return min(sg * a, sg * c), max(sg * a, sg * c)


# ------------------------------------------------------------------ the tower
def tower(b, w):
    lod = b.lod; g = b.g; T = {}; C = {}
    # corner turrets and core, each in stages that step back over the strings. (z0, z1, half width, NE face, SW face)
    ST = ((None, A1, 6.22, 6.38, 6.02), (A1 - .1, A2, 6.10, 6.26, 5.90), (A2 - .1, 22.05, 6.0, 6.16, 5.80))
    for i, (z0, z1, hx, yn, ys) in enumerate(ST):
        for k, sx, sy in (('E', 1, 1), ('N', -1, 1), ('S', 1, -1), ('W', -1, -1)):
            x0, x1 = span(sx, 2.2, hx); y0, y1 = (2.4, yn) if sy > 0 else (-ys, -2.1); t = T[k, i] = b.mass(rect(x0, y0, x1, y1), z1, bottom=z0, name=f'turret {k}{i}'); out = ('N' if sy > 0 else 'S', 'E' if sx > 0 else 'W')
            if i < 2: W.course(b, t, W.STEP, z1 - .14, sides=out)
            if i == 0: W.course(b, t, 'string', 6.32, sides=[s for s in out if s != 'N'])
            if i == 2:
                t.cap(22.03, *DARK); R = t.R; c = R.mean(0)
                for j in range(4): a, e = R[j], R[(j + 1) % 4]; far = lambda p: abs(p[0]) > 5 and abs(p[1]) > 5; W.merlons(b, a, e, 22.05, 3, gap=.2, h=.84, t=.38, hi=(.16 * far(a), .16 * far(e)))
    CS = ((6.6, A1, 5.98, 6.1, 5.76), (A1 - .1, 20.7, 5.84, 5.96, 5.68))
    for i, (z0, z1, hx, yn, ys) in enumerate(CS):
        X, Y0, Y1 = 2.24, -2.14, 2.44; c = C[i] = b.mass([(-X, -ys), (X, -ys), (X, Y0), (hx, Y0), (hx, Y1), (X, Y1), (X, yn), (-X, yn), (-X, Y1), (-hx, Y1), (-hx, Y0), (-X, Y0)], z1, bottom=z0, name=f'core {i}'); [q.off() for q in c.walls if q.L < 4 or abs(q.xy(q.L / 2) @ q.n) < 4]
        for s in 'NESW': W.course(b, c, W.STEP if i == 0 else 'string', z1 - .14 if i == 0 else A2 - .14, sides=[s])
        if i == 0: [W.course(b, c, 'string', 6.62, sides=[s]) for s in 'EW']
    C[1].cap(20.68, *DARK)
    def on(k, side, z, op, x=None, y=None):
        """Put a window on the stage of a turret (or the core) that has this height."""
        for q in np.atleast_1d(z): m = (T[k, 0 if q < A1 - .3 else 1] if k in 'NESW' else C[0 if q < A1 - .3 else 1]); wl = m[side]; W.fit(wl, op, W.at(wl, x, y), float(q))
    for op, z in ((w['five'], 17.3), (w['t'], 14.32), (w['f'], 11.38), (w['cusp'], 8.12)): on('C', 'N', z, op, x=0)
    for op, z in ((w['v'], 17.3), (w['t'], 14.32), (w['f4'], 11.55), (w['tall'], 7.62)): on('C', 'S', z, op, x=0)
    for s, sx in (('W', -1), ('E', 1)):
        for y in (1.2, -1.75): on('C', s, [17.3, 14.32], w['p'], y=y); on('C', s, 11.62, w['p5'], y=y)
        on('C', s, 7.02, w['stair'], y=-.75); n, q = ('N', 'W') if sx < 0 else ('E', 'S'); on(n, s, 14.32, w['p'], y=4.35); on(q, s, [14.32, 8.5, 2.3], w['p'], y=-4.05)
        x = 4.28 * sx; on(n, 'N', [17.3, 11.38, 8.62], w['p'], x=x); on(q, 'S', [17.3, 11.38], w['p'], x=x); on(q, 'S', 4.95, w['p5'], x=x); on(n, 'N', 5.4, w['one7'], x=3.5 * sx); wl = T[n, 0]['N']; wl.put(W.oak(w=.84, h=2.02, sw=.16, hood=False), W.at(wl, 3.44 * sx), 2.64); wl.steps(W.at(wl, 3.44 * sx), 2.64, .9, landing=.5, mat='bluestone_smooth')
        W.plinth(b, T[q, 0], .45, sides=['S', s], foot=SW + .1)
    # battlements between the turrets
    for a, e, n in (((2.2, 5.96), (-2.2, 5.96), 4), ((-2.2, -5.68), (2.2, -5.68), 4), ((-5.84, 2.4), (-5.84, -2.1), 5), ((5.84, -2.1), (5.84, 2.4), 5)): W.merlons(b, a, e, 20.7, n, gap=.15, h=.52, t=.34)
    # inscription over the porch window, carved apron on the court side
    if lod < 2:
        L = b.sty['trim']; N, S = C[0]['N'], C[0]['S']; F = N.F.at(N.L / 2, 10.36, 0); from kit.parts import glyphs; e = max(.86, glyphs('BAKER TOWER', .17, 'serif', .12)[1] / 2 + .10); g.plate(rect(-e, -.17, e, .17), -.03, .022, L, F=F, bevel=.012, w=.45); b.letters(F.at(0, 0, .022), 'BAKER TOWER', .17, mat=SHADE, raised=.002, font='serif', track=.12)
        F = S.F.at(S.L / 2, 10.95, 0); g.plate(Polygon(rect(-1.45, -.24, 1.45, .24), [rect(-1.36, -.15, 1.36, .15)[::-1]]), -.03, .02, L, F=F, bevel=.008, w=.5); g.plate(rect(-1.37, -.16, 1.37, .16), -.03, -.012, L, F=F, sides=False, bevel=0, w=.6)
        if lod == 0:
            for i in range(9): x = -1.2 + .3 * i; g.plate(foil(x, 0, .115, 4, 45), -.014, .012, L, F=F, bevel=.006, w=.5); g.ball((x, 0, .01), .028, L, F=F, n=6)
    # stone stacks at the inner corners
    for x in (-2.55, 2.45):
        for y0, y1, z in ((-5.3, -3.2, 25.9), (3.7, 5.8, 25.2)):
            m = b.mass(rect(x - .5, y0, x + .5, y1), z - .3, bottom=20.4, name='stack', rough=None); m.is_part = True; cy = (y0 + y1) / 2; F = Frame((x, cy, 0)); L = y1 - y0; cap = ('bluestone_smooth', (1., .95, .82))
            if lod == 2: m.cap(mat=cap); continue
            W.shed4(g, F, 1.0, L, .62, L - .38, z - .3, z, cap)
            for t in (-.55, 0, .55): g.lathe([(.12, z - .02), (.12, z + .1), (.09, z + .1), (.09, z - .05)], 'metal_dark', Frame((x, cy + t, 0)), seg_=10 if lod == 0 else 5)
    # lean-to penthouse with a copper slope, hatch, vents, floodlight, aerial
    g.plate(arr([(-2.0, 0), (2.4, 0), (2.4, .95), (-2.0, 2.3)]), -.2, 2.7, ('metal_panel_grey', (.16, .17, .2)), F=Frame((-.0, 0, 20.72), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), back=True, bevel=.02); g.face([(-2.72, 2.4, 21.64), (-2.72, -2.0, 22.98), (-3.35, -2.0, 20.75), (-3.35, 2.4, 20.75)], 'copper_seamed', w=.5)
    if lod == 0:
        b.plant(3.6, .4, .8, .7, .55, z=20.68, kind='box'); g.box(1.6, 2.1, 2.9, 3.6, 20.7, 21.15, ('metal_panel_light', '#dcdcd6'), bevel=.03)
        for x, y in ((1.2, -3.6), (-1.6, -4.4), (4.6, -1.2), (3.2, 2.0)): g.lathe([(.06, 20.68), (.06, 21.1), (.05, 21.1)], 'lead', Frame((x, y, 0)), seg_=8)
        F = Frame((5.6, 5.7, 23.05)).turn(38); g.box(-.03, .03, -.03, .03, 0, .32, 'iron_black', F=F); g.box(-.24, .24, -.1, .1, .3, .68, ('metal_dark', (1., .95, .8)), F=F.turn(-14, 'x'), bevel=.02); g.tube([(4.9, 5.5, 22.9), (4.9, 5.5, 24.5)], .012, ('aluminium', '#9a9a98')); g.tube([(4.7, 5.5, 24.1), (5.1, 5.5, 24.1)], .006, ('aluminium', '#9a9a98'), n=4)


def shafts(b):
    """Four stepped shafts beside the porches: a pier with niches, then three stages under little gablets. (from z, to z, width, distance from the axis)"""
    g = b.g; T = W.OLD
    for sg, wall, ST in ((1, 6.0, ((None, 6.85, .8, 7.92), (6.8, 14.1, .7, 7.05), (14.1, 19.5, .62, 6.76), (19.5, 23.3, .54, 6.56))), (-1, 5.7, ((None, 5.25, .8, 7.25), (5.2, 14.1, .7, 6.62), (14.1, 19.5, .62, 6.45), (19.5, 23.1, .54, 6.26)))):
        for x in (-2.6, 2.6):
            for i, (z0, z1, w, d1) in enumerate(ST):
                y0, y1 = span(sg, wall, d1); m = b.mass(rect(x - w / 2, y0, x + w / 2, y1), z1, bottom=z0, name=f'shaft {i}', rough=None); m.is_part = True; m['S' if sg > 0 else 'N'].off(); F = Frame((x, 0, z1), (-sg, 0, 0), (0, 0, 1)); d0 = ST[i + 1][3] if i < 3 else wall
                if i: W.gablet(b, F, w, d0, d1, .36); continue
                h = 2.75; g.box(x - w / 2, x + w / 2, y0, y1, z1, z1 + h - .75, T, skip='d', bevel=.014 if b.lod == 0 else 0, w=.5); W.tabernacle(b, F.at(0, 0, d1), w, h - .1); q = min(.8, d1 - (6.38 if sg > 0 else 6.02)); a = w / 2 + .03
                for s in (-1, 1): W.tabernacle(b, Frame((x + s * w / 2, sg * (d1 - q / 2 - .02), z1), (0, s, 0), (0, 0, 1)), q, h - .1)
                g.plate(arr([(d1 + .02, 0), (d0 - .06, 0), (d0 - .06, 1.0), (d1 - .3, .42)]), x - a, x + a, T, F=Frame((0, 0, z1 + h - .77), (0, sg, 0), (0, 0, 1)), back=True, bevel=.012 if b.lod == 0 else 0, w=.6); W.plinth(b, m, (NE if sg > 0 else SW) + .62, sides=['N' if sg > 0 else 'S', 'E', 'W'], foot=(NE if sg > 0 else SW) + .08); W.course(b, m, [(0, 0), (.03, 0), (.05, .03), (.05, .1), (0, .14)], z1 - .13, need=0)


def porches(b):
    """Limestone fronts with a four-centred arch in three orders, sunk spandrels, a pierced battlement and the balcony behind it."""
    g = b.g; T = W.OLD; lod = b.lod; win = 2.66; a = 2.2
    for sg, y, z0, sp, ap, hb in ((1, 7.8, NE, 5.75, 7.0, 7.45), (-1, -6.75, SW, 5.0, 6.4, 6.9)):
        F = Frame((0, y, 0), (-sg, 0, 0), (0, 0, 1)); dep = abs(y) - (5.95 if sg > 0 else 5.66); A = arch(win, sp, 'tudor', ap - sp, [12, 4, 2][lod]); foot = z0 - .3; order = lambda e: np.concatenate([[(win / 2 + e, foot)], offset(A, e, closed=False) if e else A, [(-win / 2 - e, foot)]]); block = Polygon(rect(-a, foot, a, hb))
        if lod: g.plate(block.difference(Polygon(order(0))), -dep, 0, T, F=F, back=True, bevel=0)
        else:
            for e, z1, z2, ch in ((.46, -.3, .0, .03), (.26, -.52, -.16, .05), (0., -dep, -.4, .07)): g.plate(block.difference(Polygon(order(e))), z1, z2, T, F=F, chamfer=(ch, ch * 1.2), w=.42, back=e == 0)
            for e, z, rr in ((.44, -.04, .035), (.245, -.2, .03)):   # rolls on little bases
                g.tube([(p[0], p[1], z) for p in order(e)[1:-1]], rr, T, F=F, n=8, w=.45)
                for s in (-1, 1): x = s * (win / 2 + e); g.tube([(x, z0 + .45, z), (x, sp, z)], rr, T, F=F, n=8, w=.45); g.lathe([(rr * 2, z0), (rr * 2, z0 + .3), (rr * 1.6, z0 + .36), (rr * 1.9, z0 + .4), (rr, z0 + .46)], T, F * Frame((x, 0, z), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=8, w=.55)
            for v in np.arange(z0 + .5, sp, .42): [g.box(s * (win / 2 + .47), s * (a - .01), v - .003, v + .003, -.01, .0015, SHADE, F=F, bevel=0, skip='d') for s in (-1, 1)]     # joints of the jambs
            k, q = offset(A, .47, closed=False), offset(A, 1.2, closed=False)
            for i in range(2, len(A) - 2, 2):    # and of the arch stones
                L = LineString([k[i], q[i]]).intersection(block.buffer(-.02))
                if i != len(A) // 2 and L.length > .1: c = arr(L.coords); d = unit(c[-1] - c[0]); n = arr([-d[1], d[0]]) * .003; g.plate(ccw([c[0] - n, c[-1] - n, c[-1] + n, c[0] + n]), -.01, .0015, SHADE, F=F, bevel=0)
            for s in (-1, 1):   # sunk spandrel with a rose
                tri = Polygon([(s * 2.02, sp + .55), (s * 2.02, hb - .12), (s * .62, hb - .12)]).difference(Polygon(order(.72))).buffer(-.02)
                for R in polys(tri): g.plate(Polygon(offset(R[0], .035), [R[0][::-1]]), -.01, .02, T, F=F, bevel=.008, w=.5); g.plate(R[0], -.01, .003, T, F=F, sides=False, bevel=0, tint=(.8, .8, .8), w=.6)
                c = arr([s * 1.68, hb - .42]); g.lathe([(.17, .0), (.16, .035), (.1, .04), (.09, .06), (.05, .075), (0, .08)], T, F.at(*c, 0), seg_=16); [g.ball((c[0] + .11 * math.cos(t), c[1] + .11 * math.sin(t), .04), .035, T, F=F, n=6) for t in np.arange(5) * TAU / 5]
        W.lay(g, [F.p((-a, 0, 0))[:2], F.p((a, 0, 0))[:2]], [(0, 0), (.03, 0), (.09, .06), (.11, .1), (.11, .15), (0, .22)], hb - .06, mat=T, w=.55); zb = hb + .16; hh = .84; t = .26
        if lod == 2: g.box(-a, a, zb, zb + hh, -t, 0, T, F=F); continue
        P = Polygon(rect(-a, zb, a, zb + .62)); H = []; M = ((.6, 1.08), (1.22, 1.68), (1.82, 2.2))
        for s in (-1, 1):
            for x0, x1 in M: P = P.union(Polygon(rect(min(s * x0, s * x1), zb + .6, max(s * x0, s * x1), zb + hh)))
            for x in (.72, .98, 1.32, 1.58, 1.92): H.append(Polygon(np.concatenate([[(s * x - .075, zb + .14), (s * x + .075, zb + .14)], arch(.15, zb + .38, 'pointed', .14, 4) + [s * x, 0]])))
        P = P.union(Polygon(np.concatenate([[(-.46, zb), (.46, zb)], arch(.92, zb + .86, 'segmental', .17, 6)])))
        g.plate(P.difference(shapely.unary_union(H)) if lod == 0 else P, -t, .0, T, F=F, back=True, chamfer=(.018, .02) if lod == 0 else None, bevel=None if lod == 0 else 0, w=.55)
        if lod == 0:
            up = Frame((0, zb + hh, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
            for s in (-1, 1):
                for x0, x1 in M: g.sweep([(min(s * x0, s * x1), .0), (max(s * x0, s * x1), .0)], [(-t - .03, 0), (.04, 0), (.04, .04), (-t * .5, .11), (-t - .03, .04)], T, F=F * up, w=.65)
            g.plate(arr([(-.25, .82), (-.25, .42), (-.2, .28), (0, .12), (.2, .28), (.25, .42), (.25, .82)]) + [0, zb], .0, .05, T, F=F, chamfer=(.03, .02), w=.5); g.plate(arr([(-.19, .5), (.19, .72), (.19, .78), (-.19, .56)]) + [0, zb], .045, .062, T, F=F, bevel=.004); g.sweep(arch(1.0, zb + .88, 'segmental', .18, 6), [(0, -.05), (0, .05), (.05, .06), (.05, -t), (0, -t)][::-1], T, F=F, w=.65, turn=40)
        y0, y1 = span(sg, abs(y) - .24, 5.6); g.box(-2.25, 2.25, y0, y1, hb - .2, hb + .02, 'lead', skip='d', bevel=0, w=.5)


def passage(b):
    """The way through: stone walls, a ribbed plaster vault, flags, and the flight down to the court."""
    g = b.g; lod = b.lod; T = b.sty['trim']; x0 = 1.75; ce = 6.55; top = 2.52; n = 19; run = .3; rise = (top - SW - .02) / n; ys = -1.0
    for sg in (-1, 1): b.mass(rect(*[f(span(sg, x0, 5.95)) for f in (lambda q: q[0],)], -5.7, span(sg, x0, 5.95)[1], 6.0), 6.65, bottom=-1.2, name='gate pier')
    for s in (-1, 1): b.solid(rect(*[span(s, 1.35, 2.2)[0], 7.5, span(s, 1.35, 2.2)[1], 7.8]), NE, 7); b.solid(rect(*[span(s, 1.35, 2.2)[0], -6.75, span(s, 1.35, 2.2)[1], -6.5]), SW, 6)
    if lod == 2: g.box(-x0, x0, ys, 7.7, NE - .4, top, 'bluestone_paver', skip='d', bevel=0); g.box(-x0, x0, -5.8, 7.6, ce, ce + .05, 'stucco', bevel=0); return
    g.box(-x0 - .02, x0 + .02, ys, 7.86, NE - .5, top, 'bluestone_paver', skip='d', bevel=0, w=.35); b.walk(rect(-x0, ys, x0, 7.9), top); b.steps(Frame((0, ys, top)), 2 * x0 - .1, n, rise, run, mat='bluestone_smooth')
    # vault: four bays of a flat cross vault on ribs
    k = [8, 3][lod]; Y = np.linspace(-5.6, 5.9, 5); sp = 4.75; h = ce - sp; f = lambda t: np.maximum(0, 1 - abs(2 * t - 1) ** 2.1) ** .5; t = np.linspace(0, 1, 2 * k + 1)
    for i in range(4):
        u, v = np.meshgrid(t, t); g.skin(np.stack([-x0 + 2 * x0 * u, Y[i] + (Y[i + 1] - Y[i]) * v, sp + h * np.maximum(f(u), f(v))], 2)[:, ::-1], ('stucco', '#b9ad96'), closed=False, w=.25)
        for q in (t, 1 - t): g.tube([(-x0 + 2 * x0 * a, Y[i] + (Y[i + 1] - Y[i]) * c, sp + h * f(a) - .02) for a, c in zip(t, q)], .06, T, n=6, w=.35)
        if lod == 0: g.lathe([(0, -.12), (.13, -.09), (.16, -.02), (.12, .02)], T, Frame((0, (Y[i] + Y[i + 1]) / 2, ce - .03)), seg_=10, w=.4)
    for y in Y[1:-1]: g.tube([(-x0 + 2 * x0 * a, y, sp + h * f(a) - .02) for a in t], .075, T, n=6, w=.35)
    if lod == 0:
        for sg in (-1, 1):
            Fw = lambda y, z=0., o=0.: Frame((sg * (x0 - o), y, z), (0, sg, 0), (0, 0, 1), (-sg, 0, 0))
            for y in Y[1:-1]: g.plate(arr([(-.1, sp - .5), (.0, sp - .62), (.1, sp - .5), (.15, sp), (-.15, sp)]), -.02, .14, T, F=Fw(y), back=True, bevel=.012, w=.4)
            g.box(sg * (x0 - .05), sg * (x0 + .02), ys, 7.0, top, top + .28, T, bevel=.012, w=.5); g.plate(rect(-.75, -.02, .75, 2.75), .0, .02, T, F=Fw(3.2, top), bevel=.01, w=.4)
            d = W.oak(w=1.02, h=2.2, sw=.2, hood=False); p = b.part(); p.wallmat = b.sty['wall']; d.draw(p, 0); g.merge(p, Fw(3.2, top + .02, .32)); b.railing([(sg * (x0 - .1), ys + .1, top), (sg * (x0 - .1), ys - n * run, top - n * rise)], h=.92, step=0, post=1.4, rails=(), r=.022)
        F = Frame((0, 1.6, ce - .1)); am = ('spandrel_glass', (1., .95, .7)); g.tube([(0, 1.6, ce - .1), (0, 1.6, ce - 1.0)], .012, 'iron_black'); g.lathe([(.07, -1.62), (.15, -1.5), (.19, -1.1), (.08, -1.0)], am, F, seg_=6, smooth=5, bevel=0, w=0); g.lathe([(.2, -1.12), (.21, -1.08), (.09, -.98), (.02, -.92)], 'iron_black', F, seg_=6, bevel=0)
    b.lamp(0, 1.6, ce - 1.4, 1.0)


# ------------------------------------------------------------------ the ranges beside the tower
def slopes(b, m, x0, x1, yn, ys, notch, ov=.22):
    """Gable roof with a level ridge at (YR, ZR) and two different eaves; notch: a rectangle left out of the court slope."""
    f = lambda p0, p1, P: Face(P, p0, p1, ZR - TAN * abs(p0[1] - YR), TAN); a, c = yn + ov, ys - ov; Fn = f((x1, a), (x0, a), Polygon(rect(x0, YR, x1, a))); Fs = f((x0, c), (x1, c), Polygon(rect(x0, c, x1, YR)).difference(Polygon(notch))); Fs.full = Fs.poly
    r = Roof(b, m, [Fn, Fs], ZR - TAN * (a - YR), eave=None, overhang=ov, verge=.05, thick=.055, cap='metal'); r.ring = m.R; r.own = True; r.kid = False; return r


def street(b, w, sg):
    """One range: street side with door, dormer, two-storey bay and the great chimney; court side with gable, flat bay and door; the diagonal wing at its end."""
    ye, yw, y0, xn = 6.6, -2.4, .62, 8.42; far = 'E' if sg > 0 else 'W'
    R = arr([(6.0, y0), (6.0, ye), (XW, ye), (XW, yw), (xn, yw), (xn, y0)]) * [sg, 1]; m = b.mass(R if sg < 0 else R[::-1], ZR - TAN * (ye - YR), name='range'); a, c = span(sg, 5.4, xn); r = slopes(b, m, *span(sg, 6.0, XW), ye, yw, rect(a, yw - 1, c, y0 - .12)); W.eaves(r)
    for q in m.walls:
        if abs(q.n[0]) > .9: q.off()
        elif q.n[1] < 0 and q.L < 4: r.gables.add(q.i)       # wall under the cut slope, over the flat bay
    n = m['N']; s = max((q for q in m.walls if q.n[1] < -.9), key=lambda q: q.L); U = lambda wl, x: W.at(wl, sg * x)
    # street side
    W.fit(n, w['t'], U(n, 10.75), 4.08); n.put(W.oak(w=1.12, h=2.14, sw=.26), U(n, 14.12), 2.62); n.steps(U(n, 14.12), 2.62, 1.7, landing=.5, mat='bluestone_smooth'); W.plinth(b, m, 3.18, sides=[n], foot=NE + .02); W.lantern(b, n.F.at(U(n, 13.05), 4.3)); W.pipe(n, U(n, 9.72), 5.35); W.pipe(n, U(n, 15.12), 5.4)
    x0, x1 = span(sg, 13.95 - 1.06, 13.95 + 1.06); d = b.mass(rect(x0, 2.6, x1, 5.62), 9.42 - 1.06 * TAN, bottom=6.8, name='dormer'); d['S'].off(); d.is_dormer = True; W.gabled(b, d, ['N', 'S'], ridge='y', gutter=False, bed=False, ov=.12, verge=.1); W.fit(d['N'], w['p5'], 1.06, 7.62)
    x0, x1 = span(sg, 16.6 - 1.27, 16.6 + 1.27); bay = b.mass(rect(x0, 2.5, x1, 6.74), 9.62 - 1.27 * TAN, name='street bay'); bay['S'].off(); W.gabled(b, bay, ['N', 'S'], ridge='y', gutter=False, bed=False); q = bay['N']; W.fit(q, w['p'], 1.27, 4.12); W.fit(q, w['p5'], 1.27, 7.1); W.fit(q, w['base'], 1.27, 2.7); W.plinth(b, bay, 3.62, sides=['N'], foot=NE + .02)
    # court side
    W.fit(s, w['p5'], U(s, 11.75), 2.95); s.put(W.oak(w=1.02, h=2.1, sw=.22), U(s, 11.75), -.5); s.steps(U(s, 11.75), -.5, 1.5, landing=.4, mat='bluestone_smooth'); W.pipe(s, U(s, 10.98), 5.3); W.lantern(b, s.F.at(U(s, 12.55), 1.5), .36); W.plinth(b, m, .3, sides=[s], foot=SW + .1)
    x0, x1 = span(sg, 8.4, 10.8); gb = b.mass(rect(x0, yw - .02, x1, 2.0), 9.5 - 1.2 * TAN, name='court gable'); W.gabled(b, gb, ['N', 'S'], ridge='y', gutter=False, bed=False); W.fit(gb['S'], w['t5'], 1.2, 6.98); W.plinth(b, gb, .3, sides=['S'], foot=SW + .1)
    x0, x1 = span(sg, 5.9, 8.38); fl = b.mass(rect(x0, yw - .01, x1, .8), 6.62, name='court flat'); fl.roof('flat', parapet=.12, mat='lead', cope_h=.08, cope_out=.06, t=.24, cope=W.OLD); q = fl['S']; W.fit(q, w['t'], U(q, 7.25), [4.02, 1.2]); fl.hide('N', 'E', 'W'); W.plinth(b, fl, .3, sides=['S'], foot=SW + .1); W.vent(b, r, 'N', U(n, 7.6), 3.2)
    if sg > 0: r.skylight('S', U(s, 12.3), 2.6, .7, 1.0)
    # diagonal wing to the north (or east), with the great chimney on its street side
    o = arr([sg * XW, YR]); a = arr([sg * S2, S2]); nn = arr([a[1], -a[0]]); h = 2.7; L = 6.66; d = b.mass([o - nn * h - a * 1.2, o + nn * h - a * 1.2, o + nn * h + a * L, o - nn * h + a * L], ZR - h * TAN, name='diagonal'); i0 = min(range(4), key=lambda i: d.walls[i].n @ a); W.gabled(b, d, [i0, (i0 + 2) % 4]); d.walls[i0].off(); end = d.walls[(i0 + 2) % 4]; side = max((d.walls[(i0 + 1) % 4], d.walls[(i0 + 3) % 4]), key=lambda q: q.n[1]); back = min((d.walls[(i0 + 1) % 4], d.walls[(i0 + 3) % 4]), key=lambda q: q.n[1])
    W.fit(end, w['t'], end.L / 2, [7.4, 4.3])
    if sg > 0: end.put(w['slit'], end.L / 2, 9.75)
    else: end.put(louvre(.95, .62, step=.09, recess=.1, surround='stone', sw=.1, frame=('metal_dark', (1., 1., 1.)), sill=None), end.L / 2, 9.42)
    zg = min(b.ground(*end.xy(u, .4)) for u in (0, end.L)); W.plinth(b, d, 3.18, sides=[end, side], foot=max(zg, 1.4) + .05); W.pipe(back, back.L - .55 if back.p0 @ a < back.p1 @ a else .55, 7.6)
    out = side.n; c = o + out * h + a * 4.55; T = W.OLD; g = b.g; R = lambda l, i, q: [c - a * l / 2 - out * i, c + a * l / 2 - out * i, c + a * l / 2 + out * q, c - a * l / 2 + out * q]; m = b.mass(R(2.2, .3, .78), 4.7, name='stack base'); m.is_part = True; W.plinth(b, m, 3.18, foot=NE - .1)
    if b.lod < 2: g.plate(arr([(.3, 0), (.84, 0), (.84, .05), (.55, .36), (.3, .36)]), -1.13, 1.13, T, F=Frame((*c, 4.7), (*out, 0), (0, 0, 1)), back=True, bevel=.012 if b.lod == 0 else 0, w=.6)
    W.stack(b, *(c + out * .18), 1.62, .82, 9.0, 13.2, 3, turn=math.degrees(math.atan2(a[1], a[0])), foot=(4.6, 1.78, 1.02))
    # little gabled bay behind it, looking away from the street
    x0, x1 = span(sg, 18, XW + 4.72); kb = b.mass(rect(x0, .05, x1, 2.7), 9.28 - 1.325 * TAN, name='knuckle'); W.gabled(b, kb, ['E', 'W'], ridge='x', gutter=False, bed=False); W.fit(kb[far], w['p5'], 1.32, 7.05); W.fit(kb[far], w['p'], 1.32, [4.05, .95] + ([-2.35] if sg < 0 else []))


# ------------------------------------------------------------------ the wings towards the court
def roof_vent(b, r, side, u, z):
    """Little slated gable of a roof vent, dark louvres inside."""
    f = r.face(side); d = unit(f.p1 - f.p0); inn = arr([-d[1], d[0]]); hw = .82; p = f.p0 + d * u + inn * (z - f.z0) / f.tan; m = b.mass(arr([p - d * hw, p + d * hw, p + d * hw + inn * 1.7, p - d * hw + inn * 1.7]), z + .42, bottom=z - .3, name='roof vent', wall=b.sty['roof'], rough=False); m.is_dormer = True; m.walls[2].off(); m.walls[0].put(louvre(1.2, .62, step=.1, recess=.12, sill=None, frame=('metal_dark', (.7, .7, .7))), hw, z - .12); W.gabled(b, m, [0, 2], gutter=False, bed=False, ov=.16, verge=.2, pitch=42)


def wing_nw(b, w):
    """Three storeys over the lower ground in the west; ridge level with the ranges."""
    x0, x1, ys = -XW - 4.7, -XW + 4.7, -13.05; m = b.mass(rect(x0, ys, x1, YR), ZR - 4.7 * TAN, name='NW wing'); r = W.gabled(b, m, ['N', 'S'], ridge='y'); m['N'].off(); q = m['W']; u = lambda d: d - .3      # d: metres from the corner of the diagonal wing, as measured
    W.fit(q, w['p5'], [u(3.15), u(6.3), u(10.85)], 4.05); W.fit(q, w['f'], [u(4.85), u(12.4)], .92); W.fit(q, w['p'], u(8.6), .92); W.fit(q, w['over'], [u(4.95), u(12.35)], -2.45); W.fit(q, w['door2'], u(8.7), -.98); q.put(W.oak(w=1.1, h=2.12, sw=.2, hood=False), u(8.7), -3.3); q.steps(u(8.7), -3.3, 1.6, landing=.3, mat='bluestone_smooth'); W.pipe(q, u(2.55), 4.9); W.pipe(q, u(14.45), 4.9); W.lantern(b, q.F.at(u(7.5), -1.3), .36); W.plinth(b, m, -2.62, sides=['W', 'S'], foot=-3.3)
    cy = YR - u(8.4); sgb = b.mass(rect(x0 - .01, cy - 1.22, -19, cy + 1.22), 7.4 - 1.22 * TAN, name='stair gable'); W.gabled(b, sgb, ['E', 'W'], ridge='x', gutter=False, bed=False); W.fit(sgb['W'], w['st1'], 1.24, 3.55)
    for d in (5.65, 13.1): roof_vent(b, r, 'W', u(d) + .22, 7.35)
    s = m['S']; W.fit(s, w['t5'], 4.45, 7.05); W.fit(s, w['p5'], 2.05, 4.15); W.fit(s, w['one5'], 5.18, [4.12, 1.25]); W.fit(s, w['over'], [1.98, 6.85], -2.45); s.put(w['slit'], 4.55, 9.5); W.pipe(s, 9.1, 4.6)
    e = m['E']; W.fit(e, w['t'], W.at(e, y=-9.9), [3.95, 1.05]); W.fit(e, w['p'], W.at(e, y=-6.4), [3.95, 1.05]); W.fit(e, w['p'], W.at(e, y=-11.9), 3.95); W.plinth(b, m, .3, sides=['E'], foot=SW + .05); W.pipe(e, W.at(e, y=-5.2), 4.9)
    W.stack(b, -15.4, -.15, 1.9, .76, 11.25, 13.45, 4, foot=(7.5, 2.06, .92)); W.stack(b, -15.4, ys + .52, 1.9, .78, 9.95, 13.45, 4, foot=(6.0, 2.06, .94))


def wing_se(b, w):
    """The high wing beside Founders Hall."""
    x0, x1, ys, yn = XW - 4.7, XW + 4.7, -13.05, .1; m = b.mass(rect(x0, ys, x1, yn), 14.52 - 4.7 * TAN, name='SE wing'); r = W.gabled(b, m, ['N', 'S'], ridge='y'); s = m['S']; W.fit(s, w['t5'], 4.95, 10.2); W.fit(s, w['one5'], 4.1, [7.35, 4.4, 1.5]); W.fit(s, w['p5'], 7.25, [7.35, 4.4, 1.5]); s.put(w['slit'], 4.7, 12.72); m['N'].put(w['slit'], 4.7, 12.4); W.pipe(s, .3, 8.2)
    q = m['W']; u = lambda d: d + .6      # d: metres from the range
    W.fit(q, w['p5'], [u(9.1), u(11.2)], 7.02); W.fit(q, w['t'], u(9.3), [5.05, 2.15]); W.fit(q, w['one5'], u(6.65), [6.5, 3.85]); q.put(W.oak(w=1.1, h=2.3, sw=.2, hood=False), u(6.65), -.5); q.steps(u(6.65), -.5, 1.7, landing=.4, mat='bluestone_smooth'); W.pipe(q, u(12.2), 8.2); W.lantern(b, q.F.at(u(7.85), 2.0), .36); W.plinth(b, m, .3, sides=['W', 'S'], foot=SW + .05)
    cg = b.mass(rect(x0 - .01, -5.5, 16, -3.1), 12.0 - 1.2 * TAN, name='court gable SE'); W.gabled(b, cg, ['E', 'W'], ridge='x', gutter=False, bed=False); W.fit(cg['W'], w['t'], 1.2, [8.0, 5.05, 2.15]); W.fit(cg['W'], w['p4'], 1.2, 10.1)
    # south-east side, left to right in the photograph of 2023
    q = m['E']; W.fit(q, w['p5'], [2.6, 7.35, 11.2], 7.02); W.fit(q, w['f'], [1.75, 7.6], 4.4); W.fit(q, w['p'], 4.95, [4.4, 1.5]); W.fit(q, w['f'], 1.75, 1.5); W.fit(q, w['p'], 7.6, 1.5); W.fit(q, w['p'], 11.2, [4.4, 1.5]); W.pipe(q, .3, 8.2); W.pipe(q, 12.7, 8.2); W.plinth(b, m, .95, sides=['E'], foot=None)
    eg = b.mass(rect(18.5, ys + 4.95 - 1.15, x1 + .01, ys + 4.95 + 1.15), 10.35 - 1.15 * TAN, name='stair gable SE'); W.gabled(b, eg, ['E', 'W'], ridge='x', gutter=False, bed=False); W.fit(eg['E'], w['st1'], 1.15, 6.95); eg['E'].put(w['slit'], 1.15, 9.3)
    for v in (2.77, 9.6): W.shed(b, r, 'E', v, 10.2, n=2, rows=5)
    roof_vent(b, r, 'W', u(8.7) + .22, 10.4); k = b.mass(rect(x0 + .1, -.3, x1 - .02, YR), ZR - 4.63 * TAN, name='SE knuckle'); W.gabled(b, k, ['N', 'S'], ridge='y', ov=.2); k.hide('N', 'S')
    W.stack(b, 15.45, -.25, 1.9, .78, 14.0, 16.45, 4, foot=(9.5, 2.06, .94)); W.stack(b, 15.15, ys + .52, 1.9, .78, 13.2, 16.45, 4, foot=(8.6, 2.06, .94))


# ------------------------------------------------------------------ the two gabled wings that flank the forecourt
def front(b, w, sg):
    g = b.g; lod = b.lod; cx, hw, yf, T = sg * 6.42, 2.69, 13.72, W.OLD; xi, xo = cx - sg * hw, cx + sg * hw; o, i = ('E', 'W') if sg > 0 else ('W', 'E')
    m = b.mass(rect(cx - hw, 5.4, cx + hw, yf), 10.4 - hw * TAN, name='front wing'); m['S'].off(); W.gabled(b, m, ['N', 'S'], ridge='y', coped=True, ov=.2, bed=False, cope=T); n = m['N']; W.fit(n, w['v'], hw, 6.78); W.fit(n, w['lab_ac' if sg > 0 else 'lab'], hw, 3.9); n.put(w['slit'], hw, 9.12)
    out, inn = m[o], m[i]; W.fit(out, w['t'], W.at(out, y=10.6), 4.75); W.fit(inn, w['p'], W.at(inn, y=12.3), 4.2); W.plinth(b, m, 3.2, foot=NE - .06); W.pipe(out, W.at(out, y=12.5), 6.7)
    for s in (-1, 1):     # corner buttresses with gabled niches
        x = cx + s * (hw - .28); y0, y1 = yf - .5, yf + .2; p = b.mass(rect(x - .4, y0, x + .4, y1), 7.42, name='corner pier', rough=None); p.is_part = True; W.plinth(b, p, 3.2, foot=NE - .06); W.course(b, p, [(0, 0), (.03, 0), (.05, .03), (.05, .1), (0, .14)], 7.29, need=0); g.box(x - .4, x + .4, y0, y1, 7.42, 8.52, T, skip='d', bevel=.012 if lod == 0 else 0, w=.5)
        W.tabernacle(b, Frame((x, y1, 7.42), (-1, 0, 0), (0, 0, 1)), .76, 1.62); W.tabernacle(b, Frame((x + s * .4, yf - .16, 7.42), (0, s, 0), (0, 0, 1)), .66, 1.62); g.plate(arr([(.22, 0), (-.52, 0), (-.52, .62), (-.05, .4)]), x - .42, x + .42, T, F=Frame((0, yf, 8.5), (0, 1, 0), (0, 0, 1)), back=True, bevel=.012 if lod == 0 else 0, w=.6)
    W.stack(b, sg * 4.22, 10.8, 1.35, .74, 7.2, 12.1, 2, turn=90)
    x0, x1 = sorted((xo + sg * .01, xo - sg * 2.6)); gb = b.mass(rect(x0, 6.3, x1, 8.2), 9.6 - .95 * TAN, name='gablet'); W.gabled(b, gb, ['E', 'W'], ridge='x', gutter=False, bed=False, ov=.12); W.fit(gb[o], w['one5'], .95, 7.35)
    if sg > 0 and lod == 0:
        F = Frame((cx, yf, 0), (-1, 0, 0), (0, 0, 1)); mt = ('aluminium', '#d9d8d2')
        for t, x, z, h in (('BAKER HALLS', -.28, 6.08, .16), ('RESIDENCE', .22, 5.82, .14), ('356', .0, 5.52, .19)): b.letters(F.at(x, z, .012), t, h, mat=mt, raised=.018, font='sans', track=.14)
