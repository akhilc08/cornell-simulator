"""Every repeated thing in a row, to look at:  python3 art/sites/lib_tool.py lib_test --quick --view a:..."""
from lib import *
import lib_parts, lib_b_parts
from lib_b_core import More
INFO = dict(slug='parts-test', name='Parts', box=(30, 196, 66, 222))
ROWS = [['bin_litter', 'bin_bottles', 'bin_trash', 'bin_recycle', 'cafe_bin', 'hydrant', 'marble_bowl', 'bollard_granite', 'post_ball'], ['cover_round', 'cover_round_large', 'cover_drain', 'cover_box', 'cover_valve', 'manhole', 'manhole_small', 'drain_square', 'drain_round'], ['rack_u', 'rack_ring', 'rack_hoop', 'rack_staple', 'bench_wood', 'bench_steel', 'cafe_bench', 'cafe_chair', 'cafe_table']]
def build(s):
    import lib; s.set_level(sbox(30, 196, 66, 222), 246.5); s.sheet(rect(34, 198, 62, 218), 'concrete_precast', None, 0., 3.); s.cut(rect(34, 198, 62, 218)); x0 = 36.
    for j, row in enumerate(ROWS):
        for i, n in enumerate(row):
            if n in lib.PARTS: s.put(n, x0 + i * 2.1, 200 + j * 2.4, 0, z=246.5)
    for i, n in enumerate(sorted(k for k in lib.PARTS if k.startswith(('bike', 'bicycle')))): s.put(n, x0 + i * 1.2, 208, 90, z=246.5)
