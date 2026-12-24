"""Where the sun stood in each flight, from the shadows.  $GP geo/ground/sun.py -> ~/scratch/ground2/sun.json {year: [azimuth, altitude, score]}
Casts shadows of the lidar surface for many sun positions and keeps the one whose shadow agrees best with the dark ground in the picture."""
import os, sys, json, numpy as np, torch, rasterio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heights import O, D, R, log
dev = "cuda"
def cast(dsm, z, az, alt, res, reach=60., soft=0.):
    """1 where the ground z is hidden from the sun. dsm, z on the same grid (rows south). Returns how far the shadow edge is, in metres of height, clamped to 0..1 when soft > 0"""
    a, t = np.radians(az), np.tan(np.radians(alt)); sx, sy = np.sin(a), -np.cos(a); H, W = dsm.shape; m = torch.full_like(z, -1e3); n = int(reach/res)
    yy, xx = torch.meshgrid(torch.arange(H, device=z.device, dtype=torch.float32), torch.arange(W, device=z.device, dtype=torch.float32), indexing="ij")
    for k in range(1, n+1):
        d = k*1.0; i = (xx+sx*d).round().long().clamp(0, W-1); j = (yy+sy*d).round().long().clamp(0, H-1); m = torch.maximum(m, dsm[j, i]-d*res*t)
    h = m-z; return (h > 0).float() if soft <= 0 else (h/soft+.5).clamp(0, 1)
if __name__ == "__main__":
    dsm = rasterio.open(D+"/world/dsm.tif").read(1); z = np.load(O+"/z0.npy", mmap_mode="r"); wins = [(-150, -200), (100, -450), (150, 50), (500, -150), (550, 100), (300, 650), (-420, -50), (650, 800)]; S = 320; out = {}
    for y in ("2023", "2018", "2015", "2012", "2007"):
        a = np.load(f"{O}/{y}.npy", mmap_mode="r"); T = []
        for x0, y0 in wins:
            i, j = int((x0+1500)*2), int((1500-y0-S)*2); n = S*2; ds = torch.tensor(dsm[j:j+n, i:i+n], device=dev); zz = torch.tensor(np.array(z[2*j:2*(j+n):2, 2*i:2*(i+n):2]), device=dev); im = torch.tensor(np.array(a[:3, 2*j:2*(j+n), 2*i:2*(i+n)]), device=dev).float().mean(0); im = torch.nn.functional.avg_pool2d(im[None, None], 2)[0, 0]
            g = (ds-zz < .4); g[:120] = g[-120:] = False; g[:, :120] = g[:, -120:] = False; v = torch.log(im+8); T.append((ds, zz, v, g))
        def score(az, al):
            s = 0
            for ds, zz, v, g in T: c = cast(ds, zz, az, al, .5)[g]; w = v[g]; c = c-c.mean(); w = w-w.mean(); s += float(-(c*w).sum()/((c*c).sum()*(w*w).sum()+1e-6).sqrt())
            return s/len(T)
        G = [(score(az, al), az, al) for az in range(90, 271, 10) for al in (25, 33, 41, 49, 57)]; s, az, al = max(G)
        for st in ((4, 3), (2, 1.5), (1, .7)):
            for _ in range(3): b = max([(score(az+i*st[0], al+j*st[1]), az+i*st[0], al+j*st[1]) for i in (-1, 0, 1) for j in (-1, 0, 1)]); s, az, al = b
        out[y] = [az, al, s]; print(y, "azimuth %.0f altitude %.1f score %.3f" % (az, al, s), flush=True)
    json.dump(out, open(O+"/sun.json", "w"))
