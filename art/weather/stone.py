"""How each material behaves in the rain, and how its age looks. The one table to tune against photographs.

water: absorb  share of the running film soaked up per metre | shed  share of the rain on it that runs off | dust  how much loose dirt lies on it where it faces up
       hold  how readily passing dirt sticks | iron, copper  what it gives to water that passes | roof 1: drained to a gutter, 2: drained inside
look:  soot  black where it never rains on it | streak  dark run-off | bio  dark film where it stays wet and shady | moss, lichen, wash (paler where rain hits hard), dry (keeps its warm colour under shelter)"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = ('absorb', 'shed', 'dust', 'hold', 'iron', 'copper', 'roof'); L = ('soot', 'streak', 'bio', 'moss', 'lichen', 'wash', 'dry')
#                       absorb shed dust hold iron cop roof    soot streak bio  moss lich wash dry
T = {
    'default':          (.25, .35, .6, .5, 0, 0, 0,            .50, .55, .35, .40, .20, .40, .30),
    'llenroc':          (.30, .35, .7, .6, 0, 0, 0,            .70, .55, .50, .55, .45, .60, .30),
    'sandstone_buff':   (.40, .30, .7, .7, 0, 0, 0,            .55, .70, .75, .45, .30, .55, .80),
    'sandstone_red':    (.40, .30, .7, .6, 0, 0, 0,            .60, .55, .55, .40, .20, .35, .30),
    'limestone':        (.16, .55, .8, .8, 0, 0, 0,            .70, 1.0, .75, .40, .25, .55, .35),
    'granite':          (.05, .80, .5, .3, 0, 0, 0,            .35, .35, .25, .30, .30, .15, .10),
    'marble':           (.10, .70, .8, .7, 0, 0, 0,            .60, .90, .60, .35, .20, .50, .20),
    'brick':            (.60, .25, .5, .4, 0, 0, 0,            .50, .40, .35, .35, .08, .35, .25),
    'brick_red_new':    (.60, .25, .4, .3, 0, 0, 0,            .25, .25, .20, .20, .03, .25, .15),
    'concrete':         (.20, .50, .8, .9, 0, 0, 0,            .45, 1.0, .85, .35, .15, .45, .60),
    'stucco':           (.35, .45, .6, .7, 0, 0, 0,            .40, .80, .50, .30, .05, .30, .20),
    'terracotta':       (.10, .70, .5, .4, 0, 0, 0,            .40, .45, .30, .25, .10, .20, .10),
    'half_timber':      (.30, .40, .5, .5, 0, 0, 0,            .40, .50, .40, .25, .05, .30, .20),
    'corten':           (.02, .90, .3, .2, .6, 0, 0,           .20, .30, .10, .05, 0, .20, .10),
    'iron':             (.02, .95, .3, .2, .22, 0, 0,           .20, .25, .05, .05, 0, .15, .05),
    'metal':            (.01, .97, .4, .25, .04, 0, 0,         .25, .35, .10, .08, 0, .15, .05),
    'copper':           (.01, .97, .3, .2, 0, 1., 1,           .30, .45, .10, .10, .05, .20, .10),
    'copper_brown':     (.01, .97, .3, .2, 0, .06, 1,          .30, .45, .10, .10, .05, .20, .10),      # not green itself: cables, pipes and straps leave hardly a trace. As full copper the lightning cables turned McGraw Hall's roofs green
    'lead':             (.01, .97, .4, .2, 0, .15, 1,          .30, .35, .10, .15, .10, .20, .10),
    'seam':             (.01, .97, .4, 0,  0, 0, 1,           .30, .35, .10, .15, .10, .20, .10),      # painted sheet roofs: like lead, but nothing green runs off them
    'slate':            (.03, .92, .35, .3, 0, 0, 1,           .30, .40, .45, .60, .60, .25, .05),
    'shingle':          (.10, .80, .4, .4, 0, 0, 1,            .30, .55, .55, .50, .25, .30, .05),
    'tile':             (.10, .85, .4, .4, 0, 0, 1,            .35, .45, .45, .60, .45, .25, .05),
    'flat_roof':        (.05, .20, .5, .4, 0, 0, 2,            .25, .30, .35, .35, .05, .15, .05),
    'wood':             (.15, .70, .4, .4, 0, 0, 0,            .35, .45, .35, .35, .05, .45, .20),
    'paint':            (.02, .92, .35, .3, 0, 0, 0,           .35, .50, .25, .25, 0, .40, .10),
    'glass':            (.00, .99, .3, .1, 0, 0, 0,            .10, .10, 0, 0, 0, 0, 0),
}
KIND = [('llenroc', 'llenroc'), ('sandstone_buff', 'sandstone_buff'), ('sandstone_red', 'sandstone_red'), ('limestone', 'limestone'), ('granite', 'granite'), ('bluestone', 'llenroc'), ('marble', 'marble'), ('brick_red_new', 'brick_red_new'), ('brick', 'brick'), ('concrete', 'concrete'), ('precast', 'concrete'), ('stucco', 'stucco'), ('terracotta', 'terracotta'),
        ('half_timber', 'half_timber'), ('corten', 'corten'), ('iron_black', 'iron'), ('metal_dark', 'iron'), ('metal', 'metal'), ('zinc', 'metal'), ('aluminium', 'metal'), ('enamel', 'metal'), ('spandrel', 'glass'), ('gold', 'metal'), ('copper_brown', 'copper_brown'), ('copper', 'copper'), ('bronze', 'copper'), ('lead', 'lead'), ('slate', 'slate'), ('standing_seam', 'seam'), ('asphalt_shingle', 'shingle'), ('roof_tile', 'tile'),
        ('roof_', 'flat_roof'), ('green_roof', 'flat_roof'), ('clapboard', 'paint'), ('shingle_siding', 'wood'), ('wood', 'wood'), ('paint', 'paint'), ('canvas', 'paint')]


def tables():
    """Arrays indexed by material id: water behaviour and look, both float32."""
    M = json.load(open(os.path.join(HERE, '..', 'materials.json')))['materials']; n = max(m['id'] for m in M) + 2; w, l = np.zeros((n, len(W)), 'f4'), np.zeros((n, len(L)), 'f4'); w[:], l[:] = T['default'][:len(W)], T['default'][len(W):]
    for m in M:
        k = next((v for p, v in KIND if m['name'].startswith(p)), 'default'); w[m['id']], l[m['id']] = T[k][:len(W)], T[k][len(W):]
    w[n - 1], l[n - 1] = T['glass'][:len(W)], T['glass'][len(W):]; return w, l, n - 1   # the last row stands for glass
