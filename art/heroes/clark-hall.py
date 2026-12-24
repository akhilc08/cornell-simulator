"""Clark Hall of Science, 1965, Warner Burns Toan Lunde. A concrete-framed tower on a long glazed podium.

Measured from lidar and one very good photograph (kit_ext/sciences_photo.py). x east, y north, z above 260.36.
  Tower         x -15.6 to 17.15, y -15.95 to 17.0. Eight bays of 3.99 on each side: concrete posts .95 wide standing .5 proud, corner posts 1.35.
                Three window floors, sills 14.85 + 3.433 k, three small windows a bay (.76, 1.08, .76); between them brown pebble panels with keyed joints.
                Open slot under the lowest panels (10.7 to 12.4), open gallery at the top (25.15 to 27.8) with sloping soffit and deep fins, edge beam to 28.5.
                South side: bay 4 from the east blank, bay 5 a metal duct shaft with louvres, bay 6 blank. West side stands inside the glass atrium of Physical Sciences.
                Roof: screen to 32.05 round a well, two solid wings to 31.95.
  Podium        x -15.6 to 19.4, y -49.7 to 50.9. Upper floor hangs out 2 m: pebble fascia, panes about 2 m wide between dark mullions, fascia with sloping sill. CLARK HALL OF SCIENCE on the east.
                Roof 10.7: two penthouses, white ducts, a field of 24 pyramid roof lights. Wing to Rockefeller at the south-west, same height.
Guessed: north side of the tower (taken as the south without its shaft), ground floor behind the piers, north, south and west podium fronts (as the east), door positions."""
from kit import *
from kit_ext import sciences as sc
from kit.openings import tone
from shapely.geometry import Polygon

INFO = dict(slug='clark-hall', rotation=2.2, name='Clark Hall', osm=[14955736], year=1965, old=False, corner='se', eye='30,-34,8,6,12,66', sun=[150, 36])
AGG, CONC, FASC = ('roof_gravel', (.96, .77, .53)), ('concrete_precast', (1., .95, .84)), ('concrete_precast', (.90, .81, .66))
DK, GL, ROOF = ('metal_dark', (.8, .78, .76)), ('metal_dark', (.62, .6, .6)), ('roof_membrane', (.12, .13, .15))
XW, XE, YS, YN = -15.6, 17.15, -15.95, 17.0; P, HALF = 3.99, .475; SILLS = [14.85 + 3.433 * k for k in range(3)]; PAR, SLOT, BEAM, TOP = 25.15, 12.4, 27.78, 28.5; IN = .5


def build(b):
    b.style(wall=AGG, trim=CONC, roof=ROOF, frame=DK, metal='aluminium', door=DK); lod = b.lod; tower(b, lod); crown(b, lod); podium(b, lod)


# ------------------------------------------------------------------ tower
def posts(side):
    """Post centres along a face in local coordinates, with the face's own frame ends."""
    return {'E': [YS + .52 + P * k for k in range(9)], 'S': [XE - .52 - P * k for k in range(9)][::-1], 'N': [XE - .52 - P * k for k in range(9)][::-1]}[side]


def tower(b, lod):
    g = b.g; t = b.mass(rect(XW, YS + IN, XE - IN, YN - IN), top=PAR, bottom=SLOT, name='tower'); t['W'].off(); one, two = [fixed(w, .93, recess=.16, sill=None, frame=DK, fw=.045) for w in (.76, 1.08)]
    faces = dict(E=(t['E'], lambda y: y - (YS + IN)), S=(t['S'], lambda x: x - XW), N=(t['N'], lambda x: XE - IN - x)); outer = dict(E=Frame.wall((XE, YS), (XE, YN)), S=Frame.wall((XW, YS), (XE, YS)), N=Frame.wall((XE, YN), (XW, YN))); U = dict(E=lambda y: y - YS, S=lambda x: x - XW, N=lambda x: XE - x)
    for k, (w, f) in faces.items():
        c = posts(k); F = outer[k]; wd = P - 2 * HALF
        for i in range(8):
            a, e = c[i], c[i + 1]; mid = f((a + e) / 2); blank = k == 'S' and i in (2, 3, 4); shaft = k == 'S' and i == 3
            if k == 'S' and c[i] < XW + 1: mid, blank = f((XW + e - HALF) / 2 + .1), True
            if not blank:
                for z in SILLS: w.put(one, [mid - .92, mid + .92], z); w.put(two, mid, z)
            if lod == 0:
                q = b.cached(('panel', blank), lambda p, bl=blank: panel(p, wd - .02, 2.45, bl))
                for z in (SLOT, *[s + .93 for s in SILLS]): g.merge(q, w.F.at(mid, z + .02, 0))
                if blank and not shaft: [g.merge(b.cached(('panelb',), lambda p: panel(p, wd - .02, .9, None)), w.F.at(mid, z + .02, 0)) for z in SILLS]
            if shaft and lod < 2: shaft_(b, F, U[k]((a + e) / 2), wd, lod)
        for i, x in enumerate(c):
            corner = (i in (0, 8)) and not (k in 'SN' and i == 0); u = U[k](x)
            if corner: continue
            post(b, F, u, HALF, lod)
    for sx, sy in ((1, -1), (1, 1)):   # corner posts, L in plan with a groove on each face
        x, y = XE, YS if sy < 0 else YN; s = 1.35; R = rect(x - s, min(y, y - sy * s), x, max(y, y - sy * s))
        if lod: g.prism(R, 10.6, BEAM + .05, CONC, top=False); continue
        for q in (rect(x - s, *sorted((y, y - sy * .5)), x - s / 2 - .02, sorted((y, y - sy * .5))[1]) if 0 else None,): pass
        g.prism(offset(ccw(R), -.045), 10.6, BEAM + .05, CONC, top=False, corner=.0, w=.45)
        for j in range(2):
            y0, y1 = sorted((y, y - sy * .4)); g.prism(rect(x - s + j * (s / 2 + .02), y0, x - s + j * (s / 2 + .02) + s / 2 - .02, y1), 10.6, BEAM + .05, CONC, top=False, corner=.03, w=.4)
            a = y - sy * (.0 if j == 0 else s / 2 + .02); e = a - sy * (s / 2 - .02); y0, y1 = sorted((a, e)); g.prism(rect(x - .4, y0, x, y1), 10.6, BEAM + .05, CONC, top=False, corner=.03, w=.4)
    # soffit under the panels, glass behind the slot
    g.face([(XW, YS + IN, SLOT), (XE - IN, YS + IN, SLOT), (XE - IN, YN - IN, SLOT), (XW, YN - IN, SLOT)], CONC, n=(0, 0, -1)); s = b.mass(rect(XW, YS + 2.3, XE - 2.3, YN - 2.3), top=SLOT + .05, bottom=10.4, wall=('concrete_precast', (.55, .52, .47)), name='slot'); s['W'].off()
    for k in 'ESN': w = s[k]; n = 8; w.put(sc.Grid(list(np.linspace(0, w.L - .3, 2 * n + 1)), [0, 1.45], mull=.06, mat=GL, recess=.05, lit=.4), w.L / 2, 10.85)


def post(b, F, u, h, lod, z0=10.6):
    g = b.g; z1 = BEAM + .05
    if lod: g.box(u - h, u + h, z0, z1, -IN - .05, 0, CONC, F=F, skip='dub')
    else:
        q = b.cached(('post', h), lambda p: (p.plate(rect(-h, z0, h, z1), -IN - .05, -.05, CONC, bevel=.01, w=.42), p.plate(rect(-h, z0, -.03, z1), -.06, 0, CONC, bevel=.012, w=.38), p.plate(rect(.03, z0, h - .16, z1), -.06, 0, CONC, bevel=.012, w=.38), p.plate(rect(h - .13, z0, h, z1), -.06, -.02, CONC, bevel=.01, w=.38))); g.merge(q, F.at(u, 0, 0))
    a = arr([(-.05, PAR - .1), (-2.55, PAR - .1), (-2.55, 26.7), (-.05, BEAM)]); S = Frame(F.p((u, 0, 0)), F.A[2], F.A[1]); g.plate(ccw(a), -.24, .24, CONC, F=S, back=True, bevel=.015)   # deep fin across the gallery
    if lod < 2: g.plate(ccw([(-IN, z0), (-2.4, z0), (-2.4, SLOT), (-IN, SLOT)]), -.24, .24, CONC, F=S, back=True, bevel=.012)


def panel(p, w, h, blank):
    """Pebble-faced panels of one storey: joint at 57 % of the height, a joint in the middle, short keys, and slim edge strips."""
    a = w / 2; j = .028; G = [];
    if blank is None: q = poly(rect(-a, 0, a, h)); G = [rect(-j / 2, -.1, j / 2, h + .1)]
    else:
        y = h * .57; G = [rect(-a - .1, y - j / 2, a + .1, y + j / 2), rect(-j / 2, y, j / 2, h + .1), rect(-j / 2, -.1, j / 2, y * .68)]; G += [rect(s * .52 - .035, y - .24, s * .52 + .035, y) for s in (-1, 1)] + [rect(s * (a - .2) - .012, .12, s * (a - .2) + .012, y - .15) for s in (-1, 1)] + [rect(s * (a - .2) - .012, y + .1, s * (a - .2) + .012, h - .15) for s in (-1, 1)]; q = poly(rect(-a, 0, a, h))
    q = q.difference(shapely.unary_union([poly(r) for r in G])); p.plate(q, 0, .055, AGG, bevel=.008, tint=tone(p, .04)); p.plate(rect(-a, 0, a, h), 0, .004, AGG, sides=False, bevel=0, tint=arr([.35] * 3))


def shaft_(b, F, u, w, lod):
    g = b.g; M = ('metal_panel_light', '#b9b7bb'); g.box(u - w / 2, u + w / 2, 10.6, 25.4, -.6, .75, M if lod else ('metal_dark', (1, 1, 1)), F=F, skip='db')
    if lod: g.box(u - w / 2, u + w / 2, 25.4, 27.6, -.6, .75, ('metal_dark', (1, 1, 1)), F=F, skip='b'); return
    for i in range(4): a = u - w / 2 + i * w / 4; [g.plate(rect(a + .006, z0, a + w / 4 - .006, z1), .74, .775, M, F=F, bevel=.004, tint=tone(g, .03)) for z0, z1 in ((10.7, 14.6), (14.62, 18.6), (18.62, 22.3), (22.32, 25.4))]
    for s in (-1, 1): G = F * Frame((u + s * w / 2, 0, 0), (0, 0, -s), (0, 1, 0)); [g.plate(rect(-.74 if s > 0 else -.6, z0, .6 if s > 0 else .74, z1), 0, .03, M, F=G, bevel=.004) for z0, z1 in ((10.7, 14.6), (14.62, 18.6), (18.62, 22.3), (22.32, 25.4))]
    g.box(u - w / 2 + .1, u + w / 2 - .1, 25.4, 27.5, -.5, .6, 'metal_dark', F=F, skip='b'); g.box(u - w / 2, u + w / 2, 27.4, 27.6, -.6, .8, M, F=F)
    for k in range(9): g.box(u - w / 2, u + w / 2, -.012, .012, -.1, .1, M, F=F.at(0, 25.55 + k * .22, .68).turn(-35, 'x'), bevel=0)
    for s in (-1, 0, 1): g.box(u + s * (w / 2 - .04) - .04, u + s * (w / 2 - .04) + .04, 25.4, 27.5, .55, .78, M, F=F, skip='ud')


def crown(b, lod):
    g = b.g; i = 2.55; R = rect(XW, YS, XE, YN); D = ('concrete_precast', (.60, .57, .51)); k = b.mass(rect(XW, YS + i, XE - i, YN - i), top=26.85, bottom=PAR - .2, wall=D, name='gallery'); k['W'].off(); fl = PAR - .75
    g.prism(rect(XW, YS + IN, XE - IN, YN - IN), fl - .1, fl, D); g.sweep([(XE - IN, YS + IN), (XE - IN, YN - IN)], [(-.25, 0), (-.25, -.75)], AGG, z=PAR, caps=False)
    for P2 in ([(XW, YS + IN), (XE - IN, YS + IN)], [(XE - IN, YS + IN), (XE - IN, YN - IN)], [(XE - IN, YN - IN), (XW, YN - IN)]): g.sweep(P2, [(0, 0), (.06, 0), (.06, .05), (-.3, .05), (-.3, -.75)], CONC, z=PAR)
    # sloping soffit
    A = [(XE - .1, YS + .1), (XE - .1, YN - .1), (XW, YN - .1), (XW, YS + .1)]; B = [(XE - i, YS + i), (XE - i, YN - i), (XW, YN - i), (XW, YS + i)]
    for a, e in ((0, 1), (1, 2), (3, 0)): g.face([(*A[a], BEAM), (*A[e], BEAM), (*B[e], 26.75), (*B[a], 26.75)], D, n=(0, 0, -1), w=.35)
    g.prism(R, BEAM, TOP, CONC, bottom=False, top=False, corner=.02, w=.62); g.sweep([(XW, YS), (XE, YS), (XE, YN), (XW, YN)], [(0, 0), (.035, 0), (.035, .07), (-.4, .07), (-.4, -.1)], ('aluminium', '#8f8f8c'), z=TOP - .04); g.prism(rect(XW, YS + .3, XE - .3, YN - .3), 28.3, 28.4, ('roof_membrane', '#b9b2a2'))
    if lod == 0:   # joints of the edge beam under every post
        for F, L, c in ((Frame.wall((XE, YS), (XE, YN)), YN - YS, [y - YS for y in posts('E')]), (Frame.wall((XW, YS), (XE, YS)), XE - XW, [x - XW for x in posts('S')])): [g.box(u - .008, u + .008, BEAM, TOP - .05, -.01, .004, ('metal_dark', (1, 1, 1)), F=F, bevel=0, skip='bud') for u in c]
    s = b.mass(rect(-7.6, -7.6, 9.05, 8.65), top=32.05, bottom=28.2, wall=('concrete_precast', (.86, .83, .76)), name='screen'); s.roof('flat', parapet=2.3, mat=('roof_membrane', '#b9b2a2'), t=.3, cope=('aluminium', '#a9a9a6'), inner=('concrete_precast', (.86, .83, .76)))
    for y0, y1 in ((8.65, 14.4), (-13.35, -7.6)): q = b.mass(rect(-4.6, y0, 5.9, y1), top=31.95, bottom=28.2, wall=('concrete_precast', (.86, .83, .76)), name='wing'); q[('S' if y0 > 0 else 'N')].off(); q.roof('flat', parapet=.12, mat=('roof_membrane', '#b9b2a2'), t=.2, cope=('aluminium', '#a9a9a6')); q['E'].put(louvre(2.6, 1.8, frame=('metal_dark', (1, 1, 1))), q['E'].L / 2, 29.4)
    for x, y, r, h in ((-2.5, -14.55, .34, 5.4), (-3.55, -14.3, .34, 4.7), (6.3, -14.6, .16, 4.2)): sc.stack(b, x, y, 28.35, r, h)
    if lod < 2:
        for x, y, h in ((-3, 4, 5.2), (-1.5, 1.2, 4.6), (1.2, 2.4, 5.6), (-2.2, -2.2, 4.8), (3.4, -.8, 5.0), (8.6, -3, 6), (7.9, 7.6, 5.5)): g.tube([(x, y, 29.7), (x, y, 29.7 + h)], .025, sc.STEEL, n=5)
        [g.box(x0, x1, y0, y1, 29.7, 29.7 + h, sc.STEEL, skip='d') for x0, x1, y0, y1, h in ((-4.5, -.5, -1.5, 3.8, 1.1), (.5, 3.8, -3.5, .8, .9), (4.6, 7, 2.5, 5.2, 1.4))]; b.railing([(-6.5, -15.5, 28.4), (3.5, -15.5, 28.4)], h=1.0, step=0, rails=(.5,), post=1.5, mat=sc.STEEL)


# ------------------------------------------------------------------ podium
def podium(b, lod):
    g = b.g; X1, Y0, Y1 = 19.35, -49.7, 50.9; ring = [(X1, Y0), (X1, Y1), (-17.6, Y1), (-17.6, 46.9), (XW, 46.9), (XW, -28.4), (-27.6, -28.4), (-27.6, -32.6), (-36.0, -32.6), (-36.0, -45.7), (-17.3, -45.7), (-17.3, Y0)]; Z0, Z1, S0, G1 = 5.75, 10.6, 6.98, 9.62
    m = b.mass(ring, top=Z1, bottom=Z0, wall=FASC, name='podium'); inner = {5, 6, 8}; fr = dict(mull=.09, hmull=.07, cap=.05, mat=GL, recess=.1, lit=.6)
    for i, w in enumerate(m.walls):
        if i in inner: w.off(); continue
        if w.L < 3: continue
        n = max(1, int(round(w.L / 2.03))); w.put(sc.Grid(list(np.linspace(0, w.L - .24, n + 1)), [0, .66, G1 - S0], rows=[(0, 2)], per=2, **fr), w.L / 2, S0)
    out = [w for i, w in enumerate(m.walls) if i not in inner]; up = arr([(0, G1), (.10, G1), (.13, G1 + .03), (.13, Z1 - .02), (.10, Z1), (0, Z1)]); lo = arr([(0, Z0), (.13, Z0), (.15, Z0 + .03), (.15, S0 - .38), (.12, S0 - .34), (-.02, S0 - .01)]); m.band(up, 0, mat=FASC, sides=out, over=True); m.band(lo, 0, mat=FASC, sides=out, over=True)
    if lod == 0:
        for w in out:
            for u in np.arange(4.06, w.L - 1, 4.06): [g.box(u - .008, u + .008, a, c, .10, .154, ('metal_dark', (1, .95, .9)), F=w.F, bevel=0, skip='bud') for a, c in ((G1 + .02, Z1), (Z0 + .02, S0 - .37))]
    g.face([(*p, Z0) for p in m.R], ('stucco', '#a9a292'), n=(0, 0, -1)); m.roof('flat', parapet=.02, mat=ROOF); g.sweep(m.R, [(.13, 0), (.16, 0), (.16, .1), (-.35, .12), (-.35, 0)], ('aluminium', '#6f6f70'), z=Z1 - .02, closed=True) if lod < 2 else None
    # ground floor: glass between piers, 2 m back
    r = b.mass([(17.3, Y0 + 2), (17.3, Y1 - 2), (XW, Y1 - 2), (XW, -30), (-26.5, -30), (-26.5, -33.6), (-35.9, -33.6), (-35.9, -43.8), (XW, -43.8), (XW, Y0 + 2)], top=Z0 + .02, wall=('concrete_precast', (.62, .57, .48)), name='ground'); r[1].off() if 0 else None; e = r['E']; ys = [YS + .52 + P * k for k in range(-8, 17)]; zf = lambda y: b.ground(18.3, y)
    for y0, y1 in zip(ys[:-1], ys[1:]):
        c = (y0 + y1) / 2; z = max(zf(y0), zf(y1), zf(c)) + .06; brick = int(round((c - ys[0]) / P)) % 4 == 3
        if brick: continue
        ent = -22 < c < -15; e.put(sc.Grid([0, .88, 1.76, 2.64, 3.5], [0, 2.1, Z0 - .12 - z] if Z0 - .12 - z > 2.3 else [0, Z0 - .12 - z], mull=.07, mat=GL, recess=.12, lit=.7), c - e.p0[1], z)
    for y in ys:
        if Y0 + .6 < y < Y1 - .6: g.box(17.0, 18.05, y - .29, y + .29, zf(y) - .4, Z0 + .01, FASC, bevel=.02, skip='du')
    for k in 'NS': w = r[k]; n = int(w.L / P); w.put(sc.Grid([0, .88, 1.76, 2.64, 3.5], [0, 1.9], mull=.07, mat=GL, recess=.12, lit=.6), w.bays(n)[1:-1:1], max(b.ground(*w.xy(u, 1)) for u in (2, w.L / 2, w.L - 2)) + .4)
    b.letters(m['E'].F.at(-18.9 - Y0, 6.2, .15), 'CLARK HALL OF SCIENCE', h=.27, mat=('aluminium', '#c9c4b4'), raised=.03, font='sans', track=.05)
    # what stands on the roof
    W = ('metal_panel_light', '#d3d6d8'); z = 10.7
    for x0, x1, y0, y1 in ((-7.4, 8.85, 31.6, 40.7), (-7.35, 8.95, -39.5, -30.7)): q = b.mass(rect(x0, y0, x1, y1), top=13.6, bottom=10.4, wall=('concrete_precast', (.8, .78, .74)), name='box'); q.roof('flat', parapet=.1, mat=ROOF, t=.2, cope=('aluminium', '#a9a9a6')); q['E'].put(louvre(3.0, 1.7, frame=('metal_dark', (1, 1, 1))), q['E'].L / 2, 11.3)
    for Pth in ([(1.0, -15.4), (1.6, -17.4), (7.0, -22.6), (7.0, -30.7)], [(3.0, -15.4), (3.4, -16.6), (8.4, -21.8), (8.4, -30.7)], [(4.6, 16.4), (4.2, 21.2), (-6.0, 29.4), (-6.0, 31.6)], [(6.0, 16.4), (5.8, 21.8), (1.0, 26.0), (1.0, 31.6)]): g.tube([(x, y, z + .85) for x, y in Pth], .42, W, square=True, n=4) if lod < 2 else None
    n, k = 6, 4; x0, x1, y0, y1 = -2.5, 5.95, -29.5, -23.6
    if lod < 2:
        g.box(x0 - .15, x1 + .15, y0 - .15, y1 + .15, 10.5, 10.95, W, skip='d')
        for i in range(n):
            for j in range(k):
                a, c, dx, dy = x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (j + .5) / k, (x1 - x0) / n * .46, (y1 - y0) / k * .46; Q = [(a - dx, c - dy, 10.95), (a + dx, c - dy, 10.95), (a + dx, c + dy, 10.95), (a - dx, c + dy, 10.95)]; ap = (a, c, 11.5); [g.face([Q[s], Q[(s + 1) % 4], ap], ('paint_smooth', '#e9ecec')) for s in range(4)]
    else: g.box(x0, x1, y0, y1, 10.6, 11.35, W, skip='d')
    sc.stack(b, 9.9, 39.9, z, .5, 1.3, ('paint_smooth', '#e4e5e3'), 'fan'); sc.stack(b, -9.6, 38.6, z, .55, 1.4, ('paint_smooth', '#e4e5e3'), 'fan'); b.plant(-1.2, 29.8, 2.6, 3.2, 1.9, z=z)
