"""Willard Straight Hall, 1925, Delano & Aldrich. Student union between Ho Plaza (ground +8.4) and Libe Slope (ground -3.4).

Measured in photographs whose cameras were recovered from lidar points (0.1 m), in aerials of five years and in the lidar itself. Frame turned 2.15 degrees
(roof planes), not 2.89 as in measure.json. Everything stands on bays of 3.91 m (hall, north block, terrace, south wing) or 4.43 m (east wing).
  East front    coped gable with a chimney block on the tip, slit under it. Great window 1+3+1 lights, 4 tiers, net tracery. Portal: arch with rosettes, 6 panels, arms,
                8 shields, 2 shafts with beasts. Two tall side windows with labels, 2 front buttresses with niches, 2 angle buttresses, lanterns, banners, 3 steps, benches, 2 lamp posts.
  North side    from the east: 2 stacked windows and 2 small ones under a parapet; cross gable (4 lights in 2 tiers over 4, 4 more below); stair turret with 2 slits; 3 great windows
                of 4 lights; chimney breast with 3 flues; 3 bays with great window, slit, 4-light window and 2 cellar windows each; 6 buttresses.
                Low block: 3 bays x 3 storeys between buttresses, then a wall with a small gable (4 lights, tracery) and single and double lights, back door.
  West gable    7 lights grouped 2+3+2, canted oriel with 4+1+1 lights, 3 tall slits, 4 buttresses in 3 stages.
  Terrace       deck +9.15, 10 windows of 4 lights over single lights on the west, buttresses between, merlons with gaps over the windows.
  East wing     7 bays of two lights in 3 tiers over arched cellar windows. Dormers: east 7 below and 3 above, courtyard 6 below and 6 above. Chimney with 4 flues on the ridge.
  South wing    east gable with canted oriel (4+1+1 lights, 3 tiers), 4 lights and a slit; south slope 2 wall gables, 3 low and 2 high dormers; west gable with a tall window of 4 lights.
Guessed: windows of the south wing's south wall and of the block facing the terrace, stair tower openings, everything on the hall's south side below the great windows."""
from kit import *
from kit.parts import plan
from kit_ext import gothic as go
from kit_ext import ag_quad as aq

INFO = dict(slug='willard-straight-hall', name='Willard Straight Hall', osm=[310881325], year=1925, old=True, landmark=True, rotation=2.15, corner='ne', eye='47,22,26,13.6,15,62', sun=[115, 38])

W0, E1, S0, N1, YC = -28.85, 25.89, 7.42, 21.24, 14.33     # hall: west, east, south, north walls, ridge
XM, ZE, V0 = 10.5, 18.02, -4.2                              # where the parapeted east part begins, roof height at the walls, level of all bed joints
P, GX = 3.91, lambda i: -2.4 - 3.91 * i
LIME = ('limestone_smooth', (.93, .87, .77)); SLATE = ('slate_grey', (.92, .97, 1.06)); PAVE = ('bluestone_smooth', (.95, .98, .98))


def build(b):
    b.style(wall=('llenroc_ashlar', (1.08, .98, .82)), trim=LIME, roof=SLATE, frame=('paint_smooth', '#8d877a'), metal='lead', iron='iron_black', door=('wood_door', (.8, .62, .5)), gutter='copper_brown')
    hall(b); north_block(b); east_wing(b); south_wing(b); terrace(b); front(b); court(b)


# ------------------------------------------------------------------ windows
def great_bay(sill=.32): return go.Great(2.4, 4.57, rise=1.17, splay=.14, depth=.2, groups=(4,), tiers=[(.42, 1.72, 'flat'), (1.82, 2.82, 'tudor'), (2.9, 3.72, 'tudor')], top='panels', y_top=3.8, slope=sill, surround=False, hood=False, orders=1)
def low_bay(): return go.Great(2.36, 2.75, 'tudor', .46, splay=.2, depth=.2, groups=(4,), tiers=[(.28, 1.62, 'flat'), (1.72, 2.6, 'flat')], top=None, slope=.24, surround=False, hood=True, bw=.02, orders=1, thin=.09)
def narrow(w=.36, h=1.0): return fixed(w, h, 2, 4, recess=.16, surround='stone', sw=.1, bar=.012, fw=.02, frame='metal_dark', sill_h=.1)
def cellar(): return casement(1.0, 1.45, 2, lights=(2, 4), recess=.24, bar=.014, frame=('paint_smooth', '#3a3833'))
def two(h=1.55): return go.mull(1.42, h, 2, light_head='flat')
def one(h=1.55, w=.8, **k): return go.mull(w, h, 1, light_head='flat', **k)


# ------------------------------------------------------------------ the hall and what stands on it
def hall(b):
    g = b.g; lod = b.lod; tan = math.tan(rad(51.1)); za = 26.58 + .5
    a = b.mass(rect(W0, S0, XM, N1), ZE, v0=V0, name='hall'); a.hide('E'); N, S, W = a['N'], a['S'], a['W']; n = lambda x: XM - x; s = lambda x: x - W0
    f = b.mass(rect(XM, S0, E1, N1), ZE, v0=V0, name='front hall'); f.hide('W'); FN, FS, E = f['N'], f['S'], f['E']; fn = lambda x: E1 - x; fs = lambda x: x - XM
    b.solid(rect(W0, S0, E1, N1), -4, 26)
    kw = dict(gables=[1, 3], verge=0); roofs.make(b, a, 'gable', 51.1, ring=rect(W0 + .3, S0, XM + .03, N1), overhang=.34, eave='thin', gutter=True, soffit=('wood_weathered', (.5, .42, .36)), **kw); roofs.make(b, f, 'gable', 51.1, ring=rect(XM + .03, S0, E1 - .3, N1), overhang=0, eave=None, **kw)
    # tops of the walls: gables, cross gable, parapets
    X = [(0, 22.0), (.42, 22.0), (n(6.25), 27.0), (8.08, 22.0), (8.4, 22.0)]; k = N.L - .5; N.top = X + [(8.4, ZE), (k, ZE), (k, 19.4), (N.L, 19.4)]; S.top = [(0, 19.4), (.5, 19.4), (.5, ZE), (S.L, ZE)]; W.top = go.slope(W.L, N1 - YC, za, 19.4, tan); E.top = go.slope(E.L, YC - S0, za, 19.4, tan)
    FN.top = [(0, 19.4), (FN.L, 19.4)]; q = fs(14.6); FS.top = [(0, ZE), (q, ZE), (q, 19.4), (FS.L, 19.4)]
    go.coped(b, N, X, drop=2.2, kneel=(.0, .12)); go.coped(b, W, W.top, kneel=(.42, .42)); go.coped(b, E, E.top, block=(.8, 1.0)); go.coped(b, FN, FN.top, drop=1.4); go.coped(b, FS, [(q, 19.4), (FS.L, 19.4)], drop=1.4)
    x = b.mass(rect(2.12, YC + 1, 10.38, N1 - .4), 21.4, 17.2, v0=V0, name='cross'); x.hide('N', 'S'); go.clip(roofs.make(b, x, 'gable', 51.4, ring=rect(2.12, YC - .1, XM + .04, N1 + .6), gables=[0, 2], overhang=0, verge=0, eave=None), sbox(-99, 0, 10.38, N1 - .3))
    # north and south: bays between buttresses
    full = go.Bay(3.0, 12.3, rise=1.45, parts=[(low_bay(), .28), (narrow(), 5.15), (great_bay(), 7.45)]); upper = go.Bay(3.0, 5.05, rise=1.45, parts=[(great_bay(), .2)]); terr = go.Bay(3.0, 8.15, rise=1.45, parts=[(narrow(.42, 1.35), .95), (great_bay(), 3.3)]); tdoor = go.Bay(3.0, 8.15, rise=1.45, parts=[(door(1.5, 2.55, head='tudor', leaves=2, style='glazed', rows=4, recess=.2, surround='stone', sw=.16, over=None), .02), (great_bay(), 3.3)]); cl = cellar()
    for i in (4, 5, 6):
        for w, u in ((N, n(GX(i))), (S, s(GX(i)))): w.put(full, u, 5.05); w.put(cl, u, [2.25, -1.0])
    N.put(upper, [n(GX(i)) for i in (0, 1, 2)], 12.3); S.put(terr, [s(GX(i)) for i in (0, 1, 3)], 9.2); S.put(tdoor, s(GX(2)), 9.2)
    a.band('string', 4.84, h=.2, out=.07, sides=[N, S]); a.band('watertable', -2.0, h=.45, out=.12, sides=[N, S, W])
    st = ((4.95, .98), (12.15, .72), (16.15, .5))
    for x_ in (-27.85, -23.86, -19.95): N.buttress(n(x_), .82, st, cap=.85); S.buttress(s(x_), .82, st, cap=.85)
    N.buttress(n(-16.2), .8, st, cap=.85); S.buttress(s(-16.04), .8, st[1:], cap=.85, v0=9)
    for x_ in (-12.12, -8.27, -4.36): N.buttress(n(x_), .82, ((16.15, .5),), cap=.85, v0=12.2); S.buttress(s(x_), .82, st[1:], cap=.85, v0=9)
    # cross gable: tall window over blind panels over four lights; one more window at the roof of the low block
    u = n(6.22); N.put(go.Great(3.1, 4.25, rise=1.75, splay=.28, depth=.28, groups=(4,), tiers=[(.36, 1.55, 'flat'), (1.65, 2.62, 'tudor')], top='panels', y_top=2.7, slope=.22, bw=.16, tooth=.12, orders=2), u, 19.15); N.put(go.mull(2.76, 2.2, 4, (1.4,), light_head='flat', recess=.24), u, 15.45); N.put(go.mull(1.95, 1.4, 4, light_head='flat'), n(7.35), 12.95)
    if lod < 2:
        g.plate(rect(u - 1.45, 17.65, u + 1.45, 19.12), -.02, .012, LIME, F=N.F, bevel=0)
        for q in range(4): g.plate(go.light(u - 1.02 + q * .68, .54, 17.78, 18.85, 'tudor', False), .008, .014, LIME, F=N.F, bevel=0, tint=arr([.72] * 3), sides=False) if lod == 0 else None
    stacked = lambda w, u, z: (w.put(two(1.6), u, [z, z + 2.85]), g.plate(rect(u - .71, z + 1.86, u + .71, z + 2.7), -.03, .014, LIME, F=w.F, bevel=.004) if lod < 2 else None)
    stacked(FN, fn(21.2), 10.15); stacked(FN, fn(24.35), 10.15); FN.put(two(2.15), fn(21.2), 15.5); FN.put(go.mull(1.5, 2.15, 2, (1.35,), light_head='flat'), fn(16.2), 15.5); FN.put(one(1.7), fn(20.35), 5.9); stacked(FS, fs(21.6), 9.95); FS.put(two(2.15), fs(21.6), 15.4)
    west_gable(b, W); turret(b); chimneys(b, N, n)
    for w, u, z in ((N, n(-20.9), 17.6), (N, n(-13.2) + 6.4, 17.6), (S, s(-20.9), 17.6), (N, n(-6.3) - 1.95, 17.6)): w.downpipe(u, z, None if z and u > 26 else 12.45, mat='lead')


def west_gable(b, W):
    u = N1 - YC; W.put(go.Great(5.5, 10.6, rise=3.25, splay=.58, depth=.55, groups=(2, 3, 2), tiers=[(.62, 2.5, 'flat'), (2.62, 4.1, 'flat'), (4.22, 5.65, 'flat'), (5.77, 7.1, 'tudor'), (7.2, 8.25, 'tudor', (1, 2, 1))], top='panels', y_top=8.34, slope=.5, thin=.11, thick=.3, bw=.2, tooth=.0, course=.5), u, 12.35)
    st = lambda t: ((5.0, 1.05), (12.4, .78), (t, .52))
    for sg in (-1, 1): W.buttress(u + sg * 6.35, 1.05, st(18.95), cap=.35); W.buttress(u + sg * 3.35, 1.05, st(18.2), cap=.42)
    sl = go.mull(.62, 4.55, 1, light_head='flat', recess=.3, tooth=(.17, .17, .5)); W.put(sl, [u - 1.07, u, u + 1.07], -.88); W.put(sl, [u - 4.95, u + 4.95], -.88)
    fr = dict(surround=None, sill=None, recess=.12, splay=.03, light_head='flat', mull=.09)
    go.oriel(b, W, u, 3.6, .92, 4.65, 9.55, mullioned(2.2, 2.7, 4, (1.85,), **fr), mullioned(.62, 2.7, 1, (1.85,), **fr), foot=.95, cant=58, para=.95, sill=5.55)


def turret(b):
    g = b.g; c = .46; x0, x1, y0, y1 = -.72, 2.36, 20.5, 23.2; T = b.mass([(x0, y0), (x1, y0), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c)], 23.6, 14.7, v0=V0, name='turret'); nf = T['N']; nf.put(narrow(.34, 1.15), nf.L / 2 + .1, [15.9, 19.95]); T.roof('flat', parapet=.55, mat=('roof_membrane', (.2, .2, .2)), t=.36, cope_h=.16, cope_out=.07); T.band('string', 22.0, h=.2, out=.07)
    B = b.mass(rect(-1.1, 21, 3.3, 23.66), 14.82, 12.2, v0=V0, name='turret foot'); B.hide('S'); B.roof('flat', parapet=.02); g.sweep(rect(-1.1, 21, 3.3, 23.66), [(0, 0), (.06, 0), (.06, .07), (-.5, .2)], LIME, z=14.82, closed=True, w=.6)


def chimneys(b, N, n):
    g = b.g; x0, x1 = -16.0, -12.45
    B = b.mass(rect(x0, 20.55, x1, 22.15), 21.45, v0=V0, name='breast'); B['N'].put(one(1.45), 1.75, 2.25); B.band('string', 12.2, h=.2, out=.06); B.band('string', 4.84, h=.2, out=.07); B.band('watertable', -1.2, h=.4, out=.12)
    g.sweep(rect(x0, 20.55, x1, 22.15), [(0, 0), (.07, 0), (.08, .1), (.04, .14), (-.22, .72)], LIME, z=21.42, closed=True, w=.6); go.stack(b, x0 + .24, x1 - .24, 20.55 + .16, 22.0, 22.0, 27.1, 3)
    # on the ridge of the hall
    b.mass(rect(.12, 12.85, 1.72, 15.95), 24.6, 22, v0=V0, name='ridge foot').is_part = True; g.sweep(rect(.12, 12.85, 1.72, 15.95), [(0, 0), (.05, 0), (.05, .1), (-.1, .3)], LIME, z=24.6, closed=True, w=.6)
    b.mass(rect(.2, 12.95, 1.64, 15.85), 27.1, 24.6, v0=V0, name='ridge stack').is_part = True; g.sweep(rect(.2, 12.95, 1.64, 15.85), [(0, 0), (.07, 0), (.07, .12), (-.1, .36)], LIME, z=27.1, closed=True, w=.6); go.stack(b, .3, 1.54, 13.1, 15.7, 27.2, 29.65, 2, side='y', pots=False)


# ------------------------------------------------------------------ low block on the north
def north_block(b):
    g = b.g; z = 12.66; m = b.mass([(-12.67, N1 - .1), (19.6, N1 - .1), (19.6, 27.29), (-.1, 27.29), (-.1, 30.89), (-12.67, 30.89)], z, v0=V0, name='block'); m['S'].off(); A, B, W, E, E2 = m.at(-6, 30.89), m.at(10, 27.29), m['W'], m.at(19.6, 24), m.at(-.1, 29); u = lambda x: 19.6 - x; b.solid(rect(-12.67, N1, 19.6, 27.29), -4, z); b.solid(rect(-12.67, 27, -.1, 30.89), -4, z)
    m.roof('flat', parapet=.24, mat=('roof_membrane', '#a9a596'), t=.44, cope_h=.15, cope_out=.06)
    B.top = [(0, z), (u(14.95), z), (u(11.66), 17.2), (u(8.37), z), (B.L, z)]; go.coped(b, B, B.top[1:4], drop=.9, ends=False); roofs.make(b, m, 'gable', 53.7, ring=rect(8.37, N1 - .1, 14.95, 27.0), z=12.42, gables=[0, 2], overhang=0, verge=0, eave=None)
    mid = go.Great(2.3, 2.6, 'segmental', .36, splay=.16, depth=.2, groups=(3,), tiers=[(.3, 1.72, 'flat'), (1.82, 2.5, 'flat')], top=None, slope=.24, bw=.14, tooth=.1, hood=False, orders=1)
    us = [-.1 - GX(i) + .03 for i in range(3)]; A.put(two(), us, 10.05); A.put(mid, us, 5.35); A.put(one(1.95, .92), us, 2.05); A.band('string', 4.78, h=.2, out=.06)
    for x in (-.46, -4.38, -8.29, -12.3): A.buttress(-.1 - x, .64, ((4.9, .62), (11.25, .42)), cap=.5)
    B.put(two(), [u(4.15), u(16.4)], 10.05); B.put(one(), u(1.35), 10.05); B.put(one(1.75), u(1.35), 5.75); B.put(one(1.6), u(1.35), 2.35); B.put(one(1.7, .86), u(7.35), 5.75)
    B.put(go.Great(2.9, 4.75, rise=1.7, splay=.3, depth=.3, groups=(4,), tiers=[(.45, 1.75, 'flat'), (1.85, 2.9, 'flat'), (3.0, 3.72, 'tudor')], top='panels', y_top=3.8, slope=.3, bw=.16, tooth=.12, orders=2), u(11.66), 9.55); B.put(go.mull(2.7, 1.7, 4, light_head='flat'), u(11.66), 5.65)
    zd = b.ground(4.6, 28) + .08; B.put(door(2.1, 2.35, head='segmental', leaves=2, style='metal', rows=1, leaf_mat=('metal_dark', (1.4, 1.5, 1.4)), recess=.5, surround=('arch',), trim=LIME, arch_d=.24), u(4.6), zd)
    for w, us in ((W, [2.6, 6.6]), (E, [3.1])): w.put(two(), us, 10.05); w.put(one(1.75), us, 5.75)
    W.put(one(1.9), [2.6, 6.6], 2.05); E2.put(one(1.55, .62), 1.8, 10.05)
    for x, y, w, d, h in ((-9.4, 25.4, 2.4, 1.6, 1.0), (-3.0, 26.2, 1.4, 1.2, .8)): b.plant(x, y, w, d, h, z=12.42, kind='box')
    g.box(17.0, 18.2, 23.2, 24.4, 12.42, 12.85, ('paint_smooth', '#c9c7bf'), skip='d')


# ------------------------------------------------------------------ dormers
def dormer_row(r, side, at, up, p):
    w = casement(1.06, 1.22, 2, lights=(3, 4), recess=.05, fw=.045, bar=.014, frame=('paint_smooth', '#b9b3a4'), sill=None); return r.dormers(side, w, at=[abs(q - p) for q in at], w=1.36, h=1.42, up=up, kind='hip', pitch=48, wall=SLATE, cheek=SLATE, overhang=.1, eave='thin', soffit=SLATE)


def east_wing(b):
    x0, x1, y0 = 4.88, 17.64, -28.9; m = b.mass(rect(x0, y0, x1, S0), 14.75, v0=V0, name='east wing'); m.hide('N', 'S'); b.solid(rect(x0, y0, x1, S0), 4, 20); E = m['E']; ys = [5.38 - 4.43 * k for k in range(7)]; u = lambda y: y - y0
    r = roofs.make(b, m, 'gable', 53, ring=rect(x0, y0, x1, YC - .2), gables=[0, 2], overhang=.42, verge=0, eave='thin', gutter=True, soffit=('wood_weathered', (.5, .42, .36)))
    E.put(go.mull(1.5, 3.6, 2, (1.38, 2.52), label=True), [u(y) for y in ys], 10.12); E.put(casement(1.62, 1.3, 2, lights=(3, 3), head='segmental', recess=.22, bar=.014, surround='arch', trim=('bluestone_smooth', (1.2, 1.05, .85)), arch_d=.26, frame=('paint_smooth', '#c9c3b2'), sill=LIME), [u(y) for y in ys[:6]], 6.92); E.band('string', 8.9, h=.2, out=.07); E.band('watertable', 6.86, h=.3, out=.06)
    for y in (3.2, -10.2): E.downpipe(u(y), 14.2, mat='copper_brown')
    s = r.face('E'); p = float(s.p0[1]); q = float(r.face('W').p0[1]); dormer_row(r, 'E', ys, 1.3, p); dormer_row(r, 'E', [-1.22, -7.85, -14.5], 4.35, p); dormer_row(r, 'W', [.8, -3.55, -8.0, -12.4, -16.85, -21.3], 1.3, q); dormer_row(r, 'W', [5.2, -1.5, -5.95, -10.3, -14.7, -21.3], 4.35, q)
    g = b.g; B = rect(9.72, -11.5, 13.0, -9.85); b.mass(B, 23.75, 19.5, v0=V0, name='stack foot').is_part = True; g.sweep(B, [(0, 0), (.06, 0), (.06, .1), (-.14, .34)], LIME, z=23.75, closed=True, w=.6); go.stack(b, 9.88, 12.84, -11.34, -10.0, 23.95, 26.5, 4, pots=True)
    # glazed corridor on the terrace, roof +12.44
    c = b.mass(rect(-1.75, -23.1, x0 + .05, 2.2), 12.6, 8.9, v0=V0, name='corridor'); c.hide('N', 'S', 'E'); b.solid(rect(-1.75, -23.1, x0, 2.2), 8, 12.6); c.roof('flat', parapet=.16, mat=('standing_seam', '#6f7375'), t=.36, cope=('metal_panel_light', '#c9cbc6'), cope_h=.1); w = c['W']; v = lambda y: 2.2 - y
    w.put(go.mull(3.1, 2.5, 4, (1.72,), light_head='tudor', lit=.6), [v(y) for y in (.0, -8.7, -13.0, -21.3)], 9.75); w.put(door(2.0, 2.75, head='tudor', leaves=2, style='glazed', rows=4, over=None, surround='stone', sw=.2, recess=.24), [v(-4.35), v(-17.3)], 9.2); w.band('string', 12.35, h=.16, out=.06)
    # lift and stair tower between hall and wing
    t = b.mass(rect(-.53, 2.12, 6.4, S0 + .05), 17.98, 8.9, v0=V0, name='tower'); t.hide('N'); t.roof('flat', parapet=.45, mat=('roof_membrane', '#8a8172'), t=.4, cope=('copper_patina', (1.15, 1.15, 1.15)), cope_h=.14, cope_out=.09); t.band('flat', 17.55, h=.42, out=.05, mat=('copper_patina', (1.15, 1.15, 1.15))); t['W'].put(narrow(.5, 1.6), 2.6, [10.4, 14.2]); t['S'].put(two(1.7), 2.2, 13.9)
    if b.lod == 0: g.tube([(.2, 6.8, 17.75), (5.6, 2.8, 17.75)], .07, 'metal_dark', n=6); b.plant(4.6, 5.6, 1.6, 1.3, 1.0, z=17.56, kind='ahu')
    # porch in the corner, reached by a path at +7.1
    k = b.mass(rect(x1 - .05, -23.2, 20.35, -19.72), 11.5, v0=V0, name='porch'); k.hide('W', 'S'); k.roof('flat', parapet=.45, mat=('roof_membrane', '#6d6a63'), t=.36); e = k['E']; e.put(door(1.9, 2.5, head='tudor', leaves=2, style='panel', over=None, recess=.4, surround=('stone', 'hood'), sw=.3), 1.75, 7.9); e.steps(1.75, 7.9, 2.8, rise=.16, run=.34, landing=.9, mat=PAVE); k['N'].put(one(1.5, .7), 1.4, 8.6); k.band('string', 10.95, h=.16, out=.06)
    if b.lod == 0: g.plate(rect(1.3, 11.02, 2.2, 11.46), 0, .03, LIME, F=e.F, bevel=.01); [go.rosette(g, e.F.at(x, 11.24, .03), .14, LIME) for x in (1.52, 1.98)]


# ------------------------------------------------------------------ south wing
def south_wing(b):
    g = b.g; x0, x1, y0, y1 = -.43, 20.43, -34.67, -23.1; yc = (y0 + y1) / 2; ze = 15.95; m = b.mass(rect(x0, y0, x1, y1), ze, v0=V0, name='south wing'); S, E, W, N = m['S'], m['E'], m['W'], m['N']; r = m.roof('gable', 51.2, ridge='x', overhang=.36, verge=.04, eave='thin', gutter=True, soffit=('wood_weathered', (.5, .42, .36))); xs = [2.2, 6.1, 10.0, 13.9, 17.8]; u = lambda x: x - x0
    T = [(0, ze)]
    for c in (6.1, 13.9): T += [(u(c) - 2.5, ze), (u(c), 19.12), (u(c) + 2.5, ze)]
    S.top = T + [(S.L, ze)]
    for c in (6.1, 13.9): go.hat(b, m, rect(c - 2.5, y0 - .6, c + 2.5, yc), math.degrees(math.atan((19.16 - ze) / 2.5)), ze, box=sbox(-99, y0 - .05, 99, 99))
    S.put(go.mull(1.5, 3.5, 2, (1.3, 2.42), label=True), [u(x) for x in xs], 10.1); S.put(go.mull(1.9, 1.75, 3, light_head='flat'), [u(6.1), u(13.9)], 15.0); S.put(two(1.75), [u(x) for x in xs], 6.0); S.put(one(1.35, .95), [u(x) for x in xs], 2.0); S.band('string', 5.1, h=.2, out=.06); S.band('string', 9.0, h=.2, out=.06)
    W.put(go.mull(3.5, 4.7, 4, (1.6, 3.15), tooth=(.32, .18, .42)), W.L / 2, 10.2); W.put(one(1.4, .5), W.L / 2, 18.9)
    c = yc - y0; E.put(one(1.45, .52), c, 18.95); E.put(go.mull(2.8, 1.3, 4, light_head='flat', mull=.12), c, 15.72); fr = dict(surround=None, sill=None, recess=.13, splay=.03, light_head='flat', mull=.1)
    go.oriel(b, E, c, 4.5, 1.0, 9.1, 15.25, mullioned(2.5, 3.7, 4, (1.35, 2.55), **fr), mullioned(.72, 3.7, 1, (1.35, 2.55), **fr), foot=.75, cant=50.5, para=1.15, sill=9.8)
    ms = ('aluminium', '#d2d0c8')
    for t, z, h in (('WILLARD', 11.35, .27), ('STRAIGHT HALL', 10.92, .27), ('UNIVERSITY UNIONS', 10.1, .125), ('136 HO PLAZA', 9.84, .125)): b.letters(E.F.at(1.95, z, .004), t, h, mat=ms, raised=.04, font='serif', track=.08)
    p = float(r.face('S').p0[0]); dormer_row(r, 'S', [2.2, 10.0, 17.8], 1.3, p); dormer_row(r, 'S', [8.25, 11.75], 4.3, p); q = float(r.face('N').p0[0]); dormer_row(r, 'N', [2.2, 18.05], 1.2, q); dormer_row(r, 'N', [4.35], 4.0, q)
    B = rect(14.05, -24.35, 16.3, -23.15); b.mass(B, 23.8, 14, v0=V0, name='south foot').is_part = True; g.sweep(B, [(0, 0), (.06, 0), (.06, .1), (-.14, .34)], LIME, z=23.8, closed=True, w=.6); go.stack(b, 14.2, 16.15, -24.2, -23.3, 24.0, 26.45, 3, pots=True)


# ------------------------------------------------------------------ terrace over the dining rooms
def terrace(b):
    g = b.g; x0, x1, y0, y1, z = -16.55, -.4, -34.58, S0 + .05, 9.15; m = b.mass(rect(x0, y0, x1, y1), z, v0=V0, name='terrace'); m.hide('N', 'E'); b.solid(rect(x0, y0, x1, y1), -4, z); m.cap(z, 'precast_paver', (1.12, .98, .9)); W, S = m['W'], m['S']; b.walk(rect(x0 + .4, y0 + .4, -1.75, y1 - .1), z, 'paver')
    ys = [-31.45 + P * k for k in range(10)]; u = lambda y: y1 - y; win = go.mull(2.75, 2.55, 4, (1.74,), light_head='flat'); low = one(1.45, .72)
    W.put(win, [u(y) for y in ys], 5.42); W.put(low, [u(y) for y in ys if y < 1], .85); xs = [x0 + 1.95 + P * k for k in range(4)]; S.put(win, [x - x0 for x in xs], 5.42); S.put(low, [x - x0 for x in xs[:3]], .85)
    for y in [ys[0] - P / 2] + [q + P / 2 for q in ys[:9]]: W.buttress(u(y), .76, ((3.62, .92),), cap=.55)
    for x in (xs[0] + P / 2, xs[1] + P / 2, xs[2] + P / 2): S.buttress(x - x0, .76, ((3.62, .92),), cap=.55)
    m.band('string', 4.12, h=.18, out=.07); m.band('watertable', -2.3, h=.4, out=.1, sides=[W, S])
    go.crenels(b, W, z - .02, [u(y) for y in ys], gap=1.5, h=.46, mh=.62, t=.42); go.crenels(b, S, z - .02, [x - x0 for x in xs], gap=1.5, h=.46, mh=.62, t=.42)
    for y in (ys[0] + P / 2 - .55, ys[2] + P / 2 + .55, ys[4] + P / 2 + .55, ys[6] + P / 2 + .55): W.downpipe(u(y), 8.9, mat='lead')
    d = b.mass(rect(-20.6, 2.0, x0 + .05, y1 - .02), 1.55, v0=V0, name='dock'); d.hide('E', 'N'); d.roof('flat', parapet=.12, mat='concrete_smooth', t=.3); d['W'].put(door(1.5, 2.3, leaves=2, style='metal', leaf_mat='metal_dark'), 2.6, b.ground(-21, 4.6) + .05)


# ------------------------------------------------------------------ entrance front
class Portal(openings.Opening):
    """The doorway composition: arch with rosettes, panels, arms, shields, shafts with beasts, stone teeth at the sides. Foot at the porch floor, w and h of the whole field."""
    w, h, margin = 4.7, 5.26, .3
    A, B = (3.62, 3.58, .6), (2.57, 2.95, .42)      # outer and inner arch: width, height, rise
    D = .8
    def path(s, q, n): return openings.around(q[0], q[1], 'tudor', q[2], n)
    def cuts(s, lod): return [Cut(ccw(s.path(s.A if lod < 2 else s.B, (12, 4, 2)[lod])), .02 if lod == 0 else s.D if lod == 1 else .1, 0, 'trim', bottom=False)]
    def draw(s, g, lod):
        t = LIME; A, B = s.path(s.A, (12, 4, 2)[lod]), s.path(s.B, (12, 4, 2)[lod]); D = s.D
        if lod: g.plate(Polygon([(-2.45, 0), (2.45, 0), (2.45, s.h), (-2.45, s.h)]).difference(Polygon(A if lod == 1 else B)), -.03, .02, t, bevel=0); g.plate(ccw(A if lod == 1 else B), -D, -D + .01 if lod == 1 else -.02, ('wood_door', (.25, .2, .17)), sides=False, bevel=0); return
        prof = [(0, 0), (.1, 0), (.1, -.05), (.18, -.07), (.24, -.14), (.42, -.24), (.5, -.25), (.5, -.3), (.6, -.4), (.72, -.44), (.78, -.45), (.78, -.5), (.86, -.62), (1, -.66), (1, -D)]
        for (a0, d0), (a1, d1) in zip(prof[:-1], prof[1:]):
            P0, P1 = lerp(A, B, a0), lerp(A, B, a1); f = lambda P, z: core.seg(np.c_[P, np.full(len(P), z)], False); S0_, S1_ = f(P0, d0), f(P1, d1); q = np.cross(S0_[:, 1] - S0_[:, 0], S1_[:, 0] - S0_[:, 0]) if abs(a1 - a0) + abs(d1 - d0) > 0 else None; N = unit(q); N = np.where((N * np.c_[-S0_.mean(1)[:, :2] + [0, 1.5], np.full(len(N), .4)]).sum(1, keepdims=True) < 0, -N, N); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]); uv = lambda v: np.stack([np.stack([L[:-1], L[1:]], 1), np.full((len(L) - 1, 2), v)], 2); g.quads(S0_, S1_, N[:, None], N[:, None], uv(-d0 + a0), uv(-d1 + a1), t)
        M = openings.resample(lerp(A, B, .3)[2:-1] if len(A) > 6 else A, 12)
        for p in M[1:-1]: go.rosette(g, Frame((*p, -.17), (1, 0, .0), (0, 1, 0)), .085, t)
        openings.hood(g, s.A[0], s.A[1], 'tudor', s.A[2], t, off=-.01, d=.13, out=.11)
        # field of dressed stone, laid in courses, teeth at the sides
        F = sbox(-2.2, 0, 2.2, s.h).difference(Polygon(A)); r = g.rng; n = 12; c = s.h / n
        for i in range(n):
            for q in polys(F.intersection(sbox(-9, i * c + .0025, 9, (i + 1) * c - .0025))):
                a, e = bbox(q[0])[0], bbox(q[0])[2]; k = max(1, round((e - a) / .7)); X = np.linspace(a, e, k + 1); [g.plate(z, -.04, .012 + r.uniform(-.002, .002), t, bevel=.004, tint=openings.tone(g, .05)) for j in range(k) for z in polys(Polygon(q[0]).intersection(sbox(X[j] + .0025, -9, X[j + 1] - .0025, 99)))]
        go.toothed(g, 4.4, 0, s.h, .12, .3, .46, t, .014)
        p = .465
        for i in range(8):   # eight shields between ribs
            x = (i - 3.5) * p; G = Frame((x, 4.83, .015)); g.plate(sbox(-p / 2, -.33, p / 2, .33).difference(sbox(-p / 2 + .035, -.29, p / 2 - .035, .29)), 0, .07, t, F=G, chamfer=(.02, .03)); go.shield(g, G, .27, .36, t, .05)
        for y, h in ((4.47, .06), (5.15, .09)): g.box(-1.92, 1.92, y - .02, y + h, 0, .11, t, bevel=.02)
        C = Polygon([(-1.86, 4.46), (1.86, 4.46), (1.86, 4.05), (-1.86, 4.05)])
        for i in range(8): x = (i - 3.5) * p; C = C.difference(Polygon(circle(x, 4.02, p * .47, 14))).difference(Polygon(circle(x - p * .2, 4.2, p * .16, 8))).difference(Polygon(circle(x + p * .2, 4.2, p * .16, 8)))
        for q in polys(C): g.plate(q, 0, .075, t, bevel=.01)
        for i in range(8):   # panels under the pendants, ribs between them
            x = (i - 3.5) * p; top = 4.08; base = s.A[1] + .2 - .5 * (abs(x) / 1.8) ** 2
            if abs(x) > .5: g.plate(go.light(x, p * .72, base, top - .1, 'tudor', False), .008, .016, t, bevel=0, tint=arr([.8] * 3), sides=False)
        for i in range(9):
            x = (i - 4) * p
            if abs(x) > .3: g.box(x - .025, x + .025, s.A[1] + .12 - .45 * (abs(x) / 1.8) ** 2, 4.12, 0, .06, t, bevel=.012)
        g.plate(rect(-.42, 3.62, .42, 4.66), 0, .05, t, chamfer=(.03, .03)); go.arms(g, Frame((0, 4.14, .05)), .8, .98, t)
        for sg in (-1, 1):   # shafts with beasts
            x = sg * 2.03
            for y0, y1, w, d in ((0, .28, .3, .2), (.28, 2.0, .22, .15), (2.0, 3.9, .19, .13), (3.9, 5.2, .22, .16)): g.box(x - w / 2, x + w / 2, y0, y1 - .03, 0, d, t, bevel=.03); g.box(x - w / 2 - .025, x + w / 2 + .025, y1 - .06, y1, 0, d + .03, t, bevel=.015)
            for y in np.arange(.5, 5.0, .52): g.plate(go.light(x, .09, y, y + .4, 'pointed', False), .1, .165, t, bevel=.004, tint=arr([.75] * 3)) if 0 else None
            g.box(x - .15, x + .15, 5.2, 5.5, 0, .24, t, bevel=.03); g.box(x - .18, x + .18, 5.5, 5.58, -.02, .3, t, bevel=.015); go.beast(g, Frame((x, 5.58, .14), (1, 0, 0), (0, 0, -1)), .92, t)


def front(b):
    g = b.g; lod = b.lod; f = next(m for m in b.masses if m.name == 'front hall'); E, FN, FS = f['E'], f['N'], f['S']; c = YC - S0; zp = 8.87
    E.put(go.Great(4.65, 8.6, rise=2.55, splay=.64, depth=.7, groups=(1, 3, 1), tiers=[(.58, 2.0, 'flat'), (2.1, 3.42, 'flat'), (3.52, 4.86, 'tudor'), (4.96, 6.05, 'tudor')], top='net', y_top=6.12, dy=.43, slope=.55, thin=.12, thick=.29, bw=.2, tooth=.3, course=.47, orders=3), c, 14.15); E.put(Portal(), c, zp)
    side = go.mull(.66, 1.3, 1, light_head='tudor', label=True, recess=.26, tooth=(.18, .12, .4)); sd = go.mull(.66, 1.5, 1, light_head='flat', recess=.26, tooth=(.18, .12, .4))
    for sg in (-1, 1):
        u = c + sg * 3.77; E.put(side, u, 12.6); E.put(sd, u, 9.95)
        if lod < 2: g.plate(rect(u - .33, 11.5, u + .33, 12.42), -.03, .012, LIME, F=E.F, bevel=.004)
        E.buttress(c + sg * 5.72, .8, ((14.05, .62), (17.45, .52), (19.62, .42)), cap=.1); M = b.masses[-1]; M.walls[0].put(blind(.4, 1.7, 'pointed', rise=.42, recess=.17, splay=.03, trim=b.sty['wall'], reveal=LIME, surround='stone', sw=.1), .4, 17.75)
        F = plan(E, c + sg * 5.72, 19.62)
        if lod < 2: g.box(-.45, .45, -.5, .1, .0, .5, LIME, F=F, bevel=.02); g.box(-.52, .52, -.57, .1, .5, .62, LIME, F=F, bevel=.02); g.box(-.47, .47, -.52, .1, .62, .76, LIME, F=F, bevel=.05, w=.6)
        else: g.box(-.47, .47, -.5, .1, 0, .76, LIME, F=F)
        go.lantern(b, E.F.at(c + sg * 2.93, 11.75, .01))
    st = ((14.0, .95), (17.5, .72), (19.05, .46)); FS.buttress(FS.L - .72, .95, st, cap=.3); FN.buttress(.72, .95, st, cap=.3)
    E.put(openings.Window(.2, 1.15, 'round', kind='plate', recess=.32, fw=0, sill=None, surround='arch', arch_d=.2, trim=('bluestone_smooth', (1.1, 1.0, .85))), c, 24.0); g.plate(rect(c - .25, 23.75, c + .25, 24.0), -.03, .02, LIME, F=E.F, bevel=.008) if lod < 2 else None
    E.band('watertable', 9.32, h=.42, out=.09)
    if lod < 2: vestibule(b, E, c, zp)
    if lod == 0:
        for sg, L in ((-1, [('WILLARD', 2.5, .15), ('STRAIGHT', 2.24, .15), ('HALL', 1.98, .15)]), (1, [('STUDENT', 2.5, .15), ('UNION', 2.24, .15), ('EST. 1925', .4, .1)])): aq.banner(b, E.F.at(c + sg * 4.64 - .43, 10.18, .0), .86, 3.0, L, ground='#a81f2c', edge='#a81f2c', ink='#f3efe6')
        P0 = arr(E.F.p((c, 14.2, .05))); d = unit(arr([.72, -.12, .68])); g.tube([P0, P0 + d * 4.6], .035, ('metal_dark', (1.6, 1.5, 1.4)), n=8); g.ball(P0 + d * 4.65, .07, 'gold_leaf'); flag(b, P0 + d * 1.6, P0 + d * 4.45); g.box(c - .15, c + .15, 14.0, 14.32, 0, .16, 'bronze_patina', F=E.F, bevel=.01)


def vestibule(b, E, c, z):
    """What is seen through the open portal: dark oak doors folded back, plaster vault, inner glazed doors."""
    g = b.g; F = plan(E, c, z); w, d, h = 1.55, 3.4, 3.15; wall = ('limestone_smooth', (.62, .57, .5)); oak = ('wood_door', (.42, .3, .24))
    g.box(-w, w, .74, d, -.2, 0, ('bluestone_paver', (.8, .82, .82)), F=F, skip='dlrfb'); [g.face([(s * w, .78, 0), (s * w, d, 0), (s * w, d, h), (s * w, .78, h)], wall, F=F, n=(-s, 0, 0)) for s in (-1, 1)]; g.face([(-w, .78, h), (w, .78, h), (w, d, h), (-w, d, h)], wall, F=F, n=(0, 0, -1)); g.face([(-w, .8, 0), (-1.28, .8, 0), (-1.28, .8, h), (-w, .8, h)], wall, F=F, n=(0, 1, 0)); g.face([(w, .8, 0), (1.28, .8, 0), (1.28, .8, h), (w, .8, h)], wall, F=F, n=(0, 1, 0))
    G = Frame(F.p((0, d - .02, 0)), F.A[0], (0, 0, 1)); g.plate(rect(-w, 0, w, h).copy(), -.05, 0, oak, F=G, sides=False, bevel=0)
    for s in (-1, 1):
        x = s * .46; g.plate(sbox(x - .43, .02, x + .43, 2.45).difference(sbox(x - .33, 1.25, x + .33, 2.33)), .0, .05, oak, F=G, bevel=.006); g.glass(rect(x - .33, 1.25, x + .33, 2.33), .012, (.66, 1.08), F=G, org=(x - .33, 1.25), lit=.8)
        if b.lod == 0: [g.box(x - .012 + q, x + .012 + q, 1.25, 2.33, .01, .04, oak, F=G, bevel=0) for q in (-.165, 0, .165)]; g.box(x - .33, x + .33, 1.42, 1.45, .01, .04, oak, F=G, bevel=0); g.tube([(x - s * .36, .95, .05), (x - s * .36, .95, .11), (x - s * .36, 1.2, .11), (x - s * .36, 1.2, .05)], .012, 'bronze_patina', G, n=6)
        g.box(s * 1.28, s * 1.21, .86, 2.05, .02, 2.7, oak, F=F, bevel=.008)
        if b.lod == 0: [g.box(s * 1.21, s * 1.195, .9, 2.0, q, q + .07, 'iron_black', F=F, bevel=.004) for q in (.45, 2.1)]
    b.lamp(*F.p((0, 2.0, 2.75)), 1); g.ball((0, 2.0, 2.78), .13, ('paint_smooth', '#f2e6c4'), F) if b.lod == 0 else None


def flag(b, p0, p1):
    """Stars and stripes hanging from a slanted pole: stripes run along the fly, which falls straight down."""
    g = b.g; a, e = arr(p1), arr(p0); L = np.linalg.norm(e - a); hoist = 1.35; q = a + (e - a) * (hoist / L); m, k = 27, 13; fly = 2.3; s = np.linspace(0, 1, m); t = np.linspace(0, 1, 15); side = unit(np.cross(a - e, [0, 0, 1.])); W = np.zeros((m, 15, 3))
    for j, v in enumerate(t): fold = .16 * v ** .7 * np.sin(s * 11 + 1.2 * v) + .05 * np.sin(s * 23 + 2 * v); base = a[None] + (q - a)[None] * (s[:, None] * (1 - .42 * v)); W[:, j] = base + side * fold[:, None] - arr([0, 0, 1]) * (fly * v) + unit(arr([a[0] - q[0], a[1] - q[1], 0])) * (.1 * v * np.sin(5 * v))
    du, dv = np.gradient(W, axis=0), np.gradient(W, axis=1); N = unit(np.cross(du, dv)); red, white, blue = rgb('#a5182b'), rgb('#e9e6df'), rgb('#22304f')
    for i in range(m - 1):
        st = min(12, int((i + .5) / (m - 1) * 13)); split = 6 if st < 7 else 0
        for j0, j1, col in ((0, split, blue), (split, 14, red if st % 2 == 0 else white)):
            for j in range(j0, j1):
                Q = arr([W[i, j], W[i + 1, j], W[i + 1, j + 1], W[i, j + 1]]); n = arr([N[i, j], N[i + 1, j], N[i + 1, j + 1], N[i, j + 1]]); uv = arr([(0, 0), (.05, 0), (.05, .15), (0, .15)]); g.add(Q, n, uv, [(0, 1, 2), (0, 2, 3)], 'canvas', col / .69, .1); g.add(Q - n * .004, -n, uv, [(0, 1, 2), (0, 2, 3)], 'canvas', col / .69, .1)


# ------------------------------------------------------------------ porch, steps, benches, lamp posts
def court(b):
    g = b.g; lod = b.lod; z = 8.87; WL = b.sty['wall']; COP = ('limestone_smooth', (.86, .85, .8)); y0, y1 = 11.35, 17.3
    go.steps3(b, E1 + .02, 29.85, y0, y1, z, 3, .18, .42, 'E', PAVE)
    def low(x0, x1, ya, yb, top, cap=.1):
        m = b.mass(rect(x0, ya, x1, yb), top - cap, v0=V0, name='low wall'); m.is_part = True; g.box(x0 - .05, x1 + .05, ya - .05, yb + .05, top - cap, top, COP, bevel=.02, w=.6)
    for s in (-1, 1):
        m = lambda y: YC + s * (y - YC); r = lambda a, c: sorted((m(a), m(c)))
        low(27.95, 28.4, *r(17.36, 21.0), 9.08); low(26.0, 34.0, *r(21.0, 21.45), 9.12); low(33.75, 34.95, *r(20.35, 21.75), 9.28, .14)
        a, c = r(17.36, 21.0); g.box(E1, 27.97, a, c, z - .5, z - .1, 'bluestone_paver', skip='dlrfb'); a, c = r(20.4, 20.96); g.box(28.7, 33.6, a, c, 8.72, 8.8, COP, bevel=.015)
        for x in (29.2, 31.1, 33.1): g.box(x - .12, x + .12, a + .05, c - .05, 8.1, 8.72, COP, skip='ud', bevel=.012) if lod == 0 else None
        go.post(b, 34.35, m(21.05), 9.28)
    if lod == 0: b.railing([(26.4, 17.6, 9.05), (28.9, 17.6, 9.05), (28.9, 20.7, 8.75)], h=.62, step=0, rails=(.3,), post=1.3, mat=('metal_dark', (1.2, 1.2, 1.2)))
