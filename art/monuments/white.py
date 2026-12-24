"""Andrew Dickson White (Karl Bitter, 1915): granite plinth, steps and the terrace round it. The bronze is art/monuments/bronze.py.
Plinth measured by stereo from photographs (die 1.853 x 1.430 m, turned 2.76 degrees) and set on the lidar; terrace from the 2012 aerial.
Local axes: x east, y north, z above 246.40. He looks west, so -x is the front."""
import numpy as np
from kit import *
from helpers import *
INFO = dict(name='Andrew Dickson White', id='statue-white', origin=(95.65, 165.56, 246.40), rotation=2.76, old=True, near=30, mid=120, reach=700)
HX, HY = .9265, .715
Z = dict(brick=-.17, slab=.26, step=.41, course=.665, die=.86, top=1.955, bronze=2.03)
GRANITE = ('granite_grey', (1.12, 1.10, 1.04))


def leaf_run(b, a, c, z, h, out, n, mat, tilt=0):
    """Carved band in low relief along a to c (plan points): leaf and dart, lying on a slope of `tilt` degrees."""
    if b.lod: return
    a, c = arr(a), arr(c); L = np.linalg.norm(c - a); W = Frame.wall(a, c, z).turn(-tilt, 'x'); s = L / n; t = np.linspace(0, 1, 7); g = b.part()
    w = .47 * s * np.array([.30, .72, .98, 1.0, .82, .46, .0]); ring = np.concatenate([np.stack([w, t * h], 1), np.stack([-w, t * h], 1)[-2::-1]]); g.plate(ring, -.002, out, mat, bevel=out * .7)
    w2 = w * .52; ring = np.concatenate([np.stack([w2, h * (.10 + t * .72)], 1), np.stack([-w2, h * (.10 + t * .72)], 1)[-2::-1]]); g.plate(ring, 0, out * 1.7, mat, bevel=out * .8)
    d = .16 * s; g.plate([(s / 2 - d, h), (s / 2 - d * .35, h * .35), (s / 2, h * .12), (s / 2 + d * .35, h * .35), (s / 2 + d, h)], -.002, out * .75, mat, bevel=out * .45)
    for i in range(n): b.g.merge(g, W.at((i + .5) * s, 0, 0))


def bead_run(b, a, c, z, r, pitch, mat):
    if b.lod: return
    a, c = arr(a), arr(c); L = np.linalg.norm(c - a); n = int(round(L / pitch)); W = Frame.wall(a, c, z); g = b.part(); g.ball((0, 0, 0), r, mat, n=7, squash=1.0)
    for i in range(n): b.g.merge(g, W.at((i + .5) * L / n, 0, 0))


def fine_grain(b, k=1.7):
    """The plinths' granite has a finer grain than the shared texture: run its coordinates faster."""
    from kit.core import mat_id
    q = mat_id('granite_grey'); b.g.op = [(P, N, T * k if (M == q).all() else T, C, M, I) for P, N, T, C, M, I in b.g.op]


def plinth(b):
    G = GRANITE; die = rect(-HX, -HY, HX, HY); o = .171
    b.box(-HX - o, HX + o, -HY - o, HY + o, Z['slab'] + .1, Z['course'], G, bevel=.008, w=.55)                               # plain course
    prof = np.concatenate([[(0, 0), (.150, 0)], curve((.150, .002), (.150, .034), .95, 6), [(.136, .036), (.136, .046)], [(.128, .050)], curve((.122, .054), (.048, .126), -.16, 5), [(.044, .130), (.044, .137), (.022, .137), (.022, .150)], curve((.020, .152), (.002, .182), -.4, 4), [(0, .19)]])
    b.sweep(die, prof, G, closed=True, z=Z['course'], bevel=.002, w=.6)                                                       # carved moulding: roll, fillet, leaf band on the slope, beads, hollow
    for i in range(4):
        p, q = die[i], die[(i + 1) % 4]; d = unit(q - p); n = arr([d[1], -d[0]]); L = np.linalg.norm(q - p); leaf_run(b, p + n * .122 - d * .10, q + n * .122 + d * .10, Z['course'] + .055, .095, .0035, int(round((L + .2) / .058)), G, tilt=45); bead_run(b, p + n * .032 - d * .03, q + n * .032 + d * .03, Z['course'] + .1435, .0075, .0165, G)
    b.box(-HX, HX, -HY, HY, Z['course'], Z['top'], G, bevel=.006, w=.42, skip='du')
    prof = np.concatenate([[(0, 0), (0, .006)], curve((-.002, .006), (-.038, .058), .55, 5), [(-.04, .064), (-.04, .078), (-.2, .08)]])
    b.sweep(die, prof, G, closed=True, z=Z['top'] - .003, bevel=.002, w=.75)                                                    # top edge with its row of leaves
    for i in range(4): p, q = die[i], die[(i + 1) % 4]; d = unit(q - p); n = arr([d[1], -d[0]]); L = np.linalg.norm(q - p); leaf_run(b, p + n * .010 + d * .012, q + n * .010 - d * .012, Z['top'] + .008, .060, .0032, int(round((L - .024) / .041)), G, tilt=30)
    b.box(-HX + .05, HX - .05, -HY + .05, HY - .05, Z['top'] + .03, Z['bronze'], G, bevel=.003, w=.8)
    b.solid(rect(-HX - o, -HY - o, HX + o, HY + o), Z['slab'], 3.9)


def terrace(b):
    S = ('limestone_smooth', (.80, .77, .70)); r = b.g.rng
    # platform: 5.7 x 5.5 m of weathered blocks, front edge 0.43 m above the brick on the west
    X0, X1, Y0, Y1 = -2.62, 3.05, -2.78, 2.72
    slabs(b, X0, X1, Y0, Y1, -.75, Z['slab'], 4, 4, S, w=.8, bevel=.022)
    slabs(b, -1.98, 2.06, -1.83, 1.83, Z['slab'] - .05, Z['step'], 2, 2, GRANITE, joint=.004, w=.6, bevel=.01)
    b.walk(rect(X0, Y0, X1, Y1), Z['slab'], 'stone'); b.walk(rect(-1.98, -1.83, 2.06, 1.83), Z['step'], 'stone')
    b.solid(rect(X0, Y0, X0 + .25, Y1), -.8, Z['slab'] - .01)


def build(b):
    b.style(wall='granite_grey', trim='granite_grey'); terrace(b); plinth(b); fine_grain(b)
