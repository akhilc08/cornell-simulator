"""Bailey Plaza (Michael Van Valkenburgh Associates, 2007). Outlines traced on the 6 inch aerial of 2012, checked against photographs of 2008 to 2023."""
from lib import *
INFO = dict(slug='bailey-plaza', name='Bailey Plaza', box=(376, 106, 434, 160))
W = lambda *p: arr(p) / 26 * [1, -1] + [376, 160]        # pixels of the traced crop -> campus metres


def build(s):
    r = s.rng
    stair = W((530, 206), (1003, 206), (1003, 566), (530, 566))
    s.pave(stair, rows(stair, 90, (.45, .6, .75, .9), (.8, 2.2), r), colour=BLUESTONE)
