"""Hydroelectric plant in Fall Creek gorge (1904, rebuilt 1981): rubble walls on a stained concrete base, flat gravel roof with a white coping,
steel switch frame at the east end, tailrace under the west door. Outline and heights from the lidar, faces from a photograph from the bridge.
Local axes: x east along the creek, y north into the slope, z above the water (192.50)."""
import math
import numpy as np
from kit import *
from helpers import *
INFO = dict(name='Hydroelectric plant', id='hydro-plant', origin=(-4.0, 499.9, 192.50), rotation=.001, year=1904, old=True, near=70, mid=220, reach=1400)
X0, X1, Y0, Y1 = -12.4, 12.4, -5.2, 5.2; BASE, ROOF, TOP = 3.55, 10.25, 11.15
RUB = 'llenroc_rubble'; CONC = ('concrete_board', (.92, .90, .80)); WHITE_ = ('paint_smooth', '#dfe0da'); GREY = ('paint_smooth', '#8f979c'); FR = ('paint_smooth', '#4c5a56')


def build(b):
    b.style(wall=RUB, trim='concrete_smooth', frame=FR, door=WHITE_); b.dtm = (np.full((4, 4), b.origin[2] - 2.), b.origin[0] - 200, b.origin[1] + 200, 100.)
    R = rect(X0, Y0, X1, Y1); r = b.g.rng; m = b.mass(R, top=TOP, bottom=BASE)
    k = dict(lights=(2, 3), kind='fixed', recess=.22, surround='lintel'); low = Window_(1.25, 2.05, **k); up = Window_(.62, .92, lights=(1, 2), kind='fixed', recess=.22, surround='lintel')
    S = m['S']; xs = np.linspace(3.0, S.L - 3.0, 5)
    for u in xs: S.put(low, u, BASE + 1.75)
    for u in xs: S.put(up, u - .62, BASE + 5.05); S.put(up, u + .62, BASE + 5.05)
    W = m['W']; W.put(door(2.1, 3.15, head='segmental', leaves=2, style='glazed', rows=2, surround='arch'), W.L - 3.3, BASE + .02); W.put(Window_(1.75, 1.6, lights=(3, 2), kind='fixed', recess=.22, surround='lintel'), 2.6, BASE + 1.35)
    E = m['E']; E.put(Window_(1.25, 2.05, **k), E.L / 2, BASE + 1.75)
    # base: board-marked concrete, a ledge at its top, stains from the creek
    b.box(X0 - .16, X1 + .16, Y0 - .16, Y1 + .1, -2.2, BASE, CONC, bevel=.02, w=.85, skip='d'); b.box(X0 - .2, X1 + .2, Y0 - .2, Y1 + .1, BASE - .14, BASE + .012, CONC, bevel=.02, w=.9)
    if b.lod == 0:
        for u in np.linspace(X0 + 2.4, X1 - 2.4, 8): b.box(u - .012, u + .012, Y0 - .166, Y0 - .15, -1, BASE - .15, 'concrete_smooth', bevel=0, tint=arr([.35] * 3))
        for u in (X0 + 5.1, X0 + 12.3, X1 - 3.3): b.lathe([(.055, -.1), (.055, .32), (.043, .32), (.043, .05)], 'iron_black', F=Frame((u, Y0 - .1, 1.9 + r.uniform(0, .5)), (1, 0, 0), (0, -.3, 1), None).turn(90, 'x'), seg_=12)
    # roof: gravel inside a parapet with a wide white coping
    b.box(X0 + .38, X1 - .38, Y0 + .38, Y1 - .38, ROOF - .1, ROOF, 'roof_gravel', bevel=0, skip='dlrfb'); q = [(X0 + .19, Y0 + .19), (X1 - .19, Y0 + .19), (X1 - .19, Y1 - .19), (X0 + .19, Y1 - .19)]
    for i in range(4):
        a, c = q[i], q[(i + 1) % 4]; L = math.dist(a, c); F = Frame.wall(a, c, 0); n = max(1, int(round(L / 3.05))) if b.lod == 0 else 1
        for j in range(n): u0, u1 = L * j / n - (.23 if j == 0 else -.003), L * (j + 1) / n + (.23 if j == n - 1 else -.003); b.box(u0, u1, TOP - .01, TOP + .055, -.23, .23, WHITE_, F=F, bevel=.006, w=.4)
        b.box(0, L, ROOF, TOP, -.21, -.17, ('roof_membrane', (.8, .8, .8)), F=F, bevel=0, skip='du')
    # hatch with a red rim, chimney stub, vents
    b.box(-3.1, .1, -.9, 1.35, ROOF, ROOF + .32, WHITE_, bevel=.02); b.box(-3.2, .2, -1.0, 1.45, ROOF + .32, ROOF + .37, ('paint_smooth', '#8d3b32'), bevel=.01); b.box(-3.16, .16, -.96, 1.41, ROOF + .37, ROOF + .5, WHITE_, bevel=.03)
    b.box(X0 - .35, X0 + .75, Y1 - .85, Y1 + .15, BASE + 2, TOP + 1.35, RUB, bevel=.02, w=.7); b.box(X0 - .45, X0 + .85, Y1 - .95, Y1 + .25, TOP + 1.35, TOP + 1.5, 'concrete_smooth', bevel=.02, w=.8)
    for x, y in ((3.2, 2.8), (6.0, -2.2), (-8.6, 1.4)): b.lathe([(.09, 0), (.09, .55), (.17, .6), (.17, .72), (.0, .78)], 'aluminium', F=Frame((x, y, ROOF)), seg_=[16, 8, 5][b.lod])
    frame(b); tail(b)
    b.walk(rect(X0, Y0, X1, Y1), TOP, 'roof'); b.solid(R, -2, TOP - .02)


def Window_(w, h, **k):
    from kit import Window
    return Window(w, h, 'flat', **k)


def frame(b):
    """Galvanised switch frame on the roof: lattice posts, two decks of beams, insulators, two small transformers, lines to the cliff."""
    M = 'aluminium'; T = arr([.62, .64, .66]); x0, x1, y0, y1 = 7.3, 11.0, -2.6, 3.1; z0, z1 = ROOF, ROOF + 2.7; b.box(6.6, 11.7, -3.2, 3.7, ROOF, ROOF + .22, WHITE_, bevel=.02)
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; r = .035
    for x, y in P:
        for dx in (-.1, .1): b.tube([(x + dx, y, z0), (x + dx, y, z1)], r * .7, M, square=True, tint=T)
        if b.lod == 0:
            n = 9; zz = np.linspace(z0 + .2, z1, n)
            for i in range(n - 1): s = 1 if i % 2 else -1; b.tube([(x - .1 * s, y, zz[i]), (x + .1 * s, y, zz[i + 1])], .009, M, n=4, tint=T)
    for z in (z1, z1 - .75):
        for i in range(4): a, c = P[i], P[(i + 1) % 4]; b.tube([(*a, z), (*c, z)], r, M, square=True, tint=T)
    if b.lod > 1: return
    for y in np.linspace(y0, y1, 4): b.tube([(x0 - .3, y, z1 - .02), (x1 + .3, y, z1 - .02)], r * .8, M, square=True, tint=T)
    for i, j in ((0, 1), (2, 3), (1, 2)): b.tube([(*P[i], z0 + .2), (*P[j], z1 - .75)], .016, M, n=5, tint=T); b.tube([(*P[j], z0 + .2), (*P[i], z1 - .75)], .016, M, n=5, tint=T)
    ins = [(.0, 0), (.02, 0), (.02, .02), (.055, .03), (.02, .06), (.055, .08), (.02, .11), (.055, .13), (.02, .16), (.02, .2), (0, .2)]
    for y in np.linspace(y0 + .5, y1 - .5, 6):
        b.lathe(ins, ('paint_smooth', '#5b2f22'), F=Frame((x1 + .1, y, z1)), seg_=[12, 6, 4][b.lod])
        if b.lod == 0: q = np.linspace(0, 1, 14); b.tube(np.stack([x1 + .1 + 34 * q, y + 7 * q, z1 + .2 + 26 * q - 5.5 * q * (1 - q) * 4 * .5], 1), .007, 'metal_dark', n=4)
    for y in (-1.1, 1.2):
        b.box(8.2, 9.3, y - .5, y + .5, ROOF + .3, ROOF + 1.5, GREY, bevel=.04); [b.box(8.2 - .12, 8.2, y - .42 + .12 * i, y - .39 + .12 * i, ROOF + .42, ROOF + 1.35, GREY, bevel=.004) for i in range(8) if b.lod == 0]
        for dx in (.25, .55, .85): b.lathe(ins, ('paint_smooth', '#5b2f22'), F=Frame((8.2 + dx, y, ROOF + 1.5)), seg_=[12, 6, 4][b.lod])


def tail(b):
    """Tailrace: an opening under the door, two wing walls running out into the creek, a slab over the start."""
    y0, y1 = Y0 + 1.7, Y0 + 4.9
    for y, L in ((y0, 4.4), (y1, 6.2)): b.box(X0 - L, X0 + .05, y - .28, y + .28, -2.2, 1.75, CONC, bevel=.03, w=.9, skip='d')
    b.box(X0 - 1.15, X0 + .05, y0 - .1, y1 + .1, BASE - .32, BASE - .02, CONC, bevel=.03, w=.8); b.box(X0 - .17, X0 - .155, y0 + .28, y1 - .28, -2, 2.25, 'metal_dark', bevel=0, tint=arr([.12] * 3))
    if b.lod == 0:
        y = np.array([y0 - .02, y1 + .02])
        for v in y: b.tube([(X0 - 1.1, v, BASE), (X0 - 1.1, v, BASE + 1.05)], .022, 'aluminium')
        for z in (.55, 1.05): b.tube([(X0 - .1, y[0], BASE + z), (X0 - 1.1, y[0], BASE + z), (X0 - 1.1, y[1], BASE + z), (X0 - .1, y[1], BASE + z)], .019, 'aluminium')
    b.walk(rect(X0 - 1.15, y0, X0, y1), BASE - .02, 'stone')
