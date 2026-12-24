"""Dense starting points for the splat from the relief maps of the straightened facades: ~/data/quad/facades/points.npz (X, rgb)."""
import os, json, glob, numpy as np, cv2
Q = os.path.expanduser("~/data/quad"); X, C = [], []
for f in sorted(glob.glob(f"{Q}/facades/*/facade_?.npz")):
    j = json.load(open(f[:-4] + ".json")); z = np.load(f); d, c, p = z["depth"], z["conf"], float(z["ppm"]); im = cv2.imread(f[:-4] + ".jpg")[:, :, ::-1]; m = j["margin_px"]; im = im[m:-m, m:-m]; H, W = d.shape; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(int)
    ok = (c > .22) & (np.abs(im - 40).max(2) > 3) & (np.abs(im - [204, 190, 176]).max(2) > 3) & (np.abs(im - [176, 190, 204]).max(2) > 3); dx = np.abs(np.diff(d, axis=1, prepend=d[:, :1])) > .3; dy = np.abs(np.diff(d, axis=0, prepend=d[:1])) > .3; ok &= ~(dx | dy); y, x = np.where(ok); o, u, n = (np.array(j[k]) for k in ("lower_left_xyz", "along", "outward")); q = o + ((x + .5) / p)[:, None] * u + d[y, x][:, None] * n; q[:, 2] = o[2] + j["height_m"] - (y + .5) / p; X.append(q.astype(np.float32)); C.append(im[y, x].astype(np.uint8)); print(f"{f.split('/')[-2]:14s} {f[-5]} {len(q):8d} points at {100/p:.1f} cm")
X, C = np.concatenate(X), np.concatenate(C); np.savez(f"{Q}/facades/points.npz", X=X, rgb=C); print("total", len(X))
