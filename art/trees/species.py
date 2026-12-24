"""Species habits. Everything a kind of tree is, in one place: size, growth, twigs, foliage, bark.
prof: crown half-width at equal heights from crown base to top (1 = r).  clear: height of the lowest limb.  Angles in degrees.
v = list of variants: dict(form, h, r, base, dbh, seed, + anything to override)."""
R = [.62, .90, 1, .97, .84, .60, .15]; OV = [.52, .82, .98, 1, .86, .58, .12]; PY = [.90, 1, .90, .72, .50, .28, .06]
VA = [.16, .30, .52, .78, 1, .92, .40]; SP = [.66, .95, 1, .92, .74, .50, .15]; NA = [.50, .80, 1, 1, .88, .62, .15]; CL = [.9, 1, 1, .95, .82, .55, .1]
BASE = dict(kind='broadleaf', prof=R, clear=2.6, K=26, il=(.40, .32), alpha=1.9, lam=(.56, .50), lead=.62, a=(72, 42), atw=48, opp=0, dist=0, light=.32, up=(.10, .05, .02), wob=.09, shed=.08, leafA=.34,
            fork=(0, 0, 0), stems=1, stemr=0., steml=0., nmax=5, dorm=3, tmin=.14, sag=.14, saglim=.35, gap=.6, skirt=.92, sprigs=8500, sprig=.66, lob=.10, r0=.0017, tipkg=.03,
            rtube=.0105, btol=.42, twt=44000, cards=13500, size=1., lai=7., s1=.82, k1t=1700, tipw=2.2, stemw=1., face=0., flat=.75, droop=0., fold=.24, flare=.42, leaf='maple', bark='maple', tile=1.0, k1=1650)
def S(name, latin, v, **k): return {**BASE, 'name': name, 'latin': latin, 'v': v, **k}
def V(form, h, r, base, dbh, seed=1, **k): return dict(imp=form in ('open', 'forest', 'shrub'), form=form, h=h, r=r, base=base, dbh=dbh, seed=seed, **k)
CON = dict(gap=.48, n=(5, 7), inter=3, pitch=(-12, 2, 42), arc=(-22, 34), side=.16, sa=62, sl=.38, smax=1.1, hang=55, u0=.12, miss=.06, var=.3, up=0., sub=0)
SPECIES = dict(
    red_oak=S('Red oak', 'Quercus rubra', [V('open', 22.5, 10.2, 5.6, 1.15, 5, fork=(8.8, 8, 60, 2), clear=3.7), V('open', 20, 8.8, 4.2, .85, 3, fork=(7.4, 7, 56, 2), clear=3.1), V('open', 15.5, 6.2, 3.4, .5, 11, clear=2.8), V('forest', 26, 6, 9, .6, 5, prof=NA, clear=8, lead=.9), V('young', 8, 2.6, 2., .15, 7, cards=4200, lead=.9, clear=1.9), V('open', 24, 9.4, 6.4, 1.05, 4, fork=(9.4, 8, 54, 2), clear=4.4), V('open', 18.5, 8.2, 4.8, .8, 1, fork=(7., 7, 60, 2), clear=3.4)],
              prof=[.70, .94, 1, .95, .80, .56, .18], clear=2.9, a=(78, 46), atw=50, lam=(.55, .508), lead=.5, il=(.44, .33), wob=.13, up=(.10, .07, .03), leaf='oak', bark='oak', flat=.5, lob=.12, gap=.55),
    crabapple=S('Crabapple', 'Malus', [V('open', 6.2, 3.3, 1.7, .24, 2), V('open', 4.9, 2.6, 1.3, .18, 5), V('open', 8.4, 3.0, 2.3, .22, 8, prof=OV)],
                prof=SP, clear=1.1, fork=(1.15, 4, 42), a=(60, 45), atw=55, lam=(.52, .50), il=(.36, .24), wob=.16, up=(.06, .02, .02), leaf='apple', bark='apple', cards=9000, twt=30000, lai=5., rtube=.007, tile=.7, sag=.25),
    norway_spruce=S('Norway spruce', 'Picea abies', [V('open', 24, 4.9, .8, .66, 1), V('open', 17.5, 4.1, .5, .46, 2), V('young', 6.5, 2.0, .15, .15, 3, cards=5200)],
                    kind='conifer', skirt=0, sprigs=0, twt=22000, con=CON, prof=[1.16, 1.10, .95, .74, .50, .26, .03], leaf='spruce', bark='spruce', flat=.35, face=.55, droop=.42, lai=9.5, tipw=1.6, stemw=.7, lob=.05, tile=.8, fold=.30, flare=.35),
    white_pine=S('White pine', 'Pinus strobus', [V('open', 25, 6.4, 5, .78, 1), V('forest', 28, 4.6, 14, .6, 2), V('young', 8, 2.4, .7, .18, 3, cards=5200)],
                 kind='conifer', skirt=0, sprigs=0, twt=22000, con={**CON, 'gap': .95, 'n': (4, 6), 'inter': .4, 'pitch': (-6, 6, 40), 'arc': (-7, 30), 'side': .27, 'sa': 48, 'sl': .42, 'smax': 1.7, 'hang': 0, 'u0': .30, 'miss': .20, 'var': .48, 'up': .16, 'sub': .45},
                 prof=[.62, .88, 1, .92, .76, .50, .12], leaf='whitepine', bark='whitepine', flat=.45, lai=4.4, tipw=2.6, stemw=.25, lob=.14, tile=.9, fold=.34, flare=.3),
    red_maple=S('Red maple', 'Acer rubrum', [V('open', 17, 5.8, 3.8, .5, 4), V('open', 13, 4.4, 2.8, .33, 6), V('forest', 23, 4.2, 9.5, .42, 3, prof=NA, clear=9, lead=.9), V('young', 7, 2.1, 1.6, .13, 5, cards=4200, clear=1.6)],
                prof=OV, opp=1, clear=2.3, a=(56, 26), atw=40, lam=(.55, .50), lead=.45, up=(.10, .08, .04), leaf='redmaple', bark='redmaple', flat=.7),
    sugar_maple=S('Sugar maple', 'Acer saccharum', [V('open', 19, 7.0, 4.4, .68, 3), V('open', 15, 5.4, 3.2, .45, 9), V('forest', 24, 4.7, 10, .5, 4, prof=NA, clear=9.5, lead=.9), V('young', 7.5, 2.3, 1.7, .13, 6, cards=4200, clear=1.7)],
                  prof=OV, opp=1, clear=2.4, a=(60, 30), atw=42, lam=(.56, .50), lead=.55, up=(.10, .07, .03), leaf='maple', bark='maple', flat=.8, lob=.10),
    honeylocust=S('Honeylocust', 'Gleditsia triacanthos', [V('open', 16, 6.9, 4.2, .45, 2), V('open', 12.5, 5.2, 3.2, .32, 7), V('young', 7.5, 2.7, 2.1, .14, 4, cards=4200, clear=2.1)],
                  prof=SP, clear=3., fork=(4., 3, 36), a=(62, 40), atw=58, lam=(.53, .50), il=(.50, .40), wob=.17, light=.24, up=(.08, .0, -.01), leaf='locust', bark='locust', flat=.85, lai=3.6, lob=.14, tmin=.2, gap=.75),
    london_plane=S('London plane', 'Platanus acerifolia', [V('open', 23, 9.4, 5.2, .98, 2, fork=(9.5, 7, 54, 2)), V('open', 17.5, 6.6, 3.8, .6, 5), V('young', 9, 3, 2.2, .18, 3, cards=4600, clear=2.2, lead=.9)],
                   prof=R, clear=3.8, a=(72, 44), atw=54, lam=(.56, .505), lead=.6, il=(.54, .42), wob=.15, leaf='plane', bark='plane', flat=.55, tile=1.3, lob=.14, lai=5.),
    hemlock=S('Hemlock', 'Tsuga canadensis', [V('forest', 23, 4.9, 3.5, .55, 1), V('open', 15, 4.2, .4, .38, 2), V('young', 6, 1.9, .1, .12, 3, cards=5200)],
              kind='conifer', skirt=0, sprigs=0, twt=22000, con={**CON, 'gap': .24, 'n': (2, 3), 'inter': 1, 'pitch': (-6, 6, 36), 'arc': (-10, -26), 'side': .13, 'sa': 56, 'sl': .36, 'smax': .95, 'hang': 14, 'u0': .14, 'miss': .10, 'var': .36, 'lean': .012}, prof=[.92, 1, .86, .66, .44, .22, .03], leaf='hemlock', bark='hemlock', flat=.85, droop=.12, lai=8., lob=.07, tile=.8, fold=.2, flare=.3),
    elm=S('American elm', 'Ulmus americana', [V('open', 21, 9.2, 5.6, .82, 3), V('open', 17, 7.2, 4.4, .56, 8), V('young', 9, 2.9, 2.2, .17, 3, cards=4600, clear=2.2, fork=(3., 3, 24))],
          prof=VA, clear=4., fork=(4.6, 5, 27), a=(40, 25), atw=46, dist=1, lam=(.52, .505), light=.26, up=(.06, .0, -.03), sag=.45, saglim=.55, leaf='elm', bark='elm', droop=.30, il=(.46, .36)),

    austrian_pine=S('Austrian pine', 'Pinus nigra', [V('open', 16.5, 4.9, 3.2, .52, 1), V('open', 12, 3.9, 1.4, .36, 2), V('young', 6, 1.9, .3, .16, 3, cards=5200)],
                    kind='conifer', skirt=0, sprigs=0, twt=22000, con={**CON, 'gap': .66, 'n': (4, 6), 'inter': .3, 'pitch': (2, 22, 55), 'arc': (2, 26), 'side': .27, 'sa': 46, 'sl': .42, 'smax': 1.4, 'hang': 0, 'u0': .40, 'miss': .12, 'var': .36, 'up': .24, 'sub': .4},
                    prof=[.72, .95, 1, .94, .78, .52, .15], leaf='blackpine', bark='blackpine', flat=.4, lai=5.5, tipw=2.8, stemw=.25, lob=.12, tile=.9, fold=.36, flare=.25),
    norway_maple=S('Norway maple', 'Acer platanoides', [V('open', 16, 6.8, 3.6, .52, 2), V('open', 12.5, 5., 2.8, .36, 5), V('young', 6.5, 2.3, 1.7, .13, 3, cards=4200, clear=1.7)],
                   prof=R, opp=1, clear=2.2, a=(66, 36), atw=46, lam=(.54, .50), lead=.4, up=(.09, .05, .02), leaf='maple', bark='ridge', flat=.85, lai=8., lob=.06, gap=.35),
    arborvitae=S('Arborvitae', 'Thuja occidentalis', [V('open', 7, 1.35, .04, .2, 1), V('open', 4.6, 1., .03, .13, 2)],
                 kind='conifer', skirt=0, sprigs=0, twt=9000, cards=8000, con={**CON, 'gap': .12, 'n': (3, 4), 'inter': 0, 'pitch': (8, 58, 78), 'arc': (0, 22), 'side': .10, 'sa': 34, 'sl': .30, 'smax': .4, 'hang': 0, 'u0': .30, 'miss': .05, 'var': .22, 'up': .5, 'steep': 1},
                 prof=[.95, 1.05, 1, .88, .66, .38, .05], leaf='cedar', bark='cedar', flat=.05, face=1.2, lai=16., tipw=2., stemw=1., lob=.05, tile=.5, fold=.2, flare=.2),
    linden=S('Linden', 'Tilia cordata', [V('open', 17.5, 5.6, 3.8, .52, 2), V('open', 13, 4.3, 2.8, .34, 4), V('young', 7, 2.2, 1.7, .13, 3, cards=4200, clear=1.7)],
             prof=[.80, .98, 1, .86, .64, .38, .08], dist=1, clear=2.1, a=(80, 34), atw=48, lam=(.58, .50), lead=.9, up=(.12, .03, .0), leaf='linden', bark='ridge', flat=.85, lai=7.6, lob=.05, gap=.4),
    pin_oak=S('Pin oak', 'Quercus palustris', [V('open', 20, 6.6, 4.0, .65, 2), V('open', 14.5, 4.9, 2.8, .4, 4), V('young', 8, 2.4, 1.6, .15, 3, cards=4200, clear=1.6)],
              prof=[1, .98, .86, .70, .52, .32, .06], clear=2.2, a=(112, 40), atw=52, lam=(.62, .505), lead=1., up=(.14, .0, .0), wob=.09, leaf='pinoak', bark='oak', flat=.6, lai=6., lob=.05, gap=.45),
    cherry=S('Cherry', 'Prunus', [V('open', 8.4, 4.4, 2.2, .38, 2), V('open', 6.4, 3.5, 1.8, .26, 5)],
             prof=[.55, .88, 1, .96, .80, .55, .18], clear=1.5, fork=(1.6, 5, 48), a=(60, 45), atw=52, lam=(.52, .505), il=(.40, .27), wob=.12, up=(.06, .02, .0), leaf='cherry', bark='cherry', cards=9000, twt=30000, lai=5.5, rtube=.007, tile=.6, sag=.2),
    birch=S('Birch', 'Betula', [V('open', 13.5, 3.9, 2.4, .24, 2), V('open', 11, 3.2, 2, .18, 4)],
            prof=[.60, .92, 1, .88, .66, .42, .10], dist=1, clear=2.2, stems=3, stemr=.20, steml=.16, a=(54, 30), atw=44, lam=(.60, .50), lead=.95, up=(.10, .02, -.05), il=(.40, .30), leaf='birch', bark='birch', droop=.35, flat=.6, lai=4.6, tile=.7, sag=.4, saglim=.6),
    ginkgo=S('Ginkgo', 'Ginkgo biloba', [V('open', 17, 4.8, 3.6, .46, 2), V('open', 12, 3.3, 2.8, .28, 4)],
             prof=[.72, .95, 1, .84, .62, .40, .14], clear=2.5, a=(64, 36), atw=56, lam=(.60, .53), lead=.95, up=(.12, .05, .03), il=(.50, .40), wob=.07, leaf='ginkgo', bark='ginkgo', flat=.5, lai=4.6, lob=.16, gap=.7),
    ash_walnut=S('Ash and walnut', 'Fraxinus, Juglans', [V('open', 18, 6.4, 4.0, .55, 2), V('forest', 24, 4.8, 9.5, .45, 3, prof=NA, clear=10, lead=.9), V('young', 8, 2.6, 1.9, .15, 4, cards=4200, clear=1.9)],
                 prof=R, opp=1, clear=3.2, a=(62, 34), atw=46, lam=(.55, .505), lead=.5, il=(.54, .42), up=(.10, .06, .03), wob=.10, leaf='pinnate', bark='elm', flat=.75, lai=5., lob=.12),
    beech=S('Beech', 'Fagus', [V('open', 17.5, 6.8, 2.6, .72, 2), V('forest', 23, 5.2, 8, .5, 3, prof=NA, clear=7.5, lead=.9), V('young', 8, 2.7, .9, .15, 4, cards=4600, clear=.9)],
            prof=[.82, .98, 1, .92, .74, .48, .12], dist=1, clear=1.5, a=(78, 40), atw=50, lam=(.57, .505), lead=.8, up=(.10, .03, .0), leaf='beech', bark='smooth', flat=.9, lai=8., tile=1.2, flare=.55, gap=.45),
    magnolia=S('Magnolia', 'Magnolia soulangeana', [V('open', 7, 3.6, 1.2, .2, 2)],
               prof=[.60, .92, 1, .94, .78, .52, .18], clear=.6, stems=4, stemr=.18, steml=.42, a=(54, 40), atw=50, lam=(.53, .505), il=(.40, .30), wob=.12, up=(.08, .06, .05), leaf='magnolia', bark='smooth', cards=6500, twt=24000, lai=4.6, rtube=.007, tile=.7),
    yew=S('Yew', 'Taxus', [V('shrub', 1.7, 1.3, .02, .06, 2), V('hedge', 1.2, .5, 0, .04, 3, cards=3600)], kind='shrub', evergreen=1, prof=CL, clear=0, stems=6, stemr=.22, steml=.5, K=16, a=(60, 40), atw=40, il=(.32, .20), up=(.05, .04, .03), leaf='yew', bark='cedar', size=.72, cards=6500, twt=6000, sprigs=0, lai=9., rtube=.004, tile=.3, gap=.3, skirt=0, sag=0, flat=.4, r0=.0011, k1=420),
    boxwood=S('Boxwood', 'Buxus', [V('shrub', .95, .62, .02, .035, 2), V('hedge', .9, .42, 0, .03, 3, cards=4200)], kind='shrub', evergreen=1, prof=CL, clear=0, stems=5, stemr=.10, steml=.4, K=14, a=(56, 40), atw=40, il=(.24, .15), up=(.05, .04, .03), leaf='box', bark='smooth', cards=4200, twt=4000, sprigs=0, lai=10., rtube=.003, tile=.3, gap=0., skirt=0, sag=0, flat=.35, face=.6, r0=.0008, k1=420),
    rhododendron=S('Rhododendron', 'Rhododendron catawbiense', [V('shrub', 2.2, 1.7, .12, .06, 2)], kind='shrub', evergreen=1, prof=[.72, 1, 1, .92, .74, .48, .15], clear=0, stems=5, stemr=.25, steml=.6, K=15, a=(60, 42), atw=48, il=(.40, .28), up=(.06, .06, .05), leaf='rhodo', bark='smooth', size=.85, cards=3600, twt=6000, sprigs=0, lai=6., rtube=.005, tile=.4, gap=.4, skirt=0, sag=0, flat=.7, r0=.0018, k1=360),
    forsythia=S('Forsythia', 'Forsythia intermedia', [V('shrub', 2.2, 1.6, .05, .025, 2)], kind='shrub', prof=[.45, .72, .92, 1, .92, .66, .20], opp=1, clear=0, stems=14, stemr=.22, steml=.55, K=16, a=(38, 24), atw=30, il=(.46, .34), light=.18, up=(.05, .0, -.04), leaf='lance', bark='smooth', cards=3600, twt=12000, sprigs=2600, lai=4., rtube=.004, tile=.4, gap=.3, skirt=0, sag=.5, saglim=.7, flat=.5, r0=.0013, k1=360),
    burning_bush=S('Burning bush', 'Euonymus alatus', [V('shrub', 2.1, 1.6, .06, .035, 2)], kind='shrub', prof=[.62, .92, 1, .95, .80, .54, .18], opp=1, clear=0, stems=7, stemr=.18, steml=.6, K=16, a=(58, 40), atw=44, il=(.34, .22), up=(.06, .04, .02), leaf='lance', bark='smooth', cards=3600, twt=12000, sprigs=3000, lai=5., rtube=.004, tile=.4, gap=.35, skirt=0, sag=.1, flat=.75, r0=.0012, k1=360),
)
