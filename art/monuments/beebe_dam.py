"""Beebe Lake dam at Triphammer Falls (1897, rebuilt 1951): a gravity section on an arc of 51 m radius, crest at 237.70 just under the lake (237.95),
abutment with the old intake on the south end. Arc fitted to the 2012 aerial, section and levels from the lidar.
Local axes: x east, y north, z above 229.00 (basin). The arc's centre lies downstream."""
import math
import numpy as np
from kit import *
from helpers import *
INFO = dict(name='Beebe Lake dam', id='beebe-dam', origin=(452.0, 470.0, 229.0), rotation=.001, year=1897, old=True, near=60, mid=240, reach=1600)
C = arr([414.1 - 452.0, 453.9 - 470.0]); RAD = 51.2; CREST = 8.70; A0, A1 = 1.0, 66.0; CO = ('concrete_board', (.88, .85, .78)); CS = ('concrete_smooth', (.84, .82, .76))


def foot(a):
    """Depth of rock below the crest, by the angle round the arc: deep in the middle of the falls, shallow on the north shelf."""
    return float(np.interp(a, [0, 6, 16, 30, 36, 42, 50, 66], [6.0, 8.6, 9.6, 9.6, 7.0, 4.2, 2.6, 2.4]))


def build(b):
    b.style(wall='concrete_board', trim='concrete_smooth'); g = b.g; n = [66, 26, 9][b.lod]; A = np.linspace(A0, A1, n + 1); r = g.rng
    D = np.stack([np.cos(np.radians(A)), np.sin(np.radians(A))], 1); F_ = arr([foot(a) for a in A])
    # section, from the lake side over the rounded crest and down the face, (outward from the arc's centre, height)
    cr = [(.95, -3.), (.95, -.06), (.88, -.01), (.70, .0), (.25, -.015), (-.10, -.06), (-.38, -.17), (-.60, -.34)]; m = 7 if b.lod == 0 else 2; rows = []
    for i in range(len(A)):
        q = np.linspace(0, 1, m + 1)[1:] ** .9; h = F_[i]; e = [(-.60 - (h - .34) * .56 * t - .5 * max(0, t - .8), -.34 - (h - .34) * t) for t in q]; rows.append([(RAD + o, CREST + z) for o, z in cr + e])
    S = arr(rows); P = np.concatenate([C + D[:, None] * S[:, :, :1], S[:, :, 1:]], 2)
    if b.lod == 0: P[:, 8:-1, 2] += r.normal(0, .02, P[:, 8:-1, 2].shape); P[:, 8:, :2] += D[:, None] * r.normal(0, .03, P[:, 8:, :1].shape)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, 3, :2], axis=0), axis=1))]); V = np.stack([np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) for p in P]); T = np.stack([np.broadcast_to(L[:, None], V.shape), V.max() - V], 2)
    q = np.swapaxes(P, 0, 1); g.skin(q, CO, closed=False, uvs=np.swapaxes(T, 0, 1), w=np.repeat(np.linspace(.6, .95, P.shape[1]), P.shape[0]) if False else .85)
    if b.lod == 0:                                                                                                                   # construction joints between the pours
        for a in np.arange(5, 65, 6.2):
            i = int(np.argmin(abs(A - a))); d = D[i]; t = arr([-d[1], d[0]]); W = P[i, 1:].copy(); o = np.stack([W + np.r_[t * .012, 0], W - np.r_[t * .012, 0]]); o[:, :, 2] += .006; o[:, :, :2] -= d * .006; g.skin(o, CS, closed=False, tint=arr([.4] * 3))
    # south abutment and intake: a long flat-topped wall with a deck, gate frames and a rail
    top = 10.10; b.box(11.3, 16.2, -34.0, -14.6, -1.5, top, CO, bevel=.03, w=.8, skip='d'); b.box(11.0, 16.5, -34.2, -14.4, top, top + .16, CS, bevel=.02, w=.7)
    b.box(15.4, 41.0, -22.0, -21.0, 4., top, CO, bevel=.03, w=.8, skip='d'); b.box(15.4, 41.2, -22.12, -20.88, top, top + .12, CS, bevel=.02, w=.75)
    if b.lod < 2:
        for y in np.arange(-32.6, -15.5, 2.8):                                                                                       # stop-log slots and the gate stands over them
            b.box(16.2, 16.55, y - .16, y + .16, 6.4, top, CS, bevel=.015, w=.85); b.tube([(15.7, y, top + .16), (15.7, y, top + 1.5)], .035, 'iron_black', square=True)
            if b.lod == 0 and int(y) % 2: F = Frame((15.7, y, top + 1.35), (0, 1, 0), (0, 0, 1)); b.tube(np.c_[circle(0, 0, .24, 20), np.zeros(20)], .016, 'iron_black', F=F, closed=True); [b.tube([(0, 0, 0), (.24 * math.cos(k * math.tau / 5), .24 * math.sin(k * math.tau / 5), 0)], .011, 'iron_black', F=F, n=5) for k in range(5)]
        rail(b, [(11.4, -34.0), (11.4, -14.8)], top + .16); rail(b, [(16.3, -14.8), (16.3, -20.7)], top + .16); rail(b, [(16.3, -22.3), (16.3, -34.0)], top + .16); rail(b, [(16.4, -21.05), (41.0, -21.05)], top + .12); rail(b, [(16.4, -21.95), (41.0, -21.95)], top + .12)
    # the crest dies into the abutment
    b.box(10.2, 13.2, -17.2, -14.6, 0, CREST + .5, CO, bevel=.05, w=.9, skip='d')
    b.walk(rect(11.0, -34.2, 16.5, -14.4), top + .16, 'stone'); b.walk(rect(15.4, -22.1, 41.2, -20.9), top + .12, 'stone'); b.solid(rect(11.0, -34.2, 16.5, -14.4), -2, top); b.solid(rect(15.4, -22.1, 41.2, -20.9), -2, top)


def rail(b, path, z, h=1.07):
    P = arr(path); L = np.linalg.norm(P[1] - P[0]); n = max(1, int(round(L / 1.9))); d = (P[1] - P[0]) / n
    for k in (.36, .72, h): b.tube([(*P[0], z + k), (*P[1], z + k)], .021, 'aluminium', tint=arr([.75] * 3), n=[8, 4, 3][b.lod])
    for i in range(n + 1): q = P[0] + d * i; b.tube([(*q, z), (*q, z + h)], .023, 'aluminium', tint=arr([.75] * 3), n=[8, 4, 3][b.lod]); b.lod or b.box(q[0] - .07, q[0] + .07, q[1] - .07, q[1] + .07, z, z + .012, 'aluminium', bevel=.002)
