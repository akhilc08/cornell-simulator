"""All facades of all buildings: facade_all.py [slug ...] [--session name]   (environment: ~/opt/bin/sp)"""
import sys, os, json, numpy as np, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import Cams, Wall, run, Q
from walls import build, parts; from refs import B
a = argparse.ArgumentParser(); a.add_argument("slug", nargs="*"); a.add_argument("--side"); a.add_argument("--parts", nargs="*", help="single walls listed in walls.py, all when no name is given"); a.add_argument("--ppm", type=float, default=0); a.add_argument("--maxn", type=int, default=56); a = a.parse_args(); c = Cams()
for w in (build(c.X, a.slug or None) if a.parts is None else [w for k in a.slug for w in parts(c.X, k, a.parts)]):
    if a.side and w["side"] not in a.side: continue
    ppm = a.ppm or min(70, 5600 / w["w"])
    try: run(w["slug"], w["side"], Wall(w["o"], w["u"], w["w"], w["z0"], w["z1"], B[w["slug"]], 6. if w.get("part") else 0.), c, ppm, None, w["d0"], w["d1"], a.maxn, w["ground"])
    except Exception as e: print(w["slug"], w["side"], "failed", repr(e)[:200], flush=True)
