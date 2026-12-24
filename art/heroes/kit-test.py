from kit import *
INFO = dict(slug='kit-test', name='Kit test', origin=(60, 200, 244.4), rotation=0, year=1880, osm=[])

def build(b):
    b.style(wall='brick_red_old', trim='sandstone_buff_smooth', roof='slate_grey', frame=('paint_smooth', WHITE))
    m = b.mass(rect(-12, -6, 12, 6), top=8.4)
    w = sash(1.15, 2.3, head='segmental', lights=(2, 2), surround='arch')
    m['S'].put(w, [2.4, 5.4, 8.4, 15.6, 18.6, 21.6], [1.2, 5.0]); m['S'].put(door(1.7, 3.2, head='round', surround='arch'), 12, .5); m['S'].put(sash(1.5, 2.3, surround='architrave', key=.03), 12, 5.0)
    m['N'].put(sash(1.0, 2.2, lights=(3, 2), surround='lintel'), m['N'].bays(8), [1.2, 5.0])
    m['E'].put(round_arch(1.4, 2.8), m['E'].bays(3), 1.2); m['W'].put(traceried(3.0, 5.2, n=3), 6, 1.6)
    m['S'].steps(12, .5, 2.6, landing=1.2, cheek=.35)
    m.band('plinth', .9); m.band('string', 4.4); m.cornice('dentil', h=.6)
    r = m.roof('gable', 42, overhang=.35, parapet=.35)
    r.dormers('S', sash(.9, 1.4), at=[5, 12, 19])
    b.chimney(-6, 1.2, 1.4, .8, top=15, on=r); b.chimney(6, 1.2, 1.4, .8, top=15, on=r)
    a = b.mass(rect(12, -3.5, 20, 3.5), top=5.2); a.hide('W'); a.roof('hip', 35, gables=['W']); a['S'].put(casement(2.2, 1.8, cols=3), a['S'].bays(2), 1.4)
    a.cornice('classical', h=.35, out=.25)
