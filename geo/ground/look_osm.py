"""OSM lines and areas drawn over an aerial.  look_osm.py <out.jpg> x0 y0 x1 y1 pxPerM [layer]"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm import *; from look import crop, frame
o, *b = sys.argv[1:6]; b = [float(v) for v in b]; s = float(sys.argv[6]); lay = sys.argv[7] if len(sys.argv) > 7 else "2023"
a = crop(lay, b, s, [1, 2, 3]).transpose(1, 2, 0).astype(np.uint8)[..., ::-1].copy(); W, N = load(); B = box(*b)
def px(c): c = np.asarray(c); return np.round(np.stack([(c[:, 0]-b[0])*s, (b[3]-c[:, 1])*s], 1)*8).astype(np.int32)
COL = {"steps": (255, 0, 255), "footway": (0, 255, 255), "path": (0, 200, 120), "cycleway": (0, 255, 120), "pedestrian": (0, 160, 255), "service": (255, 160, 0), "building": (60, 60, 255)}
for w in W:
    if not w.line.intersects(B): continue
    t = w.tags; h = t.get("highway"); c = COL.get(h) if h else COL["building"] if "building" in t else (200, 0, 200) if t.get("barrier") else (80, 255, 80) if (w.poly is not None and not t.get("boundary")) else None
    if h and c is None: c = (255, 80, 80)
    if c is None: continue
    cv2.polylines(a, [px(w.line.coords)], False, c, 1 if w.poly is not None else 2, cv2.LINE_AA, 3)
    if len(sys.argv) > 8:
        m = w.line.interpolate(0.5, normalized=True); l = t.get("surface") or t.get("landuse") or t.get("natural") or t.get("leisure") or t.get("amenity") or ""
        if l and B.contains(m): cv2.putText(a, l[:14], (int((m.x-b[0])*s), int((b[3]-m.y)*s)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
for i, (x, y, t) in N.items():
    if t.get("barrier") == "kerb" and b[0] < x < b[2] and b[1] < y < b[3]: cv2.circle(a, (int((x-b[0])*s), int((b[3]-y)*s)), 4, (0, 0, 255), -1)
cv2.imwrite(o, frame(a[..., ::-1], b, s), [cv2.IMWRITE_JPEG_QUALITY, 90])
