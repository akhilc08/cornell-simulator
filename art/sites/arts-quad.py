"""The Arts Quad: its middle, west and north. (South and east edge: sites-b.) State of 2023 to 2025: the wide concrete walk along the Stone Row was laid between the flights of 2018 and 2023.
Read from the aerials of 2012 (15 cm), 2018 and 2023 turned to the axes of the Stone Row, and from the ground photographs of 2010 and 2025. K = the Stone Row's own axes: u east across the walk from its west edge, v north along it."""
from lib_b_core import *
INFO = dict(slug='arts-quad', name='Arts Quad', box=(-56, 66, 118, 364))
K = Local((-5.6, 75.0), 2.196)                       # Stone Row walk
F = Local((-6.0, 160.8), 2.70)                       # the path of the footprints, from the walk to Goldwin Smith
N = Local((-46.0, 338.5), 2.2)                         # walks in front of Tjaden, Sibley and Lincoln
NEW = palette((3, '#b9b2a4', .025), (1.4, '#b0a99b', .03), (1, '#c0baad', .025)); OLD = palette((3, '#a59f93', .05), (1.5, '#98927f', .05), (1, '#ada89c', .04))
BIKE_NAMES = ('bike_blue', 'bike_road', 'bike_red', 'bike_city', 'bike_black', 'bike_orange')
RED, WHITE_ = '#a8323a', '#cfcdc6'


def fillet(P, q, r, sx, sy):
    """Adds the rounded inner corner of two walks at q: grass begins on the side (sx, sy)."""
    c = arr(q) + [sx * r, sy * r]; a = arr([arr(q) + [0, 0], arr(q) + [sx * r, 0], arr(q) + [0, sy * r]]); return P.union(Polygon([q, (q[0] + sx * r, q[1]), *[(c[0] - sx * r * math.sin(t), c[1] - sy * r * math.cos(t)) for t in np.linspace(0, math.pi / 2, 9)], (q[0], q[1] + sy * r)]).buffer(1e-4))


def walk_outline():
    """(new walk, old walk north of White Hall) in u, v"""
    E = [(3.72, .15), (3.75, 111), (4.0, 116), (4.35, 122), (4.45, 133), (4.25, 140), (3.95, 147), (3.68, 152), (3.62, 220), (3.45, 241.3)]; new = Polygon([(0, .15)] + E + [(0, 241.3)])
    for u0, v0, v1, r in ((-5.0, 24.7, 28.0, 1.3), (-5.2, 40.9, 45.7, .6), (-5.0, 58.8, 62.3, .5), (-2.1, 50.5, 54.3, 0), (-2.1, 32.3, 37.2, 0), (-5.6, 114.6, 118.0, .9), (-1.1, 131.4, 136.2, 0), (-5.6, 148.4, 152.6, .5), (-5.2, 204.0, 207.6, .5), (-5.0, 216.7, 228.7, .4), (-5.2, 238.9, 241.3, .3)):
        new = new.union(sbox(u0, v0, .01, v1))
        if r: new = fillet(new, (0, v0), r, -1, -1); new = fillet(new, (0, v1), r, -1, 1) if v1 < 241 else new
    old = Polygon([(-.05, 246.6), (2.95, 246.9), (2.98, 268.4), (3.5, 270.6), (5.1, 273.6), (6.9, 276.2), (8.2, 276.9), (-7.4, 276.9), (-4.7, 275.7), (-1.7, 272.0), (-.1, 268.6)]); return new, old


def north_outline():
    """(older narrow part west of Sibley's west wing, wide new part, walk in front of Lincoln, bays at doors) in the axes of N"""
    a = [(28.6, 6.9), (27.0, 9.1), (25.2, 10.8), (23.2, 11.8), (21.5, 12.05)]; c = [(39.4, 12.05), (37.6, 11.1), (35.6, 9.0), (34.2, 6.9)]
    old = Polygon([(-9, 12.05)] + a[::-1] + [(30.05, 5.0), (33.2, 5.0)] + c[::-1] + [(80.5, 12.05), (80.5, 14.85), (-9, 14.85)])
    new = Polygon([(80.5, 12.05), (81.6, 11.3), (82.8, 10.62), (142.2, 10.55), (142.9, 10.3), (143.4, 9.7), (143.6, 8.9), (143.6, 3), (147.5, 3), (147.55, 8.4), (147.9, 9.1), (148.6, 9.5), (158.5, 9.75), (158.5, 14.7), (141.0, 14.7), (141.0, 16.0), (137.4, 16.0), (137.4, 14.95), (80.5, 14.85)])
    east = Polygon([(143.6, -98.2), (147.45, -98.2), (147.5, 3), (143.6, 3)]); bays = [sbox(0, 14.85, 2.4, 17.0), sbox(21.5, 14.85, 24.5, 17.3), sbox(57.15, 14.85, 59.95, 27), sbox(76.7, 14.85, 82.7, 17.7), sbox(97.5, 14.85, 103.6, 17.7), sbox(110.9, 14.85, 114.5, 16.2)]
    return old, new, east, bays


def shoe(at, heading, left, big=1.0):
    """One painted footprint: sole and heel of a boot, 43 cm long, toes along `heading`."""
    t = np.linspace(0, TAU, 26, endpoint=False); y = .115 * np.sin(t); w = .083 * (1 + .16 * np.sin(t)) * (1 - .10 * np.cos(2 * t)); sole = np.stack([w * np.cos(t) * np.abs(np.cos(t)) ** -.12 + .010 * np.sin(t) * (1 if left else -1), y * 1.12 + .085], 1); heel = np.stack([.066 * np.cos(t), np.maximum(.058 * np.sin(t), -.05) - .125], 1); heel[:, 1] = np.minimum(heel[:, 1], -.088)
    return [rot2(q * big, heading - 90) + at for q in (sole, heel)]


def build(s):
    b = More(s); r = s.rng; new, old = walk_outline(); C = lambda P: shapely.transform(P, lambda q: K(q))
    # ---- the walk along the Stone Row, slab by slab
    main = new.intersection(sbox(-.002, -1, 9, 300)); side = new.difference(sbox(-.002, -1, 9, 300)); parts = [Polygon(p[0]) for p in polys(side)]
    for Q in parts:      # the bays in front of doors lie on the slope of the ground away from the steps, which the survey smears
        q = Q.intersection(sbox(-2.7, -9, 9, 999)); f = s.fit(C(q)) if Q.bounds[0] < -3 else None
        if f: s.set_level(C(Q.intersection(sbox(-99, -9, -.35, 999))), f)
    s.cast(C(main), (1.86, 1.86), 92.196, K(3.72, .15), colour=NEW, dirt=.8)
    for Q in parts: v0, v1 = Q.bounds[1], Q.bounds[3]; n = max(1, round((v1 - v0) / 1.75)); s.cast(C(Q), (1.7, (v1 - v0) / n), 2.196, K(0, v0), colour=NEW, dirt=.9)
    s.cast(C(old), (1.52, 1.5), 92.196, K(-.05, 246.6), colour=OLD, dirt=1.7, lip=.004, tilt=.004, chips=.16)
    E = lambda v0, v1, u=0., du=0.: K([(u + du * (v - v0), v) for v in np.arange(v0, v1 + .01, .5)])
    for i, (v0, v1, w0, w1) in enumerate(((1, 24, .02, .16), (30, 40, .02, .12), (62, 78, .05, .3), (98, 116, .03, .2), (153, 172, .12, .55), (172, 203, .05, .35), (206, 240, .22, .75))): s.soil(E(v0, v1, 3.70 if v0 < 100 else 3.64), w0, w1, 1, seed=i)
    for i, (v0, v1, w0, w1) in enumerate(((0.5, 12.8, .15, .5), (15.4, 23, .1, .45), (29.6, 32.2, .05, .3), (46.6, 50.4, .05, .3), (63, 72, .1, .4), (98, 113, .1, .5), (119, 131, .1, .45), (137, 148, .2, .6), (153, 164, .1, .5), (186, 203, .05, .3), (229, 238, .1, .4))): s.soil(E(v0, v1), w0, w1, -1, seed=20 + i)
    for u, v, L, h in ((.9, 9, 1.7, 80), (2.6, 71, 2.4, 10), (1.4, 160, 1.5, 95), (3.0, 197, 1.9, 40)): q = K(u, v); s.crack([q, q + rot2(arr([L * .5, .1]), h + 2), q + rot2(arr([L, -.05]), h + 2)], .003)
    for i in range(9): v = 248 + 2.2 * i; u = r.uniform(.2, 2.6); q = K(u, v); s.crack([q, q + rot2(arr([.8, r.uniform(-.2, .2)]), r.uniform(0, 180)), q + rot2(arr([1.7, r.uniform(-.4, .4)]), r.uniform(0, 180))], .005)
    W = lambda: K(r.uniform(.5, 3.2), r.uniform(1, 240)); marks(s, r, W, 1.)
    for v in (2.0, 15.0, 33.6, 52.2, 70.8, 91.3, 109.9, 130.4, 149, 165.7, 184.3, 202.9, 221.5): s.decal('moss', *K(1.86 + r.normal(0, .02), v + .6), 92.2, r.uniform(.8, 1.1))      # green in the joints where it stays damp
    # ---- the walks in front of Tjaden, Sibley and Lincoln
    D = lambda P: shapely.transform(P, lambda q: N(q)); no, nn, ne, bays = north_outline()
    for Q in bays: f = s.fit(D(sbox(Q.bounds[0] - .5, 13.0, Q.bounds[2] + .5, 14.8)).union(D(Q.intersection(sbox(-99, 0, 999, 15.8))))); s.set_level(D(Q.intersection(sbox(-99, 15.0, 999, 99))), f) if Q.bounds[3] < 20 else None
    s.set_level(D(sbox(113.0, 12.0, 141.5, 16.5)), s.fit(D(sbox(112.5, 9.6, 141, 13.2))))
    g = D(sbox(114.6, 14.95, 137.35, 15.32)); s.sheet(g, 'gravel', tint_for('gravel', rgb('#8d8679')), .004, .8); s.card(g, 'gravel', tint_for('gravel', rgb('#8d8679')), .004); s.cut(g)
    s.cast(D(no), (1.52, 1.40), 2.2, N(0, 12.05), colour=OLD, dirt=1.6, lip=.004, tilt=.004, chips=.14); s.cast(D(nn), (1.86, 1.41), 2.2, N(80.5, 10.62), colour=NEW, dirt=.9); s.cast(D(ne), (1.86, 1.93), 92.2, N(147.5, -98.2), colour=NEW, dirt=.8)
    for Q in bays: x0, y0, x1, y1 = Q.bounds; k = max(1, round((x1 - x0) / 1.7)); s.cast(D(Q), (1.6, (x1 - x0) / k), 92.2, N(x1, y0), colour=OLD if x0 < 80 else NEW, dirt=1.2)
    M = lambda u0, u1, v: N([(u, v) for u in np.arange(u0, u1 + .01, .5)]); V = lambda v0, v1, u: N([(u, v) for v in np.arange(v0, v1 + .01, .5)])
    for i, (P, w0, w1, sd) in enumerate(((M(-8, 20, 12.05), .1, .4, 1), (M(41, 78, 12.05), .1, .5, 1), (M(84, 112, 10.62), .03, .3, 1), (M(116, 141, 10.55), .02, .2, 1), (M(-8, -.5, 14.85), .05, .3, -1), (M(3, 21, 14.85), .1, .4, -1), (M(25, 56.8, 14.85), .15, .6, -1), (M(60.3, 76, 14.85), .1, .5, -1), (V(-96, 2, 143.6), .05, .35, -1), (V(-96, 1, 147.5), .05, .35, 1))): s.soil(P, w0, w1, sd, seed=40 + i)
    for i in range(16): u = r.uniform(-6, 78); q = N(u, r.uniform(12.3, 14.5)); s.crack([q, q + rot2(arr([.8, r.uniform(-.2, .2)]), r.uniform(0, 180)), q + rot2(arr([r.uniform(1.2, 2.2), r.uniform(-.4, .4)]), r.uniform(0, 180))], .005)
    marks(s, r, lambda: N(r.uniform(-6, 142), r.uniform(12.6, 14.4)), .8); marks(s, r, lambda: N(r.uniform(144.3, 146.9), r.uniform(-95, 7)), .5)
    footprints(s, b, r); things(s, r)


def worn(G, r, seed, n, size=.012, amp=.005):
    """Paint on asphalt after a year: ragged rim, chips gone where the stones stand up, a few long scuffs."""
    G = crumble(G, amp, step=.022, seed=seed); x0, y0, x1, y1 = G.bounds; H = []
    for _ in range(n):
        k = int(r.integers(5, 9)); t = np.sort(r.uniform(0, TAU, k)); q = size * r.uniform(.25, 1.) * r.uniform(.5, 1.2, k); sq = r.uniform(.3, 1.) if r.random() < .8 else .12; a = r.uniform(0, 180); L = 1 if sq > .2 else 3.5; H.append(Polygon(rot2(np.stack([q * np.cos(t) * L, q * np.sin(t) * sq * L], 1), a) + [r.uniform(x0, x1), r.uniform(y0, y1)]).buffer(0))
    return G.difference(unary_union(H))


def marks(s, r, at, k):
    """What four seasons leave on a concrete walk. at(): a random spot on it."""
    for n, c, a, b_ in (('gum', 26, .7, 1.2), ('drops', 16, .7, 1.3), ('tide1', 9, .8, 1.5), ('tide2', 9, .8, 1.5), ('scuff', 14, .6, 1.1), ('rust', 3, .4, .8), ('leaf1', 16, .8, 1.3), ('leaf2', 16, .8, 1.3), ('leaf3', 12, .8, 1.3), ('leaf4', 12, .8, 1.3), ('litter', 12, .8, 1.3), ('flour', 5, .8, 1.4), ('oil', 2, .5, .8)):
        for _ in range(max(1, round(c * k))): s.decal(n, *at(), r.uniform(0, 360), r.uniform(a, b_))


def footprints(s, b, r):
    """White and red boots between the two statues (the tradition: they walk to shake hands). Positions of the white ones from the 2012 aerial."""
    west = [(4.3, -.8), (6.3, -.45), (8.2, -.9), (10.2, -.5), (12.0, -1.0), (13.9, -.5), (15.8, -.95), (17.8, -.5), (19.8, -.95), (21.7, -.5), (23.6, -1.0), (25.5, -.52), (27.4, -1.02), (29.4, -.58), (31.3, -1.05), (33.3, -.55), (35.2, -1.05), (37.1, -.55), (39.3, -1.0), (41.8, -.5), (43.8, -1.0), (46.0, -.5)]
    east = [(54.5, .45), (56.8, .9), (59.3, .5), (61.7, .9), (64.0, .5), (66.6, .85), (69.1, .45), (71.5, .9), (74.0, .55), (76.2, .9), (79.0, .55), (81.6, .9), (83.9, .5), (85.6, .92), (87.3, .55), (89.2, .9), (90.9, .5), (92.4, .88), (94.1, .72), (95.1, .5), (96.1, .8)]
    P = [(q, (.98, .98, .97), 182.7) for q in west + east] + [((u + .9, -.35 - v if u > 50 else -v - .35), (.74, .20, .23), 2.7) for u, v in west + east]
    for i, ((u, v), c, h) in enumerate(P): s.decal('shoe_l' if i % 2 else 'shoe_r', *(F(u, v) + r.normal(0, .02, 2)), h - 90 + r.normal(0, 4), .98 + r.normal(0, .02), c, 'ground', lod=1)
    s.decal('emblem', *F(51.6, -.25), 2.7 - 90, 1., (1, 1, 1), 'ground', lod=1)
    for u, v, a, n in ((30, .3, 4, 'crack1'), (36.5, -1.0, 170, 'crack2'), (58.5, .1, 12, 'seal1'), (63.6, -.7, 80, 'crack3'), (69.5, .4, 30, 'craze'), (41, .6, 88, 'seal2'), (12, .2, 20, 'craze'), (84, 0, 75, 'seal1')): s.decal(n, *F(u, v), a, 1., on='ground')
    for u, v in ((26.5, .9), (33.8, -1.4), (47, 1.05), (57, -1.45), (62, 1.1), (71, -1.3), (6, 1.1), (86, 1.0)): s.decal('litter', *F(u, v), r.uniform(0, 360), r.uniform(.9, 1.4), on='ground')


def things(s, r):
    P = lambda n, u, v, yaw=0., **k: s.put(n, *K(u, v), 2.196 + yaw, **k)
    s.put('marble_bowl', 3.85, 208.45, 2.2); s.pick('marble-bowl', 'Marble bowl', circle(3.85, 208.45, .6, 10), s.z(3.85, 208.45), s.z(3.85, 208.45) + 1.2)
    g = Point(3.85, 208.45).buffer(1.55, 14); s.card(g, 'gravel', tint_for('gravel', rgb('#6a665f')), .02); s.cut(g); s.sheet(g, 'gravel', tint_for('gravel', rgb('#6f6b64')), .02, .8)
    P('cover_drain', 4.35, 15.5, 20); P('cover_round_large', 6.3, 18.2, 70); P('cover_box', -3.9, 104.9, 12); P('cover_box', -.75, 79.5, 5); P('cover_valve', 5.2, 60.3); P('cover_round', .72, 148.5, 40); P('cover_round', .70, 146.65, 10); s.put('cover_round_large', *N(120.1, 11.6), 30)
    K_ = list(BIKE_NAMES); bikes = lambda n: [K_[i % 6] for i in r.permutation(12)[:n]]
    def row(u, vs, full, off=.42):      # hoops across the bay, bicycles leaning on them
        for v in vs: P('rack_u', u, v)
        for v in vs:
            for side in (-1, 1):
                if r.random() < full: P(K_[int(r.integers(6))], u - .55 + r.uniform(-.12, .12) if side > 0 else u + .55 + r.uniform(-.12, .12), v + side * .17 + r.uniform(-.02, .02), (0 if side > 0 else 180) + r.normal(0, 2.5))
    for v in (34.75, 52.4): P('bench_teak', -1.2, v, 90 + r.normal(0, .8))      # the two bays beside Morrill's middle door hold one long red bench each, no bicycles (photographs of 2021 and 2025, flight of 2023)
    for i in range(6):
        v = 63.6 + .62 * i; P('rack_ring', -3.3, v, 90)
        if i in (0, 1, 3, 5): P(K_[(i * 2 + 1) % 6], -3.75 + r.uniform(-.1, .1), v + .07 + r.uniform(-.02, .03), r.normal(0, 3))
    for u, v, a in ((-1.5, 217.9, 90), (-3.3, 217.6, 90), (-1.5, 227.6, -90), (-3.4, 227.8, -90)): P('bench_steel', u, v, a)
    for u, v, a in ((-1.6, 122.9, 0), (-1.75, 143.8, 0), (-1.6, 161.5, 0), (-1.5, 233.2, 0)): P('bench_wood', u, v, a + 90 + r.normal(0, 1.5))      # backs to the building
    for u, v in ((-.75, 119.2), (-.7, 203.0), (-.75, 229.4)): P('bin_litter', u, v, 0); P('bin_bottles', u, v - .72 if v < 100 or v > 220 else v + .72, 0)
    G = lambda n, u, v, yaw=0., **k: s.put(n, *N(u, v), 2.2 + yaw, **k)
    for u0, n in ((39.3, 3), (43.2, 3), (61.4, 3), (65.3, 4)):      # hoops on gravel between Tjaden and Sibley
        q = [N(u0 - .8, 15.15), N(u0 + .8 * n + .1, 15.15), N(u0 + .8 * n + .1, 17.35), N(u0 - .8, 17.35)]; g = crumble(Polygon(q), .06, seed=int(u0)); s.sheet(g, 'gravel', tint_for('gravel', rgb('#8d8679')), .012, .6); s.card(g, 'gravel', tint_for('gravel', rgb('#8d8679')), .012); s.cut(g)
        for i in range(n):
            G('rack_u', u0 + .8 * i, 16.25, 90)
            for side in (-1, 1):
                if r.random() < .5: G(K_[int(r.integers(6))], u0 + .8 * i + side * .17, 16.25 - side * (-.55 + r.uniform(-.1, .1)) * -1 if side > 0 else 16.25 + .55 + r.uniform(-.1, .1), 90 if side > 0 else -90)
    for u, v, a in ((88.0, 9.7, 180), (106.5, 9.75, 180), (119.5, 9.7, 180), (133.0, 9.7, 180), (36.5, 15.6, 0), (71.5, 15.6, 0)): G('bench_wood', u, v, a + r.normal(0, 1.5))
    for u, v in ((84.2, 15.45), (105.0, 15.45), (55.9, 15.45)): G('bin_litter', u, v); G('bin_bottles', u + .72, v)
    for x, y, a in ((17.9, 98.7, 30), (13.0, 215.7, 200), (34.0, 338.2, 100), (89.7, 340.3, 260)): s.put('hydrant' if y < 100 else 'hydrant_black', x, y, a)
    for x, y, n in ((16.0, 210.9, 'cover_box'), (24.4, 200.8, 'cover_box'), (2.7, 253.8, 'cover_round'), (-4.4, 174.6, 'cover_valve'), (61.0, 263.0, 'cover_box')): s.put(n, x, y, r.uniform(0, 90))
    s.put('bin_litter', -13.3, 248.6, 10); s.put('bin_bottles', -12.55, 248.75, 6); P('hydrant_black', -2.1, 139.6, 40)
    s.put('sign_access', -21.9, 355.25, 2)                                     # Tjaden's main door, photograph of 2025
    ezra(s)


def ezra(s):
    """The paving in front of Ezra Cornell belongs to his monument (art/monuments/ezra.py): brick panels between slabs, there in the flight of 2023. The drawn ground is let down under it."""
    Z = Local((-19.80, 160.20), 2.76); q = Z.rect(.30, 6.65, -8.55, 8.75); s.cut(q, inset=.02); s.outline(q, 'concrete_walk')
