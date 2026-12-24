"""Statler Hall. Work in progress."""
from kit import *

INFO = dict(slug='statler-hall', name='Statler Hall', osm=[321746407], year=1950, old=False, landmark=False, rotation=-87.46)


def build(b):
    b.mass(b.footprint(), top=9.8)
