"""Picture catalogue of the fine parts: one free-standing wall per board, names under everything.  look.py catalogue.py --only doors,lamps"""
from kit import *
from kit_ext import fine
from kit_ext.fine.core import *
INFO = dict(slug='fine-catalogue', name='Fine parts', origin=(60, 200, 244.4), rotation=0, year=1910, osm=[], flat=True)
VIEWS = {}
BR, ST = 'brick_red_old', 'sandstone_buff_smooth'


def tag(w, u, v, t, h=.075): w.b.letters(w.F.at(u, v, .001), t, h, mat=('metal_dark', (.6, .6, .6)), raised=.003, font='grotesk')


def board(b, i, L, H, mat=BR, x0=0): m = b.mass(rect(x0, i * 40, x0 + L, i * 40 + .5), top=H, wall=mat, name='board', rough=False); return m['S']


def view(name, w, u, v, d, look=None, fov=45, dx=0, dz=0):
    p = w.xy(u + dx, d); q = w.xy(u, 0) if look is None else look; VIEWS[name] = (*p, v + dz, *q, v, fov)


def on(b, k): return not getattr(b, 'only', None) or any(k.startswith(o) or o.startswith(k) for o in b.only)


def doors(b):
    w = board(b, 0, 26, 3.6); D = [('glazed', dict(style='glazed', w=1.9, h=3.0, notice=['hours', 'smoke'], leaf_mat=('paint_smooth', '#e9e0c4'), frame=('paint_smooth', '#e9e0c4'), matt=False)), ('panel 4', dict(style='panel', stack='4', w=1.1, h=2.5)), ('half', dict(style='panel', stack='half', w=1.75, h=2.55)), ('half9', dict(style='panel', stack='half9', w=1.15, h=2.5, leaf_mat=('paint_smooth', '#24352c'))),
         ('plank', dict(style='plank', w=1.5, h=2.7, head='pointed', rise=.95)), ('steel lite=narrow', dict(style='steel', lite='narrow', w=1.05, h=2.25, notice='alarm', swing='in')), ('steel lite=half', dict(style='steel', lite='half', w=1.9, h=2.25, leaf_mat=('paint_smooth', '#7c2a22'))), ('storefront', dict(style='storefront', w=2.0, h=2.9, over=2.25, mat=True, notice='exit')), ('panel 6 over', dict(style='panel', stack='6', w=1.15, h=2.9, over=2.25, leaf_mat=('paint_smooth', '#efece2')))]
    u = .9
    for t, k in D:
        k = dict(k); q = k.pop('w'); h = k.pop('h'); k.pop('matt', 0); u += q / 2; w.put(fine.door(q, h, surround='stone', sw=.12, **k), u, .02); tag(w, u, 3.3, t); u += q / 2 + 1.05
    view('doors_a', w, 6, 1.6, 9.2, fov=42); view('doors_b', w, 18, 1.6, 9.2, fov=42); view('doors_c', w, 2.0, 1.2, 1.9, fov=48, dx=.7); view('doors_d', w, 5.2, 1.3, 1.9, fov=52, dx=-.7); view('doors_e', w, 12.6, 1.5, 2.3, fov=52, dx=.8)


def windows(b):
    w = board(b, 1, 24, 3.8); k = dict(lights=(2, 2), surround='lintel'); W = [('sash', {}), ('open=.4', dict(open=.4)), ('storm', dict(storm=True)), ('screen', dict(screen=True)), ('ac', dict(ac=True, open=.45)), ('guard', dict(guard=True)), ('blind=.5', dict(blind=.5))]
    for i, (t, q) in enumerate(W): w.put(fine.sash(1.15, 2.2, **{**k, **q}), 1.6 + i * 2.1, 1.0); tag(w, 1.6 + i * 2.1, .5, t)
    w.put(fine.casement(1.9, 1.9, cols=3, lights=(2, 4), surround='lintel'), 17.2, 1.2); tag(w, 17.2, .5, 'casement'); w.put(fine.fixed(1.6, 1.9, 2, 2, surround='lintel'), 20.5, 1.2); tag(w, 20.5, .5, 'fixed')
    view('windows_a', w, 5.6, 1.9, 8.6, fov=42); view('windows_b', w, 15.6, 1.9, 8.6, fov=42); view('windows_c', w, 10.2, 1.7, 2.0, fov=52, dx=-.9); view('windows_d', w, 2.4, 1.8, 1.9, fov=52, dx=.3)


def services(b):
    w = board(b, 2, 16, 3.4, 'brick_buff'); u = .6
    for k in ('brick', 'grille', 'hood', 'round', 'crawl'): fine.vent(w, u, 2.3, k); tag(w, u, 2.02, k, .05); u += .72
    fine.louvre(w, 5.2, 1.9, 1.3, 1.0); tag(w, 5.2, 1.75, 'louvre', .05); fine.tap(w, .7, 1.2); tag(w, .7, .9, 'tap', .05); fine.tap(w, 1.4, 1.2, box=True); tag(w, 1.4, .9, 'tap box', .05); fine.fdc(w, 2.4, 1.05); tag(w, 2.4, .7, 'fdc', .05); fine.bell(w, 3.4, 1.3); tag(w, 3.4, .85, 'bell', .05); fine.bell(w, 4.1, 1.2, strobe=True); tag(w, 4.1, .9, 'strobe', .05); fine.knox(w, 4.8, 1.2); tag(w, 4.8, .9, 'knox', .05); fine.reader(w, 5.4, 1.2); tag(w, 5.4, .9, 'reader', .05); fine.reader(w, 6.0, 1.2, button=True); tag(w, 6.0, .9, 'button', .05)
    fine.meter(w, 7.2, 1.5); tag(w, 7.2, .3, 'meter', .05); fine.meter(w, 8.6, 0, 'gas'); tag(w, 8.6, 1.15, 'gas', .05); fine.camera(w, 9.8, 2.4); tag(w, 9.8, 2.1, 'dome', .05); fine.camera(w, 10.6, 2.4, 'bullet'); tag(w, 10.6, 2.1, 'bullet', .05); fine.conduit(w, [(9.5, .3), (9.5, 1.5), (10.9, 1.5), (10.9, 1.1)]); tag(w, 10.2, 1.2, 'conduit', .05); fine.cable(w, 11.5, 0, 3.4)
    fine.plaque(w, 12.6, 2.5, ['BAILEY HALL', 'BUILT 1912'], size=.075); tag(w, 12.6, 2.1, 'plaque bronze', .05); fine.plaque(w, 14.6, 2.5, ['Bailey Hall', '230 Garden Avenue'], kind='sign', font='grotesk', size=.09); tag(w, 14.6, 2.1, 'plaque sign', .05); fine.plaque(w, 12.4, 1.4, 'MCMXII', kind='stone', size=.13); tag(w, 12.4, 1.1, 'plaque stone', .05); fine.plaque(w, 13.8, 1.4, ['101', 'Lobby'], kind='room', font='grotesk', size=.05); tag(w, 13.8, 1.1, 'plaque room', .05)
    view('services_a', w, 3.1, 1.6, 4.4, fov=52); view('services_b', w, 9.2, 1.6, 4.4, fov=52); view('services_c', w, 13.6, 1.8, 3.2, fov=52); view('services_d', w, 2.9, 1.2, 1.4, fov=52, dx=.5)


def lamps(b):
    w = board(b, 3, 9, 3.2, 'limestone_ashlar')
    for i, k in enumerate(('lantern', 'globe', 'pack', 'cylinder', 'jar', 'goose', 'bulkhead')): fine.lamp(w, .8 + i * 1.2, 1.9, k); tag(w, .8 + i * 1.2, 1.2, k, .06)
    view('lamps', w, 4.4, 1.7, 5.0, fov=46, dx=1.2); view('lamps_c', w, 1.4, 1.85, 1.6, fov=50, dx=.8)


def rain(b):
    m = b.mass(rect(0, 160, 18, 164), top=4.6, wall='llenroc_rockface', name='rain'); w = m['S']; m.band('string', 2.6, h=.2, out=.09); r = m.roof('gable', 40, overhang=.32, eave='box', verge=.2, mat='slate_grey'); z = 4.6 - .32 * math.tan(rad(40)) - .05
    for i, k in enumerate(('ogee', 'halfround')): fine.gutter(b, [w.xy(.1 + 9 * i, .33), w.xy(8.8 + 9 * i, .33)], z - .12, k, outlets=(1.1,)); tag(w, 3.4 + 9 * i, 3.4, k)
    fine.downpipe(w, 1.2, z - .1, inlet=.40, jogs=[(2.7, .09)]); fine.downpipe(w, 5.5, 4.0, hopper=True, foot='boot', jogs=[(2.7, .09)]); fine.downpipe(w, 10.2, z - .1, inlet=.40, kind='square', jogs=[(2.7, .09)]); fine.downpipe(w, 14.5, 4.0, hopper=True, mat='copper_patina', jogs=[(2.7, .09)])
    fine.snow_guards(b, r, ['S'], 'pad'); fine.ridge_tiles(b, r, 'saddle'); fine.lightning(b, r, 5); b.chimney(9, 162.0, 1.2, .8, top=8.4, on=r, cap='flat', mat=BR); fine.flashing(b, r, rect(8.4, 161.6, 9.6, 162.4)); [fine.pot(b, 9 + q, 162.0, 8.4, kind=k) for q, k in ((-.3, 'plain'), (.3, 'tall'))]
    view('rain_a', w, 6, 2.6, 11, fov=46); view('rain_b', w, 5.5, 3.4, 2.4, fov=58, dx=-1.0, dz=-1.2); VIEWS['rain_c'] = (4.5, 155.5, 7.6, 8.6, 162, 6.2, 44); VIEWS['rain_d'] = (7.0, 158.6, 7.2, 9, 162, 7.3, 50)


def slopes(b):
    m = b.mass(rect(0, 200, 16, 205), top=2.2, name='slope'); r = m.roof('hip', 38, overhang=.3, eave='gutter'); fine.ridge_tiles(b, r, 'crest'); fine.snow_guards(b, r, ['S'], 'rail'); fine.snow_guards(b, r, ['E'], 'loop'); fine.aerial(b, 12, 202.5, on=r, kind='mast'); fine.fan(b, 5, 201.0, on=r, kind='stack'); fine.rod(b, 3.0, 202.5, on=r, ball=True); VIEWS['slopes_a'] = (6, 193, 5.2, 8, 202, 3.2, 48); VIEWS['slopes_b'] = (4.2, 199, 5.0, 5.2, 202.5, 4.1, 46)


def flat(b):
    m = b.mass(rect(0, 240, 16, 250), top=1.0, name='flat'); r = m.roof('flat', parapet=.5); z = .5
    for i, k in enumerate(('mushroom', 'upblast', 'goose', 'turbine', 'stack', 'exhaust')): fine.fan(b, 1.6 + i * 1.5, 242.4, z, kind=k)
    fine.hatch(b, 11.2, 242.8, z); fine.ahu(b, 4, 246.2, z); fine.aerial(b, 13.6, 242.6, z, kind='dish'); fine.roof_rail(b, [(8, 248.6, z), (14.6, 248.6, z), (14.6, 245, z)]); b.mass(rect(9, 246, 12, 247.6), top=4.0, bottom=.4, name='shaft').cap(); fine.ladder(b, Frame((10.5, 246, z), (1, 0, 0), (0, 0, 1)), 3.5, cage=False); VIEWS['flat_a'] = (7.5, 233.5, 5.2, 7.5, 244, 1.0, 50); VIEWS['flat_b'] = (2.5, 238.6, 2.3, 4.6, 242.6, 1.0, 50)


def flights(b):
    w = board(b, 7, 26, 3.4, 'llenroc_ashlar'); f = w.plan(4, 1.12, 1.4); fine.steps(b, f, 4.2, 7, .16, .33, 'sandstone_buff_smooth', landing=1.4, cheek=.42, kind='round'); fine.handrail(b, [f.p((0, -.05, 0)), f.p((0, -.33 * 7 - .1, -1.12))], kind='steel'); tag(w, 4, 3.0, 'steps cheek handrail steel')
    f2 = w.plan(11.5, .8, 1.0); fine.steps(b, f2, 2.4, 5, .16, .32, 'granite_grey', landing=1.0, kind='nosed'); [fine.handrail(b, [f2.p((q, -.05, 0)), f2.p((q, -.32 * 5 - .1, -.8))], kind=k, pickets=k == 'iron') for q, k in ((-1.1, 'iron'), (1.1, 'pipe'))]; tag(w, 11.5, 3.0, 'nosed, handrail iron, pipe'); fine.scraper(b, 13.5, 278.6)
    fine.well(w, 16.5, 2.2, .95); fine.well(w, 20.2, 2.0, .95, 'rail'); tag(w, 16.5, 2.2, 'well'); tag(w, 20.2, 2.2, 'well rail'); fine.wallrail(w, (22.5, 0), (25.2, 1.1)); tag(w, 24, 2.6, 'wallrail')
    view('flights_a', w, 7.5, 1.2, 10.5, fov=42); view('flights_b', w, 5.8, .8, 3.8, fov=54, dx=1.0, dz=.9); view('flights_c', w, 19.5, .7, 5.5, fov=52, dz=1.2); view('flights_d', w, 12.6, .6, 3.3, fov=50, dx=.8, dz=.9)


def stones(b):
    """Left: as the kit draws it. Right: the same runs, laid."""
    for x0, laid in ((0, 0), (9, 1)):
        m = b.mass(rect(x0, 320, x0 + 8, 323), top=3.2, wall='brick_buff', name='stones'); w = m['S']; g = b.g; T = b.sty['trim']; k = (lambda *a, **q: fine.lay(g, *a, **q)) if laid else (lambda *a, **q: g.sweep(*a, **{n: v for n, v in q.items() if n not in ('wear', 'length')})); g.mute_ = True
        for p, z, q in ((pf.plinth(.5, .07), .5, .6), (pf.string(.2, .09), 1.5, .3), (pf.classical(.55, .45), 2.65, .1)): k(m.R, p, T, closed=True, z=z, wear=q)
        k(m.R, arr([(-.42, 0), (.06, 0), (.06, .09), (-.18, .13), (-.42, .09)]), T, closed=True, z=3.2, wear=.2); g.mute_ = False; tag(w, 4, 2.1, 'laid stone by stone' if laid else 'kit sweep')
    VIEWS['stones_a'] = (8.5, 310.5, 1.9, 8.5, 320, 1.7, 44); VIEWS['stones_b'] = (10.6, 317.6, 1.5, 10.0, 320, .9, 50); VIEWS['stones_c'] = (8.0, 318.4, .9, 9.4, 320.0, .5, 46)


def build(b):
    b.style(wall=BR, trim=ST, roof='slate_grey', frame=('paint_smooth', WHITE)); VIEWS.clear()
    for f in (doors, windows, services, lamps, rain, slopes, flat, flights, stones):
        if on(b, f.__name__): f(b)
