"""Mean survey colour of every ground class, so that the shader can steer each class to its true albedo whatever the aerial's own tint is.
Reads gen/ground/{surf,albedo}/0 around the campus centre, writes gen/terrain-look/means.json {"<class>": [r, g, b]} (linear, median in log space). Rerun when the albedo tiles change."""
import os, sys, json, subprocess, tempfile, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
G = os.path.expanduser("~/far-above/web/public/gen/"); KTX = os.path.expanduser("~/opt/ktx/bin/ktx"); T = tempfile.mkdtemp()
lin = lambda v: np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
def one(t):
    a = f"{T}/{t}.png"; r = subprocess.run([KTX, "extract", "--level", "0", "--transcode", "rgba8", f"{G}ground/albedo/0/{t}.ktx2", a], capture_output=True)
    if r.returncode: return None
    c = lin(cv2.imread(a)[..., ::-1]/255.); s = cv2.imread(f"{G}ground/surf/0/{t}.png")[..., ::-1]; os.remove(a); m = s[..., 2] > 60; return s[..., 0][m][::5], c[m][::5]
if __name__ == "__main__":
    x0, x1, y0, y1 = [int(v) for v in (sys.argv[1:5] or (9, 17, 9, 17))]   # tiles; default 1 x 1 km round the quad
    with ThreadPoolExecutor(8) as ex: R = [r for r in ex.map(one, [f"{x}_{y}" for x in range(x0, x1) for y in range(y0, y1)]) if r]
    k = np.concatenate([r[0] for r in R]); c = np.concatenate([r[1] for r in R]); o = {}
    for i in np.unique(k):
        m = k == i
        if m.sum() > 200: o[int(i)] = [round(float(v), 4) for v in np.exp(np.median(np.log(np.maximum(c[m], 1e-3)), 0))]
    json.dump(o, open(G+"terrain-look/means.json", "w")); print(o)
