"""A quick look: the same as tools/hero with --at or --quick, but hidden faces stay in and nothing is checked, so a big building takes a quarter of the time. Never use it for the final build.
  tools/on2 tools/forge run '$GEO art/kit_ext/peek.py lincoln-hall --at x,y,z,tx,ty,tz,fov ...'      pictures in ~/scratch/hero/<slug>/"""
import os, sys
import numpy as np
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, A)
from kit import export
export.visible = lambda b, P, I, GP, GI: np.ones(len(I), bool); export.lint = lambda b, B, limit=8: (0, 0); export.write = lambda b, B, path: (open(path, 'wb').write(b'x'), 0)[1]
import build_hero as H
H.GEN = os.path.expanduser('~/scratch/peek'); H.main()
