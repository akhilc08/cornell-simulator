"""Surface network: a small U-Net over five aerial flights and the lidar.  $GP geo/ground/seg_net.py train|predict
-> seg.pt, prob.npy (classes x 12000 x 14000, uint8 = probability * 255)"""
import os, sys, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as TF
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heights import sep, gauss1, O, R, W, H, log
from seg_labels import N
dev = "cuda"
class Block(nn.Module):
    def __init__(s, a, b): super().__init__(); s.f = nn.Sequential(nn.Conv2d(a, b, 3, padding=1, bias=False), nn.GroupNorm(8, b), nn.SiLU(), nn.Conv2d(b, b, 3, padding=1, bias=False), nn.GroupNorm(8, b), nn.SiLU()); s.r = nn.Conv2d(a, b, 1) if a != b else nn.Identity()
    def forward(s, x): return s.f(x)+s.r(x)
class UNet(nn.Module):
    def __init__(s, ci, co, w=(48, 72, 112, 160, 208)):
        super().__init__(); s.i = Block(ci, w[0]); s.d = nn.ModuleList([Block(a, b) for a, b in zip(w, w[1:])]); s.u = nn.ModuleList([Block(b+a, a) for a, b in zip(w[:-1], w[1:])]); s.o = nn.Conv2d(w[0], co, 1)
    def forward(s, x):
        h = [s.i(x)]
        for d in s.d: h.append(d(TF.avg_pool2d(h[-1], 2)))
        y = h[-1]
        for u, k in zip(reversed(s.u), reversed(h[:-1])): y = u(torch.cat([TF.interpolate(y, scale_factor=2, mode="bilinear", align_corners=False), k], 1))
        return s.o(y)
G = [("2023", 4), ("2018", 4), ("2015", 4), ("2012h", 16), ("2007h", 12), ("lid", 5)]
def stack():
    """all inputs as one uint8 array in system memory (45 x 12000 x 14000); the card is shared, so only crops go there"""
    f = O+"/stack.npy"
    if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(f"{O}/{n}.npy") for n in ("2023", "2012h", "2007h", "ndsm", "gint")): return np.load(f)
    X = np.zeros((sum(n for _, n in G), H, W), np.uint8); k = 0
    for y, n in G[:-1]:
        a = np.load(f"{O}/{y}.npy", mmap_mode="r")
        for b in range(a.shape[0]):
            if y.endswith("h"):
                t = a[b]
                for i in (0, 1):
                    for j in (0, 1): X[k] = t[i::2, j::2]; k += 1
            else: X[k] = a[b]; k += 1
    t = lambda n: torch.tensor(np.load(f"{O}/{n}.npy"), device=dev).float()
    gi, gs, nd, z = t("gint"), t("gsup"), t("ndsm"), t("z0"); g = gauss1(4.); rel = z-sep(z, g, g)/g.sum()**2; sl = torch.hypot(t("gx"), t("gy"))
    for v in ((gi-5.5)/4*255, gs*255, nd.clamp(0, 12)/12*255, rel.clamp(-1, 1)*127+127, sl.clamp(0, 2)/2*255): X[k] = v.clamp(0, 255).byte().cpu().numpy(); k += 1
    np.save(f, X); log("inputs", k, "%.1f GB" % (X.size/1e9)); torch.cuda.empty_cache(); return X
def norm(x, aug=False):
    x = x.float()/255; k = 0; out = []
    for y, n in G:
        v = x[:, k:k+n]; k += n
        if y != "lid":
            v = v*2-1; bands = 3 if y == "2007h" else 4; m = 4 if y.endswith("h") else 1
            if m == 4: full = v.reshape(len(v), bands, 4, *v.shape[2:]).mean(2)
            else: full = v
            f = ((full+1)/2)**2.2+.006; nd = ((f[:, 3]-f[:, 0])/(f[:, 3]+f[:, 0]) if bands == 4 else (2*f[:, 1]-f[:, 0]-f[:, 2])/f.sum(1)*2.2)[:, None].clamp(-1, 1)
            if aug: v = v*(1+.25*(torch.rand(len(v), 1, 1, 1, device=dev)-.5))+.2*(torch.rand(len(v), 1, 1, 1, device=dev)-.5); keep = (torch.rand(len(v), 1, 1, 1, device=dev) > .15).float(); v = v*keep; nd = nd*keep
            out += [v, nd]
        else: out.append(v*2-1)
    return torch.cat(out, 1)
def train(steps=5000, S=256, B=16):
    X = stack(); L = np.load(O+"/lab.npy"); WT = np.load(O+"/labw.npy"); rng = np.random.default_rng(1); net = UNet(45+5, len(N)).to(dev); log("parameters %.1fM" % (sum(p.numel() for p in net.parameters())/1e6))
    cnt = torch.tensor(np.bincount(L[L != 255], minlength=len(N)), device=dev).float(); cw = (cnt.sum()/(cnt+1e4)).sqrt(); cw = (cw/cw.mean()).clamp(.2, 4); print(dict(zip(N, [round(v, 2) for v in cw.tolist()])))
    # where to look: hand spots, rare classes, anything labelled
    hv = np.argwhere(WT > 1)[::40]; rare = np.concatenate([np.argwhere(L == c)[::200] for c in (2, 4, 5, 9) if (L == c).any()]); opt = torch.optim.AdamW(net.parameters(), 1.5e-3, weight_decay=1e-2); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, steps, pct_start=.1); ema = None; acc = 0
    import concurrent.futures as cf; ex = cf.ThreadPoolExecutor(6)
    def batch(seed):
        r = np.random.default_rng(seed); c = np.stack([r.integers(0, H, B), r.integers(0, W, B)], 1); a = B//4 if len(hv) else 0
        if a: c[:a] = hv[r.integers(0, len(hv), a)]
        c[a:a+B//4] = rare[r.integers(0, len(rare), B//4)]; c = c+r.integers(-S//3, S//3, c.shape); y0, x0 = np.clip(c[:, 0]-S//2, 0, H-S), np.clip(c[:, 1]-S//2, 0, W-S)
        return tuple(torch.from_numpy(np.stack([a[..., j:j+S, i:i+S] for j, i in zip(y0, x0)])) for a in (X, L, WT))
    from collections import deque; Q = deque(ex.submit(batch, i) for i in range(10))
    for it in range(steps):
        x, y, w = Q.popleft().result(); Q.append(ex.submit(batch, it+10)); x = x.to(dev, non_blocking=True); y = y.to(dev).long(); w = w.to(dev).float()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            v = norm(x, True); r = int(torch.randint(0, 4, (1,))); f = bool(torch.rand(1) < .5); T = lambda t: torch.rot90(t.flip(-1) if f else t, r, (-2, -1)); p = net(T(v).contiguous(memory_format=torch.channels_last))
        y, w = T(y), T(w); m = y != 255; l = TF.cross_entropy(p.float(), y.where(m, torch.zeros_like(y)), weight=cw, reduction="none", label_smoothing=.03); loss = (l*w*m).sum()/((w*m).sum()+1)
        opt.zero_grad(set_to_none=True); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.); opt.step(); sch.step(); acc = acc*.9+.1*float(((p.argmax(1) == y) & m).sum()/(m.sum()+1)) if it % 10 == 0 else acc
        if it > steps//2:
            if ema is None: ema = {k: v.detach().clone() for k, v in net.state_dict().items()}
            else:
                for k, v in net.state_dict().items(): ema[k].lerp_(v.detach(), .005)
        if it % 500 == 0: log(it, "loss %.3f agreement %.3f" % (float(loss.detach()), acc))
    torch.save(ema, O+"/seg.pt"); log("trained"); return X, net.load_state_dict(ema) and net
@torch.no_grad()
def predict(X=None, net=None):
    X = stack() if X is None else X
    if net is None: net = UNet(45+5, len(N)).to(dev); net.load_state_dict(torch.load(O+"/seg.pt"))
    net.eval(); S, M = 768, 96; P = np.zeros((len(N), H, W), np.uint8)
    for j in range(0, H, S-2*M):
        for i in range(0, W, S-2*M):
            y0, x0 = min(j, H-S), min(i, W-S); v = norm(torch.from_numpy(X[None, :, y0:y0+S, x0:x0+S].copy()).to(dev)); q = 0
            with torch.autocast("cuda", dtype=torch.bfloat16):
                for r in (0, 1, 2, 3): t = net(torch.rot90(v, r, (-2, -1)).contiguous(memory_format=torch.channels_last)); q = q+torch.rot90(t.float().softmax(1), -r, (-2, -1))
            q = (q[0]/4*255).round().byte().cpu().numpy(); a, b = (0 if y0 == 0 else M), (0 if x0 == 0 else M); P[:, y0+a:y0+S, x0+b:x0+S] = q[:, a:, b:]
    np.save(O+"/prob.npy", P); c = P.argmax(0).astype(np.uint8); np.save(O+"/seg.npy", c); log("predicted", {n: round(float((c == k).mean())*100, 1) for k, n in enumerate(N)})
if __name__ == "__main__":
    if sys.argv[1] == "train": X, n = train(int(sys.argv[2]) if len(sys.argv) > 2 else 5000); predict(X, None)
    else: predict()
