"""Between Uris Library and Olin Library: the island with the Lipchitz bronze, split cubes and quarry seats (2008), the bicycle strip in front of Uris, chains round the lawn.
Plan taken from photographs of April 2010 whose cameras are solved, laid flat on the ground (lib_b_ortho.py), good to about 10 cm. Heights from the 2020 lidar."""
from lib_b_core import *
import lib_b_parts
from lib_b_vowels import vowels
INFO = dict(slug='library-walk', name='Between the libraries', box=(-14, 2, 30, 68))


def build(s):
    b = More(s); r = s.rng
    island = [(-1.0, 42.65), (10.9, 42.72), (11.12, 50.0), (-1.15, 49.55)]; b.cubes(island, 1.5)
    s.bed([(-.82, 42.62), (11.1, 42.7), (11.32, 37.25), (-.25, 37.25)], plant='boxwood', h=.55, spacing=1.5, tint=(1.15, 1.0, .9))
    b.cubes([(-7.2, 42.6), (-3.72, 42.6), (-3.98, 50.0), (-7.2, 50.0)], 1.5)
    # quarry stones to sit on: foot of the east face, and length along it, from the flattened photographs
    for x, y0, y1, w, h in ((7.32, 42.45, 44.68, .72, .46), (5.85, 43.25, 45.45, .72, .43), (1.5, 42.95, 44.62, .74, .45), (3.62, 45.65, 46.78, .66, .42), (3.76, 47.46, 48.46, .62, .47), (2.12, 46.55, 49.0, .74, .5), (6.02, 50.15, 51.75, .70, .44), (4.9, 41.2, 42.2, .6, .42), (.62, 45.0, 46.2, .68, .44)):
        b.quarry((x - w / 2, (y0 + y1) / 2), (y1 - y0, w, h), 90 + r.normal(0, 2.5), rough=.034)
    # tapered pedestal of pale cast stone
    z = s.z(7.95, 46.2); s.lathe([(.535, -.3), (.535, .0), (.462, 1.62), (.452, 1.632), (0, 1.632)], ('concrete_precast', (1.0, .98, .95)), Frame((7.95, 46.2, z)), seg_=[56, 24, 12][s.lod], bevel=.006, w=.35); s.solid(circle(7.95, 46.2, .54, 10), z, z + 3.4)
    vowels(s, (7.95, 46.2, z + 1.632), -42.)
    # bicycles: square hoops across the strip
    names = list(lib_b_parts.BIKES)
    for i, y in enumerate((49.55, 48.55, 47.62, 46.6, 45.6, 44.55, 43.5)):
        s.put('rack_staple', -6.15, y, 1.5 + r.normal(0, .6), up=.014)
        for k in ([1], [], [1, -1], [1], [1, -1], [], [-1])[i]: s.put(names[int(r.integers(len(names)))], -6.2 + r.normal(0, .12), y + .16 * k, 1.5 + (0 if r.random() < .6 else 180) + r.normal(0, 3), up=.014)
    # chains round the bed and the lawn
    b.chain([(-.95, 42.3), (-.62, 39.8), (-.42, 37.12), (2.3, 37.05), (5.05, 37.02), (7.8, 37.02), (11.42, 37.1), (11.4, 39.6), (11.2, 42.35)])
    b.chain(rounded([(11.35, 50.2), (11.1, 54.0), (9.6, 57.6), (6.4, 60.6), (3.0, 62.0), (.4, 61.2), (-.75, 58.6), (-1.0, 55.0), (-1.2, 51.9)], 0))
    s.put('manhole', 13.2, 47.4, 20, up=.004); s.put('drain_square', 10.35, 43.05, 1.5, up=.018); s.put('bin_trash', -5.9, 31.3, 2); s.put('bin_recycle', -5.1, 31.35, 0); b.done()
