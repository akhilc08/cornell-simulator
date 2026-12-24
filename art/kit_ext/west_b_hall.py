"""North and South Baker Hall: one design, built twice (1915 to 1916). Local axes of both: x = south-east, y = north-east.
A long hall 36 m x 9.2 m under one ridge, then a lower part 11 m long that steps down the slope and ends in a wing turned by 45 degrees.
The north-west fronts of both halls carry the doors (in shallow bays with a parapet) and the stair gables; the south-east fronts are quiet: pairs and threes, five copper dormers, one stair gable.
What differs: the court lies south-east of North Baker and north-west of South Baker, so the gable towards the court, the big street gable and the turned wing change sides; the lower part of South Baker is a storey lower.
Counted from an architect's scan (north-west and south-west sides), a 1920 photograph of the court straightened onto the wall (south-east side), lidar and the dusk picture of Boldt Hall (north-east gable).
Guessed: south-east side of South Baker (taken from North Baker), the end of its turned wing, its north-east gable."""
from kit import *
from kit_ext import west_b as W

TAN = math.tan(rad(50)); S2 = math.sqrt(.5)


def windows():
    k = W.win; w3 = dict(king=3)
    return dict(p=k(2), p5=k(2, 5), t=k(3), t5=k(3, 5), t4=k(3, 4), v5=k(4, 5), f5=k((2, 2), 5), q5=k((2, 2), 5, **w3), c5=k((2, 1, 2), 5, **w3), d5=k((2, 3, 2), 5, **w3), s5=k((3, 3), 5), e5=k((1, 3, 1), 5), qt=k((2, 2), 9, tiers=(6,), **w3), pt=k(2, 9, tiers=(6,)), qt8=k((2, 2), 8, tiers=(5,)), tt=k(3, 10, tiers=(7,)), f23=k((2, 3), 5), o5=k(1, 5), o4=k(1, 4), ot=k(1, 14, tiers=(6,)), olong=k(1, 9, tiers=(5,)), p4=k(2, 4), slit=W.Slit())


def build(b, north):
    """north: True for North Baker, False for South Baker."""
    w = windows(); court = 1 if north else -1; X = -.12; H = 4.58; g = b.g; lod = b.lod; W.style(b)
    zr, zl = (14.8, 13.85) if north else (14.62, 11.58); NEe, SWe, st = 23.65, -23.7, -12.75; m = b.mass(rect(X - H, st, X + H, NEe), zr - H * TAN, name='hall'); r = W.gabled(b, m, ['N', 'S'], ridge='y'); lo = b.mass(rect(X - H, SWe, X + H, st), zl - H * TAN, name='lower hall'); rl = W.gabled(b, lo, ['N', 'S'], ridge='y'); lo['N'].off()
    nw, se, ln, ls = m['W'], m['E'], lo['W'], lo['E']; G = lambda wl, y, o=.6: b.ground(*wl.xy(W.at(wl, y=y), o))
    def put(wl, op, y, z):
        """Only what stands clear of the ground."""
        for q in np.atleast_1d(z):
            for v in np.atleast_1d(y):
                if q > G(wl, v) + .12: W.fit(wl, op, W.at(wl, y=float(v)), float(q))
    def cross(y, side, hw, z, out, back=0., name='gable', **k):
        """Gable that runs into the main roof at right angles, `out` in front of the wall."""
        x0, x1 = sorted((X + side * (H + out), X + side * back)); q = b.mass(rect(x0, y - hw, x1, y + hw), z - hw * TAN, name=name); a = 'E' if side > 0 else 'W'; W.gabled(b, q, ['E', 'W'], ridge='x', gutter=k.pop('gutter', False), bed=k.pop('bed', False), **k); q['W' if side > 0 else 'E'].off(); return q, q[a]
    # ---- north-west front: doors and stairs
    if north:
        put(nw, w['p5'], 15.5, [7.5, 4.45, 1.1]); st1, s1 = cross(13.2, -1, 1.35, 13.1, .012); W.fit(s1, w['t4'], 1.35, 10.35); W.fit(s1, w['o5'], 1.35, [7.5, 4.45]); W.fit(s1, w['p5'], 1.35, 1.1); by = 11.0
        put(nw, w['c5'], [4.75, -2.7], [7.45, 4.45]); put(nw, w['p5'], 1.0, [7.45, 4.45]); put(nw, w['p5'], [7.9, -5.8], 1.12); put(nw, w['qt'], [4.3, -2.3], 1.12); put(nw, w['pt'], 1.0, 1.12); b2 = (-8.0, 2.72)
    else:
        cb = canted(b, w, nw, W.at(nw, y=17.9)); put(nw, w['f5'], 18.4, 7.5); st1, s1 = cross(14.6, -1, 1.45, 13.0, .012); W.fit(s1, w['t4'], 1.45, 10.35); W.fit(s1, w['t5'], 1.45, [7.45, 4.5]); put(nw, w['p5'], [16.75, 12.95], 1.45); by = 10.95
        put(nw, w['d5'], [5.05, -1.85], [7.45, 4.45]); put(nw, w['q5'], [6.6, -3.4], 1.45); put(nw, w['p5'], [2.45, .75], 1.45); b2 = (-6.95, 2.9)
    door_bay(b, w, nw, by, 2.85, True, .35 if north else .75); door_bay(b, w, nw, b2[0], b2[1], False, None, ground=w['p5'] if north else w['f23'])
    g3, s3 = cross(-11.12, -1, 1.3, 13.1, .012); W.fit(s3, w['t4'], 1.3, 10.3); zd = .3 if north else .78
    if north: W.fit(s3, w['tt'], 1.3, 6.4); W.fit(s3, w['p5'], 1.2, 3.75)
    else: W.fit(s3, w['t5'], 1.3, [7.5, 4.55]); panel(b, s3, 1.3, 6.55, 1.75, .95)
    s3.put(W.oak(w=1.12, h=2.12, sw=.24), 1.3, zd); s3.steps(1.3, zd, 1.7, landing=.5, mat='bluestone_smooth'); W.lantern(b, s3.F.at(2.35, zd + 1.7), .34)
    for y in ((9.35, -6.2, -9.7) if north else (21.5, 12.75, 1.55, -9.0)): W.pipe(nw, W.at(nw, y=y), 8.4)
    # ---- south-east front: quiet
    put(se, w['s5'], -5.8, 7.4); put(se, w['p5'], -1.2, 7.4); put(se, w['t5'], 2.1, 7.4); put(se, w['c5'], 6.5, 7.4); put(se, w['t5'], -6.6, 4.4); put(se, w['p5'], [-3.2, -1.0, 2.6, 4.65], 4.4); put(se, w['t5'], 8.05, 4.4)
    ys = 10.9 if north else 10.75; g4, s4 = cross(ys, 1, 1.3, 13.1, .012); W.fit(s4, w['p5'], 1.3, 10.25); W.fit(s4, w['ot'], 1.3, 5.75); zg = G(s4, ys); s4.put(W.oak(w=.95, h=2.05, sw=.2), 1.3, zg + .12); s4.steps(1.3, zg + .12, 1.5, landing=.4, mat='bluestone_smooth'); W.lantern(b, s4.F.at(2.3, zg + 1.95), .34)
    g5, s5 = cross(-11.05, 1, 1.3, 13.05, .012); W.fit(s5, w['t4'], 1.3, 10.25); W.fit(s5, w['p5'], 1.3, 7.4)
    if north: put(se, w['t5'], [15.0], 7.4); put(se, w['p5'], 18.8, 7.4); put(se, w['t5'], 14.4, 4.4); put(se, w['p5'], [19.2, 21.6], 4.4)
    for y in (-2.25, 3.6, 17.2 if north else 14.9): W.pipe(se, W.at(se, y=y), 8.4)
    for y, n in ((-8.45, 2), (-3.35, 4), (3.05, 4), (8.35, 2)) + (((18.9, 4),) if north else ()): W.shed(b, r, 'E', W.at(se, y=y) + .22, 10.05, n=n, rows=5)
    for y in ((3.0, -3.2) if north else (19.6, 3.4, -2.3)): W.shed(b, r, 'W', W.at(nw, y=y) + .22, 10.05, n=4, rows=5)
    for y in (13.2,) if north else (): pass
    # big gable towards the street, over three storeys
    sd = -court; yb = 19.35 if north else 18.95; bg, q = cross(yb, sd, 3.15, 13.08 if north else 13.02, 1.45, gutter=True, name='street gable'); W.fit(q, w['t5'], 3.15, 10.15); put_u(b, q, w['e5'], 3.15, [7.2, 4.25]); put_u(b, q, w['qt8'], 3.15, 1.05); zq = min(b.ground(*q.xy(u, .4)) for u in (0, q.L)); W.plinth(b, bg, zq + .95, foot=zq + .06)
    # ---- north-east gable
    q = m['N']; put_u(b, q, w['p'], [2.75, 6.1], [9.35, 6.3]); put_u(b, q, w['p'], [2.75, 6.6], 3.3); q.put(louvre(.95, .7, step=.09, recess=.1, surround='stone', sw=.1, frame=('metal_dark', (1., 1., 1.)), sill=None), H + .0, 12.2)
    # ---- stacks
    W.stack(b, X - 2.25, -.2, 1.95, .82, 13.0, 16.6, 4, foot=(9.4, 2.12, .98)); W.stack(b, X - 2.3, NEe - .5, 1.6, .8, 13.1, 16.55, 3, foot=(10.0, 1.76, .96))
    # ---- lower part
    dz = zl - 13.85; put(ln if north else ls, w['p5'], [-16.3, -18.4], 6.62 + dz); put(ln if north else ls, w['p5'], -13.6, 3.75 + dz); put(ln if north else ls, w['f5'], -17.2, 3.75 + dz); put(ln if north else ls, w['t5'], -13.75, .9 + dz); put(ln if north else ls, w['f5'], -17.25, .9 + dz)
    cw = ls if north else ln; put(cw, w['v5'], -21.35, 6.6 + dz)
    if north: put(cw, w['t5'], -21.35, 3.8); put(cw, w['t5'], -21.35, .75)
    else: put(cw, w['p5'], -21.6, 1.62); q = W.at(cw, y=-21.6); cw.put(door(1.0, 2.1, style='metal', rows=1, leaf_mat=('metal_dark', (1., 1., 1.)), surround='stone', sw=.12), q, -2.62); cw.steps(q, -2.62, 1.6, landing=.6, mat='concrete_smooth')
    W.shed(b, rl, 'W' if north else 'E', W.at(ln if north else ls, y=-15.9) + .22, 9.05 + dz, n=4, rows=5); W.pipe(cw, W.at(cw, y=-19.35), 7.5 + dz); W.pipe(ln if north else ls, W.at(ln if north else ls, y=-19.25), 7.5 + dz)
    # gable towards the court
    gz = 0 if not north else 2.3; cg, q = cross(-15.63, court, 3.15, 9.2 + gz, 1.45, gutter=True, name='court gable'); W.fit(q, w['o5'], 3.15, 7.1 + gz + .0); put_u(b, q, w['s5'], 3.15, 4.6 + gz); put_u(b, q, w['p5'], [1.65, 4.65], [1.72 + gz, -1.1 + gz]); tablet(b, q, 3.15, 3.22 + gz, 1.55); zq = min(b.ground(*q.xy(u, .4)) for u in (0, q.L)); W.plinth(b, cg, zq + .9, foot=zq + .06); side = cg['S']; u = side.L - .72 if court < 0 else .72; put_u(b, side, w['olong'], u, [.62 + gz, -2.05 + gz]) if side.L > 1.4 else None
    # south-west gable
    q = lo['S']; e = 1 if north else -1; W.fit(q, w['t5'], H + e * .9, 9.15 + dz); put_u(b, q, w['p5'], H + e * 1.75, [6.25 + dz, 3.35 + dz, .45 + dz]); q.put(w['slit'], H, 11.35 + dz); zq = min(b.ground(*q.xy(u, .4)) for u in (0, q.L))
    for wl in (m, lo):
        for q in wl.walls:
            if q.on and q.L > 3: base_line(b, wl, q)
    cx = X + (-1.3 if north else .72); W.stack(b, cx, SWe + .5, 1.35, .82, 12.9 + dz, 16.5 if north else 14.25, 3, foot=(8.6 + dz, 1.5, .98))
    # stepped gable between the two parts: a low strip hung with slate on the north hall, a stone gable with loops on the south hall
    q = m['S']
    if north: q.mat = 'slate_grey'
    else: q.put(W.win(1, 4), H - 1.0, 12.0)
    wing(b, w, north, X, zl, dz); W.finish(b)


def put_u(b, wl, op, u, z):
    for a in np.atleast_1d(u):
        for q in np.atleast_1d(z):
            if q > b.ground(*wl.xy(float(a), .5)) + .12: W.fit(wl, op, float(a), float(q))


def base_line(b, m, q):
    """Plinth that follows the ground in level steps."""
    n = max(1, int(round(q.L / 9))); G = [b.ground(*q.xy(u, .5)) for u in np.linspace(.3, q.L - .3, n + 1)]; W.plinth(b, m, max(G) + .55 if max(G) - min(G) < 1.2 else min(G) + .75, sides=[q], foot=None)


def panel(b, wl, u, v, w, h):
    """Limestone panel with sunk tracery between two windows."""
    if b.lod == 2: return
    g = b.g; T = b.sty['trim']; F = wl.F.at(u, v, 0); g.plate(rect(-w / 2 - .1, -h / 2 - .02, w / 2 + .1, h / 2 + .02), -.03, .006, T, F=F, bevel=.006 if b.lod == 0 else 0, w=.45)
    if b.lod: return
    n = 3; cw = w / n
    for i in range(n): x = -w / 2 + cw * (i + .5); R = Polygon(rect(x - cw * .44, -h * .42, x + cw * .44, h * .42)); f = foil(x, 0, min(cw, h) * .36, 4, 45); g.plate(R.difference(f), -.0, .032, T, F=F, chamfer=(.02, .02), w=.45); g.ball((x, 0, .01), .05, T, F=F, n=8)


def tablet(b, wl, u, v, w, h=.3, text=None):
    if b.lod == 2: return
    F = wl.F.at(u, v, 0); b.g.plate(rect(-w / 2, -h / 2, w / 2, h / 2), -.03, .02, b.sty['trim'], F=F, bevel=.01, w=.5)
    if text: b.letters(F.at(0, 0, .02), text, h * .5, mat=('limestone_smooth', (.36, .33, .28)), raised=.002, track=.12)


def door_bay(b, w, nw, y, wd, entrance, zd, ground=None):
    """Shallow bay that breaks the eaves with a limestone parapet: fours on two floors, a cornice, and below it either the door with its carved head or a window."""
    g = b.g; lod = b.lod; T = b.sty['trim']; O = W.OLD; x = nw.p0[0]; m = b.mass(rect(x - .42, y - wd / 2, x + .5, y + wd / 2), 9.35, name='door bay'); q = m['W']; m['E'].off(); u = wd / 2; W.fit(q, w['v5'], u, [6.95, 3.95]); m.cap(9.33, 'lead')
    W.course(b, m, [(0, 0), (.03, 0), (.06, .05), (.12, .1), (.12, .17), (0, .27)], 3.32, sides=['W', 'N', 'S']); W.course(b, m, [(0, 0), (.03, 0), (.07, .06), (.13, .12), (.13, .2), (0, .24)], 8.5, sides=['W', 'N', 'S'])
    # parapet: stone course, coping raised at both ends
    a = wd / 2; F = Frame((x - .42, y, 9.35), (0, -1, 0), (0, 0, 1)); g.box(-a, a, 0, .42, -.3, 0, b.sty['wall'], F=F, skip='d', bevel=0)
    for s in (-1, 1):
        g.box(s * a - .62 * (s > 0), s * a + .62 * (s < 0), .42, .66, -.3, 0, b.sty['wall'], F=F, bevel=0); W_ = Frame.wall((x - .42, y + a), (x - .42, y - a), 9.35); u0 = 0 if s < 0 else wd - .62
        W.cope2(g, W_, u0 - .04, u0 + .66, .66, .3, O)
    W.cope2(g, Frame.wall((x - .42, y + a), (x - .42, y - a), 9.35), .62, wd - .62, .42, .3, O)
    if entrance:
        ud = u + .55; q.put(W.oak(w=1.05, h=2.1, head='flat', sw=.16, hood=False), ud, zd); q.steps(ud, zd, 1.7, landing=.6, mat='bluestone_smooth'); W.fit(q, w['o4'], .52, zd + .95); W.lantern(b, q.F.at(ud - 1.0, zd + 1.85), .34); W.plinth(b, m, zd + .55, foot=None)
        if lod < 2:   # carved head over the door
            F = q.F.at(ud, zd + 2.62, 0); g.plate(rect(-.78, -.3, .78, .34), -.03, .05, T, F=F, chamfer=(.03, .03) if lod == 0 else None, bevel=None if lod == 0 else 0, w=.45)
            if lod == 0:
                g.plate(arr([(-.17, .22), (-.17, -.02), (-.12, -.14), (0, -.24), (.12, -.14), (.17, -.02), (.17, .22)]), .05, .085, T, F=F, chamfer=(.025, .02)); [g.plate(foil(s * .46, 0, .19, 4, 45), .048, .075, T, F=F, chamfer=(.02, .015)) for s in (-1, 1)]; [g.ball((s * .46, 0, .075), .045, T, F=F, n=8) for s in (-1, 1)]
                W.labels(g, 1.62, .36, O, drop=.3)
    else: put_u(b, q, ground, u if ground.w > 2 else u - .35, 1.0 if ground.w < 2 else 1.42); W.plinth(b, m, max(b.ground(*q.xy(u, .5)) + .7, .7), foot=None)
    return m


def canted(b, w, nw, u, wd=4.15):
    """Two-storey bay window with a limestone balcony on top."""
    g = b.g; lod = b.lod; O = W.OLD; m = nw.bay(u, wd, .92, top=6.72, kind='canted', cant=45, name='bay window'); f = m.walls[1] if abs(m.walls[1].n @ nw.n) > .9 else max(m.walls, key=lambda q: q.n @ nw.n)
    for z in (4.62, 1.62): W.fit(f, w['v5'] if f.L > 2.5 else w['t5'], f.L / 2, z); [W.fit(q, w['o5'], q.L / 2, z) for q in m.walls if .5 < q.n @ nw.n < .9]
    m.cap(6.7, 'lead'); W.course(b, m, [(0, 0), (.03, 0), (.07, .06), (.14, .13), (.14, .22), (0, .28)], 6.45, sides=[q for q in m.walls if q.on]); W.plinth(b, m, 1.35, sides=[q for q in m.walls if q.on], foot=None)
    P = [m.R[i] for i in range(4)]; path = [q for q in P]; k = [q for q in m.walls if q.on]; pts = [k[0].p0] + [q.p1 for q in k]
    g.sweep(pts, [(0, 0), (0, .62), (-.2, .62), (-.2, 0)], O, z=6.72, bevel=.01 if lod == 0 else 0, turn=5, w=.5); W.lay(g, pts, [(-.24, .0), (.05, 0), (.05, .05), (-.1, .12), (-.24, .05)], z=7.34, mat=O, w=.65)
    if lod == 0:
        for q in k:   # sunk quatrefoils in the parapet
            n = max(1, int(q.L / .62)); [g.plate(Polygon(rect(x - .26, .1, x + .26, .56)).difference(foil(x, .33, .19, 4, 45)), .0, .03, O, F=q.F.at(0, 6.72 - .0, 0), chamfer=(.018, .02), w=.5) for x in spread(n, q.L)]
    return m


def wing(b, w, north, X, zl, dz):
    """The end of the lower part, turned by 45 degrees: it looks due west (north hall) or due south (south hall)."""
    c = arr([-4.65, -23.35]) if north else arr([4.05, -23.4]); a = arr([-S2, -S2]) if north else arr([S2, -S2]); n = arr([a[1], -a[0]]); h = 3.12; zr = 12.95 + dz; L = 5.6; m = b.mass([c - n * h - a * L, c + n * h - a * L, c + n * h, c - n * h], zr - h * TAN, name='turned wing'); i = max(range(4), key=lambda k: m.walls[k].n @ a); W.gabled(b, m, [i, (i + 2) % 4]); m.walls[(i + 2) % 4].off(); q = m.walls[i]; put_u(b, q, w['t5'], h, [9.2 + dz, 6.15 + dz]); put_u(b, q, w['q5'], h, [3.1 + dz, .12 + dz]); zq = min(b.ground(*q.xy(u, .4)) for u in (0, q.L)); W.plinth(b, m, zq + .85, foot=zq + .06); q.put(w['slit'], h, zr - 1.55)
    for k in (1, 3):
        q = m.walls[(i + k) % 4]; far = q.L - .95 if q.p1 @ a > q.p0 @ a else .95; put_u(b, q, w['o5'], far, [7.3 + dz, 4.3 + dz, 1.2 + dz])
    return m
