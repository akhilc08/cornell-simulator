"""Statler Hotel. Work in progress."""
from kit import *

INFO = dict(slug='statler-hotel', name='Statler Hotel', osm=[321746408], year=1989, old=False, landmark=False, rotation=-87.46)


def build(b):
    b.mass(b.footprint(), top=9.8)
