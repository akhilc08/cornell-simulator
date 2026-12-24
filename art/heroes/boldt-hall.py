"""Boldt Hall and Boldt Tower, 1921 to 1923, Charles Z. Klauder. Local axes: x = east, y = north, z above 206.44. The ground falls 6 m from east to west.
From east to west: a small gabled wing and a flat-roofed link, the south-east wing turned towards the Baker stair, the hall (ridge 14.9), the lower hall (13.6),
an archway through the building, and the tower (17.2) with a flat annex on either side.

Counted from an architect's scan (south, west and, poorly, north sides), the dusk photograph 01 (south-east gable, stair gable, link), lidar and aerials
  South, east to west   pairs; stair gable with door, carved panel between two pairs, pair in the gable; canted bay with balcony; 2+3 and 3+2 lights on two floors, 2+2 and 2+3 below;
                        2+2 on three floors; second stair gable; on the lower hall a second canted bay; the arch; a pair on two floors.
  South-east gable      pair, five (1+3+1), tablet, 2+2. Link beside it: two floors of pairs.
  Tower, west           2+2, pair, then 2+2 on three floors, between broad flat buttresses. South: 3, 3, 2, 2.
  Roof                  3 copper dormers to the south, 3 to the north, 4 brick stacks, the tower's own stack at its north-east corner.
Guessed: the ground floor of the north side, the inside of the archway, the wall behind the glazed canopy (the canopy itself is recent and not modelled)."""
from kit import *
from kit_ext import west_b as W, west_b_hall as hall
from kit.core import TAU

INFO = dict(slug='boldt-hall', name='Boldt Hall and Boldt Tower', osm=[540528807], year=1922, old=True, rotation=1.27, corner='sw', eye='-6,-24,2,-4,7')
TAN = hall.TAN; S2 = math.sqrt(.5); H = 4.58; Y0 = -.2


def build(b):
    W.style(b); w = hall.windows(); w.update(two=W.win(2, 5), f23=W.win((2, 3), 5), f32=W.win((3, 2), 5), q6=W.win((2, 2), 6, king=3), five=W.win((1, 3, 1), 6, king=3), p=W.win(2), t=W.win(3))
    main(b, w); east(b, w); archway(b, w); tower(b, w); W.finish(b)


PX0, PX1 = -20.25, -17.3      # the passage


def lower(b):
    """Lower hall: one gable roof, cut out on both slopes above the passage."""
    from kit.roofs import Roof, Face
    y0, y1, yr, zr, ov = .08 - 4.5, .08 + 4.5, .08, 13.6, .22; top = zr - 4.5 * TAN; W_ = b.mass(rect(-22.7, y0, PX0, y1), top, name='lower hall W'); E = b.mass(rect(PX1, y0, -10.9, y1), top, name='lower hall E'); E['E'].off(); W_['W'].off(); z0 = top - ov * TAN; a, c = y0 - ov, y1 + ov; F = []
    for p0, p1, P in (((-22.7, a), (-10.9, a), rect(-22.7, a, -10.9, yr)), ((-10.9, c), (-22.7, c), rect(-22.7, yr, -10.9, c))):
        cut = rect(PX0, a - 1, PX1, -2.42) if p0[1] < 0 else rect(PX0, 2.57, PX1, c + 1); f = Face(Polygon(P).difference(Polygon(cut)), p0, p1, z0, TAN); F.append(f)
    r = Roof(b, W_, F, z0, eave=None, overhang=ov, verge=.05, thick=.055, cap='metal'); r.ring = arr(rect(-22.7, y0, -10.9, y1)); r.own = False; r.kid = False; W.eaves(r)
    for m, k in ((W_, 'E'), (E, 'W')):     # sides of the notch rise to the roof
        q = m[k]; q.top = [(u, z - .055) for u, z in r.profile(q.p0, q.p1)]
    return W_, E, r


def cross(b, x, side, hw, z, out, y=Y0, h=H, name='gable', **k):
    """Gable that runs into the hall roof at right angles."""
    y0, y1 = sorted((y + side * (h + out), y)); m = b.mass(rect(x - hw, y0, x + hw, y1), z - hw * TAN, name=name); W.gabled(b, m, ['N', 'S'], ridge='y', gutter=k.pop('gutter', False), bed=k.pop('bed', False), **k); m['S' if side > 0 else 'N'].off(); return m, m['N' if side > 0 else 'S']


def stair_gable(b, w, x, zd, z=13.1):
    """Door, two pairs with a carved panel between them, a pair in the gable, a loop."""
    m, q = cross(b, x, -1, 1.3, z, .012); W.fit(q, w['p5'], 1.3, 10.1); W.fit(q, w['p5'], 1.3, [6.55, 3.75]); hall.panel(b, q, 1.3, 5.68, 1.05, 1.0); q.put(w['slit'], 1.3, 11.85); q.put(W.oak(w=1.12, h=2.12, sw=.24), 1.3, zd); q.steps(1.3, zd, 1.7, landing=.5, mat='bluestone_smooth'); W.lantern(b, q.F.at(2.42, zd + 1.7), .34); return m


def main(b, w):
    g = b.g; m = b.mass(rect(-10.9, Y0 - H, 19.5, Y0 + H), 14.9 - H * TAN, name='hall'); r = W.gabled(b, m, ['E', 'W'], ridge='x'); m['W'].mat = 'slate_grey'; s, n = m['S'], m['N']; at = lambda wl, x: W.at(wl, x=float(x)); lo, le, rl = lower(b); ls, ln = le['S'], le['N']
    # south front
    F3 = [7.45, 4.5, 1.45]; W.fit(s, w['f5'], at(s, -5.45), F3); W.fit(s, w['f23'], at(s, -.55), F3[:2]); W.fit(s, w['f32'], at(s, 3.7), F3[:2]); W.fit(s, w['f5'], at(s, -.9), 1.45); W.fit(s, w['f23'], at(s, 4.2), 1.45); W.fit(s, w['f5'], at(s, 8.7), 7.45); W.fit(s, w['two'], at(s, 14.75), F3)
    stair_gable(b, w, -9.2, .1); stair_gable(b, w, 12.65, .35); hall.canted(b, w, s, at(s, 8.7)); [W.pipe(s, at(s, x), 8.5) for x in (-3.2, 6.35, 10.95)]
    hall.canted(b, w, ls, at(ls, -13.5)); W.fit(ls, w['v5'], at(ls, -13.5), 7.3); W.fit(lo['S'], w['two'], at(lo['S'], -21.5), [7.0, 4.3]); W.pipe(ls, at(ls, -16.7), 7.5)
    # north front: like North Baker's, the ground hides the lowest floor in the east
    def pn(wl, op, x, z): hall.put_u(b, wl, op, [at(wl, v) for v in np.atleast_1d(x)], z)
    pn(n, w['q5'], [6.6, -1.4], [7.4, 4.5]); pn(n, w['two'], [2.6, -5.4], [7.4, 4.5]); pn(n, w['q5'], -1.4, 1.5); pn(n, w['two'], -5.4, 1.5); pn(lo['N'], w['two'], -21.5, [6.2]); [W.pipe(n, at(n, x), 8.5) for x in (9.3, .7, -7.0)]
    for x in (11.45, -8.7): q, f = cross(b, x, 1, 1.3, 13.12, .012); W.fit(f, w['p5'], 1.3, 10.2); hall.put_u(b, f, w['p5'], 1.3, [7.4, 4.5, 1.6])
    q, f = cross(b, 16.47, 1, 3.15, 13.2, 1.95, gutter=True, name='north gable'); W.fit(f, w['p5'], 3.15, 10.3); hall.put_u(b, f, w['e5'], 3.15, 7.3); hall.put_u(b, f, w['q5'], 3.15, 4.75); zq = min(b.ground(*f.xy(u, .4)) for u in (0, f.L)); W.plinth(b, q, zq + .8, foot=zq + .05)
    q, f = cross(b, -13.5, 1, 3.1, 11.2, 1.3, y=.08, h=4.5, gutter=True, name='north gable W'); W.fit(f, w['p5'], 3.1, 8.3); hall.put_u(b, f, w['e5'], 3.1, 5.2); hall.put_u(b, f, w['q5'], 3.1, 1.95); zq = min(b.ground(*f.xy(u, .4)) for u in (0, f.L)); W.plinth(b, q, zq + .8, foot=zq + .05)
    # gable ends, dormers, stacks
    e = m['E']; W.fit(e, w['f5'], H, 10.75); e.put(louvre(1.3, .85, step=.09, recess=.1, surround='stone', sw=.1, frame=('metal_dark', (1., 1., 1.)), sill=None), H, 12.35)
    for x in (-1.0, 5.4): W.shed(b, r, 'S', at(s, x) + .22, 10.15, n=4, rows=5)
    for x in (7.1, -5.5): W.shed(b, r, 'N', at(n, x) + .22, 10.15, n=4, rows=5)
    W.shed(b, rl, 'S', -14.9 + 22.7, 8.95, n=3, rows=5)
    W.stack(b, 11.25, -2.65, 1.75, .85, 13.0, 16.65, 3, turn=90, foot=(9.5, 1.92, 1.0)); W.stack(b, 1.5, 1.7, 1.75, .85, 13.6, 17.0, 3, turn=90, foot=(10.0, 1.92, 1.0)); W.stack(b, -10.75, -2.15, 1.75, .85, 12.6, 16.6, 3, foot=(8.8, 1.92, 1.0))
    for wl in (s, ls, n):
        hall.base_line(b, wl.m, wl)


def east(b, w):
    """South-east wing under 45 degrees, flat-roofed link, small gabled wing to the east."""
    g = b.g; T = b.sty['trim']; a = arr([S2, -S2]); n = arr([-a[1], a[0]]); c = arr([20.6, -5.15]); h = 3.15; L = 7.2; m = b.mass([c - n * h, c + n * h, c + n * h - a * L, c - n * h - a * L], 13.0 - h * TAN, name='south-east wing'); i = max(range(4), key=lambda k: m.walls[k].n @ a); W.gabled(b, m, [i, (i + 2) % 4]); m.walls[(i + 2) % 4].off(); q = m.walls[i]
    W.fit(q, w['p'], h, 9.75); W.fit(q, w['five'], h, 6.75); hall.tablet(b, q, h, 5.28, 1.75, .32, 'BOLDT HALL'); W.fit(q, w['q6'], h, 3.45); W.plinth(b, m, 2.9, foot=2.15); side = min((m.walls[(i + 1) % 4], m.walls[(i + 3) % 4]), key=lambda v: v.n[0]); us = side.L - 1.6 if side.p1 @ a > side.p0 @ a else 1.6; W.fit(side, W.win(3, 9, tiers=(5,)), us, 1.6); W.fit(side, w['two'], us, 6.75)
    p = c - n * (h + .02) - a * 2.6; W.stack(b, *(p + n * .55), 1.7, .85, 12.1, 15.5, 3, turn=-45, foot=(9.0, 1.86, 1.0))
    k = b.mass([(18.6, 5.6), (18.6, -4.4), (20.9, -4.4), (25.2, -.1), (25.2, .5), (23.35, .5), (23.35, 5.6)], 10.45, name='link'); k.roof('flat', parapet=.28, mat=('roof_membrane', (.2, .2, .22)), t=.3, cope_h=.09, cope_out=.05, cope=W.OLD); q = max(k.walls, key=lambda v: v.n @ a)
    for u in (q.L * .36, q.L * .8): W.fit(q, w['p'], u, [6.75, 3.4])
    W.pipe(q, .55, 9.9); q = k['N']; hall.put_u(b, q, w['t5'], q.L * .55, [7.2]); W.plinth(b, k, 2.9, sides=[max(k.walls, key=lambda v: v.n @ a)], foot=2.15)
    e = b.mass(rect(21.5, -.15, 26.4, 4.85), 10.7 - 2.5 * TAN, name='east wing'); W.gabled(b, e, ['E', 'W'], ridge='x'); e['W'].off(); q = e['E']; hall.put_u(b, q, w['t5'], 2.5, [6.3, 3.6]); q.put(w['slit'], 2.5, 8.9); W.plinth(b, e, b.ground(26.8, 2.3) + .6)


def archway(b, w):
    """The lower hall is cut back on both sides over a passage from court to street: a low arched front with a parapet, above and behind it a small gable."""
    g = b.g; lod = b.lod; T = b.sty['trim']; O = W.OLD; xc = (PX0 + PX1) / 2
    for sg, yf, yb, zp in ((-1, -4.0, -2.3, 4.75), (1, 4.2, 2.45, 4.5)):
        side = 'S' if sg < 0 else 'N'; y0, y1 = sorted((yf, yb - sg * .3)); m = b.mass(rect(PX0 - .02, y0, PX1 + .02, y1), zp, bottom=-1.4, name='arch front'); q = m[side]; [v.off() for v in m.walls if v is not q]; u = q.L / 2; R = opening_ring(1.75, 2.75, 'tudor', .5, [12, 4, 2][lod]); q.hole(R, .5, None, u, -.42); m.cap(zp - .02, 'lead'); W.course(b, m, [(0, 0), (.03, 0), (.07, .06), (.13, .12), (.13, .2), (0, .27)], zp - .85, sides=[q], need=1)
        W.lay(g, [q.xy(0), q.xy(q.L)], [(-.32, .0), (.05, 0), (.05, .06), (-.12, .14), (-.32, .06)], z=zp, mat=O, w=.65); F = q.F.at(u, -.42, .0); k = np.concatenate([[(1.75 / 2, 0)], R[2:], [(-1.75 / 2, 0)]])
        if lod == 0:
            for e0, e1, z in ((.004, .2, .02), (.2, .36, .05)): g.plate(np.concatenate([offset(k, e0, closed=False), offset(k, e1, closed=False)[::-1]]), -.05, z, T, F=F, bevel=.012, w=.45)
            g.sweep(k, arr([(.0, -.46), (-.05, -.46), (-.05, -.34), (-.02, -.28), (-.02, -.2), (0, -.12)])[::-1], T, F=F, turn=40, smooth=45, w=.4); g.sweep(offset(R[2:], .36, closed=False), arr([(.085, 0), (.085, .02), (.06, .09), (.03, .11), (0, .03), (0, 0)]), O, F=F, turn=40, w=.6)
        elif lod == 1: g.plate(np.concatenate([k, offset(k, .36, closed=False)[::-1]]), -.02, .03, T, F=F, bevel=0)
        if sg < 0: W.fit(q, W.win(1, 4), .36, 1.15); W.lantern(b, q.F.at(q.L - .25, 1.6), .3)
        y0, y1 = sorted((yb, .08)); d = b.mass(rect(PX0 + .03, y0, PX1 - .03, y1), 11.85 - 1.445 * TAN, bottom=4.2, name='arch gable'); W.gabled(b, d, ['N', 'S'], ridge='y', gutter=False, bed=False, ov=.02, verge=.1); d['N' if sg < 0 else 'S'].off(); W.fit(d[side], w['two'], 1.445, 9.0); W.fit(d[side], w['two'], 1.445, 6.2)
    # passage: walls, ceiling, floor
    for s in (-1, 1): g.face([(xc + s * .88, -3.9, -.45), (xc + s * .88, 4.1, -.45), (xc + s * .88, 4.1, 2.4), (xc + s * .88, -3.9, 2.4)], b.sty['wall'], n=(-s, 0, 0), w=.3)
    g.face([(xc - .9, -3.9, 2.36), (xc + .9, -3.9, 2.36), (xc + .9, 4.1, 2.36), (xc - .9, 4.1, 2.36)], ('stucco', '#b4a98f'), n=(0, 0, -1), w=.3); g.box(xc - .9, xc + .9, -4.4, 4.6, -.8, -.4, 'concrete_walk', skip='d', bevel=0); b.walk(rect(xc - .9, -4.4, xc + .9, 4.6), -.4); b.lamp(xc, 0, 2.1, .8)


def tower(b, w):
    """Flat-topped tower with clasping buttresses, a lower annex on the south and a low one on the north."""
    g = b.g; lod = b.lod; O = W.OLD; x0, x1, y0, y1 = -29.6, -22.7, -4.45, 2.72; D = ('roof_membrane', (.085, .088, .095)); m = b.mass(rect(x0, y0, x1, y1), 15.9, name='tower'); m.cap(15.62, *D); q = m['W']; u = lambda y: W.at(q, y=y); W.fit(q, w['f5'], u(-.5), [13.3, 7.1, 4.15, 1.4]); W.fit(q, w['p5'], u(-.5), 10.25); W.course(b, m, 'string', 14.75)
    e = m['E']; W.fit(e, w['p5'], W.at(e, y=-1.2), 12.2); W.fit(m['N'], w['p5'], m['N'].L / 2, 12.3)
    # buttresses that clasp the corners, battlements stepped up over them
    for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        sx, sy = (-1 if x == x0 else 1), (-1 if y == y0 else 1); R = rect(min(x + sx * .22, x - sx * 1.15), min(y + sy * .22, y - sy * 1.15), max(x + sx * .22, x - sx * 1.15), max(y + sy * .22, y - sy * 1.15)); p = b.mass(R, 16.75, name='clasp', rough=None); p.is_part = True; W.course(b, p, 'string', 14.75); W.course(b, p, W.STEP, 9.35)
        if lod < 2: a, c = R.min(0), R.max(0); F = Frame((*((a + c) / 2), 0)); s = c - a; g.prism(rect(-s[0] / 2 - .05, -s[1] / 2 - .05, s[0] / 2 + .05, s[1] / 2 + .05), 16.75, 16.87, O, F=F, bottom=True, w=.6, bevel=.01 if lod == 0 else 0); W.shed4(g, F, s[0] + .1, s[1] + .1, s[0] - .3, s[1] - .3, 16.87, 17.15, O)
    for a, c in (((x0, y1 - 1.1), (x0, y0 + 1.1)), ((x0 + 1.1, y0), (x1 - 1.1, y0)), ((x1, y0 + 1.1), (x1, y1 - 1.1)), ((x1 - 1.1, y1), (x0 + 1.1, y1))): W.merlons(b, a, c, 15.9, 1, h=.52, t=.34, cap=O)
    # south annex
    s = b.mass(rect(x0 + .25, -6.2, x1 - .1, y0 + .2), 14.95, name='south annex'); s['N'].off(); s.roof('flat', parapet=.25, mat='lead', cope_h=.1, cope_out=.07, t=.3, cope=O); q = s['S']; v = lambda x: W.at(q, x=x); W.fit(q, w['t'], v(-26.3), [13.05 - .35, 9.95]); W.fit(q, w['p'], v(-25.5), [6.75, 3.85]); W.course(b, s, 'string', 14.0); W.course(b, s, 'string', 2.75)
    for x in (x0 + .7, x1 - .55): p = b.mass(rect(x - .5, -6.42, x + .5, -6.0), 14.2, name='annex buttress', rough=None); p.is_part = True; p['N'].off(); W.gablet(b, Frame((x, 0, 14.2), (1, 0, 0), (0, 0, 1)), 1.0, 6.2, 6.42, .3)
    W.merlons(b, (-28.1, -6.2), (-23.9, -6.2), 15.02, 1, h=.75, t=.3, cap=O)
    # north annex, a flat roof behind a parapet; it runs on along the lower hall
    k = b.mass(rect(x0 - .05, y1 - .2, x1 + 2.45, 4.62), 9.75, name='north annex'); k['S'].off(); k.roof('flat', parapet=.7, mat='lead', cope_h=.1, cope_out=.06, t=.3, cope=O); q = k['N']; z = lambda x: W.at(q, x=x); hall.put_u(b, q, w['p5'], [z(-27.6), z(-24.4)], [6.5, 3.5, .7]); hall.put_u(b, q, w['one'] if 'one' in w else w['o5'], z(-21.4), [6.5, 3.5]); W.pipe(q, z(-22.6), 9.2)
    # the tower's own stack at the north-east corner: stone, with a row of white pots
    p = b.mass(rect(-23.75, .35, -22.62, 2.5), 19.1, bottom=9.0, name='tower stack', rough=None); p.is_part = True
    if lod < 2:
        F = Frame((-23.185, 1.425, 0)); g.prism(rect(-.68, -1.2, .68, 1.2), 19.1, 19.24, O, F=F, bottom=True, w=.6); W.shed4(g, F, 1.36, 2.4, 1.0, 2.0, 19.24, 19.32, O)
        for t in (-.62, 0, .62): g.lathe([(.17, 19.28), (.17, 19.75), (.14, 19.75), (.14, 19.3)], ('paint_smooth', '#dfe0dc'), Frame((-23.185, 1.425 + t, 0)), seg_=12 if lod == 0 else 6)
    else: p.cap(mat=O)
    g.box(-26.1, -25.2, -3.0, -2.2, 15.64, 16.15, ('metal_panel_grey', (.8, .3, .2)), bevel=.03) if lod == 0 else None     # red roof hatch of the scan
    for wl in (m['W'], s['S'], k['N'], k['W']): zq = min(b.ground(*wl.xy(u, .4)) for u in (0, wl.L)); W.plinth(b, wl.m, zq + .95, sides=[wl], foot=zq + .05)
