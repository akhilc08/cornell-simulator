"""Far Above landmark kit. `from kit import *` in art/heroes/<slug>.py. See docs/notes/kit.md."""
from .core import (Frame, Geo, WORLD, area, arch, arr, bbox, ccw, circle, clamp, lerp, MATBY, MATERIALS, ngon, offset, opening_ring, poly, polys, rad, rect, rgb, tidy, unit)
from .building import (BRONZE, Building, CREAM, Cut, DARK, GREEN, Mass, RED, SAGE, STONE_WHITE, WHITE, Wall, spread, squared)
from .openings import (Curtain, Door, Louvre, Opening, Rose, Stone, Window, blind, casement, curtain, door, fixed, foil, hood, lancet, lintel, louvre, mullioned, quoins, ribbon, rock, round_arch, sash, sill, slit, tone, traceried, voussoirs)
from .parts import cope2, glyphs, plan
from .profiles import curve, cyma
from .roofs import Face, Roof, make as make_roof
from . import core, building, openings, parts, profiles, roofs, skeleton
import math
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
