"""The stone library: real quarry-faced blocks in CC0 photogrammetry scans (Poly Haven), with their true relief in metres.
Walls are laid from them: every stone of a layout borrows the face of a real block of about its own shape, see borrow().
stones.py [out.jpg]   draws the outlines over the relit scans, to check them.
Outlines were read off by eye, in pixels of the 1200 px picture that this script draws (y down); a stone may run over the edge, the scans repeat."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
BOX = {
 'stone_brick_wall_001': [(380,12,583,66),(598,10,802,53),(834,16,1032,71),(154,14,241,123),(258,14,359,124),(67,143,359,238),(385,89,440,231),(463,93,654,226),(679,91,947,301),(964,95,1164,240),(966,259,1102,296),(-75,264,167,392),(263,258,539,400),(567,313,807,402),(835,315,1099,400),(193,263,238,489),(91,419,183,486),(258,427,408,491),(258,504,408,634),(433,429,903,642),(926,429,1280,517),(928,543,1084,634),(1115,546,1366,799),(188,665,540,792),(557,663,779,876),(813,665,1088,802),(805,825,988,876),(1003,827,1251,939),(70,829,306,939),(329,813,456,1032),(475,897,885,1032),(906,965,1141,1186),(-39,967,301,1071),(321,1059,659,1185),(677,1053,879,1188),(-35,1107,191,1186),(215,1107,301,1186)],
 'sandstone_blocks_05': [(33,19,273,190),(281,21,489,192),(499,19,767,194),(778,19,1017,194),(1027,19,1225,196),(-22,201,354,378),(361,205,895,378),(927,205,1165,380),(-91,393,160,564),(169,395,377,556),(385,393,594,554),(603,395,803,558),(811,393,1102,564),(-111,577,151,750),(158,577,419,750),(427,577,515,748),(523,577,748,746),(754,575,1082,746),(21,763,229,888),(243,761,485,886),(495,759,687,890),(695,761,879,888),(889,759,1211,888),(-221,899,141,1026),(150,899,410,1024),(417,897,496,1020),(504,901,970,1028),(-117,1041,203,1204),(212,1041,599,1206),(608,1043,868,1208),(877,1041,1074,1206)]}
PIC = 1200; _S = {}; TONE = {'stone_brick_wall_001': .5, 'sandstone_blocks_05': 1.}     # the first wall is speckled with lichen, take less of its colour
def relief_scale(h, nor, W):
    """metres per unit of the displacement map, from the slopes in the normal map of the same scan"""
    gx, gy = slopes(blur(h, .004, W), W); nx, ny = -nor[0] / nor[2].clamp(min=.2), -nor[1] / nor[2].clamp(min=.2); nx, ny = blur(nx, .004, W), blur(ny, .004, W); return float((gx * nx + gy * ny).sum() / (gx * gx + gy * gy).sum())
def load(n):
    """-> width, height field in metres, linear colour, boxes (x0, y0, w, h) in metres with y up, and for each box the plane through its edges"""
    if n not in _S:
        W = scan_size(n); h = scan(n, W, 'hgt'); h = h * relief_scale(h, scan(n, W, 'nor'), W); c = scan(n, W, 'col'); B = np.array([(a, PIC - d, e - a, d - b) for a, b, e, d in BOX[n]], np.float32) * W / PIC; P = []; M = []; fine = h - blur(h, .006, W)
        for x0, y0, w, hh in B:
            u = torch.linspace(.03, .97, 96, device=dev); v = torch.linspace(.04, .96, 48, device=dev); g = lambda a, b: (((y0 + b * hh) / W * N).long() % N, ((x0 + a * w) / W * N).long() % N); e = torch.cat([torch.stack([u, torch.full_like(u, q)], 1) for q in (.02, .98)] + [torch.stack([torch.full_like(v, q), v], 1) for q in (.015, .985)]); z = h[g(e[:, 0], e[:, 1])]; A = torch.stack([e[:, 0] - .5, e[:, 1] - .5, torch.ones(len(e), device=dev)], 1)
            k = torch.ones_like(z)
            for _ in range(4): p = torch.linalg.lstsq(A * k[:, None], (z * k)[:, None]).solution[:, 0]; r = z - A @ p; k = 1 / (1 + (r / .006) ** 2)
            P.append(p); U, V = torch.meshgrid(torch.linspace(.02, .98, 128, device=dev), torch.linspace(.03, .97, 64, device=dev), indexing='xy'); q = g(U, V); M.append(torch.cat([c[:, q[0], q[1]].mean((1, 2)), fine[q].abs().mean()[None] * 1000, torch.quantile(h[q] - (p[0] * (U - .5) + p[1] * (V - .5) + p[2]), torch.tensor([.5, .95], device=dev))]))
        _S[n] = W, h, c, B, torch.stack(P), torch.stack(M)
    return _S[n]
def borrow(U, seed, use=None, amp=1., calm=0., squash=1.7, tone=.8, chroma=.6, keep=.35):
    """for every stone of the layout U the face of a real block (a stone on a tile edge depends on its key only, so that variants meet): the nearest in shape and size among a few good ones, mirrored at random.
    amp: relief factor. calm: above 0 prefers smooth blocks with a few clean scars, below 0 rugged ones. squash: how much a block may be stretched one way. -> height above the edge plane in metres, colour factor (3, N, N) around 1"""
    use = use or list(BOX); L = [(n, i, *load(n)[3][i][2:], float(load(n)[5][i][3])) for n in use for i in range(len(BOX[n]))]; mid = float(np.median([l[4] for l in L])); T = np.zeros((U.n, 8), np.float32); last = []
    for i in range(U.n):
        g = U.rng(i, 5); x0, x1, y0, y1 = U.rect[i]; w, h = x1 - x0, y1 - y0; c = []
        for k, (n, j, lw, lh, rug) in enumerate(L):
            sx, sy = np.log(w / lw), np.log(h / lh); c.append((abs(sx - sy) / math.log(squash) * 1.3 + .55 * abs(sx + sy) / 2 + g.exponential(.35) + (1.5 if U.keys[i][0] != 'e' and k in last[-6:] else 0) + calm * (rug / mid - 1), k))
        k = min(c)[1]; last.append(k); n, j, lw, lh, rug = L[k]; T[i] = (use.index(n), j, g.random() < .5, g.random() < keep, amp * math.exp(g.normal(0, .16)) * min(1.25, max(.55, math.sqrt(w * h / (lw * lh)))), 0, 0, 0)
    t = torch.from_numpy(T).to(dev)[U.id]; u, v = (U.dl / U.w).clamp(0, 1), (U.db / U.h).clamp(0, 1); u = torch.where(t[..., 2] > .5, 1 - u, u); v = torch.where(t[..., 3] > .5, 1 - v, v); H = full(0); D = torch.ones(3, N, N, device=dev)
    for q, n in enumerate(use):
        W, h, c, B, P, M = load(n); m = t[..., 0] == q; j = t[..., 1].long().clamp(max=len(B) - 1); b = torch.from_numpy(B).to(dev)[j]; X = (b[..., 0] + u * b[..., 2]) / W * N - .5; Y = (b[..., 1] + v * b[..., 3]) / W * N - .5; xi, yi = X.floor(), Y.floor(); fx, fy = X - xi, Y - yi; xi, yi = xi.long(), yi.long(); s = 0; k = 0
        for dy, wy in ((0, 1 - fy), (1, fy)):
            for dx, wx in ((0, 1 - fx), (1, fx)): a = ((yi + dy) % N, (xi + dx) % N); s = s + h[a] * wx * wy; k = k + c[:, a[0], a[1]] * wx * wy
        p = P[j]; z = (s - (p[..., 0] * (u - .5) + p[..., 1] * (v - .5) + p[..., 2])) * t[..., 4]; H = torch.where(m, z, H); f = (k / M[j][..., :3].permute(2, 0, 1)).clamp(.05, 4); l = lum(f); D = torch.where(m[None], (l * (1 + chroma * TONE.get(n, 1.) * (f / l.clamp(min=.02) - 1))).clamp(min=.05) ** (tone * TONE.get(n, 1.)), D)
    return H, D
def inside(n, margin=.06, count=400, seed=1, use=None):
    """random points on the blocks of a scan, at least margin metres from any joint"""
    B = load(n)[3]; B = B[use] if use is not None else B; r = np.random.default_rng(seed); B = B[(B[:, 2] > 2.4 * margin) & (B[:, 3] > 2.4 * margin)]; k = r.choice(len(B), count, p=(B[:, 2] * B[:, 3]) / (B[:, 2] * B[:, 3]).sum()); b = B[k]; return b[:, :2] + margin + r.random((count, 2)) * (b[:, 2:] - 2 * margin)
def level(n):
    """the height field with every block brought to its own edge plane, so that patches from different blocks meet at one level"""
    W, h, c, B, P, M = load(n); H = torch.zeros_like(h); x, y = grid(); done = torch.zeros_like(h)
    for k, (x0, y0, w, hh) in enumerate(B):
        for ox in (0, -W, W):
            for oy in (0, -W, W):
                u, v = (x * W - x0 - ox) / w, (y * W - y0 - oy) / hh; m = (u > 0) & (u < 1) & (v > 0) & (v < 1)
                if m.any(): H = torch.where(m, h - (P[k][0] * (u - .5) + P[k][1] * (v - .5) + P[k][2]), H)
    return H
if __name__ == '__main__':
    ims = []
    for n in BOX:
        W, h, c, B, P, M = load(n); gx, gy = slopes(h, W); z = 1 / (1 + gx * gx + gy * gy).sqrt(); im = relight(srgb(c * .4 / c.mean()), torch.stack([-gx * z, -gy * z]) * .5 + .5, torch.stack([full(1), full(1), norm01(h, .001, .999)]), W, .04); im = (cv2.resize(im, (PIC, PIC), interpolation=cv2.INTER_AREA) * 255).clip(0, 255).astype(np.uint8).copy()
        for k, (a, b, d, e) in enumerate(BOX[n]):
            for ox in (0, PIC, -PIC):
                for oy in (0, -PIC): cv2.rectangle(im, (a + ox, b + oy), (d + ox, e + oy), (255, 40, 40), 1); cv2.putText(im, '%d r%.0f' % (k, float(M[k][3]) * 100), (a + ox + 4, e + oy - 5), cv2.FONT_HERSHEY_SIMPLEX, .42, (40, 40, 255), 1, cv2.LINE_AA)
        ims.append(im)
    cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else 'stones.jpg', np.concatenate(ims, 1)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
