"""Bailey Hall, 1912, Edward B. Green; restored in 2006 by Mitchell Giurgola. Concert hall with a horseshoe plan.

Measured: lidar for every ring and height, three photographs (02, 05, 06) solved together with it, the 0.15 m aerial of 2012 for the east side. Numbers below are metres.
  South front   6 smooth Ionic columns in antis every 3.31, 5 bays. Each bay: two leaves of 5 lights, stone lintel with egg-and-dart, lattice of 5 x 4 crosses, brick pilasters 1.04 wide behind the columns.
                Carved BAILEY HALL. Brick attic, its end piers stand 0.3 forward. 13 broad steps and a raised door sill, sloped cheeks, pedestals, iron globe lamps, 2 handrails of 6 posts, a banner on each pier.
  East, west    loggia: 9 Ionic columns a side every 3.26, in each bay a French window of 2 x 6 panes with a solid foot, a hanging globe, an iron railing, a basement window; pierced frieze (6 crosses a bay), scroll brackets.
                One bay next to the front block is solid brick (from 50.4 degrees on). A steel stair each side, not in the same bay: east 35.4 to 44.2 degrees, west 26.6 to 35.4 (lidar, five flights).
  Roofs         lower ring 29 degrees (8.93 to 11.04), brick drum, cornice with a pierced parapet of about 145 posts, upper ring 28 degrees (13.8 to 18.1) with a snow rail, flat deck behind a lattice cresting (19.8).
                North gable with two hollow brick turrets (21.0).
  North         stage house and the 2006 addition: outline and heights from lidar; cornice on blocks every .55 (2007 flight), plain east and west walls (2012, 2015), loading dock at +1.1 with a parapet on its north side (lidar).
Guessed: openings of the stage house and of the north wall, the dock's doors, roof hatches, colour of the loggia ceiling, the text on the banners, pipes and meters at the back."""
from kit import *
from kit import profiles as pf
from kit.openings import Opening
from kit_ext import ag_quad as aq, fine

INFO = dict(slug='bailey-hall', name='Bailey Hall', osm=[107869173], year=1912, old=True, landmark=True, origin=(405.61, 187.24, 266.11), eye='-6.5,-49,.5,-28,5.6,46')

S = aq.Shoe(-.9, 21.2); YC, YN = -.9, 11.0
RW, RC, RF, RK, RB, RE = 19.1, 21.4, 21.76, 22.2, 21.9, 22.28   # hall wall and drum, column axes, frieze, brick corner, basement wall, floor edge
E1, E2, RD = 23.05, 19.9, 10.75                                    # lower eave, drum cornice, cresting of the deck
CQ = [3.26 * k + (.05 if k > 0 else 0) for k in range(-3, 6)]      # columns, arc length at 21.2
QN, QE, QF = YC - YN, S.q(50.4), S.q(60.3)                         # stage house, end of the brick corner, inside the front block
FL, LA = 1.93, 1.79                                                # floor of the loggias and door sills, landing of the front steps
XB, YF, BAY, YW = 11.30, -28.4, 3.31, -26.72                       # front block: half width, front face, bay, wall behind the columns

T = ('limestone_smooth', (.97, .915, .97)); TL = ('limestone_smooth', (.90, .915, .98)); DARKT = ('limestone_smooth', (.36, .34, .34)); ST = ('limestone_smooth', (.74, .67, .66)); BR = ('brick_buff', (.80, .845, 1.)); PG = ('stucco', (.62, .52, .39))
PA, FR, FZ = ('paint_smooth', '#ddd3ba'), ('paint_smooth', '#d2cabb'), ('paint_smooth', '#efeadd'); DK = ('wood_weathered', (.17, .15, .13)); SL = ('slate_grey', (.50, .565, .68)); BZ = ('metal_dark', (1.5, 1.15, .85)); PL = ('wood_weathered', (.62, .50, .40))
CAP = [(0, 0), (.022, .004), (.022, .085), (.042, .09), (.042, .175), (.062, .18), (.062, .255), *pf.curve((.066, .262), (.105, .325), .3, 3), (.112, .33), (.112, .40), (-.5, .42)]     # capital of the brick piers
FOOT = [(0, 0), (.055, 0), (.055, .285), (.05, .30), (.022, .335), (.022, .355), (0, .372)]


def build(b):
    b.style(wall=BR, trim=T, roof=SL, frame=PA, metal='zinc', iron='iron_black', door=PA, gutter='zinc')
    hall(b); loggia(b); crown(b); front(b); porch(b); flight(b); stage(b)
    if b.lod == 0: fine.finish(b, front='S', doors=False, windows=False, rain=False, roof=False, services=False, lamps=False, length=1.3)
    clear(b)


def clear(b):
    done = b.finish
    def fin():
        done()
        for i, c in enumerate(b.g.gl):
            y = c[0][:, 1].mean()
            if y < 10: C = c[4].copy(); C[:, 2] = .008; C[:, 1] = .85 if y < -26 else .45; b.g.gl[i] = (*c[:4], C, *c[5:])
        return b
    b.finish = fin


def arcs(lod): return [2.4, 6.5, 15][lod]                          # degrees per facet of the rings
def full(R, lod, d=None): n = max(2, int(round(90 / (d or arcs(lod))))); return aq.shoe(R, YN, YC, np.linspace(0, 90, n + 1)[1:])


# ------------------------------------------------------------------ the brick hall behind the loggias
def hall(b):
    lod = b.lod; D = [math.degrees(q / 21.2) for q in CQ if q > 0]
    h = b.mass(aq.shoe(RW, YN, YC, D + [50.4, 60, 70, 80], [YC - q for q in CQ if q < 0]), top=10.95, name='hall', v0=FL); b.solid(h.R, -.6, 13.2)
    fw = [fine.door(1.06, 2.56, style='glazed', leaves=1, lights=(2, 6), rail=.42, stile=.095, bar=.028, recess=.2, over=0, frame=PA, leaf_mat=PA, surround='brickarch', pull=p, saddle=False, threshold=None, notice=None) for p in (None, 'thumb')]
    for i, w in enumerate(h.walls):
        m = (w.p0 + w.p1) / 2; t = math.degrees(math.atan2(YC - m[1], abs(m[0])))
        if w.n[1] > .9 or t > 53: w.off()
        elif w.L > 1.8 and m[1] < 9: w.put(fw[i % 3 == 1], w.L / 2, FL + .064); w.band([(-.1, 0), (.05, 0), (.05, .06), (-.1, .07)], FL - .002, w.L / 2 - .62, w.L / 2 + .62) if lod == 0 else None


# ------------------------------------------------------------------ curved loggias
def loggia(b):
    g, lod = b.g, b.lod; st = [.8, 2.2, 5][lod]; sup = [QN] + CQ + [QE]; cut = XB
    bw = fine.casement(1.36, .92, cols=2, lights=(2, 3), recess=.22, sill=PG, sill_h=.09, sill_out=.035, frame=PA, fw=.045, bar=.024)
    for sd in (1, -1):
        # basement: one flat facet and one window a bay
        Q = sup + [QF]; o = [S.at(RB, q, sd)[0] for q in Q]; i = [S.at(RB - 1.6, q, sd)[0] for q in (QN, 0, S.q(20), S.q(40), QF)]; base = b.mass(ccw(np.array(o + i[::-1])), top=1.64, name='base', wall=PG)
        for w in base.walls:
            m = (w.p0 + w.p1) / 2; r = abs(m[0]) if m[1] > YC else math.hypot(m[0], m[1] - YC)
            if r < RB - .7 or abs(w.n @ arr([m[0], min(0, m[1] - YC)])) / max(r, 1) < .5: w.off()
            elif w.L > 1.8: w.put(bw, w.L / 2, .42)
        b.solid(S.ring(RE, RW - .2, QN, QF, sd, 2), -.6, FL)
        # floor with a moulded stone edge
        P = S.run(RE, QN, QF, sd, st); g.sweep(P, [(RB - RE - .03, 1.60), (-.16, 1.60), (-.15, 1.655), *pf.curve((-.14, 1.66), (-.02, 1.735), -.3, 3), (0, 1.74), (0, FL - .014), (-.014, FL), (-.62, FL)] if lod == 0 else [(-.38, 1.6), (0, 1.7), (0, FL), (-.62, FL)], T, turn=16)
        aq.strip(g, [(RE - .61, FL - .001), (RW - .05, FL - .001)], sd, 'concrete_walk', YN, YC, end=58); b.walk(S.ring(RE, RW, QN, QE, sd, 2), FL)
        # columns
        for q in CQ:
            F = S.plan(RC, q, FL, sd); aq.ionic_fine(b, F, 7.94 - FL, .70, mat=TL, n=26, eggs=16, tint=fine.tone(g, .035)) if lod == 0 else aq.ionic(b, F, 7.94 - FL, .70, TL, top=.86); p = F.o[:2]; b.solid(circle(*p, .36, 8), FL, 7.9)
        frieze(b, sd, sup, st); eaves(b, sd, st)
        # brick corner beside the front block
        k = b.mass(S.ring(RK, RW - .2, QE, QF, sd, st), top=7.62, bottom=1.55, name='corner', v0=FL); b.solid(k.R, 0, 8)
        for w in k.walls:
            m = (w.p0 + w.p1) / 2; r = math.hypot(m[0], m[1] - YC); a = math.degrees(math.atan2(YC - m[1], abs(m[0])))
            if r < RK - .6 and not a < 50.6: w.off()
            if a > 60.2: w.off()
        k.band(FOOT, FL - .003, over=True, lod=1); k.band(CAP, 7.56, over=True, lod=1)
        # railings between the columns; the stair takes one bay on the east side
        if lod < 2:
            for q0, q1 in zip(sup[:-1], sup[1:]):
                if q0 == (CQ[7] if sd > 0 else CQ[6]): continue
                P = S.run(21.62, q0 + (.49 if q0 > QN else .1), q1 - (.49 if q1 < QE else .02), sd, .8); b.railing(np.c_[P, np.full(len(P), FL)], h=.98, step=.112, post=1.7, r=.019, rails=(.09, .87), picket=.0065)
    stair(b, 1, (CQ[7] + CQ[8]) / 2); stair(b, -1, (CQ[6] + CQ[7]) / 2, 2.2)


def frieze(b, sd, sup, st):
    """Painted entablature: fascia between impost blocks, crosses between posts, a band above, scroll brackets under the eave."""
    g, lod = b.g, b.lod; k = 21.2 / RF; h = .40 * k; E = [(a, c) for a, c in zip(sup[:-1], sup[1:])] + [(QE, QF)]
    if lod: g.sweep(S.run(RF, QN, QF, sd, st), [(-.5, 7.95), (0, 7.95), (0, 8.93), (-.3, 8.95)], FZ, turn=16, tint=arr([.86] * 3)); return
    g.sweep(S.run(RF - .24, QN, QF, sd, st), [(0, 8.18), (0, 9.5)], DK, turn=16, bevel=0)
    for q0, q1 in E:
        a, c = q0 + (h if q0 > QN else 0), q1 - (h if q1 < QF else 0)
        g.sweep(S.run(RF, a, c, sd, st), [(-.56, 8.06), (-.56, 7.95), (0, 7.95), (0, 8.135), (.014, 8.14), (.014, 8.235), (.03, 8.245), (.03, 8.268), (-.24, 8.275)], FZ, turn=16, tint=fine.tone(g, .03))
        n = 6 if q1 < QF else 7; w = (c - a) / k / n; cell = b.cached(('fz', round(w, 3)), lambda p: aq.grille(p, w, .46, 1, 1, post=.075, bar=.026, d=.045, mat=FZ, rivets=False, border=.045))
        for j in range(n): g.merge(cell, S.wall(RF - .035, a + (j + .5) * w * k, 8.27, sd).at(-w / 2, 0, 0))
    g.sweep(S.run(RF, QN, QF, sd, st), [(-.24, 8.725), (.012, 8.728), (.012, 8.80), (.035, 8.815), (.035, 8.90), (.02, 8.915), (-.24, 8.93)], FZ, turn=16)
    def post(p):
        p.box(-.40, .40, 7.935, 8.17, -.60, .045, FZ, bevel=.006); p.box(-.425, .425, 8.17, 8.262, -.3, .075, FZ, bevel=.008, skip='b'); p.box(-.36, .36, 8.262, 8.735, -.3, .03, FZ, bevel=.005, skip='bd'); p.sweep(rect(-.27, 8.33, .27, 8.67), [(0, .028), (0, .042), (.022, .042), (.03, .028)][::-1], FZ, closed=True, bevel=0)
        p.lathe([(.115, .03), (.115, .045), (.09, .055), (.075, .046), (.05, .05), (.035, .07), (0, .074)], FZ, Frame((0, 8.5, 0)), seg_=18, bevel=0, smooth=50)
        for i in range(8): a = math.tau * i / 8; p.ball((.066 * math.cos(a), 8.5 + .066 * math.sin(a), .052), .017, FZ, n=5)
    for q in CQ + [QE + h]: g.merge(b.cached('post', post), S.wall(RF, q, 0, sd)); g.merge(b.cached('console', lambda p: aq.console(p, 1.0, .47, .24, FZ)), S.plan(RF + .02, q, 9.03, sd))


def eaves(b, sd, st):
    g, lod = b.g, b.lod; cut = XB
    aq.shell(g, [(E1 + .015, 8.935), (22.1, 9.45), (21.1, 9.99), (20.1, 10.53), (RW + .1, 11.05)], sd, SL, YN, YC, cut=cut, w=.42)
    aq.strip(g, [(E1 - .10, 8.79), (E1 - .03, 8.795), (E1 + .015, 8.86), (E1 + .035, 8.955), (E1 + .02, 8.965), (E1 - .05, 8.965)] if lod == 0 else [(E1 - .1, 8.79), (E1 + .03, 8.86), (E1, 8.96)], sd, 'zinc', YN, YC, cut=cut)
    if lod == 2: return
    aq.strip(g, [(RF - .24, 9.52), (E1 - .09, 8.80)], sd, DK, YN, YC, cut=cut, w=.3)
    aq.strip(g, [(RW + .42, 10.84), (RW + .06, 11.10)], sd, 'zinc', YN, YC, cut=cut)
    aq.strip(g, [(RW - .03, 8.046), (RF - .54, 8.046)], sd, PL, YN, YC, end=57)
    if lod: return
    for q in np.arange(QN + .3, S.q(60), .54): p0, p1 = S.at(RF - .2, q, sd)[0], S.at(E1 - .10, q, sd)[0]; g.tube([(*p0, 9.42), (*p1, 8.765)], .042, DK, square=True)
    sup = [QN + .4] + CQ + [QE]
    for q0, q1 in zip(sup[:-1], sup[1:]): aq.hanging_globe(b, S.plan(20.35, (q0 + q1) / 2, 8.05, sd), 2.3, .2)


def stair(b, sd, q, pad=1.3):
    """Black steel stair down from a loggia, treads filled with concrete, a slab at its foot."""
    g, lod = b.g, b.lod; F = S.plan(RE + .01, q, FL, sd); gz = b.ground(*F.p((0, -3.1, 0))[:2]); H = FL - gz; n = max(8, int(round(H / .172))); r, t = H / n, .30; L = t * (n - 1); W = .88; I = ('metal_dark', (.75, .75, .76))
    P = lambda x, y: tuple(F.p((x, y, 0))[:2]); ey = F.A[1][:2]; k = r / t; b.walk([P(-W, -L), P(W, -L), P(W, 0), P(-W, 0)], [float(ey[0] * k), float(ey[1] * k), float(F.o[2] - k * (ey @ F.o[:2]))])
    for i in range(1, n): g.box(-W + .01, W - .01, -t * i - .02, -t * (i - 1), -r * i - .035, -r * i - .004, I, F=F, bevel=.004, skip='' if lod == 0 else 'd'); g.box(-W + .03, W - .03, -t * i + .01, -t * (i - 1) - .004, -r * i - .01, -r * i, 'concrete_smooth', F=F, bevel=0, skip='d') if lod == 0 else None
    for sg in (-1, 1):
        x = sg * W; Y = Frame(F.p((x, 0, 0)), -F.A[1], F.A[2]); g.plate(ccw([(-.02, -.02), (-.02, -.27), (L - .06, -H - .02), (L + .22, -H - .02), (L + .02, -H + .06)]), -.02, .02, I, F=Y, back=True, bevel=.003)
        top = [F.p((x, .35, .98)), F.p((x, 0, .98)), F.p((x, -L, .98 - H + r)), F.p((x, -L - .32, .98 - H + r))]; g.tube(top, .021, I, n=8 if lod == 0 else 4)
        if lod == 0:
            for o in (.30, .52, .74): g.tube([F.p((x, .30, o)), F.p((x, 0, o)), F.p((x, -L, o - H + r)), F.p((x, -L - .28, o - H + r))], .013, I, n=6)
            for y, z in ((.32, 0), (0, 0), (-L * .33, -(H - r) * .33), (-L * .66, -(H - r) * .66), (-L, -H + r), (-L - .30, -H)): g.tube([F.p((x, y, z - .02)), F.p((x, y, (.98 if y > -L - .1 else .98 + r) + z))], .021, I, n=8)
    g.box(-1.15, 1.15, -L - pad, -L - .0, -H - .5, -H + .03, 'concrete_smooth', F=F, bevel=.01, skip='d') if lod < 2 else None


# ------------------------------------------------------------------ drum, roofs, deck, gable
def crown(b):
    g, lod = b.g, b.lod; d = b.mass(full(RW, lod), top=12.6, bottom=10.95, name='drum', v0=FL); [w.off() for w in d.walls if w.n[1] > .9]; P = full(RW, lod); R = lambda r, prof: [(a - r, z) for a, z in prof]
    g.sweep(P, [(0, 11.02), (.075, 11.02), (.075, 11.30), (.06, 11.33), (.02, 11.37), (0, 11.38)] if lod == 0 else [(0, 11.0), (.07, 11.0), (.07, 11.34), (0, 11.38)], T, turn=16)
    g.sweep(P, [(0, 12.40), (.045, 12.40), (.045, 12.475), (.075, 12.49), *pf.curve((.08, 12.50), (.50, 12.80), -.42, 7), (.53, 12.81), (.53, 12.845), (.635, 12.85), (.635, 12.83), (.66, 12.83), (.66, 12.985), (.68, 12.995), (.68, 13.025), *pf.cyma((.69, 13.03), (.79, 13.14), 6), (.80, 13.145), (.80, 13.19), (.20, 13.24)] if lod == 0 else [(0, 12.4), (.52, 12.8), (.66, 12.84), (.8, 13.14), (.8, 13.19), (.2, 13.24)], FR, turn=16)
    # pierced parapet: a post every .59 with a pointed cap, dark behind
    ro = 19.66; C = full(ro, lod)
    if lod == 0:
        g.sweep(C, [(-.17, 13.19), (.075, 13.19), (.075, 13.27), (.06, 13.285), (-.17, 13.285)], FR, turn=16); g.sweep(C, [(-.16, 13.60), (.065, 13.60), (.085, 13.62), (.085, 13.68), (.06, 13.70), (-.16, 13.715)], FR, turn=16); g.sweep(full(ro - .135, lod), [(0, 13.27), (0, 13.61)], FR, turn=16, bevel=0, tint=arr([.33, .32, .31]))
        q, w = aq.around_ring(ro, YC, -(YN - YC) + .15, math.pi / 2 * ro, .59)
        def pst(p): p.box(-.105, .105, 0, .32, -.13, .055, FR, bevel=.006, skip='bud'); p.sweep(rect(-.085, -.10, .085, .07), [(0, 0), (.012, .012), (.012, .035), (-.03, .06), (-.085, .15)], FR, F=Frame((0, .415, 0), (1, 0, 0), (0, 0, -1)), closed=True, bevel=0)
        pt = b.cached('pst', pst); [g.merge(pt, aq.out_frame(*aq.ring_point(ro, YC, s, sd), 13.283)) for sd in (1, -1) for s in q]
    else: g.sweep(C, [(-.16, 13.19), (.06, 13.19), (.06, 13.70), (-.16, 13.71)], FR, turn=16, tint=arr([.80] * 3))
    # slates, laid in rings so that they keep their width; snow rail; metal gutter behind the parapet
    for sd in (1, -1): aq.shell(g, [(19.30 - 8.1 * i / 6, 13.78 + 4.32 * i / 6) for i in range(7)] if lod < 2 else [(19.3, 13.78), (11.2, 18.1)], sd, SL, YN, YC, end=90, w=.42); aq.strip(g, [(ro - .15, 13.70), (19.42, 13.60), (19.26, 13.80)], sd, 'zinc', YN, YC) if lod < 2 else None
    if lod == 0:
        for r, up in ((18.78, .11), (18.70, .20)): g.tube([(x, y, 13.78 + (19.3 - r) * .5333 + up) for x, y in full(r, 0, 3)], .0165, 'iron_black', n=6, caps=False)
        q, w = aq.around_ring(18.76, YC, -(YN - YC) + .3, math.pi / 2 * 18.76, 1.2)
        def brk(p): p.plate(arr([(-.10, .0), (.16, .0), (.13, .02), (.03, .24), (0, .26), (-.02, .24), (-.09, .02)]), -.006, .006, 'iron_black', F=Frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), back=True, bevel=0); p.box(-.03, .03, -.14, .22, -.004, .008, 'iron_black', bevel=0, skip='d')
        bt = b.cached('brk', brk)
        for sd in (1, -1):
            for s in q: p, a = aq.ring_point(18.76, YC, s, sd); g.merge(bt, Frame((*p, 13.78 + .54 * .5333 + .004)).turn(a + 90).turn(28.1, 'x'))
    deck(b); gable(b)


def deck(b):
    g, lod = b.g, b.lod; C = full(RD, lod, [4, 11, 30][lod]); g.prism(full(RD - .1, lod, [6, 15, 30][lod]), 18.35, 18.46, ('roof_membrane', (.36, .37, .39)), sides=False, corner=0, bevel=0)
    g.sweep(C, [(.10, 17.98), (.43, 17.98), (.45, 18.0), *pf.curve((.44, 18.02), (.27, 18.20), .3, 4), (.265, 18.23), (.32, 18.245), (.32, 18.31), (.29, 18.33), *pf.curve((.27, 18.34), (.17, 18.42), -.3, 3), (.17, 18.60), (.15, 18.62), (-.15, 18.62), (-.15, 18.40)] if lod == 0 else [(.12, 17.98), (.45, 18.0), (.3, 18.3), (.15, 18.62), (-.15, 18.62)], FR, turn=16)
    if lod: g.sweep(C, [(.10, 18.6), (.10, 19.3), (.2, 19.32), (.2, 19.52), (-.2, 19.52), (-.2, 19.3), (-.1, 19.3), (-.1, 18.6)] if lod == 1 else [(.12, 18.6), (.2, 19.52), (-.2, 19.52)], FR, turn=16, tint=arr([.84] * 3))
    else:
        g.sweep(C, [(-.13, 19.29), (.13, 19.29), (.15, 19.31), (.15, 19.36), *pf.curve((.16, 19.365), (.24, 19.43), .3, 3), (.25, 19.435), (.25, 19.485), (.0, 19.53), (-.25, 19.485), (-.25, 19.435), (-.15, 19.36), (-.13, 19.29)], FR, turn=16); R = RD + .02; q, w = aq.around_ring(R, YC, -(YN - YC) + .1, math.pi / 2 * R, .62)
        def cell(p): aq.grille(p, w, .68, 1, 1, post=.19, bar=.052, d=.10, mat=FR, rivets=False, border=.095)
        def knob(p): p.lathe([(.085, 0), (.085, .03), (.05, .05), (.038, .075), (.075, .115), (.086, .155), (.07, .20), (.035, .235), (0, .25)], FR, seg_=10, bevel=0, smooth=55)
        c, k = b.cached('cell', cell), b.cached('knob', knob)
        for sd in (1, -1):
            for s in q: p, a = aq.ring_point(R, YC, s, sd); g.merge(c, aq.out_frame(p, a, 18.615).at(-w / 2, 0, -.05)); p, _ = aq.ring_point(R, YC, s - w / 2, sd); g.merge(k, Frame((*p, 19.515)))
    for x, y, r, zt in ((1.9, 4.9, .82, 20.3), (.2, -6.3, .95, 20.6), (.5, -9.3, .32, 19.3)): g.lathe([(r * .60, 18.4), (r * .60, zt - r * .92), (r * .98, zt - r * .86), (r * 1.0, zt - r * .52), (r * .72, zt - r * .14), (0, zt)], ('paint_smooth', '#d9dad5'), Frame((x, y, 0)), seg_=[24, 9, 5][lod], smooth=60)
    if lod == 0:
        for sd in (1, -1): [fine.rod(b, *aq.ring_point(RD, YC, s, sd)[0], 19.5, .42) for s in np.arange(-9, 17, 6.3)]
        for x, y, k in ((-9.6, -21.8, 'mushroom'), (-9.9, -26.0, 'mushroom'), (4.2, -22.6, 'stack'), (8.6, -24.4, 'stack')): fine.fan(b, x, y, 10.635, d=.72, kind=k)
    if lod < 2: g.box(-4.6, -3.1, 8.7, 9.8, 18.4, 19.05, ('metal_panel_light', '#cfd2cf'), bevel=.015)


def gable(b):
    """North wall of the hall above the stage house, following the roof, with two hollow turrets."""
    g, lod = b.g, b.lod; X = 19.95; F = Frame.wall((X, YN + .28), (-X, YN + .28)); L = 2 * X; o = arr([(0, 10.8), (L, 10.8), (L, 14.05), (L - 9.35, 19.0), (L - 9.35, 19.62), (9.35, 19.62), (9.35, 19.0), (0, 14.05)]); g.plate(o, -.42, 0, BR, F=F, back=True, uv=(3.1, -FL))
    if lod < 2: g.sweep(o[2:], [(-.03, -.47), (0, .06), (.02, .075), (.12, .075), (.14, .06), (.14, -.46), (.12, -.48), (0, -.48)][:0:-1], T, F=F, bevel=.006)
    for sg in (-1, 1):
        x0, x1 = sorted((sg * 10.25, sg * 13.3)); y0, y1 = YN - .55, YN + 1.15
        if lod == 2: g.box(x0, x1, y0, y1, 11, 21.0, BR, skip='d'); continue
        m = b.mass(rect(x0, y0, x1, y1), top=19.1, bottom=10.9, name='turret', v0=FL); m.is_part = True; g.prism(rect(x0, y0, x1, y1), 19.02, 19.1, T, sides=False, corner=0, bevel=0); g.sweep(rect(x0, y0, x1, y1), [(0, 19.02), (.07, 19.02), (.07, 19.14), (.03, 19.18), (-.05, 19.18)], T, closed=True)
        for a, c in ((x0, x0 + .62), (x1 - .62, x1)): q = b.mass(rect(a, y0, c, y1), top=20.34, bottom=19.1, name='turret', v0=FL); q.is_part = True
        q = b.mass(rect(x0, y0, x1, y1), top=20.72, bottom=20.34, name='turret', v0=FL); q.is_part = True; g.prism(rect(x0 + .02, y0 + .02, x1 - .02, y1 - .02), 20.33, 20.337, T, bottom=True, top=False, sides=False); g.sweep(rect(x0, y0, x1, y1), [(-.3, 20.721), (.075, 20.721), (.09, 20.735), (.09, 20.86), (.07, 20.88), (-.40, 20.925)], T, closed=True); g.prism(rect(x0 + .39, y0 + .39, x1 - .39, y1 - .39), 20.90, 20.926, T, sides=False, corner=0, bevel=0)


# ------------------------------------------------------------------ front block: piers, entablature, attic
def front(b):
    g, lod = b.g, b.lod; path = [(-XB, -18.4), (-XB, YF), (XB, YF), (XB, -18.4)]
    for sg in (-1, 1):
        R = arr([(8.83, YF), (XB, YF), (XB, -26.95), (XB - .11, -26.95), (XB - .11, -21.0), (XB, -21.0), (XB, -18.6), (8.83, -18.6)]); R = R if sg > 0 else (R * [-1, 1])[::-1]
        p = b.mass(R, top=8.05, bottom=LA - .04, name='pier', v0=FL); p.hide('N'); p.band(FOOT, LA, over=True, lod=1); p.band(CAP, 7.635, over=True, lod=1, sides=[w for w in p.walls if w.on and not (abs(w.xy(w.L / 2)[0]) > XB - .2 and w.xy(w.L / 2)[1] > -27)]); b.solid(p.R, -.6, 11.4)
        f = b.mass(offset(ccw(R), .035), top=LA, name='foot', wall=PG); f.hide('N'); f.v0 = 0
    a = arr([(0, 0), (.0, .155), (.016, .16), (.016, .315), (.034, .32), *pf.curve((.036, .325), (.066, .365), .35, 3), (.072, .37), (.072, .385), *pf.cyma((.076, .39), (.118, .445), 5), (.12, .447), (.12, .47), (.01, .478)]) if lod == 0 else arr([(0, 0), (0, .36), (.12, .45), (.12, .47), (.01, .48)])
    g.sweep(path, np.concatenate([[(-.62, 0)], a]) + [0, 8.05], T); name(b, path)
    c = arr([(0, 0), (.03, 0), (.03, .025), *pf.curve((.034, .03), (.17, .115), -.4, 5), (.18, .118), (.18, .14), (.46, .15), (.46, .125), (.485, .125), (.485, .245), (.50, .25), (.50, .275)]) if lod == 0 else arr([(0, 0), (.17, .12), (.485, .125), (.485, .275)])
    k = arr([(.50, .275), *pf.cyma((.505, .28), (.66, .495), 8), (.665, .50), (.665, .535), (-.2, .575)]) if lod == 0 else arr([(.485, .275), (.66, .5), (.66, .535), (-.2, .575)]); g.sweep(path, c + [0, 8.965], T); g.sweep(path, k + [0, 8.965], DARKT)
    # attic: brick between end piers that stand forward, on a stone course
    n = .30; O = arr([(-XB, YF), (-8.88, YF), (-8.88, YF + n), (8.88, YF + n), (8.88, YF), (XB, YF), (XB, -25.95), (XB - .12, -25.95), (XB - .12, -16.2), (-XB + .12, -16.2), (-XB + .12, -25.95), (-XB, -25.95)])
    at = b.mass(O, top=11.26, bottom=9.45, name='attic', v0=FL); at.hide('N'); at.roof('flat', parapet=.62, t=.36, mat=('roof_membrane', (.33, .34, .36)), cope=T, cope_h=.15 if lod else .001, cope_out=.0)
    if lod < 2:
        Q = np.concatenate([O[10:], O[:9]]); g.sweep(Q, [(0, 9.5), (.085, 9.5), (.085, 9.86), (.07, 9.88), (.015, 9.955), (.015, 10.02), (0, 10.03)], T); g.sweep(Q, [(-.40, 11.26), (0, 11.26), (.07, 11.262), (.085, 11.275), (.085, 11.41), (.07, 11.425), (-.18, 11.455), (-.44, 11.425), (-.44, 11.26), (-.40, 11.26)][1:], T)
        for sg in (-1, 1):
            fine.rod(b, sg * (XB - .2), YF + .25, 11.44, .32); W = Frame.wall((-XB, YF), (XB, YF)); banner(b, W.at(XB + sg * 10.03, 0, 0), sg)
    for sg in (-1, 1): g.box(*sorted((sg * 8.9, sg * (XB - .02))), YF + .02, YF + .3, 11.25, 11.27, T, skip='udfblr') if False else None


def name(b, path):
    """The frieze; BAILEY HALL is cut into its three middle stones."""
    g, lod = b.g, b.lod; z0, z1 = 8.527, 8.968; pr = [(0, z0), (0, z1), (-.2, z1)]
    if lod: g.sweep(path, pr, T); return
    X = 2.79; fine.lay(g, path[:2] + [(-X, YF)], [(0, z0), (0, z1)], T, length=1.7, wear=0, bed=False, caps=False); fine.lay(g, [(X, YF)] + path[2:], [(0, z0), (0, z1)], T, length=1.7, wear=0, bed=False, caps=False)
    F = Frame.wall((-XB, YF), (XB, YF)).at(XB, 0, 0); G = []
    for t, x, W in (('BAILEY', -1.27, 2.52), ('HALL', 1.63, 1.80)): w0 = glyphs(t, .365, 'serif', 0)[1]; P, _ = glyphs(t, .365, 'serif', (W - w0) / ((len(t) - 1) * .365)); G += [aq.shapely.affinity.translate(p, x, 8.752) for p in P]
    U = aq.shapely.unary_union(G)
    for i in range(3): x0, x1 = -X + i * 2 * X / 3, -X + (i + 1) * 2 * X / 3; g.plate(aq.sbox(x0 + .003, z0, x1 - .003, z1).difference(U), -.05, 0, T, F=F, bevel=.0025, tint=fine.tone(g, .03))
    g.plate(aq.sbox(-X, z0, X, z1), -.05, -.024, T, F=F, sides=False, bevel=0, tint=arr([.40, .385, .37]), w=.7)


def banner(b, F, sg):
    """Cloth banner in front of a pier, 1.85 x 4.3, tied to two steel arms. West: the hall's own, blue. East: the concert series, white with pictures."""
    g, lod = b.g, b.lod; z0, z1, w = 3.12, 7.42, .925; D = .30; C = lambda c: ('canvas', c)
    if lod == 0:
        for z in (z0 - .09, z1 + .10): g.tube([(-1.12, z, D), (1.12, z, D)], .022, 'iron_black', F=F, n=8); [g.tube([(x, z, 0), (x, z, D)], .018, 'iron_black', F=F, n=6) for x in (-.98, .98)]; [g.box(x - .06, x + .06, z - .06, z + .06, -.005, .012, 'iron_black', F=F, bevel=.003) for x in (-.98, .98)]
        for x in np.linspace(-.8, .8, 5): [g.tube([(x, z, D), (x, zz, D)], .004, C('#e8e6df'), F=F, n=4, caps=False) for z, zz in ((z0 - .09, z0 + .01), (z1 + .10, z1 - .01))]
    X, Y = np.meshgrid(np.linspace(-w, w, 13 if lod == 0 else 2), np.linspace(z0, z1, 25 if lod == 0 else 2)); bl = lambda x, y: D + .018 * np.sin(3.1 * y + 1.7 * x) * (1 - (x / w) ** 2) + .012 * np.sin(5.3 * x + y); Z = bl(X, Y); f = lambda c, x0, y0, x1, y1, h=.004: sheet(g, F, bl, x0, y0, x1, y1, h, C(c))
    sheet(g, F, bl, -w, z0, w, z1, 0, C('#2c5d86' if sg < 0 else '#ecebe6')); sheet(g, F, bl, -w, z0, w, z1, -.003, C('#24506f' if sg < 0 else '#d8d6cf'), back=True)
    if lod: return
    L = lambda t, y, h, ink, x=0., font='serif', tr=.05: [g.plate(p, 0, .0015, C(ink), F=F.at(x, y, float(bl(x + p.centroid.x, y + p.centroid.y)) + .0065), sides=False, bevel=0) for p in glyphs(t, h, font, tr)[0]]
    if sg < 0:
        for i in range(9): y = 5.15 + i * .085; r = .86 - i * .065; f('#6f9cc0' if i % 2 else '#a9c4d8', -r, y, r, y + .045)
        f('#1c3d59', -w, 4.62, w, 5.10); L('BAILEY', 6.62, .30, '#f1f0ea'); L('HALL', 6.20, .30, '#f1f0ea'); L('CORNELL UNIVERSITY', 7.05, .10, '#dfe6ea')
        for y, t in ((4.35, 'CONCERTS'), (4.17, 'LECTURES'), (3.99, 'ORCHESTRA'), (3.81, 'JAZZ'), (3.63, 'CHORUS')): L(t, y, .085, '#e6ebee', font='grotesk', tr=.12)
    else:
        f('#9fb1c4', -w, 7.12, w, z1); f('#a3302b', -w, 7.09, w, 7.12); L('CORNELL CONCERT SERIES', 7.27, .105, '#25323f', font='grotesk', tr=.02)
        cs = ['#4a3730', '#2f3a40', '#5d5148', '#23262b', '#7a4a26', '#3b2c2c', '#59603a', '#3b4656']
        for i, c in enumerate(cs): y = 6.62 - i * .425; f(c, -.80, y, -.22, y + .37); f('#c9b9a4', -.66 + .12 * (i % 3), y + .06, -.52 + .12 * (i % 3), y + .24, .006); [f('#6e6d69', -.12, y + .27 - .085 * j, -.12 + (.62, .84, .46)[(i + j) % 3], y + .30 - .085 * j) for j in range(3)]


def sheet(g, F, z, x0, y0, x1, y1, h, mat, back=False):
    """Piece of cloth that follows the banner's ripples."""
    n, m = max(2, int((x1 - x0) / .10) + 1), max(2, int((y1 - y0) / .12) + 1); X, Y = np.meshgrid(np.linspace(x0, x1, n if g.lod == 0 else 2), np.linspace(y0, y1, m if g.lod == 0 else 2)); P = np.stack([X, Y, z(X, Y) + h], 2); g.skin(P if not back else P[:, ::-1], mat, F, closed=False, uvs=np.stack([X, Y], 2) if not back else np.stack([X, Y], 2)[:, ::-1], w=.2)


# ------------------------------------------------------------------ porch
class Lattice(Opening):
    """Painted window over a door: moulded frame round 5 x 4 crosses."""
    def __init__(s, w, h): s.w, s.h = w, h
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), .16)] if lod < 2 else []
    def draw(s, g, lod):
        w, h = s.w, s.h; R = rect(-w / 2, 0, w / 2, h)
        if lod == 2: g.plate(R, 0, .01, PA, sides=False, bevel=0, tint=arr([.5] * 3)); return
        g.glass(rect(-w / 2 + .15, .15, w / 2 - .15, h - .15), -.105, (w, h), lights=(5, 4), bar=.09 if lod else 0, frame=.2 if lod else 0, color=PA[1])
        if lod: return
        g.sweep(R, [(0, -.16), (0, .018), (-.014, .032), (-.036, .034), (-.05, .022), (-.056, .012), (-.10, .010), (-.108, -.004), (-.118, -.022), (-.20, -.024), (-.20, -.085)], PA, closed=True, bevel=0, smooth=40); W, H = w - .40, h - .335; q = g.lod; aq.grille(_sub(g, (-W / 2, (h - H) / 2, -.075)), W, H, 5, 4, post=.088, bar=.030, d=.042, mat=PA, border=.004)
    def drips(s): return []


class _sub:
    """Draw into another Geo with a shifted origin."""
    def __init__(s, g, o): s.g, s.F = g, Frame(o)
    def plate(s, *a, **k): k['F'] = s.F * k['F'] if k.get('F') else s.F; s.g.plate(*a, **k)
    def box(s, *a, **k): k['F'] = s.F * k['F'] if k.get('F') else s.F; s.g.box(*a, **k)
    def lathe(s, p, mat=None, F=None, **k): s.g.lathe(p, mat, s.F * F if F else s.F, **k)


def porch(b):
    g, lod = b.g, b.lod; xs = arr([-2, -1, 0, 1, 2]) * BAY; xc = (np.arange(6) - 2.5) * BAY
    w = b.mass(rect(-8.9, YW, 8.9, YW + .6), top=8.41, bottom=LA - .1, name='porch', v0=FL); [w[k].off() for k in 'NEW']; w = w['S']; w.put(Lattice(2.19, 1.70), xs + 8.9, 6.025)
    for i, x in enumerate(xs): w.put(fine.door(2.04, 3.55, style='glazed', leaves=2, lights=(1, 5), stile=.172, rail=.285, top_rail=.17, bar=.044, recess=.13, frame=PA, leaf_mat=PA, metal=BZ, pull='bar', over=0, threshold=None, notice='hours' if i in (0, 3) else 'smoke' if i == 1 else None, closer=False), x + 8.9, FL)
    for x in xc:   # the six columns and the brick pilasters behind them
        F = Frame((x, YF + .35, LA)); aq.ionic_fine(b, F, 8.052 - LA, .71, n=40, eggs=22, plinth_mat=ST, tint=fine.tone(g, .03)) if lod == 0 else aq.ionic(b, F, 8.05 - LA, .71, top=.86); b.solid(circle(x, YF + .35, .38, 8), LA, 8)
        x0, x1 = max(x - .52, -8.86), min(x + .52, 8.86); p = b.mass(rect(x0, YW - .25, x1, YW + .1), top=8.405, bottom=LA - .1, name='pilaster', v0=FL); p.is_part = True; p.hide('N'); p.band([(0, 0), (.045, 0), (.045, .33), (.02, .365), (0, .372)], LA, over=True, lod=1)
    b.solid(rect(-8.9, YW - .02, 8.9, YW + .6), LA, 8.1)
    # one ceiling behind the architrave, cross beams on the columns
    g.box(-8.86, 8.86, YF + .6, YW + .1, 8.40, 8.46, PL, skip='lrfbu', bevel=0); g.box(-8.86, 8.86, YF + .58, YF + .64, 8.05, 8.42, T, skip='lrfud', bevel=0)
    if lod == 2: return
    for x in xc: g.box(max(x - .30, -8.85), min(x + .30, 8.85), YF + .6, YW - .0, 8.07, 8.41, T, skip='ufb', bevel=.01)
    for x in xs:
        a, c = x - 1.135, x + 1.135; L = [(a, YW), (c, YW)]; g.box(a, c, YW - .40, YW + .02, LA - .02, FL - .004, ST if lod else T, bevel=.012, skip='db')
        if lod: g.sweep(L, [(0, 5.56), (.06, 5.56), (.06, 5.86), (.17, 5.88), (.17, 5.985), (0, 6.01)], T); continue
        g.box(x - 1.02, x + 1.02, YW + .015, YW + .10, 5.47, 5.57, PA, bevel=.006, skip='bu'); g.sweep(L, [(0, 5.555), (.035, 5.555), (.035, 5.64), (.05, 5.65), (.05, 5.735), (.062, 5.742), (.066, 5.765), (.052, 5.775), (.052, 5.855), (.145, 5.862), (.155, 5.872), (.17, 5.885), (.17, 5.97), (.155, 5.985), (0, 6.012)], T); g.merge(b.cached('eggs', lambda p: aq.egg_run(p, 2.26, .071, T)), Frame.wall((a, YW), (c, YW)).at(1.135, 5.782, .056))
        for s_ in (-1, 1): u = x + s_ * 1.078; [g.box(u - .056 - e, u + .056 + e, YW - .03 - e, YW + .02, z0, z1, T, bevel=.004, skip='b') for z0, z1, e in ((5.33, 5.37, .012), (5.37, 5.43, .004), (5.43, 5.475, .016), (5.475, 5.555, .03))]; g.box(*sorted((x + s_ * 1.008, x + s_ * 1.122)), YW - .03, YW + .02, FL, 5.33, BR, bevel=.004, skip='bdu', uv=(.3, -FL)); g.box(u - .07, u + .07, YW - .06, YW + .02, FL - .006, LA + .372, T, bevel=.006, skip='bd')
        if x < 7: X = x + BAY / 2
    for x in xs: R = rect(x - 1.18, YF + .12, x + 1.18, YF + .50); g.sweep(R, [(0, .002), (0, -.018), (-.03, -.018), (-.045, -.004), (-.045, .002)][::-1], T, closed=True, z=8.05, bevel=0); g.sweep(offset(R, -.07), [(0, .002), (0, -.010), (-.015, -.010), (-.015, .002)][::-1], T, closed=True, z=8.05, bevel=0)


# ------------------------------------------------------------------ steps, cheeks, lamps
def flight(b):
    g, lod = b.g, b.lod; ye, n, r, t = -29.15, 13, .14, .4925; F = Frame((0, ye, LA))
    fine.steps(b, F, 19.9, n, r, t, ST, stone=3.1, kind='round', wear=.45, landing=YW - ye, landing_stone=.81)
    for sg in (-1, 1):
        xm = sg * 10.68; W = 1.46
        if lod == 0: fine.cheek_wall(b, Frame((xm, -29.62, LA)), 5.02, 1.45, W, .17, 0, T, .3, 1.62, .17, .03)
        else: aq.sloped_cheek(b, xm - W / 2, xm + W / 2, -29.6, -34.6, 1.96, .61, -.7, end=1.65)
        b.solid(rect(*sorted((sg * 9.95, sg * 11.41))[:1], -36.25, sorted((sg * 9.95, sg * 11.41))[1], YF), -.6, 2.2)
        a, c = sorted((sg * 9.66, sg * 10.93)); g.box(a, c, -29.62, YF + .02, LA, 2.95, T, bevel=.014, skip='bd'); a2, c2 = sorted((sg * 9.42, sg * 11.38)); g.box(a2, c2, -29.74, YF + .02, LA - .3, 2.13, T, bevel=.016, skip='bd')
        g.box(*sorted((sg * 11.40, sg * 13.4)), -36.22, -35.86, -.6, b.ground(sg * 13, -36.6) + .20, ST, bevel=.02, skip='d') if lod < 2 else None
        aq.lamp_post(b, xm, -35.45, .612)
        if lod == 2: continue
        x = sg * 5.15; Y = np.linspace(ye + .06, ye - t * (n - 1) - .12, 6); z = lambda y: LA - max(0, (ye - y) // t + 1) * r if y < ye else LA; hh = lambda y: LA + .93 + (y - ye) * r / t
        g.tube(fine.steps.__globals__['bentz'](arr([(x, ye + .42, hh(ye)), (x, ye + .06, hh(ye)), (x, Y[-1], hh(Y[-1])), (x, Y[-1] - .28, hh(Y[-1])), (x, Y[-1] - .28, hh(Y[-1]) - .22), (x, Y[-1] - .04, hh(Y[-1]) - .22)])), .0195, ('aluminium', '#c7c5bf'), n=12 if lod == 0 else 4)
        for y in Y: g.box(x - .008, x + .008, y - .028, y + .028, z(y) - .01, hh(min(y, ye)) - .10, BZ, bevel=.002, skip='du' if lod else 'd'); (g.tube([(x, y, hh(min(y, ye)) - .11), (x, y, hh(min(y, ye)) - .01)], .008, ('aluminium', '#c7c5bf'), n=6), g.box(x - .05, x + .05, y - .05, y + .05, z(y), z(y) + .008, BZ, bevel=.002, skip='d')) if lod == 0 else None


# ------------------------------------------------------------------ stage house and the addition of 2006
def stage(b):
    g, lod = b.g, b.lod; mem = ('roof_gravel', (.95, .9, .8)); ZD = 1.12; GR = ('paint_smooth', '#4b4a46'); hi = fine.sash(1.05, 1.9, lights=(2, 2), surround='jack', recess=.16, frame=PA); up = fine.sash(1.05, 1.9, lights=(2, 2), surround='jack', recess=.16, frame=PA, open=.3)
    a = b.mass(rect(-23.2, YN - .3, 23.1, 17.85), top=11.36, name='stage', v0=FL); a.roof('flat', parapet=.22, mat=mem, cope=T)
    n = b.mass([(15.8, 17.6), (15.8, 25.55), (-10.6, 25.55), (-15.7, 26.55), (-15.7, 17.6)], top=11.38, name='back', v0=FL); n.roof('flat', parapet=.85, mat=('roof_membrane', (.36, .38, .41)), cope=T); n.hide('S')
    for m in (a, n): m.cornice('modillion', 9.62, h=.62, out=.55, step=.55) if lod == 0 else m.cornice('classical', 9.62, h=.62, out=.55); m.band('flat', 8.72, h=.16, out=.025); m.band([(0, 0), (.055, 0), (.055, .30), (.02, .36), (0, .37)], FL, over=False); b.solid(m.R, -2, 11.4)
    for k in 'EW': w = a[k]; x = w.bays(2, 1.1, 1.1); w.put(hi, x, 5.6); w.put(hi, x[0], 2.6); w.put(up if k == 'W' else hi, x[1], 2.6)
    # north wall: seven shallow panels, windows above, louvres and blanks below
    w = n['N']; x = w.bays(7, .5, .5); w.put(blind(2.3, 5.9, recess=.09), x, 2.55); pw = [w.F.at(u, 0, -.09) for u in x]
    for i, F in enumerate(pw if lod < 2 else []):
        q = b.part(); (hi if i % 3 else up).draw(q, lod) if i not in (0, 6) else None; g.merge(q, F.at(0, 5.75, .10)) if i not in (0, 6) else None
        g.box(-1.19, 1.19, 2.42, 2.557, -.12, .075, T, F=F.at(0, 0, .09), bevel=.008, skip='d') if lod < 2 else None
        if lod == 0 and i in (1, 2, 4): louvre_(g, F.at(0, 3.0, 0), 1.6, 1.7)
    u = 2.6; gz = b.ground(*w.xy(u, .6)); w.put(fine.door(1.95, 2.35, style='steel', leaves=2, lite='narrow', leaf_mat=GR, frame=GR), u, gz + .06)
    # east side of the addition: loading dock
    e = n['E']; Y = lambda y: y - 17.6
    if lod < 2: g.box(15.83, 19.15, 17.88, 25.01, -.8, ZD, 'concrete_smooth', bevel=.02, skip='dlfb'); g.box(15.83, 20.2, 25.0, 25.42, -.9, 1.74, BR, bevel=.006, skip='dul', uv=(.4, -FL)); g.box(20.2, 24.9, 25.02, 25.40, -.9, .84, BR, bevel=.006, skip='dul', uv=(.9, -FL)); g.box(15.83, 20.26, 24.95, 25.47, 1.741, 1.86, T, bevel=.012, skip='l'); g.box(20.26, 24.96, 24.97, 25.45, .841, .95, T, bevel=.012, skip='l')
    b.walk(rect(15.8, 18.2, 19.15, 25.0), ZD); b.solid(rect(15.7, 25.0, 24.9, 25.42), -.9, 1.8); b.solid(rect(15.7, 18.2, 19.12, 25.0), -.9, ZD)
    if lod < 2:
        e.put(blind(2.9, 2.9, recess=.14, surround='jack', trim=GR), Y(22.9), ZD); e.put(fine.door(1.0, 2.2, style='steel', lite='narrow', leaf_mat=GR, frame=GR), Y(19.6), ZD + .01); F = e.F.at(Y(22.9), ZD, -.14)
        if lod == 0:
            for i in range(24): g.box(-1.45, 1.45, .02 + i * .12, .125 + i * .12, 0, .022, ('metal_panel_grey', '#8f9290'), F=F, bevel=.006, skip='d')
            g.box(19.10, 19.17, 18.2, 25.0, ZD - .10, ZD + .004, 'metal_dark', bevel=.004); [g.box(19.15, 19.27, y - .13, y + .13, ZD - .42, ZD - .08, ('canvas', '#1c1c1b'), bevel=.01) for y in (21.6, 22.9, 24.2)]; [g.lathe([(.085, -.3), (.085, 1.0), (.07, 1.05), (0, 1.07)], ('paint_smooth', '#c9a227'), Frame((19.75, y, b.ground(19.75, y))), seg_=12) for y in (20.6, 24.7)]
        zs = b.ground(20.8, 18.9); k = max(3, int(round((ZD - zs) / .17))); b.steps(Frame((19.16, 18.95, ZD)).turn(90), 1.25, k, (ZD - zs) / k, .28, 'concrete_smooth')
        fine.handrail(b, [(18.2, 19.62, ZD), (19.2, 19.62, ZD), (19.2 + .28 * (k - 1), 19.62, zs + (ZD - zs) / k)], .95, 'pipe', step=1.2); fine.handrail(b, [(19.05, 19.75, ZD), (19.05, 21.2, ZD)], 1.0, 'pipe', ends=False, step=1.4)
    p = b.mass(rect(3.35, YN + .35, 9.85, 23.65), top=14.9, bottom=10.4, name='fly', wall=('metal_panel_grey', '#a9b2b5')); p.roof('shed', pitch=8.7, up='S', mat=('standing_seam', '#9fb0ba'), overhang=.15)
    b.plant(-3.0, 21.2, 3.2, 2.4, 1.0, z=10.53, kind='ahu')
    for x in (-7.3, -4.2, -1.2, 1.6): g.box(x - .75, x + .75, 13.0, 15.2, 11.12, 11.75, ('metal_panel_light', '#c4c7c3'), skip='d', bevel=.02); g.plate(rect(x - .82, 12.9, x + .82, 15.3), 11.75, 11.82, 'zinc', back=True, bevel=.01) if lod == 0 else None
    if lod == 0: back_services(b, a, n)


def louvre_(g, F, W, H):
    """Air grille in a panel: frame, blades, dark behind."""
    m = ('paint_smooth', '#6d665a'); g.plate(aq.sbox(-W / 2, 0, W / 2, H).difference(aq.sbox(-W / 2 + .05, .05, W / 2 - .05, H - .05)), 0, .06, m, F=F, bevel=.004); g.plate(rect(-W / 2 + .04, .04, W / 2 - .04, H - .04), 0, .004, ('metal_dark', (.4, .4, .4)), F=F, sides=False, bevel=0)
    for i in range(int((H - .1) / .10)): g.box(-W / 2 + .045, W / 2 - .045, -.042, .042, -.004, .004, m, F=F.at(0, .10 + i * .10, .032).turn(-38, 'x'), bevel=0)


def back_services(b, a, n):
    """Pipes, meters, lamps and vents where such a building has them: never on the front or the loggias."""
    gz = lambda w, u: b.ground(*w.xy(u, .3)); w = n['N']
    for q, u in ((w, .45), (w, 17.6), (w, 25.6), (n['W'], 4.4), (a['E'], .5), (a['W'], a['W'].L - .5), (n['E'], .62)): fine.downpipe(q, u, 8.66, hopper=True, kind='square', r=.05, mat='zinc', foot='boot' if u > 20 else 'shoe', jogs=[(FL + .16, .055)]); fine.scupper(q, u, 8.44)
    fine.meter(w, 23.2, gz(w, 23.2) + 1.5, riser=1.2); fine.meter(w, 21.6, gz(w, 21.6), 'gas'); fine.lamp(w, 2.6, gz(w, 2.6) + 3.0, 'pack'); fine.reader(w, 3.95, gz(w, 3.95) + 1.1); fine.camera(w, .9, 5.2, 'bullet'); fine.conduit(w, [(23.2, 5.6), (23.2, 7.9), (12.2, 7.9), (12.2, 8.6)]); fine.tap(w, 9.9); fine.vent(w, 14.1, 1.2, 'hood'); fine.vent(w, 15.0, 1.2, 'hood')
    e = n['E']; fine.lamp(e, 5.3, 4.75, 'goose'); fine.lamp(e, 2.0, 3.72, 'pack'); fine.camera(e, .6, 5.0, 'dome'); fine.reader(e, 2.75, 2.2, button=True); fine.plaque(e, 7.0, 3.1, ['BAILEY HALL', 'DELIVERIES'], kind='sign')
    q = a['E']; fine.fdc(q, 3.55, gz(q, 3.55) + .95); fine.bell(q, 3.55, gz(q, 3.55) + 2.6); fine.vent(q, 6.6, 4.8, 'grille'); q = a['W']; fine.tap(q, 3.6); fine.vent(q, 3.6, 4.9, 'grille'); fine.cable(q, .5, gz(q, .5), 9.5)
    q = n['W']; fine.vent(q, 2.4, 5.6, 'grille', .6, .45); fine.vent(q, 6.6, 1.3, 'brick'); fine.lamp(q, 6.4, 4.2, 'pack')
    for x, y, z, k in ((-12.6, 20.4, 10.53, 'stack'), (-9.4, 23.4, 10.53, 'mushroom'), (12.6, 20.2, 10.53, 'mushroom'), (-18.4, 14.0, 11.14, 'stack'), (17.6, 13.2, 11.14, 'mushroom'), (20.4, 15.9, 11.14, 'stack')): fine.fan(b, x, y, z, d=.75, kind=k)
    fine.aerial(b, -13.4, 19.2, 10.53, kind='dish'); fine.hatch(b, 13.2, 23.2, 10.53, turn=180)
