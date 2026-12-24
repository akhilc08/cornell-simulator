"""The ground of the quad seen from above, blended from eye-level photographs of one session (environment: ~/opt/bin/sp).
Used to read where the shadows lie and so what the clock of the camera was worth.
ground.py <session: 0305, 0306a, 0306p ...> <out.jpg> [px per m] [from HH:MM] [to HH:MM]"""
import sys, os, json, numpy as np, torch, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from align_lidar import DTM
class Flat: T = [None, None, torch.tensor([0, 0, 1.], device=dev), None]
def main(ses, out, ppm=6, t0="00:00", t1="24:00", box_=(-75, -60, 150, 405)):
    c = Cams(); dtm = DTM(); M = json.load(open(f"{Q}/sfm/meta.json")); x0, y0, x1, y1 = box_; W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm); gx, gy = np.meshgrid(x0 + (np.arange(W) + .5) / ppm, y1 - (np.arange(H) + .5) / ppm); X = torch.tensor(np.stack([gx, gy, dtm(gx, gy) + .1], -1), dtype=torch.float32, device=dev); L = []
    for i in range(c.n):
        if c.ses[i] != ses or not t0 <= M[c.name[i]]["date"][11:16] <= t1: continue
        s = Shot(c, i, Flat); d = (X - s.C).norm(dim=-1); ys, xs = torch.where(d < 60)
        if len(ys) < 100: continue
        a, b, e, f = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; V = X[a:b, e:f]; dd = d[a:b, e:f]; y, ok, veg = s.warp(s.level(4, True), V); p, _ = project(V, s.K, s.R, s.t); g = F.grid_sample(s.seg, (p / s.wh * 2 - 1)[None], mode="nearest", align_corners=False)[0, 0]; res = s.K[0] / dd * ((s.C[2] - V[..., 2]) / dd).clamp(min=0); w = ok * ((g == 6) | (g == 7) | (g == 0)) * (res / ppm).clamp(max=1.5) ** 1.5 * (dd < 60); L.append((a, b, e, f, y.half().cpu(), w.half().cpu(), i)); del s
    acc = torch.zeros(3, H, W, device=dev); aw = torch.zeros(H, W, device=dev); ref, rw = acc.cpu(), aw.cpu(); G = {l[6]: 1. for l in L}
    for it in range(5):          # exposure against the running mean, then robust passes
        acc.zero_(); aw.zero_()
        for a, b, e, f, y, w, i in L:
            y, w = y.to(dev).float(), w.to(dev).float()
            if it: r = ref[:, a:b, e:f].to(dev); q = (w > .05) & (rw[a:b, e:f].to(dev) > .05); G[i] = float((r[1][q] / y[1][q].clamp(min=1e-3)).median()) if q.sum() > 200 else G[i]
            if it > 1: w = w / (1 + ((y * G[i] - r) / (.3 * r.clamp(min=.05))).pow(2).sum(0)) ** 2
            acc[:, a:b, e:f] += y * G[i] * w; aw[a:b, e:f] += w
        ref = (acc / aw.clamp(min=1e-4)).cpu(); rw = aw.cpu()
    o = lin2srgb(ref / np.quantile(ref[1][rw > .1].numpy(), .97) * .9).permute(1, 2, 0).numpy(); o[(rw < .01).numpy()] = 0; cv2.imwrite(out, (o[:, :, ::-1] * 255).astype(np.uint8), [1, 90]); np.savez_compressed(out[:-4] + ".npz", rgb=ref.numpy().astype(np.float16), w=rw.numpy().astype(np.float16), box=np.array(box_), ppm=ppm); print("ground from", len(L), "photographs", o.shape)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 6, *sys.argv[4:6])
