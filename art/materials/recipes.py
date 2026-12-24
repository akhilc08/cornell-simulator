"""One recipe per material name in art/materials.json. fn(m, t) -> Mat, m = the json entry, t = variant number.
Sizes are real metres. Colours are sampled from data/refs photographs where there are any, see palettes below."""
from core import *
from stones import borrow, inside, level, load

R = {}
def recipe(*names, T=1):
    def deco(f):
        for n in names: R[n] = (f, T)
        return f
    return deco

# ================================================================ rock-faced and ashlar walls
def mortar(W, seed, col, depth=-.004, rough=.0009):
    """colour and height of a sanded joint"""
    n = noise(W, .3, .02, 2.2, seed); g = noise(W, .006, .002, .6, seed + 1)
    return rgb(*col)[:, None, None] * (1 + .10 * n + .10 * g)[None], depth + rough * (.7 * n + .5 * g)

def joint_mask(U, w, seed, wob=.35):
    """1 on stone, 0 in the joint of width w (metres), with an edge that wanders a little"""
    d = U.dist(.006); e = w / 2 * (1 + wob * noise(U.W, .12, .01, 1.8, seed)); return ss(-.0012, .0012, d - e), d - e

def rocky(m, t, T, lay, seed, pal, amp, joint, mcol, mdepth=-.001, wander=.0022, dirt=.4, stain=None, use=None, tone=.8, chroma=.6, strata=.04, jit=.08, hue=.02, soot=.25, halo=0., top=.06, tilt=.003, lean=.004, calm=0., squash=1.7, lime=0., plane=0., recess=None, fine=1., cut=None, proud=.0, pitch=(.9, 2.)):
    """quarry-faced masonry: each stone wears the face of a real scanned block, its colour comes from the palette. amp: relief factor, top: highest point for the height map, lean: how much further out
    the lower edge stands (some stones hardly, some three times as much), plane: smooths small bumps and keeps the clean breaks, recess: colour of the fresher stone in undercuts, halo: dark weathering that creeps in from edges and hollows, cut: settings for scars(),
    proud: how far the whole face stands out from the joints, pitch: how steeply the worked edge rises"""
    W = m['tile'][0]; U = Units(lay, W, T, t, seed, warp=wander, wl=(.6, .04)); H, D = borrow(U, seed, use, amp, calm, squash, tone, chroma); M, d = joint_mask(U, joint, seed + 40, .18)
    if plane: H = shrink(H, W, (.003, .008), (.0004 * plane, .0009 * plane))
    H = H + tilt * ((U.r(10) - .5) * (U.dl / U.w - .5) + (U.r(11) - .5) * (U.db / U.h - .5) + (U.r(12) - .5) * .8) * 2 + lean * (.15 + 2.6 * U.r(14) ** 2) * (1 - U.db / U.h)
    H = H + proud * (.55 + .9 * U.r(17))
    if cut: H = scars(U, H, cut.get('P', .03) * (.75 + .5 * U.r(16)), seed + 80, **{k: v for k, v in cut.items() if k != 'P'})
    ed = U.window(noise(W, .4, .07, 2.6, seed + 81), 22); H = smin(H + .002, d.clamp(min=0) * mix(pitch[0], pitch[1], ss(-1.3, 1.3, ed)) + .0004 + .003 * U.r(13), .0025).clamp(min=0)     # the arris is chipped: no face starts at full height on the joint
    mc, mh = mortar(W, seed + 50, mcol, mdepth, .0006); mh = mh - .0008 * ss(0, joint * .5, -d); H2 = torch.where(d > 0, torch.maximum(H, mh), mh)
    band = U.window(noise(W, .25, .004, 1.7, seed + 60, ax=1 / 7, ay=1.6), 30); big = U.window(noise(W, .5, .04, 2.2, seed + 62), 34); g = noise(W, .008, .0022, .7, seed + 61); c = palette(U, pal, 0, jit, hue) * D * torch.exp(strata * band + .05 * big + .03 * fine * g)[None]; gy = slopes(blur(H2, .003, W), W)[1]; cv = cavity(H2, W, .014); c = c * torch.exp((.22 * cv).clamp(-.25, .14))[None]
    if recess is not None: k = (ss(.05, .9, gy) * .7 + ss(.0, -.35, cv) * .7).clamp(0, 1) * ss(-1.2, .8, U.window(noise(W, .4, .02, 2., seed + 66), 26)); c = mix(c, rgb(*recess)[:, None, None] * (lum(c) / lum(rgb(*recess)))[None], (.75 * k)[None])
    if stain is not None: c = stain(U, c, seed, W)
    if halo:
        e = .55 * torch.exp(-d.clamp(min=0) / .03) + ss(.05, -.45, cavity(H2, W, .03)) + .6 * ss(.05, .8, gy) + .5 * ss(1., .55, lum(D)); n = U.window(.62 * noise(W, .6, .04, 2.4, seed + 67) + .30 * noise(W, .06, .004, 1.5, seed + 68) + .22 * noise(W, .012, .0022, .8, seed + 69), 38); k = ss(.35, 1.7, e + .55 * n + .9 * (U.r(15) - .45))
        c = mix(c, lum(c)[None] * torch.tensor((.42, .405, .385), device=dev)[:, None, None], (halo * k)[None])
    if soot: k = (ss(.1, 1.3, gy) * .8 + ss(.0, -.5, cv) * .4).clamp(0, 1) * ss(-1, 1.2, U.window(noise(W, .5, .02, 2., seed + 63), 38)); c = c * (1 - soot * k)[None]   # gy > 0 faces down: rain never washes it
    if lime: r = runs(ss(.2, 1.8, noise(W, .3, .02, 1.6, seed + 64)) * (1 - M), W, .035, seed + 65); c = mix(c, rgb(200, 190, 174)[:, None, None], (lime * ss(.16, .5, r) * M)[None])
    H2 = H2 + .00012 * fine * g * M; return Mat(W, mix(mc, c, M[None]), H2, mix(full(.95), full(.89), M), dirt=dirt, reach=.10, units=U, range=(mdepth - .002, top))

def rust(share, col=(108, 74, 52), k0=8, amount=.65):
    """iron: some stones are brown right through, others carry a soft brown patch, longer than high"""
    def f(U, c, seed, W):
        a = ss(1 - share, 1 - share + .03, U.r(k0)); whole = ss(.6, .75, U.r(k0 + 1)); n = U.window(noise(W, .5, .012, 2.5, seed + 70, ax=1 / 1.8), 40); fine = U.window(noise(W, .08, .003, 1.5, seed + 71, ax=1 / 3), 36); patch = ss(0, 1.6, n + .10 * fine); k = a * mix(patch, .5 + .5 * patch, whole) * amount
        return mix(c, rgb(*col)[:, None, None] * (lum(c) / lum(rgb(*col)))[None].clamp(.4, 1.4) ** .5 * torch.exp(.12 * fine)[None], k[None])
    return f

# stone patterns, shared with the layout.json files and the kit
LAYOUTS = {
    'sandstone_buff_rockface': lambda: random_ashlar(4, 4, 4, .05, [(2, 1.6), (3, 4), (4, 4), (5, 3), (6, 2.2), (7, .8)], (1.7, 4.4), 11, wmax=20, wmin=5),
    'llenroc_rockface': lambda: random_ashlar(3.6, 3.6, 4, .05, [(2, 1.6), (3, 4), (4, 4), (5, 3), (6, 1.)], (1.9, 4.8), 21, wmax=19, wmin=5),
}

TOWER = [((.352, .300, .224), 40), ((.328, .280, .207), 28), ((.380, .328, .250), 16), ((.302, .266, .206), 10), ((.360, .284, .193), 6)]    # beside snow and white frames: mean .33 .28 .21, red to blue 1 : .63
@recipe('sandstone_buff_rockface', T=4)
def _(m, t):
    lay = LAYOUTS['sandstone_buff_rockface']()
    return rocky(m, t, 4, lay, 11, TOWER, 1.35, .010, (176, 168, 152), .0004, tone=.6, chroma=.35, calm=.3, soot=.12, halo=.15, recess=(196, 158, 112), top=.075, lean=.009, proud=.003)

STONEROW = [((.205, .198, .166), 42), ((.178, .174, .150), 28), ((.236, .227, .188), 13), ((.165, .164, .152), 10), ((.180, .152, .125), 5), ((.118, .116, .106), 2)]    # .13 beside blinds in shade, .25 beside the white letters of White Hall: .19 between them
@recipe('llenroc_rockface', T=4)
def _(m, t):
    lay = LAYOUTS['llenroc_rockface']()
    return rocky(m, t, 4, lay, 21, STONEROW, 1.05, .012, (176, 168, 156), .0008, stain=rust(.07), tone=.5, chroma=.2, calm=.6, soot=.3, halo=.55, lime=.35, top=.055, lean=.007, proud=.002)

LLENROC = [((.152, .163, .163), 27), ((.178, .175, .148), 24), ((.205, .172, .128), 18), ((.165, .130, .100), 13), ((.105, .102, .098), 10), ((.225, .186, .122), 5), ((.25, .24, .205), 3)]    # Law School, Willard Straight, Balch: wall with mortar .17 to .24, blue 0.8 to 0.9 of red
LAYOUTS['llenroc_ashlar'] = lambda: random_ashlar(3.6, 3.6, 4, .04, [(1, .7), (2, 4), (3, 4), (4, 2.4), (5, 1.)], (2., 7.), 31, wmax=22, wmin=5, vmax=2.6)
LAYOUTS['limestone_rockface'] = lambda: random_ashlar(3.6, 3.6, 4, .1, [(2, 1.5), (3, 4), (4, 2)], (1.6, 3.4), 41, wmax=11, wmin=3)
LAYOUTS['sandstone_red_rockface'] = lambda: random_ashlar(4., 4., 4, .08, [(2, .8), (3, 4), (4, 4), (5, 2.4)], (1.3, 2.8), 51, wmax=12, wmin=3)   # Lincoln Hall 0.2 to 0.35 m, Uris Library base up to 0.4 m
LAYOUTS['llenroc_rubble'] = lambda: random_ashlar(3., 3., 4, .025, [(1, 1.6), (2, 4), (3, 4), (4, 2.4), (5, 1.4), (6, .6)], (2.4, 8.), 61, wmax=26, wmin=6, vmax=3.)
LAYOUTS['limestone_ashlar'] = lambda: coursed(3.6, 3.6, 4, [.4, .3, .4, .35, .4, .3, .4, .3, .4, .35], (.55, 1.15), 71)
LAYOUTS['sandstone_buff_ashlar'] = lambda: coursed(4., 4., 4, [.4, .3, .45, .3, .4, .35, .4, .3, .45, .3, .35], (.5, 1.25), 81)
def seamface(m, t, T, lay, seed, pal, joint, mcol, mdepth=-.003, relief=.0045, amp=.30, tilt=.003, rim=.42, jit=.13, hue=.05, soot=.18):
    """split-face ashlar: the natural seams of the siltstone, nearly flat, finely laminated, blue-grey inside and rusty where water got in along the edges"""
    W = m['tile'][0]; U = Units(lay, W, T, t, seed, warp=.0022, wl=(.5, .02)); M, d = joint_mask(U, joint, seed + 40, .25); H, D = borrow(U, seed, None, amp, tone=.45, chroma=.25, squash=3.); H = H.clamp(-.004, .02)
    wv = noise(W, .5, .03, 2.6, seed + 20, ax=1 / 2.5); y = U.Y + .012 * wv; lam = U.window(noise(W, .3, .0022, 1.35, seed + 21, ax=1 / 11), 40); lam = warp(lam, None, .010 * wv, W); q = U.window(noise(W, .5, .012, 2.3, seed + 22, ax=1 / 2), 36); st = ss(-.10, .10, torch.sin(2.4 * q)) * .5 + ss(-.06, .06, torch.sin(2.4 * q + 1.9)) * .5; g = noise(W, .02, .0022, 1.1, seed + 23)
    H = H + relief * (.45 * (st - .5) + .10 * lam + .22 * U.window(noise(W, .4, .05, 2.6, seed + 24), 32)) + .00016 * g + tilt * ((U.r(10) - .5) * (U.dl / U.w - .5) + (U.r(11) - .5) * (U.db / U.h - .5) + (U.r(12) - .5) * .9) * 2 + .002; H = smin(H, d.clamp(min=0) * 1.8 + .0006 + .002 * U.r(13), .0018).clamp(min=mdepth + .0006)
    mc, mh = mortar(W, seed + 50, mcol, mdepth, .0010); mh = mh + .0016 * ss(joint * .5, 0, -d)
    c = palette(U, pal, 0, jit, hue); edge = torch.exp(-d.clamp(min=0) / .022) * .9 + .7 * ss(.4, 1.7, U.window(noise(W, .4, .015, 1.9, seed + 25, ax=1 / 2.2), 28)); warm = rgb(150, 112, 72)[:, None, None] * (lum(c) / lum(rgb(150, 112, 72)))[None] * 1.08; c = mix(c, warm, (rim * edge.clamp(0, 1) * ss(.25, .6, U.r(9)))[None])
    c = c * D * torch.exp(.085 * lam + .05 * (st - .5) + .04 * g + .07 * U.window(noise(W, .5, .04, 2.2, seed + 26), 34))[None]; H2 = torch.where(d > 0, torch.maximum(H, mh), mh); gy = slopes(blur(H2, .003, W), W)[1]; c = c * (1 - soot * ss(.1, 1., gy))[None]
    return Mat(W, mix(mc, c, M[None]), H2, mix(full(.95), .82 + .02 * lam, M), dirt=.4, reach=.05, units=U, range=(mdepth - .0015, .018))
@recipe('llenroc_ashlar', T=4)
def _(m, t): return seamface(m, t, 4, LAYOUTS[m['name']](), 31, LLENROC, .013, (164, 157, 141))
@recipe('limestone_rockface', T=4)
def _(m, t): return rocky(m, t, 4, LAYOUTS[m['name']](), 41, [((.40, .38, .325), 40), ((.36, .342, .295), 30), ((.44, .42, .36), 20), ((.32, .305, .268), 10)], 1.3, .012, (186, 180, 168), tone=.7, chroma=.4, soot=.25, halo=.35, top=.065)
@recipe('sandstone_red_rockface', T=4)
def _(m, t): return rocky(m, t, 4, LAYOUTS[m['name']](), 51, [((.265, .153, .124), 40), ((.225, .124, .100), 28), ((.305, .190, .155), 18), ((.180, .102, .086), 10), ((.35, .24, .20), 4)], 1.4, .011, (166, 124, 108), tone=.5, chroma=.2, soot=.3, halo=.6, top=.085, lean=.010, proud=.006)
@recipe('llenroc_rubble', T=4)
def _(m, t): return rocky(m, t, 4, LAYOUTS[m['name']](), 61, LLENROC, .8, .010, (62, 58, 50), mdepth=-.045, stain=rust(.2), tone=.5, chroma=.2, plane=1., soot=.35, dirt=.6, top=.045, tilt=.016, squash=3.)

# ---------------------------------------------------------------- sawn stone
def sawn(W, seed, base, bed=.05, cloud=.06, grain=.05, pits=.0, warm=.02, tool=0., ax=1 / 5):
    """a cut face: clouds, soft mottling, even sand grain, pits. Bedding only in patches, on about every seventh stone: all over it looked like brushed wood. -> colour, height"""
    k = min(1., max(0., (bed - .012) / .018))      # stone; sheet metal and tile come here with hardly any bedding and stay smooth
    c1 = noise(W, W / 2, .05, 2.4, seed); w = noise(W, W / 2, .1, 2.6, seed + 3); g = noise(W, .009, .0022, .5, seed + 2); mo = noise(W, .11, .012, 1.7, seed + 6); lay = noise(W, .5, .012, 1.7, seed + 1, ax=ax, ay=1.2) * ss(.85, 1.5, noise(W, 1.3, .35, 2.6, seed + 7))
    pit = ss(1.7, 2.5, noise(W, .022, .004, .8, seed + 4)) * min(1., .35 * k + pits) + .6 * ss(2.2, 3., noise(W, .06, .010, 1.0, seed + 8)) * min(1., .2 * k + pits); e = cloud * c1 + .55 * bed * lay + k * (.030 + .25 * bed) * mo + (1 + .25 * k) * grain * g
    b0 = noise(W, .5, .004, 1.7, seed + 1, ax=ax, ay=2.); was = torch.exp(cloud * c1 + bed * b0 + grain * noise(W, .006, .0018, .3, seed + 2) - .5 * ss(1.9, 2.6, noise(W, .03, .003, .9, seed + 4)) * pits).mean(); now = torch.exp(e - .5 * pit); now = now * (was / now.mean())      # same mean brightness as before
    col = rgb(*base)[:, None, None] if not isinstance(base[0], float) else torch.tensor(base, device=dev)[:, None, None]; c = col * now[None] * torch.stack([1 + warm * w, 1 + 0 * w, 1 - 1.5 * warm * w]); H = .00012 * lay + .00012 * (1 + .33 * k) * g + .00016 * k * mo + .0002 * c1 - .0012 * pit
    if tool: x, y = grid(); H = H + tool * torch.sin(2 * math.pi * (x * round(W / .011) + .8 * noise(W, .5, .05, 2.5, seed + 5)))
    return c, H

def ashlar(m, t, T, seed, pal, joint, mcol, depth=-.004, jit=.07, hue=.03, bed=.05, tilt=.0006, stain=.0, pits=.3):
    W = m['tile'][0]; U = Units(LAYOUTS[m['name']](), W, T, t, seed, warp=.0006, wl=(.4, .02)); M, d = joint_mask(U, joint, seed + 40, .15); mc, mh = mortar(W, seed + 50, mcol, depth, .0005)
    c, H = sawn(W, seed + 60, (1., 1., 1.), bed=bed, cloud=.05, pits=pits); c, H = U.window(c, 40), U.window(H, 40); c = c * palette(U, pal, 0, jit, hue)
    H = H + ((U.r(10) - .5) * (U.dl / U.w - .5) + (U.r(11) - .5) * (U.db / U.h - .5)) * 4 * tilt + (U.r(12) - .5) * 2 * tilt - .003 * (1 - ss(0, .005, d))
    wash = U.window(noise(W, .8, .05, 2.4, seed + 63, ay=1 / 3), 34); c = c * (1 + stain * wash)[None]
    return Mat(W, mix(mc, c, M[None]), mix(mh, H, M), mix(full(.93), .82 + .03 * noise(W, .1, .004, 1.4, seed + 64), M), dirt=.35, reach=.03, units=U, range=(depth - .001, .0025))
LIME = [((.47, .43, .35), 40), ((.43, .395, .325), 26), ((.50, .465, .39), 20), ((.40, .37, .31), 14)]
@recipe('limestone_ashlar', T=4)
def _(m, t): return ashlar(m, t, 4, 71, LIME, .006, (165, 158, 142), stain=.05)
@recipe('sandstone_buff_ashlar', T=4)
def _(m, t): return ashlar(m, t, 4, 81, [((.41, .335, .235), 40), ((.37, .305, .22), 26), ((.44, .37, .27), 20), ((.40, .30, .19), 14)], .007, (165, 154, 134), bed=.09, hue=.05, stain=.06)
@recipe('sandstone_buff_smooth')
def _(m, t): c, H = sawn(3., 91, (.40, .33, .235), bed=.08, cloud=.07, warm=.04, pits=.3); return Mat(3., c, H, .84, dirt=0)
@recipe('sandstone_red')
def _(m, t): c, H = sawn(3., 92, (.215, .10, .072), bed=.10, cloud=.09, warm=.03, pits=.4); return Mat(3., c, H, .86, dirt=0)
@recipe('limestone_smooth')
def _(m, t): c, H = sawn(3., 93, (.475, .435, .36), bed=.035, cloud=.05, warm=.02, pits=.5); return Mat(3., c, H, .80, dirt=0)
@recipe('bluestone_smooth')
def _(m, t):
    c, H = sawn(2.4, 94, (.185, .19, .185), bed=.03, cloud=.10, warm=.05, pits=.1); cl = noise(2.4, .6, .02, 2.6, 95); k = ss(-.2, .3, torch.sin(cl * 5)) ; return Mat(2.4, c * (1 + .04 * k)[None], H + .0006 * k + .0005 * cl, .74, dirt=.2)
@recipe('granite_grey')
def _(m, t):
    W = 2.; d1, d2, r, _o = cells(W, .0045, 96); d, _d, q, _o = cells(W, .009, 97); v = torch.where(r[0] < .16, .22, torch.where(r[0] < .5, 1.0, torch.where(r[0] < .8, 1.25, .8))) * (1 + .15 * (r[1] - .5)); pk = (q[0] > .8).float() * .12
    c = torch.tensor((.33, .325, .312), device=dev)[:, None, None] * v[None] * torch.stack([1 + pk, full(1), 1 - pk]) * torch.exp(.05 * noise(W, 1., .05, 2.4, 98))[None]; return Mat(W, c, .0004 * noise(W, .02, .002, .8, 99) + .0003 * (r[2] - .5), .58 + .1 * r[1], dirt=0)
@recipe('marble_white')
def _(m, t):
    W = 3.; w = noise(W, 1.5, .02, 2.4, 100); v = (noise(W, 1.5, .06, 2.8, 101, ax=1.6) + .35 * w).abs(); vein = torch.exp(-v / .05) * ss(-.6, 1., noise(W, 1.2, .1, 2.4, 102)); soft = torch.exp(-v / .35)
    c = torch.tensor((.66, .65, .62), device=dev)[:, None, None] * (1 - .32 * vein - .10 * soft + .02 * w)[None]; return Mat(W, c, .00008 * noise(W, .02, .003, 1., 103), .40 + .05 * soft, dirt=0)
def panels(m, seed, base, joint=.012, depth=-.02, jit=.04, cloud=.05, bed=.03, rough=.78, jcol=(70, 68, 64), bow=.0, edge=.002, pits=0., off=0., grain=.05):
    """sawn or sheet panels on a regular grid with open or sealed joints"""
    W, V = m['tile']; U = Units(bonded(W, V, m['module'], m['course'], 'running' if off else 'stack', off), W, 1, 0, seed); d = torch.minimum(torch.minimum(U.dl, U.dr), torch.minimum(U.db, U.dt)) - joint / 2; M = ss(-.0006, .0006, d)
    c, H = sawn(W, seed + 1, (1., 1., 1.), bed=bed, cloud=cloud, pits=pits, grain=grain); c, H = U.window(c, 40), U.window(H, 40); c = c * torch.tensor(base, device=dev)[:, None, None] * torch.exp((U.r(1) - .5) * 2 * jit)[None]
    cx, cy = (U.dl / U.w - .5) * 2, (U.db / U.h - .5) * 2; H = H + bow * (U.r(5) - .35) * (1 - cx ** 2) * (1 - cy ** 2) - edge * (1 - ss(0, edge * 1.5, d)) + (U.r(6) - .5) * .0008
    return Mat(W, mix(rgb(*jcol)[:, None, None], c, M[None]), mix(full(depth), H, M), mix(full(.9), full(rough) + .02 * noise(W, .3, .01, 1.8, seed + 7), M), dirt=.4, reach=.03, units=U)
@recipe('limestone_panel')
def _(m, t): return panels(m, 110, (.48, .44, .37), .009, -.006, jit=.07, cloud=.07, bed=.05, rough=.78, jcol=(120, 114, 102), pits=.5)
@recipe('terracotta')
def _(m, t):
    M = panels(m, 111, (.40, .205, .125), .008, -.02, jit=.06, cloud=.03, bed=.02, rough=.7, jcol=(48, 32, 26)); return M
@recipe('metal_panel_light')
def _(m, t): return panels(m, 112, (.76, .76, .75), .014, -.02, jit=.012, cloud=.012, bed=.0, rough=.40, jcol=(60, 60, 60), bow=.0012, grain=.004)
@recipe('metal_panel_grey')
def _(m, t): return panels(m, 113, (.42, .43, .435), .012, -.02, jit=.03, cloud=.015, bed=.01, rough=.36, jcol=(34, 34, 35), bow=.0014, grain=.006)

# ---------------------------------------------------------------- brick
def brick(m, seed, pal, joint, mcol, depth=-.005, bond='running', jit=.15, hue=.05, wob=.0014, relief=.0008, tilt=.0012, flash=0., smear=.0, rough=.87, soft=.003, burnt=.0):
    W, V = m['tile']; U = Units(bonded(W, V, m['module'], m['course'], bond), W, 1, 0, seed, warp=wob, wl=(.2, .008), beta=2.); d = U.dist(.004) - joint / 2 * (1 + .22 * noise(W, .15, .008, 1.7, seed + 1)) + (U.r(9) - .5) * .0014; M = ss(-.0008, .0008, d)
    f = U.window(noise(W, .12, .005, 2.1, seed + 2), 40); g = noise(W, .006, .0024, .8, seed + 3); crease = U.window(noise(W, .09, .004, 1.6, seed + 4, ax=1 / 3), 36); c = palette(U, pal, 0, jit, hue) * torch.exp(.07 * f + .05 * g + .05 * crease)[None]
    pit = ss(1.7, 2.4, U.window(noise(W, .025, .003, 1., seed + 5), 32)); c = c * (1 - .4 * pit)[None]
    if burnt: e = ss(.02, .0, torch.minimum(d, U.dt)) * .5 + .5 * ss(.2, 1.2, f); c = c * (1 - burnt * (U.r(12) > .72).float() * (.4 + .6 * e))[None]
    if flash: k = ss(.35, 0., torch.minimum(U.dl, U.dr) / U.w) * (U.r(13) > .5).float(); c = c * torch.exp(-flash * k)[None]
    H = relief * (f + .13 * g) - .002 * pit + ((U.r(14) - .5) * (U.dl / U.w - .5) * 1.4 + (U.r(15) - .5) * (U.db / U.h - .5)) * 2 * tilt + (U.r(16) - .5) * tilt * 1.6 - .0022 * (1 - ss(0, soft, d))
    mc, mh = mortar(W, seed + 6, mcol, depth); mh = mh + .002 * ss(joint * .5, 0, -d); s = ss(.8, 1.6, U.window(noise(W, .1, .006, 1.6, seed + 7), 28)) * smear; c = mix(c, mc, s[None])
    return Mat(W, mix(mc, c, M[None]), mix(mh, H, M), mix(full(.95), rough + .03 * f, M).clamp(.5, 1), dirt=.35, reach=.03, units=U)
REDOLD = [((.315, .118, .070), 34), ((.285, .102, .060), 26), ((.345, .140, .086), 18), ((.245, .086, .054), 12), ((.375, .172, .112), 5), ((.17, .066, .048), 5)]    # against the crosswalk and stone bands beside Sage Hall
@recipe('brick_red_old')
def _(m, t): return brick(m, 120, REDOLD, .0052, (150, 104, 84), -.0032, jit=.10, hue=.035, wob=.0011, relief=.0007, tilt=.0013, smear=.10, soft=.004, burnt=.22)
@recipe('brick_red_new')
def _(m, t): return brick(m, 121, [((.245, .092, .060), 40), ((.215, .078, .052), 30), ((.275, .112, .074), 20), ((.16, .062, .047), 10)], .010, (158, 150, 138), -.006, jit=.09, wob=.0007)
@recipe('brick_buff')
def _(m, t): return brick(m, 122, [((.42, .315, .20), 36), ((.37, .275, .17), 26), ((.47, .36, .24), 22), ((.32, .22, .13), 16)], .010, (170, 160, 142), -.005, jit=.10, wob=.001, flash=.18)
@recipe('brick_brown')
def _(m, t): return brick(m, 123, [((.125, .074, .053), 36), ((.10, .058, .046), 28), ((.155, .092, .062), 20), ((.085, .055, .052), 16)], .010, (128, 118, 106), -.006, jit=.12, wob=.001, flash=.3)
@recipe('brick_orange')
def _(m, t): return brick(m, 124, [((.32, .135, .070), 36), ((.27, .11, .058), 28), ((.37, .175, .095), 20), ((.19, .08, .05), 16)], .010, (166, 156, 140), -.005, jit=.12, wob=.0012, flash=.35)
@recipe('brick_painted')
def _(m, t): M = brick(m, 125, [((.72, .71, .69), 1)], .010, (222, 220, 215), -.0035, jit=.015, hue=.004, wob=.001, relief=.0006, rough=.68); return M
@recipe('concrete_block')
def _(m, t):
    W = m['tile'][0]; M = brick(m, 126, [((.39, .38, .355), 1)], .010, (150, 147, 140), -.004, jit=.05, hue=.01, wob=.0005, relief=.0006, tilt=.0008, rough=.93); p = ss(.9, 2., noise(W, .016, .003, .7, 127)); M.H = M.H - .0022 * p * ss(-.003, .0, M.H); M.col = M.col * (1 - .28 * p)[None]; return M
@recipe('brick_paver')
def _(m, t): return brick(m, 128, [((.20, .088, .062), 40), ((.165, .072, .053), 30), ((.235, .11, .078), 20), ((.13, .066, .054), 10)], .005, (108, 98, 84), -.0045, jit=.12, wob=.0012, tilt=.0018, soft=.006)

# ---------------------------------------------------------------- concrete, stucco, timber
@recipe('concrete_board')
def _(m, t):
    W = m['tile'][0]; lay = coursed(W, W, 1, [.16] * 30, (2.2, 2.6), 130); U = Units(lay, W, 1, 0, 130, warp=.0006, wl=(.8, .05)); gr = U.window(noise(W, .3, .003, 1.5, 131, ax=1 / 14), 40); kn = U.window(noise(W, .4, .015, 2.2, 132), 36)
    d = torch.minimum(U.db, U.dt); de = torch.minimum(U.dl, U.dr); some = ss(.35, .75, U.r(6)); fin = torch.exp(-(d / .0018) ** 2) * ss(-.2, 1., noise(W, .7, .02, 1.8, 133)) * some; H = (U.r(3) - .5) * .0022 + .00035 * gr + .0005 * kn + .0022 * fin - .0010 * torch.exp(-(de / .0015) ** 2)
    d1, d2, r, _o = cells(W, .055, 134, ay=1.); size = .0012 + .0080 * r[0] ** 4; dd = d1 * (1 + .16 * noise(W, .04, .008, 2.2, 135)); hole = ss(1., .75, dd / size) * (r[1] < .34).float(); H = H - .0045 * hole * (size / .008).clamp(max=1); cl = noise(W, 1.8, .05, 2.4, 136); st = noise(W, .8, .012, 1.8, 137, ax=1 / 7)
    c = torch.tensor((.36, .31, .25), device=dev)[:, None, None] * torch.exp(.055 * cl + .045 * (U.r(4) - .5) * 2 + .022 * gr + .035 * st + .03 * noise(W, .006, .002, .4, 138) - .9 * hole - .12 * fin)[None]
    return Mat(W, c, H, .88 - .03 * ss(0, 1.5, cl), dirt=.35, reach=.03, units=U)
@recipe('concrete_precast')
def _(m, t):
    W = 3.; d1, d2, r, _o = cells(W, .009, 137); v = 1 + .22 * (r[0] - .5) - .10 * ss(.0028, .0042, d1); c = torch.tensor((.415, .39, .345), device=dev)[:, None, None] * (v * torch.exp(.05 * noise(W, 1.4, .05, 2.4, 138)))[None] * torch.stack([1 + .08 * (r[1] - .5), full(1), 1 - .12 * (r[1] - .5)]); return Mat(W, c, -.0011 * ss(.002, .0045, d1) + .0002 * noise(W, .01, .002, .6, 139), .84, dirt=.25, reach=.01)
@recipe('concrete_smooth')
def _(m, t):
    W, V = m['tile']; U = Units(bonded(W, V, 1.2, 2.4, 'stack'), W, 1, 0, 140); d = torch.minimum(torch.minimum(U.dl, U.dr), torch.minimum(U.db, U.dt)); cl = U.window(noise(W, 1.4, .02, 2.2, 141), 40); H = .0004 * cl - .0035 * torch.exp(-(d / .003) ** 2) + (U.r(3) - .5) * .0016; h = full(9)
    for fx in (.25, .75):
        for fy in (.125, .375, .625, .875): h = torch.minimum(h, ((U.dl - fx * U.w) ** 2 + (U.db - fy * U.h) ** 2).sqrt())
    k = ss(.0135, .0115, h); H = H - .012 * k; bug = ss(2.3, 2.9, noise(W, .025, .003, .9, 142)); H = H - .002 * bug; st = noise(W, 1.2, .02, 1.9, 143, ay=1 / 6)
    c = torch.tensor((.35, .335, .305), device=dev)[:, None, None] * torch.exp(.085 * cl + .07 * (U.r(4) - .5) + .04 * st + .025 * noise(W, .006, .002, .4, 144) - .35 * bug - .25 * torch.exp(-(d / .004) ** 2))[None]; return Mat(W, c, H, .80 + .03 * cl, dirt=.45, reach=.02, units=U)
@recipe('stucco')
def _(m, t):
    W = 3.; n = noise(W, .012, .003, 1.2, 145); big = noise(W, .8, .03, 2.4, 146); c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.03 * big + .02 * n)[None]; return Mat(W, c, .0007 * n + .0008 * big, .9, dirt=.3, reach=.01)
@recipe('half_timber')
def _(m, t):
    W = 3.6; x, y = grid(); X, Y = x * W + .006 * noise(W, .8, .05, 2.4, 147), y * W + .006 * noise(W, .8, .05, 2.4, 148); dx = ((X + .3) % .6 - .3).abs() - .075; dy = ((Y + .9) % 1.8 - .9).abs() - .10; d = torch.minimum(dx, dy); T = ss(.001, -.001, d); g = torch.where(dy < dx, noise(W, .3, .004, 1.6, 149, ax=1 / 12), noise(W, .3, .004, 1.6, 150, ay=1 / 12))
    st = torch.tensor((.60, .56, .47), device=dev)[:, None, None] * torch.exp(.04 * noise(W, .8, .03, 2.3, 151))[None]; wd = torch.tensor((.055, .036, .024), device=dev)[:, None, None] * torch.exp(.25 * g)[None]; return Mat(W, mix(st, wd, T[None]), mix(.0006 * noise(W, .012, .003, 1.2, 152), .022 + .0012 * g, T), mix(full(.92), full(.78), T), dirt=.4, reach=.05, lock=True)
def board(m, seed, w, along='v', gap=.004, wedge=0., base=None, grain=.12, knots=.6, jit=.08, rough=.8, lengths=(1.8, 3.6), bump=.0005, silver=0., round_=.002):
    """planks of width w. along v (upright) or u (lying). wedge: clapboard, how far the lower edge stands out"""
    W = m['tile'][0]; n = round(W / w); lay = coursed(W, W, 1, [w] * n, lengths, seed); U = Units(lay, W, 1, 0, seed, warp=.0004, wl=(.8, .05)); kn = noise(W, .5, .03, 2.6, seed + 1, ax=1 / 5); gr = noise(W, .05, .0016, 1.4, seed + 2, ax=1 / 26); ring = torch.sin(9 * kn + 3 * noise(W, .3, .01, 2.2, seed + 3, ax=1 / 14)); gr, ring = U.window(gr, 40), U.window(ring, 40)
    d1, d2, r, _o = cells(W, .34, seed + 4); k = ss(.012, .006, d1 * (1 + .25 * noise(W, .06, .01, 1.8, seed + 5))) * (r[0] < knots * .5).float(); d = torch.minimum(U.db, U.dt); de = torch.minimum(U.dl, U.dr); M = ss(gap / 2 - .0006, gap / 2 + .0006, torch.minimum(d, de + gap * .3))
    c = torch.tensor(base or m['albedo'], device=dev)[:, None, None] * torch.exp(grain * (.6 * gr + .5 * ring) + (U.r(3) - .5) * 2 * jit - .9 * k)[None]; H = bump * (gr + .6 * ring) - round_ * (1 - ss(gap / 2, gap / 2 + .004, d)) + (U.r(4) - .5) * .0014 + .001 * k
    if wedge: H = H + wedge * (1 - U.db / U.h)
    if silver: s = ss(-1., 1., noise(W, .8, .02, 2., seed + 6, ax=1 / 4)); c = mix(c, lum(c)[None] * torch.tensor((1.05, 1., .93), device=dev)[:, None, None], (silver * s)[None])
    M2 = Mat(W, c * mix(.22, 1., M)[None], H - (0 if wedge else .006) * (1 - M), rough, dirt=.35, reach=.03, units=U)
    if along == 'v':    # turn a quarter: rows of boards become columns
        for a in ('col', 'H'): setattr(M2, a, getattr(M2, a).transpose(-1, -2))
        U.id = U.id.t()
    return M2
@recipe('clapboard')
def _(m, t): return board(m, 160, m['course'], 'u', .0, .0115, base=[.74, .735, .72], grain=.012, knots=0, jit=.012, rough=.6, lengths=(2.4, 4.), bump=.00012)
@recipe('wood_weathered')
def _(m, t): return board(m, 161, m['module'], 'v', .006, grain=.16, silver=.6, rough=.86, lengths=(1.9, 1.93), bump=.0008)
@recipe('wood_cladding')
def _(m, t): return board(m, 162, m['course'], 'u', .007, grain=.14, jit=.12, rough=.66)
@recipe('wood_door')
def _(m, t):
    W = 1.5; kn = noise(W, .8, .05, 2.8, 163, ay=1 / 6); gr = noise(W, .02, .0012, 1.2, 164, ay=1 / 40); ring = torch.sin(11 * kn); c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.14 * gr + .12 * ring)[None]; return Mat(W, c, .00012 * gr, .46 + .05 * ss(-1, 1, gr), dirt=0)

# ---------------------------------------------------------------- metal and paint
def sheet(m, seed, base=None, cloud=.03, fine=.01, rough=None, rv=.05, bump=.0001, wave=.0):
    W = m['tile'][0]; a = noise(W, W / 2, .03, 2.2, seed); g = noise(W, .008, .002, .6, seed + 1); c = torch.tensor(base or m['albedo'], device=dev)[:, None, None] * torch.exp(cloud * a + fine * g)[None]; return Mat(W, c, bump * g + wave * noise(W, .6, .12, 2.4, seed + 2), (rough or m['rough']) + rv * noise(W, .5, .01, 1.8, seed + 3), dirt=0)
@recipe('metal_dark')
def _(m, t): return sheet(m, 170, cloud=.03, rv=.03)
@recipe('aluminium')
def _(m, t): M = sheet(m, 171, cloud=.02, rv=.04); g = noise(2., .05, .0012, .8, 172, ax=1 / 60); M.col = M.col * (1 + .02 * g)[None]; M.rough = M.rough + .03 * g; return M
@recipe('paint_smooth')
def _(m, t): return sheet(m, 173, cloud=.012, fine=.004, rv=.03, bump=.00012)
@recipe('enamel_panel')
def _(m, t): return sheet(m, 174, cloud=.006, fine=.002, rv=.015, bump=.00002, wave=.0003)
@recipe('spandrel_glass')
def _(m, t): return sheet(m, 175, cloud=.01, fine=.002, rv=.008, bump=.0, wave=.0003)
@recipe('iron_black')
def _(m, t): M = sheet(m, 176, cloud=.05, rv=.07, bump=.0002); r = ss(1.9, 2.6, noise(1.5, .12, .004, 1.6, 177)); M.col = mix(M.col, rgb(96, 52, 30)[:, None, None], (.7 * r)[None]); M.rough = mix(M.rough, .9, r); return M
@recipe('gold_leaf')
def _(m, t): M = sheet(m, 178, cloud=.03, rv=.05, bump=.00006, wave=.0002); return M
@recipe('zinc')
def _(m, t): a = noise(3., .5, .006, 1.7, 179); M = sheet(m, 180, cloud=.05, rv=.05, wave=.0004); M.col = M.col * torch.exp(.05 * a)[None]; return M
@recipe('lead')
def _(m, t): a = noise(2., .4, .01, 1.8, 181); M = sheet(m, 182, cloud=.09, rv=.06, wave=.0012); M.col = M.col * torch.exp(.08 * a)[None]; return M
@recipe('bronze_patina')
def _(m, t):
    W = 1.5; n = noise(W, .5, .006, 1.9, 183); k = ss(-.3, 1.1, n + .4 * noise(W, .5, .01, 1.6, 184, ay=1 / 5)); a = torch.tensor((.075, .055, .032), device=dev)[:, None, None]; b = torch.tensor((.135, .19, .145), device=dev)[:, None, None]; return Mat(W, mix(a, b, k[None]) * torch.exp(.06 * n)[None], .0001 * n, mix(.38, .7, k), dirt=0)
def patina(W, seed):
    """green copper: pale crust, dark run-off, brown where it is rubbed. -> colour, roughness, height"""
    n = noise(W, .9, .008, 1.9, seed); run = noise(W, .5, .008, 1.6, seed + 1, ay=1 / 9); dk = ss(.1, 1.6, run + .3 * n); pale = ss(.0, 1.6, noise(W, .4, .01, 1.7, seed + 2)); br = ss(1.2, 2.2, noise(W, .7, .01, 1.8, seed + 3))
    c = mix(torch.tensor((.175, .335, .265), device=dev)[:, None, None], torch.tensor((.31, .47, .385), device=dev)[:, None, None], (.6 * pale)[None]); c = mix(c, torch.tensor((.062, .092, .070), device=dev)[:, None, None], (.62 * dk)[None]); c = mix(c, torch.tensor((.10, .062, .040), device=dev)[:, None, None], (.5 * br)[None]); return c * torch.exp(.05 * n)[None], .74 - .1 * dk, .00012 * n
@recipe('copper_patina')
def _(m, t): c, r, H = patina(3., 185); return Mat(3., c, H, r, dirt=0)
@recipe('copper_brown')
def _(m, t):
    W = 3.; n = noise(W, .7, .008, 1.9, 189); run = noise(W, .5, .01, 1.6, 190, ay=1 / 8); c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.16 * n - .14 * run)[None]; g = ss(1.6, 2.4, n + run) * .5; return Mat(W, mix(c, torch.tensor((.13, .22, .17), device=dev)[:, None, None], g[None]), .0001 * n, .48 + .08 * n.clamp(-1, 2), dirt=0)
@recipe('corten')
def _(m, t):
    W = 3.6; a = scan('rust_coarse_01', W, 'col', hp=.5); n = noise(W, 1.2, .01, 1.9, 191); run = noise(W, .5, .01, 1.5, 192, ay=1 / 10); g = noise(W, .01, .002, .7, 193); c = torch.tensor(m['albedo'], device=dev)[:, None, None] * a.clamp(.4, 2.) ** .6 * torch.exp(.10 * n + .08 * run + .05 * g)[None]; return Mat(W, c, .00015 * g + .0001 * n, .84 + .03 * n, dirt=0)
def seams(m, seed, c, H, rough, h=.026, w=.012, cross=.0):
    W = m['tile'][0]; x, y = grid(); p = m['module']; u = (x * W + p / 2) % p - p / 2; k = torch.floor((x * W + p / 2) / p) % round(W / p); s = ss(w / 2 + .0012, w / 2 - .0012, u.abs()); rnd = torch.frac(torch.sin(k * 91.7 + seed) * 4375.5).abs(); oil = noise(W, .9, .15, 2.6, seed + 1) * .0011
    H = H + h * s + oil * (1 - s) + .0015 * torch.exp(-((u.abs() - w / 2) / .004).clamp(min=0)); return Mat(W, c * torch.exp((rnd - .5) * .05)[None], H, rough, dirt=.35, reach=.06)
@recipe('standing_seam')
def _(m, t): M = sheet(m, 194, cloud=.02, rv=.03); return seams(m, 195, M.col, M.H, M.rough)
@recipe('copper_seamed')
def _(m, t): c, r, H = patina(3.6, 196); return seams(m, 199, c, H, r)
@recipe('metal_perforated')
def _(m, t):
    W = 2.4; x, y = grid(); p = .0125 * 1.6; n = round(W / p); r = round(W / (p * .866) / 2) * 2; Y = y * r; j = Y.floor(); X = x * n + (j % 2) * .5; dx = (X - X.floor() - .5) * W / n; dy = (Y - j - .5) * W / r; hole = ss(.0062, .0054, (dx * dx + dy * dy).sqrt()); u, v = (x * W) % 1.2, (y * W) % 1.2; d = torch.minimum(torch.minimum(u, 1.2 - u), torch.minimum(v, 1.2 - v)); hole = hole * ss(.02, .021, d); jn = ss(.005, .004, d); a = .02 * noise(W, .8, .05, 2.2, 200)
    c = torch.tensor((.52, .525, .53), device=dev)[:, None, None] * torch.exp(a)[None]; k = torch.maximum(hole, jn); return Mat(W, c * (1 - .95 * k)[None], -.004 * k, .34, dirt=0)
@recipe('canvas')
def _(m, t): W = 1.5; x, y = grid(); n = round(W / .0032); a = torch.sin(2 * math.pi * x * n) * torch.sin(2 * math.pi * y * n); c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.03 * a + .02 * noise(W, .5, .02, 2.2, 201))[None]; return Mat(W, c, .0002 * a + .0012 * noise(W, .7, .1, 2.8, 202), .92, dirt=0)

# ---------------------------------------------------------------- roofs
def lapped(m, seed, pal, widths, th, gap=.004, chip=.003, rough=.62, surf=.0006, tilt=.0022, jit=.10, hue=.04, cleft='slate_floor', streak=.05, lay=None, edge=.0):
    """slates, shingles: every course lies on the one below, so the lower edge stands out by th metres"""
    W = m['tile'][0]; e = m['course']; U = Units(lay or coursed(W, W, 1, [e] * round(W / e), widths, seed, shift=.34), W, 1, 0, seed); w1 = noise(W, .16, .010, 2., seed + 1) * chip; db = U.db + U.window(w1, 36); de = torch.minimum(U.dl, U.dr) + U.window(noise(W, .14, .012, 2., seed + 2), 32) * chip * .4
    f = U.window(noise(W, .25, .004, 1.8, seed + 3), 40); lam = U.window(ss(-.15, .15, torch.sin(3.2 * noise(W, .4, .02, 2.6, seed + 4))), 40); on = ss(-.0006, .0006, db) * ss(gap / 2 - .0005, gap / 2 + .0005, de)
    H = th * (1.05 - .95 * (U.db / U.h).clamp(0, 1)) + ((U.r(10) - .5) * (U.dl / U.w - .5) * 2 + (U.r(11) - .5) * .9) * tilt + surf * (f * .6 + lam) - .0014 * (1 - ss(0, .004, torch.minimum(db, de - gap / 2))); c = palette(U, pal, 0, jit, hue) * torch.exp(.07 * f + .05 * lam + .03 * noise(W, .008, .002, .4, seed + 5) + streak * noise(W, .5, .01, 1.7, seed + 6, ay=1 / 5) + edge * torch.exp(-db.clamp(min=0) / .006))[None]
    return Mat(W, c * mix(.35, 1., on)[None], H - th * .9 * (1 - on), rough + .04 * f, dirt=.45, reach=.05, units=U)
@recipe('slate_grey')
def _(m, t): return lapped(m, 210, [((.098, .106, .117), 40), ((.085, .093, .104), 30), ((.115, .12, .127), 20), ((.10, .10, .098), 10)], (.18, .32), .007, edge=.10)
@recipe('slate_mixed')
def _(m, t): return lapped(m, 211, [((.125, .135, .122), 27), ((.112, .104, .118), 24), ((.112, .122, .130), 22), ((.155, .160, .142), 12), ((.090, .086, .094), 8), ((.135, .092, .080), 5), ((.155, .138, .108), 2)], (.17, .32), .008, edge=.12)
@recipe('slate_red')
def _(m, t): return lapped(m, 212, [((.155, .070, .057), 45), ((.13, .058, .05), 30), ((.18, .09, .073), 25)], (.18, .32), .007, edge=.1)
@recipe('asphalt_shingle')
def _(m, t):
    W = 4.; e, p = m['course'], m['module']; U = Units(bonded(W, W, p, e), W, 1, 0, 213); g = noise(W, .004, .0016, .2, 214); th = .003 + .0035 * (U.r(3) > .45).float() * ss(.006, .012, torch.minimum(U.dl, U.dr)); c = torch.tensor((.30, .295, .285), device=dev)[:, None, None] * torch.exp(.22 * g + (U.r(1) - .5) * .5 + .04 * noise(W, 1.2, .1, 2.4, 215) - .25 * torch.exp(-U.dt / .012))[None]
    return Mat(W, c, th * (1.1 - U.db / U.h * .9) + .0005 * g - .003 * ss(.003, .001, torch.minimum(U.dl, U.dr)) * (U.r(3) > .45).float(), .94, dirt=.5, reach=.03, units=U)
@recipe('shingle_siding')
def _(m, t): M = lapped(m, 216, [((.42, .38, .33), 1)], (.09, .2), .009, .005, .002, .86, .0003, .003, .16, .06, streak=.10); g = M.units.window(noise(3.6, .06, .002, 1.4, 217, ay=1 / 20), 40); M.col = M.col * torch.exp(.10 * g)[None]; M.H = M.H + .0004 * g; return M
@recipe('roof_tile_clay')
def _(m, t):
    W = 3.; e, p = m['course'], m['module']; U = Units(bonded(W, W, p, e, 'stack'), W, 1, 0, 218); q = U.dl / U.w; s = torch.sin(2 * math.pi * q); f = U.window(noise(W, .15, .004, 1.7, 219), 40); H = .018 * s + .016 * (1.05 - U.db / U.h) + .0004 * f + (U.r(4) - .5) * .003; c = palette(U, [((.28, .12, .07), 40), ((.24, .10, .06), 30), ((.32, .15, .09), 20), ((.17, .085, .06), 10)], 0, .1, .05) * torch.exp(.07 * f + .06 * noise(W, .6, .02, 1.9, 220))[None]; return Mat(W, c, H, .82, dirt=.5, reach=.08, units=U)
@recipe('roof_membrane')
def _(m, t):
    W = 6.; x, y = grid(); u = (x * W) % 3.; d = torch.minimum(u, 3. - u); lap = ss(0, .003, u) * ss(.12, .115, u); n = noise(W, 2.5, .03, 2.2, 221); pond = ss(.5, 1.6, noise(W, 3., .1, 2.8, 222)); ring = torch.exp(-((noise(W, 3., .1, 2.8, 222) - .6) / .06) ** 2); c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.05 * n - .16 * pond - .10 * ring - .12 * torch.exp(-(u / .008) ** 2))[None]; return Mat(W, c, .002 * lap + .0006 * noise(W, .8, .08, 2.6, 223), .7 + .03 * n, dirt=.1, reach=.02)

# ---------------------------------------------------------------- ground from photographs of real ground
def ground(m, a, b=None, blend=.5, hue=None, seed=0, mean=True, contrast=1., wl=1.2, extra=None, relief=None, sat=1.):
    """a scan, or two mixed by a slow noise and by height; mean colour set by materials.json"""
    W = m['tile'][0]; rel = (relief or m['relief']) / 1000
    def one(n): return scan(n, W, 'col'), norm01(scan(n, W, 'hgt'), .002, .998), scan(n, W, 'nor'), scan(n, W, 'rgh'), scan(n, W, 'ao')
    A = one(a); c, h, n, r, o = A
    if b:
        B = one(b); k = ss(-.25, .25, noise(W, wl, .06, 2.2, seed + 1) + (B[1] - A[1]) * 1.6 + (blend - .5) * 2.4); ga, gb = c.mean((1, 2)), B[0].mean((1, 2)); c = mix(c, B[0] * mix(torch.ones(3, device=dev), ga / gb, .5)[:, None, None], k[None]); h, r, o = mix(h, B[1], k), mix(r, B[3], k), mix(o, B[4], k); n = mix(n, B[2], k[None]); n = n / n.norm(dim=0)[None]
    if sat != 1: c = mix(lum(c)[None], c, sat).clamp(min=.001)
    if contrast != 1: g = c.mean((1, 2))[:, None, None]; c = g * (c / g).clamp(min=.02) ** contrast
    M = Mat(W, c, h * rel, r, ao=o, nor=n, dirt=0); return extra(M) if extra else M
@recipe('asphalt_road')
def _(m, t): return ground(m, 'asphalt_02', sat=.4)
@recipe('asphalt_path')
def _(m, t): return ground(m, 'asphalt_04', sat=.5)
@recipe('roof_gravel')
def _(m, t): return ground(m, 'gravel_ground_01', 'gravel_floor_02', .45, sat=.8)
@recipe('gravel')
def _(m, t): return ground(m, 'gravel_floor_02', sat=.9)
@recipe('dirt')
def _(m, t): return ground(m, 'park_dirt', 'dirt_floor', .35)
@recipe('mulch')
def _(m, t): return ground(m, 'wood_chips', 'wood_chip_path', .4)
@recipe('grass_lawn')
def _(m, t): return ground(m, 'leafy_grass', 'forrest_ground_01', .4)
@recipe('grass_rough')
def _(m, t): return ground(m, 'grass_ground', 'withered_grass', .35)
@recipe('green_roof')
def _(m, t): return ground(m, 'mossy_rock', 'forrest_ground_01', .5)
@recipe('leaf_litter')
def _(m, t): return ground(m, 'leaves_forest_ground', 'dry_decay_leaves', .4)
@recipe('forest_floor')
def _(m, t): return ground(m, 'forest_leaves_03', 'forest_ground_04', .45)
@recipe('sand')
def _(m, t): return ground(m, 'sand_02', 'sand_03', .5)
@recipe('snow_ground')
def _(m, t): return ground(m, 'snow_02', 'snow_05', .5, sat=.5, contrast=.5)
@recipe('creek_bed')
def _(m, t): return ground(m, 'dry_riverbed_rock', 'river_small_rocks', .5, sat=.8)
@recipe('running_track')
def _(m, t): M = ground(m, 'asphalt_track', contrast=.6); W = M.W; d1, d2, r, _o = cells(W, .004, 230); M.col = torch.tensor(m['albedo'], device=dev)[:, None, None] * (1 + .5 * (r[0] - .5))[None]; return M
@recipe('turf_artificial')
def _(m, t): W = 4.; g = noise(W, .02, .0024, .8, 231, ay=1 / 3); b = noise(W, .5, .03, 2.2, 232); c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.28 * g + .05 * b)[None]; return Mat(W, c, .004 * g + .003 * b, .85, dirt=.3, reach=.01)

# ---------------------------------------------------------------- paving
@recipe('concrete_walk')
def _(m, t):
    W = m['tile'][0]; U = Units(bonded(W, W, m['module'], m['course'], 'stack'), W, 1, 0, 240); d = torch.minimum(torch.minimum(U.dl, U.dr), torch.minimum(U.db, U.dt)); fr = ss(.052, .048, d); cl = U.window(noise(W, 1.4, .03, 2.3, 242), 40); g = noise(W, .010, .003, .5, 243); tide = U.window(noise(W, 1.1, .08, 2.8, 246), 36); ring = torch.exp(-((tide - .6) / .05) ** 2) * .5 + ss(.6, 1.1, tide) * .6; spot = ss(1.7, 2.4, noise(W, .10, .012, 2., 244)); pit = ss(2.4, 3., noise(W, .02, .004, .8, 245))
    H = .00012 * g + .0004 * cl - .0075 * torch.exp(-(d / .0036) ** 2) - .0008 * torch.exp(-((d - .050) / .003) ** 2) - .0012 * pit + (U.r(3) - .5) * .003; c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.045 * cl + .035 * g * (1 - .6 * fr) + .03 * fr - .06 * ring - .10 * spot - .4 * pit + (U.r(4) - .5) * .09 - .55 * torch.exp(-(d / .0036) ** 2))[None]
    return Mat(W, c, H, .88 - .05 * fr, dirt=.3, reach=.02, units=U)
LAYOUTS['bluestone_paver'] = lambda: random_ashlar(3.6, 3.6, 1, .15, [(2, 3), (3, 4), (4, 3), (5, 1)], (.9, 2.1), 251, wmax=7, wmin=2)
@recipe('bluestone_paver')
def _(m, t):
    W = 3.6; U = Units(LAYOUTS['bluestone_paver'](), W, 1, 0, 251, warp=.0015, wl=(.5, .02)); M, d = joint_mask(U, .010, 252); mc, mh = mortar(W, 253, (138, 134, 126), -.004); a = U.window(noise(W, 1.1, .09, 3., 254), 40); cl = sum(ss(-.035, .035, a - v + .02 * U.window(noise(W, .12, .01, 1.8, 258), 28)) for v in (-.9, .1, 1.)) / 1.5; n = U.window(noise(W, .6, .01, 2., 255), 36)
    c = palette(U, [((.165, .178, .182), 40), ((.19, .195, .188), 24), ((.14, .15, .155), 14), ((.205, .19, .155), 10), ((.215, .15, .098), 8), ((.165, .15, .155), 4)], 0, .10, .03) * torch.exp(.07 * n + .05 * cl + .03 * noise(W, .006, .002, .4, 256))[None]; H = .0007 * a + .0022 * cl + .00025 * n + .00012 * noise(W, .012, .003, 1.1, 259) + (U.r(9) - .5) * .003 - .0025 * (1 - ss(0, .006, d)); return Mat(W, mix(mc, c, M[None]), mix(mh, H, M), mix(full(.94), .76 + .04 * n, M), dirt=.3, reach=.03, units=U)
@recipe('precast_paver')
def _(m, t): M = panels(m, 257, (.33, .315, .285), .005, -.006, jit=.07, cloud=.05, bed=.0, rough=.86, jcol=(96, 90, 80), edge=.003, off=.5, pits=.4); return M
LAYOUTS['cobble'] = lambda: coursed(2.4, 2.4, 1, [.12] * 20, (.13, .24), 258)
@recipe('cobble')
def _(m, t):
    W = 2.4; U = Units(LAYOUTS['cobble'](), W, 1, 0, 258, warp=.004, wl=(.3, .02)); d = U.dist(.02) - .006; M = ss(-.001, .001, d); f = U.window(noise(W, .1, .004, 1.8, 259), 40); dome = (1 - torch.exp(-d.clamp(min=0) / .012)) * .014; d1, d2, r, _o = cells(W, .004, 260)
    c = palette(U, [((.20, .195, .185), 40), ((.165, .16, .155), 30), ((.225, .205, .18), 20), ((.13, .13, .13), 10)], 0, .12, .04) * (torch.exp(.07 * f) * (1 + .25 * (r[0] - .5)))[None]; mc, mh = mortar(W, 261, (92, 84, 70), -.004, .0018); return Mat(W, mix(mc, c, M[None]), mix(mh, dome + .0012 * f + (U.r(9) - .5) * .005, M), mix(full(.95), full(.78), M), dirt=.45, reach=.05, units=U)

# ---------------------------------------------------------------- the gorge
def strata(W, seed, thin=(.012, .05), thick=(.06, .24), share=.3, deep=.10, warp_=.03, blocks=(.25, 1.1)):
    """thin-bedded shale with harder siltstone beds: every bed breaks back to its own depth along upright cracks. -> H, bed number, hard 0/1, place in bed 0..1"""
    r = np.random.default_rng(seed); y = 0; th = []; hard = []
    while y < W:
        if r.random() < share * .35: k = [np.exp(r.uniform(np.log(thick[0]), np.log(thick[1])))]; hd = 1
        else: k = np.exp(r.uniform(np.log(thin[0]), np.log(thin[1]), r.integers(2, 7))).tolist(); hd = 0
        th += k; hard += [hd] * len(k); y += sum(k)
    th = np.array(th); th *= W / th.sum(); top = np.cumsum(th); nb = len(th); set_ = np.zeros(nb); s = 0
    for i in range(nb): s = .72 * s + r.normal(0, .5); set_[i] = s + (.55 if hard[i] else -.15) + r.normal(0, .22)
    set_ -= set_.mean(); X, Yv = grid(); wv = noise(W, 3., .12, 2.8, seed + 1, ay=2.) * warp_; Y = (Yv * W + wv) % W; lut = torch.from_numpy(np.searchsorted(top, (np.arange(N * 8) + .5) / (N * 8) * W).clip(0, nb - 1)).to(dev); b = lut[(Y / W * N * 8).long() % (N * 8)]
    T = lambda v: torch.as_tensor(np.asarray(v, np.float32), device=dev)[b]; y0 = T(top - th); t = T(th); f = ((Y - y0) / t).clamp(0, 1); hd = T(hard); c = torch.arange(N, device=dev)[None].expand(N, N)
    n1 = noise(W, .9, .012, 2., seed + 2, ax=1 / 2.2); br = n1[(torch.arange(N, device=dev)[:, None] + b * 389) % N, c]; bl = torch.zeros(nb, N, device=dev)      # blocks between upright cracks
    for i in range(nb):
        q = []; x = r.uniform(0, .5)
        while x < W: q.append(x); x += np.exp(r.uniform(np.log(blocks[0]), np.log(blocks[1]))) * (1 if hard[i] else .6)
        bl[i] = torch.from_numpy(r.normal(0, 1, len(q) + 1).astype(np.float32)).to(dev)[torch.from_numpy(np.searchsorted(q, (np.arange(N) + .5) / N * W) % len(q)).to(dev)]
    xi = (c + (noise(W, .4, .02, 2., seed + 3) * .012 / W * N).long()) % N; H = deep * (T(set_) * .5 + .20 * bl[b, xi] + .16 * br); e = torch.minimum(f, 1 - f) * t; H = H - .010 * torch.exp(-e / .006) * (.4 + .6 * hd) + deep * .5 * noise(W, 2.5, .3, 2.6, seed + 4); return H, b, hd, f, T(r.random(nb)), T(r.random(nb))
def gorge(m, seed, moss=0.):
    W = m['tile'][0]; H, b, hd, f, r1, r2 = strata(W, seed); lam = noise(W, .3, .003, 1.4, seed + 10, ax=1 / 12); fr = noise(W, .12, .004, 1.7, seed + 11); sc = scan('dark_rock', W, hp=.06); H = H + (.0022 * lam * (1 - hd) + .0018 * fr * hd + .0014 * sc)
    a = torch.tensor((.118, .112, .102), device=dev)[:, None, None]; s = torch.tensor((.185, .172, .148), device=dev)[:, None, None]; c = mix(a, s, (.75 * hd)[None]) * torch.exp((r1 - .5) * .45 + .07 * lam + .08 * fr + .12 * noise(W, 2., .05, 2.2, seed + 12))[None]; ru = ss(.72, .95, r2) * ss(-.4, 1.2, noise(W, .8, .02, 2., seed + 13, ax=1 / 2)); c = mix(c, torch.tensor((.21, .125, .06), device=dev)[:, None, None], (.55 * ru)[None]); wet = ss(.4, 1.6, noise(W, .9, .02, 1.7, seed + 14, ay=1 / 7)); c = c * (1 - .35 * wet)[None]; rough = .88 - .3 * wet
    if moss: gx, gy = slopes(blur(H, .008, W), W); k = ss(-.1, .8, -gy * .5 + .55 * noise(W, .9, .01, 1.9, seed + 15) + moss - .4); mo = torch.tensor((.062, .085, .022), device=dev)[:, None, None] * torch.exp(.3 * noise(W, .06, .003, 1.2, seed + 16))[None]; c = mix(c, mo, k[None]); H = H + .006 * k * (1 + .5 * noise(W, .02, .003, 1., seed + 17)); rough = mix(rough, .95, k)
    return Mat(W, c, H, rough, dirt=.5, reach=.25, lock=False)
@recipe('shale_rock')
def _(m, t): return gorge(m, 270)
@recipe('shale_moss')
def _(m, t): return gorge(m, 290, .55)

# ================================================================ asked for by the tower job
CALM = [2, 5, 14, 16, 17, 22, 24, 27, 28]      # blocks of sandstone_blocks_05 with broad, clean fracture planes
@recipe('sandstone_buff_rock')
def _(m, t):
    n = 'sandstone_blocks_05'; W = 3.; Wf, h, col = load(n)[:3]; L = level(n); f = col / torch.stack([blur(c, .10, Wf) for c in col]); H, D = bomb([L, f], Wf, W, .40, inside(n, .15, 400, 5, CALM), 300, ay=1.1, sharp=2.4, wob=.006)
    band = noise(W, .5, .006, 1.7, 308, ax=1 / 9, ay=1.3); led = noise(W, 1.4, .14, 3., 306, ax=1 / 5) + .04 * noise(W, .12, .012, 1.9, 311); H = 1.25 * H + .010 * noise(W, 1.2, .25, 3., 305) + .006 * sum(ss(-.05, .05, led - v) for v in (-.9, .6)) + .0005 * band
    c = torch.tensor((.42, .385, .32), device=dev)[:, None, None] * D ** .5 * torch.exp(.05 * band + .06 * noise(W, 1.2, .08, 2.4, 309))[None]; gy = slopes(blur(H, .003, W), W)[1]; k = ss(.05, .9, gy); c = mix(c, rgb(196, 158, 112)[:, None, None] * (lum(c) / lum(rgb(196, 158, 112)))[None], (.6 * k)[None]); return Mat(W, c, H, .89, dirt=.35, reach=.08)
@recipe('copper_leaded')
def _(m, t):
    W = 3.; n = noise(W, .8, .008, 1.9, 310); run = noise(W, .5, .008, 1.6, 311, ay=1 / 10); dk = ss(.3, 1.8, run + .35 * n); c = mix(torch.tensor((.32, .37, .365), device=dev)[:, None, None], torch.tensor((.40, .44, .43), device=dev)[:, None, None], (.6 * ss(0, 1.6, noise(W, .4, .01, 1.7, 312)))[None]); c = mix(c, torch.tensor((.085, .062, .046), device=dev)[:, None, None], (.6 * dk)[None]); return Mat(W, c * torch.exp(.05 * n)[None], .00012 * n, .60 + .06 * n.clamp(-1, 2), dirt=0)

# ================================================================ asked for by sites-a
def cleft(W, seed, big=1.1, small=.09, levels=(-.9, .1, 1.), step=.0022):
    """split bluestone: a few flat terraces with thin ragged edges, gentle swell. -> height, terrace 0..1, edge mask"""
    a = noise(W, big, small, 3., seed); r = .03 * noise(W, .12, .008, 1.7, seed + 1); q = [a - v + r for v in levels]; t = sum(ss(-.02, .02, x) for x in q) / len(q); e = sum(torch.exp(-(x / .03) ** 2) for x in q).clamp(max=1); return step * t * len(q) / 2 + .0008 * a, t, e
@recipe('flagstone_cleft')
def _(m, t):
    W = 2.4; H, te, e = cleft(W, 320, small=.12, levels=(-1.1, -.2, .7, 1.5), step=.0020); wv = noise(W, 1.2, .3, 3., 321); pl = warp(noise(W, .5, .006, 1.7, 322, ax=1 / 5), None, .02 * wv, W); g = noise(W, .010, .0024, .9, 323); sp = ss(2.3, 3., noise(W, .05, .004, 1.3, 324)); n = noise(W, 1., .03, 2.2, 325)
    c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.05 * n + .04 * (te - .5) + .014 * pl + .035 * g - .10 * e)[None]; c = mix(c, rgb(176, 128, 84)[:, None, None], (.45 * sp)[None]); return Mat(W, c, H + .00008 * pl + .00012 * g + .0005 * noise(W, .25, .03, 2.4, 326), .80 + .015 * pl.clamp(-1.5, 1.5), dirt=.25, reach=.02)
@recipe('concrete_paving')
def _(m, t):
    W = 3.; n = noise(W, 1.6, .05, 2.4, 330); g = noise(W, .010, .0032, .5, 331); tide = noise(W, 1.2, .10, 2.8, 332); ring = torch.exp(-((tide - .5) / .05) ** 2) * .6 + ss(.5, .9, tide) * .5; d1, d2, r, _o = cells(W, .035, 333); pea = ss(.0045, .003, d1 * (1 + .2 * noise(W, .02, .005, 1.5, 334))) * (r[0] < .10).float(); pin = ss(2.4, 3., noise(W, .02, .004, .9, 335)); worn = ss(-.4, 1.2, noise(W, .9, .04, 2.1, 336))
    c = torch.tensor(m['albedo'], device=dev)[:, None, None] * torch.exp(.035 * n + .035 * g * (.5 + worn) - .05 * ring - .45 * pin + pea * (r[1] - .6) * .5)[None]; return Mat(W, c, .00010 * g + .0003 * n + .0002 * pea - .0012 * pin, .88 - .03 * worn, dirt=.2, reach=.01)
