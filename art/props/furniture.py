"""Street furniture of the campus, drawn from photographs taken there. Forge: $GEO art/props/furniture.py -> gen/props/furniture.glb + furniture.json
One mesh per kind and level (`lamp.0`, `lamp.1`, `lamp.2`), shared architecture vertex format; `<kind>.glow` are the parts that shine.
Every piece stands at the origin, z up, its front towards +x (a bench is sat on facing +x, a sign is read from +x)."""
import json, math, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.join(ROOT, 'art'), os.path.join(ROOT, 'art/monuments')]
from kit import *
from kit.core import soften, seg
from helpers import arcbar, slab, tone
from shapely.geometry import Polygon as Pg, box as sbox
GEN = os.path.join(ROOT, 'web/public/gen/props')
BLACK = ('paint_smooth', (.022, .022, .023)); GALV = ('aluminium', (.55, .56, .57)); CONC = 'concrete_smooth'; AGG = ('concrete_precast', (.93, .90, .84)); BROWN = ('paint_smooth', '#4a3a30'); RED = ('paint_smooth', '#8e1a1c'); WHITE_ = ('paint_smooth', '#e6e6e2'); YEL = ('paint_smooth', '#d9a514'); GREEN_ = ('paint_smooth', '#1f4a33'); BLUE_ = ('paint_smooth', '#1c3f78'); WOOD = 'wood_weathered'; STEEL = 'aluminium'
X = lambda y=0, z=0, x=0: Frame((x, y, z), (0, 1, 0), (0, 0, 1))                                                                            # a plane that faces +x: u = y, v = z


def text(g, s, y, z, h, mat, x, font='grotesk', track=.04, d=.0012, back=False):
    if g.lod: return
    F = X(y, z, x) if not back else Frame((x, y, z), (0, -1, 0), (0, 0, 1))
    for q in glyphs(s, h, font, track)[0]: g.plate(q, 0, d, mat, F=F, bevel=0)


def bolt(g, F, r=.012, h=.008, mat=GALV):
    if g.lod: return
    g.lathe([(r * 1.7, 0), (r * 1.7, h * .25), (r * 1.0, h * .25)], mat, F=F, seg_=12, bevel=0); g.plate(ngon(0, 0, r * .86, 6), 0, h, mat, F=F, bevel=.001)


def foot(g, r=.29, z=.035): g.lathe([(r + .01, -.35), (r, z - .012), (r - .012, z), (0, z)], CONC, seg_=[28, 12, 6][g.lod], w=.7)


# ---------------------------------------------------------------- light
def lamp(g, glow):
    """Lantern post of the quads and Ho Plaza, measured from a photograph of 2 May 2025 (IMG_7820-A, camera solved against the columns of Goldwin Smith, 108 to 284 px a metre).
    Pale round foot 66 cm, black cast base with a fluted bell, band of leaves and rosettes a metre up, shaft with 14 flutes 17 to 12 cm, eight-sided lantern with a crown. 4.85 m to the tip."""
    L = g.lod; s = [36, 9, 5][L]; f = .165; Z = lambda P: [(r, z + f) for r, z in P]
    if L == 2:
        g.lathe([(.33, -.05), (.30, f)], CONC, seg_=5, bevel=0); g.lathe(Z([(.246, 0), (.128, .48), (.116, .98), (.080, 1.04), (.062, 3.68), (.150, 3.76)]), BLACK, seg_=5, bevel=0, w=.4); g.lathe(Z([(.255, 4.09), (.05, 4.27), (0, 4.62)]), BLACK, seg_=5, bevel=0); K, r0, r1, z0, z1 = 5, .155, .222, 3.76, 4.09
        for k in range(K): m = (k + .5) * math.tau / K; c = math.cos(math.pi / K); F = Frame((r0 * c * math.cos(m), r0 * c * math.sin(m), z0 + f), (-math.sin(m), math.cos(m), 0), ((r1 - r0) * math.cos(m), (r1 - r0) * math.sin(m), z1 - z0)); w = [q * math.sin(math.pi / K) * .8 for q in (r0, r1)]; glow.append((F.at(0, 0, .012), [(-w[0], 0), (w[0], 0), (w[1], z1 - z0), (-w[1], z1 - z0)]))
        return
    g.lathe([(.33, -.35), (.33, f - .018), (.318, f), (0, f)], CONC, seg_=[40, 14][L], bevel=.004, w=.7)
    g.lathe(Z([(.246, 0), (.246, .10), (.238, .116), (.226, .122), (.226, .134), (.236, .142), (.241, .160), (.236, .178), (.218, .186), (.212, .200), (.204, .212)] if L == 0 else [(.246, 0), (.246, .11), (.226, .13), (.24, .16), (.206, .21)]), BLACK, seg_=s, bevel=.002, w=.5)
    n = 14; t = np.linspace(0, math.tau, n * 7 if L == 0 else 9, endpoint=False); fl = lambda d: 1 - d * np.abs(np.sin(t * n / 2)) ** .6 if L == 0 else np.ones(len(t))                      # flutes: real hollows that catch the light
    ring = lambda r, z, d: np.stack([r * fl(d) * np.cos(t), r * fl(d) * np.sin(t), np.full(len(t), z + f)], 1)
    q = np.linspace(0, 1, 7 if L == 0 else 3); g.skin([ring(.104 + .098 * (1 - a) ** 2.3, .212 + .53 * a, .10) for a in q], BLACK, w=.4)                                                            # the bell of the base
    g.lathe(Z([(.192, .19), (.192, .213), (0, .213)]), BLACK, seg_=s, bevel=0) if L == 0 else None
    g.lathe(Z([(.108, .735), (.128, .742), (.134, .755), (.128, .768), (.118, .772), (.118, .905), (.128, .910), (.134, .922), (.128, .934), (.104, .942), (.100, .975), (.110, .982), (.110, .996), (.092, 1.004)] if L == 0 else [(.11, .735), (.132, .755), (.124, .80), (.124, .90), (.134, .92), (.102, .945), (.108, .99), (.09, 1.004)]), BLACK, seg_=s, bevel=.0015, w=.5)
    if L == 0:                                                                                                                                                                  # band: rosettes with leaves between them
        for k in range(6):
            a = 60 * k; F = Frame((0, 0, f + .838)).turn(a) * Frame((.117, 0, 0), (0, 1, 0), (0, 0, 1))
            for i in range(8): g.plate(circle(0, .022, .0125, 8), -.004, .009, BLACK, F=F.turn(45 * i), bevel=.004)
            g.lathe([(.011, 0), (.009, .013), (0, .016)], BLACK, F=F, seg_=10, bevel=.001)
            for sx in (-1, 1):
                for i in range(3): o = 10 + 8.2 * i; F2 = Frame((0, 0, f + .838)).turn(a + sx * (o + 9)) * Frame((.117, 0, 0), (0, 1, 0), (0, 0, 1)); u = np.linspace(0, 1, 6); w = .010 * np.sin(np.pi * np.clip(u * .85 + .12, 0, 1)); y = -.045 + .09 * u; g.plate(np.concatenate([np.stack([w + sx * .012 * u, y], 1), np.stack([-w + sx * .012 * u, y], 1)[::-1]]), -.004, .0085, BLACK, F=F2, bevel=.003)
        for k in range(4): F = Frame((0, 0, f)).turn(45 + 90 * k).at(.226, 0, .122); bolt(g, F, .010, .014, BLACK)
        D = Frame((.1545, 0, f + .29), (0, 1, 0), (-.17, 0, 1)); g.plate(rect(-.042, 0, .042, .17), -.02, .006, BLACK, F=D, bevel=.002, corner=.006); bolt(g, D.at(0, .15, .006), .006, .005, BLACK)            # hand-hole door
    zs = np.linspace(1.0, 3.62, 6 if L == 0 else 2); g.skin([ring(lerp(.086, .062, (z - 1.0) / 2.62), z, .13) for z in zs], BLACK, w=.35)
    g.lathe(Z([(.062, 3.60), (.078, 3.612), (.083, 3.628), (.078, 3.644), (.066, 3.650), (.066, 3.662)] if L == 0 else [(.062, 3.6), (.082, 3.63), (.066, 3.66)]), BLACK, seg_=s, bevel=.0015, w=.4)
    K = 8; ci = 1 / math.cos(math.pi / K); O = lambda r, z: np.stack([[r * ci * math.cos((k + .5) * math.tau / K), r * ci * math.sin((k + .5) * math.tau / K), z + f] for k in range(K)])   # eight sides, a corner to the front
    g.skin([O(.062, 3.655), O(.064, 3.70), (O(.085, 3.725)), O(.128, 3.742)], BLACK, w=.4, smooth=30); zb, zt, rb, rt = 3.742, 4.085, .134, .196
    g.prism(ngon(0, 0, rb * ci + .010, K), zb + f, zb + f + .026, BLACK, bevel=.003, bottom=True)
    for k in range(K):
        a = (k + .5) * math.tau / K; c, d = math.cos(a), math.sin(a); e = arr([c, d, 0]); p, q_ = arr([rb * ci * c, rb * ci * d, zb + f + .02]), arr([rt * ci * c, rt * ci * d, zt + f]); g.tube([p, q_], .0095, BLACK, square=True, n=4)
        out = e * .012; P = [q_ + out + [0, 0, -.05], q_ + out * 1.6 + [0, 0, .0], q_ + e * .030 + [0, 0, .05], q_ + e * .044 + [0, 0, .095], q_ + e * .066 + [0, 0, .142]]                                              # horns of the crown lean outwards
        if L == 0: [g.tube([P[i], P[i + 1]], r, BLACK, n=6) for i, r in enumerate((.010, .0095, .008, .005))]; g.tube([p + out + [0, 0, .02], p + out * 1.3 + [0, 0, -.035], p + out * .6 + [0, 0, -.07]], .006, BLACK, n=5)
        else: g.tube([P[1], P[4]], .008, BLACK, n=3)
        m = k * math.tau / K; w = 2 * rb * math.tan(math.pi / K) - .016, 2 * rt * math.tan(math.pi / K) - .016; F = Frame(((rb - .003) * math.cos(m), (rb - .003) * math.sin(m), zb + f + .026), (-math.sin(m), math.cos(m), 0), ((rt - rb) * math.cos(m), (rt - rb) * math.sin(m), zt - zb)); h = math.hypot(rt - rb, zt - zb) - .05
        glow.append((F, [(-w[0] / 2, 0), (w[0] / 2, 0), (w[1] / 2, h), (-w[1] / 2, h)]))
    g.skin([O(rt - .002, zt - .032), O(rt + .010, zt - .032), O(rt + .014, zt + .028), O(rt + .022, zt + .034), O(rt + .020, zt + .046), O(rt - .012, zt + .058), O(.052, zt + .158), O(.034, zt + .168)], BLACK, w=.6, smooth=20)          # head band, rim, roof
    if L == 0:
        for k in range(K): a = (k + .5) * math.tau / K; e = arr([math.cos(a), math.sin(a), 0]); g.tube([e * (rt * ci - .010) + [0, 0, zt + f + .060], e * .056 + [0, 0, zt + f + .160]], .006, BLACK, n=5)                      # ribs of the roof
    g.lathe(Z([(.036, zt + .160), (.036, zt + .192), (.030, zt + .200), (.046, zt + .208), (.049, zt + .217), (.044, zt + .226), (.020, zt + .232), (.016, zt + .246), (.028, zt + .256), (.030, zt + .264), (.020, zt + .272), (.018, zt + .280), (.010, zt + .345), (.004, zt + .415), (0, zt + .418)] if L == 0 else [(.036, zt + .16), (.034, zt + .2), (.048, zt + .217), (.018, zt + .24), (.028, zt + .26), (.004, zt + .41), (0, zt + .418)]), BLACK, seg_=[20, 7][L], bevel=.001, w=.6)


def street(g, glow):
    """Road light: tapered aluminium pole on a bolted base, curved arm, flat LED head."""
    L = g.lod; h = 8.6; s = [20, 8, 5][L]; g.lathe([(.27, -.4), (.27, .10), (.25, .13), (0, .13)], CONC, seg_=s, w=.7); g.lathe([(.105, .13), (.055, h)], GALV, seg_=s, w=.4)
    if L == 0:
        g.prism(rect(-.17, -.17, .17, .17), .13, .16, GALV, bevel=.004)
        for a in (-1, 1):
            for b in (-1, 1): g.lathe([(.013, .16), (.013, .215), (0, .215)], GALV, F=Frame((a * .125, b * .125, 0)), seg_=8, bevel=0); g.plate(ngon(0, 0, .022, 6), .16, .185, GALV, F=Frame((a * .125, b * .125, 0)), bevel=.002)
        g.plate(rect(-.05, 0, .05, .22), 0, .006, GALV, F=X(0, .55, .099), bevel=.002, corner=.01)
    q = np.linspace(0, 1, [14, 6, 3][L]); g.tube(np.stack([.05 + 1.85 * q, 0 * q, h - .55 + .62 * np.sin(q * math.pi / 2)], 1), .03, GALV, n=[10, 5, 3][L]); g.lathe([(.066, h - .62), (.07, h - .6), (.07, h - .5), (.066, h - .48)], GALV, seg_=s)
    R = [(1.80, -.055), (1.95, -.13), (2.42, -.14), (2.50, -.10), (2.50, .10), (2.42, .14), (1.95, .13), (1.80, .055)]; g.prism(R, h + .02, h + .085, ('paint_smooth', '#8d9194'), bevel=.012, bottom=True); glow.append((Frame((2.20, 0, h + .018), (1, 0, 0), (0, -1, 0)), rect(-.2, -.10, .2, .10)))
    if L == 0: [g.box(1.98 + .055 * i, 2.0 + .055 * i, -.10, .10, h + .083, h + .108, ('paint_smooth', '#8d9194'), bevel=.002) for i in range(8)]


def bluelight(g, glow):
    """Emergency phone: weathered swan-neck pole, caged blue lamp hanging from it, yellow telephone box."""
    L = g.lod; P = ('metal_dark', (1.55, 1.5, 1.42)); s = [16, 8, 5][L]; g.lathe([(.23, -.4), (.23, .02), (.215, .035), (0, .035)], CONC, seg_=s, w=.7); h = 3.95; q = np.linspace(0, math.pi, [16, 8, 4][L]); r = .30
    g.tube(np.concatenate([[(0, 0, .03), (0, 0, 2.2)], np.stack([r - r * np.cos(q), 0 * q, h + r * np.sin(q)], 1), [(2 * r, 0, h - .16)]]), .045, P, n=[14, 7, 4][L], w=.6)
    if L == 0:
        g.prism(ngon(0, 0, .11, 24), .03, .045, P, bevel=.003); [bolt(g, Frame((0, 0, .045)).turn(45 + 90 * k).at(.082, 0, 0), .009, .010) for k in range(4)]
        for z in (1.18, 1.52): arcbar(g, arr([0, 0, z]), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0, 360, [(.045, -.012), (.049, -.012), (.049, .012), (.045, .012)], STEEL, n=20, caps=False)
    F = Frame((2 * r, 0, h - .16)); c = ('paint_smooth', '#7e7f7b')                                                                                            # vapour-tight fitting: cast head, ring, jar, cage
    g.lathe([(0, .03), (.045, .03), (.05, .0), (.085, -.02), (.105, -.045), (.108, -.09), (.095, -.10)][::-1], c, F=F, seg_=s, bevel=.003); jar = [(0, -.275), (.038, -.268), (.058, -.24), (.062, -.20), (.062, -.10)]; glow.append(('lathe', F, jar, [18, 10, 6][L]))
    if L == 0:
        for k in range(6): a = k * math.tau / 6; ca, sa = math.cos(a), math.sin(a); g.tube([F.p((x * ca, x * sa, z)) for x, z in ((.080, -.095), (.080, -.22), (.062, -.275), (.02, -.298), (0, -.30))], .0032, c, n=5)
        for z in (-.15, -.21): g.tube(np.c_[circle(2 * r, 0, .080, 24), np.full(24, h - .16 + z)], .0032, c, n=5, closed=True)
    B = X(0, 1.35, .062); g.box(.045, .20, -.15, .15, 1.15, 1.56, YEL, bevel=.012, w=.4)
    if L == 0:
        g.plate(rect(-.125, -.17, .125, .185), 0, .004, YEL, F=X(0, 1.35, .20), bevel=.002, corner=.008); g.box(.198, .206, .128, .146, 1.26, 1.44, STEEL, bevel=.002); g.plate(rect(-.07, -.10, .07, .02), 0, .003, STEEL, F=X(0, 1.35, .204), bevel=.001); g.lathe([(.020, 0), (.020, .010), (.017, .014), (0, .014)], RED, F=X(0, 1.31, .207), seg_=20, bevel=.001)
        for i in range(5): g.box(.2068, .2078, -.05, .05, 1.345 + i * .0045, 1.3465 + i * .0045, 'metal_dark', bevel=0)
        text(g, 'EMERGENCY', 0, 1.485, .026, BLACK, .2042, 'grotesk'); text(g, 'PUSH FOR HELP', 0, 1.445, .014, BLACK, .2042, 'grotesk'); g.tube([(.0, -.03, 1.16), (.03, -.045, 1.10), (.0, -.05, .9)], .009, 'metal_dark', n=6)


# ---------------------------------------------------------------- seats and tables
def bench_steel(g, glow):
    """Black steel-rib bench: every rib runs from the rolled top of the back over the seat to the rolled front."""
    L = g.lod; W = 1.86; P = np.concatenate([[(-.335, .855), (-.350, .872), (-.342, .892), (-.318, .896), (-.302, .880)], [(-.255, .70), (-.215, .56), (-.185, .485), (-.150, .445), (-.09, .428), (.0, .430), (.12, .438), (.21, .440)], [(.243, .428), (.255, .398), (.240, .372), (.214, .368)]]) + [.02, 0]
    n = [27, 13, 5][L]; w = [.038, .055, .22][L]; q = P if L == 0 else P[[4, 6, 8, 12, 14]] if L == 1 else P[[4, 8, 12]]
    for i in range(n):
        y = -W / 2 + .07 + (W - .14) * i / (n - 1); D = np.gradient(q, axis=0); N = unit(np.stack([-D[:, 1], D[:, 0]], 1)); t = .0045; A, B = q + N * t, q - N * t
        if L == 0: g.plate(Pg(np.concatenate([A, B[::-1]])).buffer(0), -w / 2, w / 2, BLACK, F=Frame((0, y, 0), (1, 0, 0), (0, 0, 1)), back=True, bevel=.0015, w=.4)
        else: g.skin([np.c_[q[:, 0], np.full(len(q), y - w / 2), q[:, 1]], np.c_[q[:, 0], np.full(len(q), y + w / 2), q[:, 1]]], BLACK, closed=False, w=.4)
    for y in (-W / 2, 0, W / 2) if L < 2 else (-W / 2, W / 2):
        b = [(-.33, 0), (-.27, .40), (-.23, .47), (-.315, .86)]; g.tube([(x + .0, y, z) for x, z in b], .017, BLACK, square=True); g.tube([(.24, y, 0), (.20, y, .405), (-.20, y, .405)], .017, BLACK, square=True)
        if y and L < 2: g.tube([(-.285, y, .66), (.10, y, .675), (.20, y, .65), (.235, y, .58), (.215, y, .42)], .016, BLACK, n=[10, 5, 3][L])
        for x in (-.33, .24) if L == 0 else (): g.prism(ngon(x, y, .035, 16), 0, .008, BLACK, bevel=.002)
    for x, z in ((.18, .418), (-.17, .43), (-.29, .80)) if L < 2 else (): g.tube([(x, -W / 2, z - .01), (x, W / 2, z - .01)], .011, BLACK, n=[8, 4, 3][L])


def bench_wood(g, glow):
    """Memorial bench: weathered hardwood slats, turned-down arms, a small plate on the back."""
    L = g.lod; W = 1.80; r = g.rng
    for y in (-W / 2 + .035, W / 2 - .035) + ((0.,) if L == 0 else ()):
        k = .035; B = [(-.30, 0), (-.235, 0), (-.225, .44), (-.32, .90), (-.375, .885), (-.285, .44)]; g.plate(B, -k, k, WOOD, F=Frame((0, y, 0), (1, 0, 0), (0, 0, 1)), back=True, bevel=.005, tint=tone(g, .1)); g.box(-.27, .24, y - .025, y + .025, .335, .40, WOOD, bevel=.005, tint=tone(g, .1))
        if y: g.box(.205, .27, y - k, y + k, 0, .60, WOOD, bevel=.005, tint=tone(g, .1)); g.plate([(-.335, 0), (.30, 0), (.315, .018), (.29, .038), (-.34, .038)], -.045, .045, WOOD, F=Frame((0, y, .60), (1, 0, 0), (0, 0, 1)), back=True, bevel=.006, tint=tone(g, .1)); L or g.box(-.25, .22, y - .022, y + .022, .12, .17, WOOD, bevel=.005)
    for i in range([6, 6, 2][L]): x = -.205 + i * (.088 if L < 2 else .30); g.box(x, x + (.068 if L < 2 else .28), -W / 2, W / 2, .40, .424 - .004 * abs(i - 2.5) * 0, WOOD, bevel=.005, tint=tone(g, .12), w=.5)
    F = Frame((-.262, 0, .47), (0, 1, 0), (-.20, 0, .98))
    for i in range([5, 5, 1][L]): v = i * .082; g.box(-W / 2 + .07, W / 2 - .07, v, v + (.064 if L < 2 else .4), -.004, .018, WOOD, F=F, bevel=.004, tint=tone(g, .12), w=.45)
    if L == 0:
        g.box(-.075, .075, .175, .222, .018, .0205, 'bronze_patina', F=F, bevel=.001, tint=arr([1.9, 1.7, 1.3])); [g.box(-.05 + r.uniform(0, .012), .05 - r.uniform(0, .012), .185 + i * .010, .1885 + i * .010, .0205, .0209, 'metal_dark', F=F, bevel=0) for i in range(3)]
        for y in (-W / 2 + .035, 0, W / 2 - .035):
            for i in range(6): g.lathe([(.006, .4242), (.006, .4252), (0, .4252)], STEEL, F=Frame((-.171 + i * .088, y, 0)), seg_=8, bevel=0)


def picnic(g, glow):
    L = g.lod
    for i in range([5, 5, 1][L]): w = .145 if L < 2 else .77; y = -.385 + i * .157; g.box(-.92, .92, y, y + w, .715, .755, WOOD, bevel=.005, tint=tone(g, .12), w=.5)
    for s in (-1, 1):
        for i in range([2, 2, 1][L]): w = .14 if L < 2 else .29; y = s * .60 + (i * .152 if s > 0 else -i * .152 - w); g.box(-.92, .92, y, y + w, .415, .452, WOOD, bevel=.005, tint=tone(g, .12), w=.5)
    for x in (-.62, .62):
        g.box(x - .02, x + .02, -.80, .80, .345, .415, WOOD, bevel=.004); g.box(x - .02, x + .02, -.36, .36, .645, .715, WOOD, bevel=.004)
        for s in (-1, 1): g.plate([(s * .62, 0), (s * .72, 0), (s * .32, .715), (s * .22, .715)], -.02, .02, WOOD, F=X(0, 0, x + .04), back=True, bevel=.004); L or [bolt(g, X(s * y, z, x + .06), .009, .006) for y, z in ((.46, .38), (.30, .68))]


# ---------------------------------------------------------------- bins, racks, bollards
def bins(g, glow):
    """Pair by the hall doors: aggregate panels in a brown frame; litter with an open hood, cans and bottles through a round hole."""
    L = g.lod; w = .56
    for k, y in enumerate((-w / 2 - .012, w / 2 + .012)):
        a, b = y - w / 2, y + w / 2; g.box(-.27, .27, a + .012, b - .012, .05, .80, AGG if L else ('concrete_precast', (.90, .86, .80)), bevel=.006, w=.4); g.box(-.29, .29, a, b, 0, .055, BROWN, bevel=.008); g.box(-.29, .29, a, b, .795, .85, BROWN, bevel=.008)
        for sx in (-1, 1):
            for sy in (-1, 1): g.box(sx * .29 - (.05 if sx > 0 else 0), sx * .29 + (0 if sx > 0 else .05), y + sy * w / 2 - (.05 if sy > 0 else 0), y + sy * w / 2 + (0 if sy > 0 else .05), .05, .80, BROWN, bevel=.008)
        H = Pg(np.concatenate([[(a, .85), (b, .85), (b, 1.10)], np.stack([np.linspace(b - .02, a + .02, 7), 1.125 + .035 * np.sin(np.linspace(0, math.pi, 7))], 1), [(a, 1.10)]])); hole = sbox(a + .07, .915, b - .07, 1.075) if k == 0 else Pg(circle(y, .99, .068, 24 if L == 0 else 8))
        for sx in (-1, 1): F = Frame((sx * .29, 0, 0), (0, 1, 0), (0, 0, 1)) if sx > 0 else Frame((sx * .29, 0, 0), (0, -1, 0), (0, 0, 1)); S = H if sx > 0 else shapely_mirror(H); h = hole if sx > 0 else shapely_mirror(hole); g.plate(S.difference(h), -.03, 0, BROWN, F=F, bevel=.004, back=True); g.plate(h, -.09, -.06, ('paint_smooth', (.008, .008, .008)), F=F, sides=False, bevel=0)
        g.box(-.26, .26, a, a + .025, .85, 1.10, BROWN, bevel=.004); g.box(-.26, .26, b - .025, b, .85, 1.10, BROWN, bevel=.004); q = np.linspace(0, 1, 7); g.skin([np.c_[np.full(7, x), lerp(a, b, q), 1.10 + .025 * (q > .02) * (q < .98) + .035 * np.sin(q * math.pi)] for x in (-.292, .292)], BROWN, closed=False, w=.5)
        if L == 0 and k: g.plate(sbox(a + .05, .858, b - .05, .905), 0, .0012, ('paint_smooth', '#3b2e27'), F=X(0, 0, .29), bevel=0); text(g, 'PLEASE RECYCLE', y + .02, .889, .015, WHITE_, .2914); text(g, 'CANS AND BOTTLES', y + .02, .869, .015, WHITE_, .2914)
        if L == 0: g.box(.268, .276, y - .10, y + .10, .30, .56, ('paint_smooth', '#4a3a30'), bevel=.002) if k else None


def shapely_mirror(g):
    from shapely.affinity import scale
    return scale(g, -1, 1, origin=(0, 0))


def rack(g, glow):
    """One staple: bent black pipe on flanges."""
    L = g.lod; q = np.linspace(0, math.pi / 2, [7, 4, 2][L]); r = .11; w, h = .40, .86; P = np.concatenate([[(0, -w, 0)], np.stack([0 * q, -w + r - r * np.cos(q), h - r + r * np.sin(q)], 1), np.stack([0 * q, w - r + r * np.sin(q), h - r + r * np.cos(q)], 1), [(0, w, 0)]]); g.tube(P, .0245, BLACK, n=[12, 6, 4][L], w=.45); g.tube([(0, -w, .32), (0, w, .32)], .0165, BLACK, n=[10, 5, 3][L])
    if L == 0:
        for y in (-w, w): g.prism(ngon(0, y, .062, 20), 0, .009, BLACK, bevel=.002); [bolt(g, Frame((0, y, .009)).turn(60 * k + 30).at(.046, 0, 0), .0055, .006) for k in (0, 2, 4)]


def bollard(g, glow, sign=None):
    """Square aggregate post at the ends of Ho Plaza."""
    a = .185; g.box(-a, a, -a, a, -.3, .93, ('concrete_precast', (1.12, 1.09, 1.03)), bevel=.018, w=.5)
    if g.lod < 2 and sign:
        c, L, bd = sign; g.plate(rect(-.135, -.19, .135, .19), 0, .003, bd, F=X(0, .67, a), corner=.018, bevel=.001); g.plate(rect(-.125, -.18, .125, .18), .003, .0036, c, F=X(0, .67, a), corner=.014, bevel=0, sides=False)
        for s, v, h, m in L: text(g, s, 0, .67 + v, h, m, a + .0036, 'grotesk')
        if g.lod == 0 and len(L) == 2:                                                                                                          # bicycle
            for y in (-.052, .056): g.plate(Pg(circle(y, -.025, .040, 28)).difference(Pg(circle(y, -.025, .033, 28))), .0036, .0044, BLACK, F=X(0, .67, a), bevel=0)
            for p, q in (((-.052, -.025), (-.028, .028)), ((-.028, .028), (.034, .028)), ((.034, .028), (.056, -.025)), ((-.052, -.025), (.0, -.028)), ((.0, -.028), (.034, .028)), ((.0, -.028), (-.030, .040)), ((-.043, .042), (-.018, .042)), ((.034, .028), (.030, .050)), ((.030, .050), (.048, .055))): d = unit(arr(q) - p) * .0032; n = arr([-d[1], d[0]]); g.plate([p - n, q - n, q + n, p + n], .0036, .0044, BLACK, F=X(0, .67, a), bevel=0)


# ---------------------------------------------------------------- signs
def post(g, h, mat=GALV):
    """Perforated square sign post."""
    a = .025; g.box(-a, a, -a, a, -.3, h, mat, bevel=.003, w=.5)
    if g.lod == 0:
        for z in np.arange(.10, h - .04, .0508): [g.plate(circle(0, z, .0055, 8), 0, .0005, 'metal_dark', F=F, bevel=0, sides=False) for F in (X(0, 0, a), Frame((-a, 0, 0), (0, -1, 0), (0, 0, 1)))]


def stop(g, glow):
    post(g, 2.75); R = .375; O = ngon(0, 2.35, R, 8, turn=0); F = X(0, 0, .027); g.plate(O, 0, .003, STEEL, F=F, back=True, bevel=.0008); g.plate(O, .003, .0034, WHITE_, F=F, sides=False, bevel=0); g.plate(ngon(0, 2.35, R - .017, 8), .0034, .0038, RED, F=F, sides=False, bevel=0)
    if g.lod < 2: [g.plate(q, .0038, .0042, WHITE_, F=X(0, 2.35, .027), bevel=0, sides=False) for q in glyphs('STOP', .255, 'grotesk', .05)[0]]
    for z in (2.16, 2.54) if g.lod == 0 else (): bolt(g, X(0, z, .031), .007, .005)


def parking(g, glow):
    """Reserved parking, as beside Morrill Hall."""
    post(g, 2.35, ('metal_dark', (1.3, 1.3, 1.3))); F = X(0, 0, .027); g.plate(rect(-.152, 1.78, .152, 2.24), 0, .003, STEEL, F=F, back=True, bevel=.001, corner=.02); g.plate(rect(-.148, 1.784, .148, 2.236), .003, .0034, WHITE_, F=F, sides=False, bevel=0, corner=.018); g.plate(rect(-.152, 1.63, .152, 1.765), 0, .003, WHITE_, F=F, back=True, bevel=.001, corner=.02)
    for s, z, h, m in (('RESERVED', 2.19, .036, BLUE_), ('PARKING', 2.14, .036, BLUE_), ('AT ALL TIMES', 1.875, .021, BLUE_), ('TOW-AWAY ZONE', 1.835, .021, BLUE_), ('C.U. PERMIT', 1.725, .024, BLUE_), ('REQUIRED', 1.685, .024, BLUE_)): text(g, s, 0, z, h, m, .0304, 'grotesk')
    if g.lod < 2:
        G = X(0, 2.005, .0304); g.plate(rect(-.072, -.085, .072, .085), 0, .0005, BLUE_, F=G, bevel=0, sides=False, corner=.01); W = Pg(circle(.004, -.028, .040, 24)).difference(Pg(circle(.004, -.028, .031, 24))).difference(sbox(.012, -.01, .1, .1)); g.plate(W, .0006, .001, WHITE_, F=G, bevel=0, sides=False)
        g.plate(circle(-.008, .062, .0105, 14), .0006, .001, WHITE_, F=G, bevel=0, sides=False); g.plate([(-.016, .046), (-.003, .046), (.0, .014), (.030, .014), (.048, -.040), (.060, -.036), (.040, .022), (-.0165, .022)][:8], .0006, .001, WHITE_, F=G, bevel=0, sides=False)


def busstop(g, glow):
    post(g, 2.9); F = X(0, 0, .027); T = ('paint_smooth', '#1d6f8c'); g.plate(rect(-.17, 2.28, .17, 2.84), 0, .003, T, F=F, back=True, bevel=.001, corner=.02)
    if g.lod < 2: G = X(0, 2.66, .030); g.plate(rect(-.10, -.055, .10, .075), 0, .0006, WHITE_, F=G, bevel=0, sides=False, corner=.012); [g.plate(rect(x, .01, x + .04, .055), .0006, .001, T, F=G, bevel=0, sides=False) for x in (-.085, -.04, .005, .05)]; [g.plate(circle(y, -.055, .017, 16), .0006, .001, WHITE_, F=G, bevel=0, sides=False) for y in (-.055, .055)]
    text(g, 'BUS', 0, 2.50, .060, WHITE_, .0302); text(g, 'STOP', 0, 2.42, .050, WHITE_, .0302); g.plate(rect(-.12, 1.35, .12, 1.80), 0, .012, 'metal_dark', F=F, bevel=.003); g.plate(rect(-.108, 1.362, .108, 1.788), .012, .0125, WHITE_, F=F, bevel=0, sides=False)
    if g.lod == 0: [g.plate(rect(-.095, 1.755 - .016 * i, -.095 + g.rng.uniform(.10, .19), 1.7585 - .016 * i), .0125, .0129, ('paint_smooth', '#3a3a3c'), F=F, bevel=0, sides=False) for i in range(23)]


def board(g, glow):
    """Notice board: two posts, a roofed case, layers of posters pinned over one another."""
    L = g.lod; r = np.random.default_rng(4); G = ('paint_smooth', '#23282a')
    for y in (-.98, .98): g.box(-.045, .045, y - .045, y + .045, -.3, 2.22, G, bevel=.006, w=.5)
    g.box(-.05, .05, -.94, .94, .92, 2.06, ('wood_weathered', (.9, .82, .7)), bevel=.006); g.box(-.062, .062, -.945, .945, .86, .93, G, bevel=.006); g.box(-.062, .062, -.945, .945, 2.04, 2.12, G, bevel=.006); g.plate([(-.24, 2.14), (.24, 2.14), (.24, 2.165), (0, 2.29), (-.24, 2.165)], -1.10, 1.10, ('standing_seam', (.5, .52, .54)), F=Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), back=True, bevel=.005)
    if L > 1: return
    C = ['#f2efe6', '#f2efe6', '#e9d9a8', '#c8d8df', '#e3b7a3', '#b31b1b', '#f0d04a', '#2f6d8f', '#4d8a5a', '#f5f5f2', '#d86f3a', '#3b3b46']
    for side in (1, -1):
        F = Frame((.05 * side, 0, 0), (0, side, 0), (0, 0, 1)); z = 0
        for i in range(40 if L == 0 else 16):
            w, h = [(.216, .279), (.279, .432), (.14, .216), (.279, .216)][r.integers(4)]; x, y = r.uniform(-.90, .90 - w), r.uniform(.95, 2.02 - h); a = r.normal(0, 1.6); c = C[r.integers(len(C))]; z += .0007; Q = F.at(x + w / 2, y + h / 2, z).turn(a); g.plate(rect(-w / 2, -h / 2, w / 2, h / 2), 0, .0004, ('paint_smooth', c), F=Q, sides=False, bevel=0)
            if L: continue
            dark = sum(rgb(c)) > .6; ink = ('paint_smooth', '#26262a' if dark else '#f0ede2'); m = w * .09; y0 = h / 2 - h * .09; hh = h * r.uniform(.07, .13); g.plate(rect(-w / 2 + m, y0 - hh, w / 2 - m * r.uniform(1, 3), y0), .0004, .0006, ink, F=Q, sides=False, bevel=0); y1 = y0 - hh - h * .05
            if r.random() < .55: k = h * r.uniform(.25, .4); g.plate(rect(-w / 2 + m, y1 - k, w / 2 - m, y1), .0004, .0006, ('paint_smooth', C[r.integers(len(C))]), F=Q, sides=False, bevel=0); y1 -= k + h * .05
            while y1 > -h / 2 + h * .12: g.plate(rect(-w / 2 + m, y1 - h * .016, w / 2 - m * r.uniform(1, 4.5), y1), .0004, .0006, ink, F=Q, sides=False, bevel=0); y1 -= h * .045
            for sx in (-1, 1): g.lathe([(.0045, .0006), (.004, .005), (0, .0055)], ('paint_smooth', ['#c0392b', '#2c6fbb', '#e8e8e8', '#e0b020'][r.integers(4)]), F=Q.at(sx * w * .42, h * .46, 0), seg_=7, bevel=0)


def hydrant(g, glow):
    L = g.lod; s = [24, 10, 6][L]; R = ('paint_smooth', '#a3211f'); g.lathe([(.155, 0), (.155, .028), (.105, .035), (.098, .06), (.098, .44), (.128, .455), (.128, .505), (.118, .51), (.122, .53), (.112, .58), (.088, .625), (.050, .655), (.030, .665), (.030, .70), (0, .70)], R, seg_=s, bevel=.003, w=.45)
    if L == 0:
        [bolt(g, Frame((0, 0, .028)).turn(45 * k).at(.130, 0, 0), .009, .012, R) for k in range(8)]; [bolt(g, Frame((0, 0, .505)).turn(45 * k + 20).at(.118, 0, 0), .0075, .010, R) for k in range(8)]; g.plate(ngon(0, 0, .017, 5), .70, .735, R, F=Frame((0, 0, 0)), bevel=.003)
    for a, z, r_, l in ((0, .36, .058, .165), (90, .38, .040, .155), (-90, .38, .040, .155)):
        F = Frame((0, 0, z)).turn(a) * Frame((.08, 0, 0), (0, 1, 0), (0, 0, 1)); g.lathe([(r_ * .86, 0), (r_ * .86, l - .10), (r_ * 1.15, l - .095), (r_ * 1.15, l - .04), (r_ * .9, l - .025), (0, l - .025)], ('paint_smooth', '#d8d6cc'), F=F, seg_=s, bevel=.002); L or g.plate(ngon(0, 0, .014, 5), l - .025, l + .002, ('paint_smooth', '#d8d6cc'), F=F, bevel=.002)
    if L == 0: q = np.linspace(0, 1, 9); [g.tube(np.stack([.10 + .02 * q, sy * (.09 + .06 * q), .40 - .10 * np.sin(q * math.pi) - .02 * q], 1), .003, 'metal_dark', n=4) for sy in (-1, 1)]


def postbox(g, glow):
    B = ('paint_smooth', '#1f3f7a'); q = np.linspace(0, math.pi, [14, 7, 4][g.lod]); S = np.concatenate([[(-.255, .16), (.255, .16)], np.stack([.255 * np.cos(q), .98 + .255 * np.sin(q)], 1)]); g.plate(S, -.255, .255, B, F=X(0, 0, 0) if False else Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), back=True, bevel=.012, w=.4)
    for x in (-.21, .21):
        for y in (-.21, .21): g.box(x - .025, x + .025, y - .02, y + .02, 0, .17, B, bevel=.003)
    if g.lod == 0:
        g.box(.250, .268, -.20, .20, .99, 1.055, B, bevel=.004); g.tube([(.262, -.12, 1.03), (.300, -.12, 1.03), (.300, .12, 1.03), (.262, .12, 1.03)], .008, B, n=8); g.plate(rect(-.17, -.24, .17, .24), 0, .006, B, F=X(0, .52, .255), bevel=.003, corner=.01); bolt(g, X(.14, .52, .261), .007, .004, STEEL)
        text(g, 'U.S. MAIL', 0, .86, .045, WHITE_, .2555); g.plate(rect(-.07, -.05, .07, .05), 0, .001, WHITE_, F=X(0, .60, .2615), bevel=0)
        for i in range(5): g.box(.2624, .2628, -.055, .055 - .02 * (i % 2), .575 + .012 * i, .580 + .012 * i, 'metal_dark', bevel=0)


def flagpole(g, glow):
    """White pole, truck and gilt ball, halyard on its cleat."""
    L = g.lod; h = 15.0; g.lathe([(.36, -.3), (.36, .10), (.33, .14), (0, .14)], 'granite_grey', seg_=[28, 12, 8][L]); g.lathe([(.115, .14), (.115, 2.0), (.10, 5.5), (.055, h - .1), (.075, h - .08), (.075, h), (0, h)], WHITE_, seg_=[20, 8, 5][L], w=.4); g.ball((0, 0, h + .13), .13, 'gold_leaf', n=[16, 8, 5][L]); g.lathe([(.17, .14), (.165, .17), (.12, .24)], WHITE_, seg_=[20, 8, 5][L])
    if L < 2: g.tube([(.13, .03, 1.2), (.115, .02, 6.), (.085, .01, h - .15)], .004, ('paint_smooth', '#d9d4c6'), n=4); g.tube([(.13, -.03, 1.2), (.115, -.02, 6.), (.085, -.01, h - .15)], .004, ('paint_smooth', '#d9d4c6'), n=4); g.tube([(.125, 0, 1.06), (.125, 0, 1.34)], .008, STEEL, n=6)


KINDS = dict(lamp=lamp, street=street, bluelight=bluelight, bench=bench_steel, benchwood=bench_wood, picnic=picnic, bins=bins, rack=rack, stop=stop, parking=parking, busstop=busstop, board=board, hydrant=hydrant, postbox=postbox, flagpole=flagpole,
             bollard=lambda g, w: bollard(g, w, (WHITE_, [('EMERGENCY', .09, .030, RED), ('VEHICLES', .02, .030, RED), ('ONLY', -.05, .030, RED)], RED)), bollardbike=lambda g, w: bollard(g, w, (('paint_smooth', '#e2b61c'), [('SHARED', .125, .032, BLACK), ('WALKWAY', -.13, .032, BLACK)], BLACK)))


def main():
    M, info, glows = [], {}, []
    for kind, fn in KINDS.items():
        for lod in (0, 1, 2):
            g = Geo(lod, 7, .35, .006); g.default = CONC; g.sty = {}; w = []; fn(g, w); o = 0; I = []
            for c in g.op: I.append(c[5] + o); o += len(c[0])
            P, N, T, C, Q = (np.concatenate([c[k] for c in g.op]) for k in range(5)); I = np.concatenate(I); A = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1); I = I[A > 1e-8]
            key = np.concatenate([np.round(P * 5000), np.round(N * 100), np.round(T * 1000), np.round(C * 255), Q[:, None]], 1).astype(np.int64); u = np.unique(I); _, f, inv = np.unique(key[u], axis=0, return_index=True, return_inverse=True); m = np.zeros(len(P), int); m[u] = inv.ravel(); k = u[f]; M.append((f'{kind}.{lod}', P[k], N[k], T[k], np.clip(C[k], 0, 1), Q[k], m[I])); info.setdefault(kind, dict(tris=[], h=0))['tris'].append(len(I)); info[kind]['h'] = round(float(max(info[kind]['h'], P[:, 2].max())), 2)
            if w and (lod < 2 or kind == 'lamp'):
                h = Geo(lod, 7, 0, 0); h.default = 'paint_smooth'
                for q in w:
                    if q[0] == 'lathe': h.lathe(q[2], 'paint_smooth', F=q[1], seg_=q[3], bevel=0, smooth=80)
                    else: h.plate(q[1], 0, 0.0001, 'paint_smooth', F=q[0], sides=False, bevel=0)
                o = 0; I = []
                for c in h.op: I.append(c[5] + o); o += len(c[0])
                P, N, T, C, Q = (np.concatenate([c[k] for c in h.op]) for k in range(5)); M.append((f'{kind}glow.{lod}', P, N, T, C, Q, np.concatenate(I)))
    raw = os.path.join(GEN, 'furniture.glb.raw'); os.makedirs(GEN, exist_ok=True); spec = dict(meshes=[], out=os.path.join(GEN, 'furniture.glb')); blob = []; off = 0
    def put(a, t): nonlocal off; a = np.ascontiguousarray(a, t); q = a.tobytes(); q += b'\0' * (-len(q) % 4); blob.append(q); r = off; off += len(q); return dict(offset=r, n=1 if a.ndim == 1 else a.shape[1], t=np.dtype(t).name)
    ax = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    for n, P, N, T, C, Q, I in M: spec['meshes'].append(dict(name=n, count=len(P), index=dict(put(I.ravel(), 'u4'), count=I.size), attributes=dict(POSITION=put(ax(P), 'f4'), NORMAL=put(ax(N), 'f4'), TEXCOORD_0=put(T, 'f4'), COLOR_0=put(np.round(C * 255), 'u1'), _MATID=put(Q, 'u1'))))
    open(raw, 'wb').write(b''.join(blob)); json.dump(spec, open(raw + '.json', 'w')); r = subprocess.run(['node', os.path.join(ROOT, 'art/kit/pack.mjs'), raw], capture_output=True, text=True); os.remove(raw); os.remove(raw + '.json'); r.returncode and sys.exit(r.stderr[-900:])
    json.dump(dict(v=int(time.time()), kinds=info), open(os.path.join(GEN, 'furniture.json'), 'w'), separators=(',', ':')); print('furniture', os.path.getsize(spec['out']) // 1024, 'KB'); [print(f"  {k:12s} {v['tris']}  {v['h']} m") for k, v in info.items()]


if __name__ == '__main__': main()
