"""South Baker Hall, 1915 to 1916, Day and Klauder. The design and all counts are in art/kit_ext/west_b_hall.py (both halls are one design)."""
from kit_ext import west_b_hall as hall

INFO = dict(slug='south-baker-hall', name='South Baker Hall', osm=[216632489], year=1915, old=True, rotation=46.27, corner='nw')


def build(b): hall.build(b, False)
