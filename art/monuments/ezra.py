"""Ezra Cornell (Hermon MacNeil, 1919): granite block of two courses on the long bench. The bronze is art/monuments/bronze.py.
Sizes from the record (block 10 x 8 ft, bench about 50 ft), lidar (block top 244.10) and photographs from five sides.
Local axes: x east, y north, z above 242.82: the paving in front of the bench, lidar 242.87 at the bench to 242.79 at its edge (it was built 17 cm too low before, under the drawn ground). Seat 42 cm above it: photograph of 2013, 2.2 times lower than the block shows above the seat. He looks east, so +x is the front."""
import numpy as np
from kit import *
from helpers import *
INFO = dict(name='Ezra Cornell', id='statue-ezra', origin=(-19.80, 160.20, 242.82), rotation=2.76, old=True, near=30, mid=120, reach=700)
PINK = ('granite_grey', (1.22, 1.06, .95))
HX, HY = 1.21, 1.51
Z = dict(seat=.42, course=.93, top=1.28)
FRONT = 2.28                                            # x of the bench's nose


def bench(b, y0, y1, x0=.3, proud=0.0):
    """One length of bench: a thick seat with a rounded nose over a recessed face with a small bed mould."""
    f = FRONT + proud; w = Frame((0, 0, 0)); t = .21; s = Z['seat']
    prof = np.concatenate([[(x0, s - t)], [(f - .05, s - t)], curve((f - .05, s - t), (f, s - t + .06), .5, 3)[1:], curve((f, s - .07), (f - .07, s), .55, 5), [(x0, s)]])
    F = Frame((0, y1, 0), (1, 0, 0), (0, 0, 1)); g = b.g                                                                    # outline in the x-z plane, pushed along -y
    g.plate(prof, 0, y1 - y0, PINK, F=F, back=True, bevel=.006, w=.75)
    g.box(x0, f - .10, y0 + .004, y1 - .004, -.4, s - t + .01, PINK, bevel=.004, w=.8, skip='du')
    g.box(f - .12, f - .065, y0 + .004, y1 - .004, s - t - .055, s - t + .005, PINK, bevel=.012, w=.85)


def build(b):
    b.style(wall='granite_grey', trim='granite_grey'); r = b.g.rng; s = Z['seat']
    L = [(-7.62, -5.35), (-5.35, -3.02), (-3.02, -1.86), (1.86, 3.02), (3.02, 5.35), (5.35, 7.62)]
    for y0, y1 in L: bench(b, y0 + .003, y1 - .003, x0=.35)
    bench(b, -1.857, -.52, proud=.05); bench(b, .52, 1.857, proud=.05); bench(b, -.517, .517, proud=-.055)               # under the block the face steps forward on both sides of a short gap
    b.box(-2.2, .5, -2.85, 2.85, -.4, s - .002, PINK, bevel=.015, w=.7)                                                      # slab under and behind the block
    b.box(-HX, HX, -HY, HY, s - .01, Z['course'], PINK, bevel=.014, w=.5, tint=arr([1.0, .985, .97]))
    b.box(-HX + .025, HX - .025, -HY + .025, HY - .025, Z['course'], Z['top'], PINK, bevel=.03, w=.55, tint=arr([1.03, 1.02, 1.0]), skip='d')
    b.box(-.98, .98, -.74, .74, Z['top'] - .01, Z['top'] + .035, PINK, bevel=.02, w=.6)
    # paving in front: border slabs, brick between
    B = ('limestone_smooth', (.86, .83, .76)); x0, x1, y0, y1 = 2.0, 6.65, -8.55, 8.75; z = .0
    for a in ((x0, 3.05, y0, y1, 1, 9), (5.35, x1, y0, y1, 1, 9), (3.05, 5.35, y0, -7.25, 2, 1), (3.05, 5.35, -5.6, -4.75, 2, 1), (3.05, 5.35, 5.15, 6.45, 2, 1), (3.05, 5.35, 7.8, y1, 2, 1)): slabs(b, a[0], a[1], a[2], a[3], -.3, z, a[4], a[5], B, w=.45, bevel=.008)
    for a, c in ((-7.25, -5.6), (-4.75, 5.15), (6.45, 7.8)): b.box(3.05, 5.35, a, c, -.3, z - .004, 'brick_paver', bevel=0, w=.5, skip='dlrfb')
    b.solid(rect(.35, -7.62, FRONT + .03, 7.62), -.4, s); b.solid(rect(-2.2, -2.85, .5, 2.85), -.4, s); b.solid(rect(-HX, -HY, HX, HY), s, 4.3)
    b.walk(rect(.35, -7.62, FRONT, 7.62), s, 'stone'); b.walk(rect(-2.2, -2.85, .5, 2.85), s, 'stone'); b.walk(rect(x0, y0, x1, y1), z, 'stone')
