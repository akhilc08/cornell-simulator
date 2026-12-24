"""One line per building from measure.json, with a flag where the outline or the lidar looks doubtful."""
import json, glob, os, sys
import shapely.geometry as sg
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../data/refs"); L = []
for f in sorted(glob.glob(R + "/*/measure.json")):
    m = json.load(open(f)); o = m["area_osm"]; r = m["area"] / max(o, 1)
    bad = not (0.7 < r < 1.12) or m["lidar_cover"] < 0.6 or m["footprint_source"] == "osm"
    L.append(f"{m['slug'][:24]} {m['size'][0]:.0f}x{m['size'][1]:.0f} A{m['area']:.0f} r{r:.2f} c{m['lidar_cover']:.2f} g{m['ground']['min']:.0f}-{m['ground']['max']:.0f} +{m['top_above_ground']}" + (" <<" if bad else ""))
print("\n".join(l for l in L if "-b" not in sys.argv or "<<" in l))
