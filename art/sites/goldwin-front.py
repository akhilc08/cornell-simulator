"""The front of Goldwin Smith Hall on the Arts Quad: brick terrace round A. D. White, front walk, brick strip at the steps, cafe terrace, bins, bicycles.
Read off the aerials of 2012 (15 cm) and 2018 in the statue's own axes, heights from the 2020 lidar, patterns from photographs of 2007, 2008, 2010 and 2013. State shown: after the Klarman works (2016), so the front walk is concrete.
The platform and plinth of the statue are art/monuments/white.py, the steps are the hall's own."""
from lib_b_core import *
import lib_b_parts
INFO = dict(slug='goldwin-front', name='Goldwin Smith Hall, front', box=(82, 84, 121, 246))
G = Local((95.65, 165.56), 2.76)            # A. D. White: u towards the hall, v north
WALK = lambda v: 8.62 + .013 * v            # west edge of the front walk
BAND = .32; V0, V1 = -2.75, 2.65; WIDE = 3.55


def ramp(x0, z0, x1, z1):
    """Plane that rises evenly from z0 at u = x0 to z1 at u = x1 (statue axes): [a, b, c] for set_level."""
    k = (z1 - z0) / (x1 - x0); return [k * G.e[0], k * G.e[1], z0 - k * x0 - k * float(G.e @ G.o)]


def build(s):
    b = More(s)
    # the survey carries the platform into the paving round it: lay the panels on planes through the clean points
    s.set_level(G.rect(-8.6, 9.2, -3.1, 3.0), ramp(-8.57, 245.83, 8.65, 247.05)); s.set_level(G.rect(2.7, 9.2, V0, V1), ramp(2.9, 246.565, 8.65, 247.05))
    U = lambda x, y: G.inv(np.stack([x, y], -1))[..., 0]; b.level(G.rect(11.5, 23.6, -20, -7), ramp(12.2, 247.215, 23.2, 247.47), U, (12.2, 15.)); b.level(G.rect(11.5, 23.6, 5.8, 60), ramp(12.2, 247.2, 23.2, 247.30), U, (12.2, 15.)); b.level(G.rect(11.5, 16.2, -7, 5.8), ramp(12.2, 247.19, 15.6, 247.40), U, (12.2, 13.6))
    terrace(b); walk(b); cafe(b); things(b); b.done()


def terrace(b):
    s = b.s; e0, e1 = WALK(V0), WALK(V1)
    west, east = G([(-8.25, V0), (-2.35, V0), (-2.35, V1), (-8.25, V1)]), G([(2.75, V0), (e0, V0), (e1, V1), (2.75, V1)])
    b.weave(west, G.turn, o=G(-8.25, V0)); b.weave(east, G.turn, o=G(e0, V0))
    # concrete band round the bricks: long single castings, a joint every 1.8 m or so
    for p, q, o in (((-8.57, V1), (WALK(V1), V1), BAND), ((WALK(V0) - .004, V0), (-8.57, V0), BAND)):
        path = G([p, q]); r = strip(path, -o, 0); s.pave(r, along(path, BAND, (1.6, 2.3), s.rng, -BAND / 2), colour=BAND_OLD, lift=.016, dirt=.2)
    path = G([(-8.25, V0), (-8.25, V1)]); s.pave(strip(path, -BAND, 0), along(path, BAND, (1.7, 2.2), s.rng, -BAND / 2), colour=BAND_OLD, lift=.016, dirt=.2)


def walk(b):
    """Front walk, 3.55 m of broomed concrete in two rows of slabs, and the brick strip between it and the steps."""
    s = b.s; v = arr([-78, -30, 20, 78]); path = G(np.stack([WALK(v), v], 1)); r = strip(path, 0, WIDE); d = path[-1] - path[0]
    b.walk_slabs(r, math.degrees(math.atan2(d[1], d[0])), (WIDE / 2, 1.83), o=path[0], colour=CONCRETE_NEW, renew=.03)
    b.weave(G([(WALK(-7) + WIDE, -7.0), (16.0, -7.0), (16.0, 5.8), (WALK(5.8) + WIDE, 5.8)]), G.turn, o=G(16., -7.))


def cafe(b):
    """Tables under the crabapples south of the portico."""
    s = b.s; r = s.rng; e = WALK(-7) + WIDE; ring = G(rounded([(e, -7.0), (22.3, -7.0), (22.3, -17.2), (17.6, -18.6), (e - .12, -18.2)], [0, 0, .5, 3, 1.2])); b.walk_slabs(ring, 90 + G.turn, (1.75, 1.75), o=G(e, -7), colour=CONCRETE_NEW, renew=.05)
    s.bed(G([(22.3, -7.0), (23.3, -7.0), (23.3, -17.2), (22.3, -17.2)]), plant='perennials', h=.4)
    for i, (u, v, n, a) in enumerate([(14.1, -9.3, 4, 20), (17.6, -9.9, 4, 55), (14.7, -13.0, 4, 5), (18.6, -13.7, 3, 80), (14.2, -16.5, 3, 40), (17.9, -16.9, 4, 15)]):
        p = G(u, v); s.put('cafe_table', *p, r.uniform(0, 90))
        for k in range(n): t = a + 360 / n * k + r.normal(0, 9); q = p + arr([math.cos(rad(t)), math.sin(rad(t))]) * (.62 + abs(r.normal(0, .12))); s.put('cafe_chair', *q, t - 90 + r.normal(0, 13))
    for v in (-8.6, -12.2, -15.6): s.put('cafe_bench', *G(21.75, v), G.turn + 90 + 180 + r.normal(0, 1.5))
    s.put('cafe_chair', *G(20.1, -11.0), G.turn + 60); s.put('cafe_bin', *G(12.9, -7.7), 0)


def things(b):
    s = b.s; s.put('bin_trash', *G(13.35, 6.75), G.turn + 3); s.put('bin_recycle', *G(14.15, 6.62), G.turn - 4)
    s.put('drain_square', *G(9.6, -24.5), G.turn, up=.016); s.put('manhole', *G(10.9, 31.0), 12, up=.016); s.put('valve_box', *G(9.2, 12.4), 0, up=.016)
    # bicycle racks in the brick apron at the south-west corner
    k = Local((132, 95), 2.2); names = list(lib_b_parts.BIKES)
    rack = k([(-19.6, 4.7), (-11.6, 4.7), (-11.6, 6.9), (-19.6, 6.9)]); b.running(rack, k.turn)
    for i in range(9): u = -19.2 + .86 * i; s.put('rack_hoop', *k(u, 5.75), k.turn, up=.014)
    for i in (0, 1, 2, 4, 5, 6, 8): u = -19.2 + .86 * i + .09 * (-1) ** i; s.put(names[int(s.rng.integers(len(names)))], *k(u, 5.62 + s.rng.normal(0, .06)), k.turn + (90 if i % 2 else -90) + s.rng.normal(0, 3), up=.014)
