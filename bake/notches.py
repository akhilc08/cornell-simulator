"""Repairs dark pockets in the baked sky map: places where the lidar scan missed a strip of a building (behind a downpipe, a tree, a dark pane), so that the traced
world has a slot in the wall. The slot is nearly closed, sees almost no sky, and its darkness is what the wall beside it reads.
    python notches.py [--dry]        works on sky0.npy and sky1.npy in $FA_BAKE (default ~/scratch/light/bake), then: python pack.py sky json
Only cells near the buildings of the Arts Quad are touched, and they only get brighter. A wall takes its light at most two cells further out than
before, so that nothing reaches across a narrow court. A free cell in a slot at most `gap` metres wide counts as wall; then every wall cell takes again, for each
face, the value of the first free cell in front of it, as bake.py fill() does. Keeps the first raw files as *.before.npy, and always starts from them, so it can run twice."""
import os, sys, json, numpy as np
from scipy import ndimage as ndi
BK = os.path.expanduser(os.environ.get("FA_BAKE", "~/scratch/light/bake")); SKY = [(-352, -544, 1., 7), (-480, -1024, 2., 4)]          # x0, z0, cell, width of the closing in cells
QUAD = {"Goldwin Smith": (131.3, 166.0, 34, 66), "Morrill": (-22.1, 117.5, 18, 30), "White": (-28.1, 297.2, 18, 30), "Olin": (63.4, 30.0, 52, 36), "McGraw Hall": (-28.2, 207.4, 24, 40), "Lincoln": (126.8, 287.6, 40, 40), "Stimson": (139.4, 22.6, 34, 28),
        "McGraw Tower": (.7, -.7, 9, 9), "Uris": (-21.0, 17.3, 42, 36), "Tjaden": (-27.2, 369.3, 26, 22), "Sibley": (79.8, 371.5, 76, 24)}                                                           # middle and half size, x and y
STEP = [(2, 1), (2, -1), (0, 1), (1, 1), (1, -1)]                                                                                         # face px nx py pz nz: axis of [layer, z, x], direction


def fill(v, ok, ax, sg, far=24):
    v, ok = v.copy(), ok.copy(); n = v.shape[ax]; at = np.where(ok, 0, 99)      # at: how many cells away the value came from
    for i in range(far):
        a = [slice(None)]*3; b = [slice(None)]*3; a[ax], b[ax] = (slice(1, None), slice(0, n-1)) if sg > 0 else (slice(0, n-1), slice(1, None)); o2 = np.zeros_like(ok); o2[tuple(b)] = ok[tuple(a)]; take = ~ok & o2
        if not take.any(): break
        w = np.zeros_like(v); w[tuple(b)] = v[tuple(a)]; v[take] = w[take]; ok |= take; at[take] = i+1
    return v, at


def outer(free, slot):
    """Slots that open to the outside. Light wells, gaps between dormers and the court of Goldwin Smith are real and stay."""
    out = np.zeros_like(slot)
    for l in range(len(free)):
        lab, _ = ndi.label(free[l] & ~slot[l]); rim = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); air = np.isin(lab, rim[rim > 0]); q, m = ndi.label(slot[l], np.ones((3, 3)))
        for i in np.unique(q[ndi.binary_dilation(air) & (q > 0)]): out[l] |= q == i
        for i in np.unique(q[ndi.binary_dilation(air, iterations=2) & (q > 0)]):          # a single hole right behind the wall's face
            if (q == i).sum() <= 4: out[l] |= q == i
    return out


if __name__ == "__main__":
    for n, (x0, z0, cs, k) in enumerate(SKY):
        f = f"{BK}/sky{n}.npy"; keep = f"{BK}/sky{n}.before.npy"
        if not os.path.exists(keep): os.rename(f, keep) if "--dry" not in sys.argv else None
        s = np.load(keep if os.path.exists(keep) else f).astype(np.float32); ok = np.load(f"{BK}/sky{n}_ok.npy"); out = s.copy(); seen = np.zeros(s.shape[:3], bool)
        for name, (cx, cy, hx, hy) in QUAD.items():
            p = 4; i0, i1, j0, j1 = [int(round(q)) for q in ((cx-hx-x0)/cs-p, (cx+hx-x0)/cs+p, (-cy-hy-z0)/cs-p, (-cy+hy-z0)/cs+p)]; i0, j0 = max(i0, 0), max(j0, 0); B = np.s_[:, j0:j1, i0:i1]; o = ok[B]; pad = k
            wall = ~o; shut = np.stack([ndi.binary_closing(np.pad(w, pad), np.ones((k, k)))[pad:-pad, pad:-pad] for w in wall]) & o; shut = outer(o, shut); good = o & ~shut; new = s[B].copy()
            for c, (ax, sg) in enumerate(STEP):
                for q in (c, c+5):
                    v, at = fill(s[B][..., q], good, ax, sg); m = ~good & (at < 99) & (at - fill(s[B][..., q], o, ax, sg)[1] <= 2); new[..., q][m] = v[m]
            rim = ndi.binary_dilation(good, np.ones((3, 3, 3))) & ~good; d = np.abs(new-s[B]).max(-1); hit = d > .02; new = np.where(hit[..., None], np.maximum(new, s[B]), s[B]); out[B] = np.where((hit & ~seen[B])[..., None], new, out[B]); seen[B] |= hit
            big = (new-s[B])[..., [5, 6, 8, 9]].max(-1)*rim; l, z, x = np.unravel_index(big.argmax(), big.shape)
            print(f"level {n} {name:14s} slot cells {int(shut.sum()):5d} of {int(o.sum())}   wall cells brighter by .1: {int((big > .1).sum()):4d}, by .3: {int((big > .3).sum()):4d}   darker by .1: {int((((new-s[B])[..., [5, 6, 8, 9]].min(-1)*rim) < -.1).sum()):4d}   most +{big.max():.2f} at x {x0+(i0+x+.5)*cs:.0f}, y {-(z0+(j0+z+.5)*cs):.0f}, layer {l}")
        print(f"level {n}: changed {int((np.abs(out-s).max(-1) > 0).sum())} of {ok.size} cells")
        if "--dry" not in sys.argv: np.save(f, out.astype(np.float16))
