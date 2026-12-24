"""From the votes (evidence.py) to a skeleton: the trunk axis, then the cheapest ways through dark cubes from everywhere in the crown down to the root.
usage: limbs.py <id> x y z0 h r dbh_cm        writes ev/<id>_limbs.npz (P campus metres, par, w = how much crown hangs on a point, s = evidence)"""
import numpy as np, os, sys, cv2, time, json
from numba import njit
from scipy import ndimage as ndi
OUT = os.path.expanduser('~/scratch/quadtrees/ev')

@njit(cache=True, fastmath=True)
def dijkstra(C, src, far):
    """cheapest way from every cube to the source cubes. C = cost per metre. Returns distance and predecessor (flat index)."""
    nz, ny, nx = C.shape; N = nz * ny * nx; D = np.full(N, 1e30, np.float32); P = np.full(N, -1, np.int32); done = np.zeros(N, np.bool_)
    # radix-like buckets of width dw
    dw = .02; nb = int(far / dw) + 2; head = np.full(nb, -1, np.int32); cap = 30_000_000; nxt = np.empty(cap, np.int32); item = np.empty(cap, np.int32); n = 0
    for s in src: D[s] = 0; item[n] = s; nxt[n] = head[0]; head[0] = n; n += 1
    for b in range(nb):
        while head[b] >= 0:
            q = head[b]; head[b] = nxt[q]; v = item[q]
            if done[v]: continue
            done[v] = True; z = v // (ny * nx); y = (v // nx) % ny; x = v % nx; d0 = D[v]; c0 = C[z, y, x]
            for dz in (-1, 0, 1):
                zz = z + dz
                if zz < 0 or zz >= nz: continue
                for dy in (-1, 0, 1):
                    yy = y + dy
                    if yy < 0 or yy >= ny: continue
                    for dx in (-1, 0, 1):
                        xx = x + dx
                        if xx < 0 or xx >= nx or (dx == 0 and dy == 0 and dz == 0): continue
                        u = (zz * ny + yy) * nx + xx
                        if done[u]: continue
                        l = np.sqrt(dx * dx + dy * dy + dz * dz); d = d0 + .5 * (c0 + C[zz, yy, xx]) * l * (1.0 + (.25 if dz < 0 else 0.))
                        if d < D[u] and d < far:
                            D[u] = d; P[u] = v; k = int(d / dw)
                            if n < cap: item[n] = u; nxt[n] = head[k]; head[k] = n; n += 1
    return D, P

@njit(cache=True)
def flow(P, order, w):
    f = w.copy()
    for i in order[::-1]:
        if P[i] >= 0: f[P[i]] += f[i]
    return f

def main():
    t0 = time.time(); name = sys.argv[1]; x, y, z0, h, r, dbh = map(float, sys.argv[2:8]); stem = float(sys.argv[8]) if len(sys.argv) > 8 else 0.; base = float(sys.argv[9]) if len(sys.argv) > 9 else h * .3; z = np.load(f'{OUT}/{name}_vol.npz'); M = z['M'].astype(np.float32) / 255; lo, vs = z['lo'], float(z['vs']); nz, ny, nx = M.shape
    # local contrast: what stands out from its surroundings
    bg = ndi.gaussian_filter(M, .45 / vs); sd = np.sqrt(np.maximum(ndi.gaussian_filter((M - bg) ** 2, .6 / vs), 1e-5)); E = (M - bg) / (sd + .03); Ms = ndi.gaussian_filter(M, .6); W = np.clip((Ms - bg) / .30, 0, 1) * .75 + .25 * np.clip((Ms - .35) / .4, 0, 1)
    # trunk: lidar and photographs agree on it to a hand's breadth. Start at the median of the lidar returns on the lower trunk, follow the darkest disc upwards
    L = np.load(os.path.expanduser('~/scratch/quadtrees/lidar.npz'))['X']; hh = L[:, 2] - z0; d = np.hypot(L[:, 0] - x, L[:, 1] - y); q = L[(d < 1.7) & (hh > .5) & (hh < 3.2)]; guess = np.median(q[:, :2], 0) if len(q) >= 3 else np.array([x, y])
    # the trunk is the straight dark post near there: every foot within 1.6 m and every lean up to 5 degrees is tried
    M2 = z['M2'].astype(np.float32) / 255; lo2 = z['lo2']; mz, my, mx = M2.shape; hz = (np.arange(mz) + .5) * vs - .2; hs = float(np.clip(.24 * h, 1.8, 5.5)); K_ = [k for k in range(mz) if .45 < hz[k] < max(hs, 5.5)]; Rz = lambda q: dbh / 200 * max(1.04 - .035 * q, .6); con = {}
    for k in K_:
        R = Rz(hz[k]); n = int(np.ceil((R + .45) / vs)); yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; rr = np.hypot(yy, xx) * vs; g = np.clip((R - rr) / vs + .5, 0, 1); o_ = np.exp(-((rr - R - .24) / .10) ** 2); sl = M2[max(0, k - 1):k + 2].mean(0); con[k] = ndi.convolve(sl, g / g.sum(), mode='nearest') - ndi.convolve(sl, o_ / o_.sum(), mode='nearest')
    best = (-9,); fx = np.arange(-1.6, 1.61, .1); FX, FY = np.meshgrid(guess[0] + fx, guess[1] + fx); pen = .055 * np.hypot(FX - guess[0], FY - guess[1]) * (2.2 if len(q) >= 3 else 1); low = [k for k in K_ if hz[k] < hs]
    for lx in np.arange(-.08, .081, .02):
        for ly in np.arange(-.08, .081, .02):
            sm = np.zeros(FX.shape)
            for k in low: i = np.clip((FX + lx * hz[k] - lo2[0]) / vs, 0, mx - 1.01); j = np.clip((FY + ly * hz[k] - lo2[1]) / vs, 0, my - 1.01); sm += np.clip(ndi.map_coordinates(con[k], [j - .5, i - .5], order=1, mode='nearest'), -.15, .30)
            sm = sm / len(low) - pen - .35 * np.hypot(lx, ly); u = np.unravel_index(sm.argmax(), sm.shape)
            if sm[u] > best[0]: best = (sm[u], FX[u], FY[u], lx, ly)
    sc_, tx, ty, lx, ly = best; T = np.array([tx, ty]); cc = np.array([ndi.map_coordinates(con[k], [[(ty + ly * hz[k] - lo2[1]) / vs - .5], [(tx + lx * hz[k] - lo2[0]) / vs - .5]], order=1)[0] for k in K_]); cc = np.convolve(np.pad(cc, 4, 'edge'), np.ones(9) / 9, 'valid'); lvl = np.median(cc[[k in low for k in K_]]); hk = hz[K_]; lowest, highest = max(1.7, .09 * h), min(.34 * h, max(base * .9, 2.6), 6.5)
    end_ = np.nonzero((cc < max(lvl * .4, .02)) & (hk > lowest))[0]; sure = lvl > .05; top_h = stem or float(np.clip(hk[end_[0]] if len(end_) and sure else .17 * h, lowest, highest)); zz = np.arange(.3, top_h + vs, vs); axis = np.c_[tx + lx * zz, ty + ly * zz, z0 + zz]; top = len(zz) - 1
    print(name, 'recorded', (x, y), 'lidar', guess.round(2), len(q), 'trunk', T.round(2), 'single stem up to %.1f m' % top_h, 'contrast %.2f' % lvl, 'lean %.1f deg' % np.degrees(np.arctan(np.hypot(lx, ly))))
    # the stem itself costs nothing: everything joins its axis
    C = 1 / (.035 + W ** 2.0); C[:max(1, int(.3 / vs))] = 1e3; gz = np.arange(nz) * vs + lo[2] + vs / 2; IY, IX = np.mgrid[0:ny, 0:nx]; px_ = lo[0] + (IX + .5) * vs; py_ = lo[1] + (IY + .5) * vs; st = []
    for k in range(top + 1):
        kk = int((axis[k, 2] - lo[2]) / vs); R = dbh / 200 * max(.45, 1.0 - .055 * (axis[k, 2] - z0)); dd = np.hypot(px_ - axis[k, 0], py_ - axis[k, 1]); m = dd < R * 1.05; C[kk][m] = np.minimum(C[kk][m], .9 + 1.6 * dd[m] / R); j, i = np.unravel_index(dd.argmin(), dd.shape); C[kk, j, i] = .02; st.append((kk * ny + j) * nx + i)
    src = np.array(st[:1]); C = np.ascontiguousarray(C.astype(np.float32))
    # ends: the lidar returns of this crown (shared with the neighbours by distance over crown radius). Every one is joined to the root.
    dT = np.hypot(L[:, 0] - T[0], L[:, 1] - T[1]); own = (dT < r * 1.15) & (hh > 1.6) & (hh < h * 1.05); c = L[own]; mine = dT[own] / r; TL = json.load(open(os.path.expanduser('~/scratch/quadtrees/list.json'))); other = np.full(len(c), 9.)
    for t in TL:
        if np.hypot(t['x'] - T[0], t['y'] - T[1]) > 1.6 and np.hypot(t['x'] - T[0], t['y'] - T[1]) < r + t['r'] + 2: other = np.minimum(other, np.hypot(c[:, 0] - t['x'], c[:, 1] - t['y']) / max(t['r'], .8) + 3. * np.maximum(c[:, 2] - z0 - t['h'] * 1.05, 0))
    c = c[mine < other * 1.22]; ci = ((c[:, :3] - lo) / vs).astype(int); ok = (ci >= 0).all(1) & (ci[:, 0] < nx) & (ci[:, 1] < ny) & (ci[:, 2] < nz); ci = ci[ok]; c = c[ok]
    e = int(.25 / vs); end = []
    for a, b, k in ci:
        q = W[max(0, k - e):k + e + 1, max(0, b - e):b + e + 1, max(0, a - e):a + e + 1]; q = np.unravel_index(q.argmax(), q.shape); end.append(((max(0, k - e) + q[0]) * ny + max(0, b - e) + q[1]) * nx + max(0, a - e) + q[2])
    end = np.unique(end); near = np.zeros((nz, ny, nx), bool); near.ravel()[end] = True; near = ndi.distance_transform_edt(~near) * vs; lev = gz[:, None, None] - z0; C = np.where((near > 2.2) & (np.hypot(px_ - T[0], py_ - T[1])[None] > r * .55), 1e3, C).astype(np.float32)
    first = True
    for tol, wmin, fat in ((1.0, 1e9, 0), (1.0, 25, .22), (1.0, 8, .16), (1.0, 0, 0)):
        D, P = dijkstra(C, src, 900.); order = np.argsort(D); order = order[D[order] < 1e29].astype(np.int32); w = np.zeros(nz * ny * nx, np.float32); w[end] = 1; F = flow(P, order, w)
        if first: # does one stream still carry most of the crown further up, close to the line of the trunk? Then the stem goes on to there.
            first = False; Fv = F.reshape(nz, ny, nx); tot = max(F.max(), 1); up = top_h; at = None
            for zq in np.arange(top_h, min(.45 * h, 9.), .2):
                k = int((zq + z0 - lo[2]) / vs); j, i = np.unravel_index(Fv[k].argmax(), Fv[k].shape); pq = np.array([lo[0] + (i + .5) * vs, lo[1] + (j + .5) * vs])
                if Fv[k, j, i] < .58 * tot: break
                up, at = zq, pq
            if at is not None and up > top_h + .3 and not stem:
                # a trunk stands under its crown: where the lidar did not hit the lower trunk, the foot is moved under the stream; where it did, the trunk leans
                f0 = np.array([tx, ty]); d_ = (at - f0) / up; l_ = np.hypot(*d_); firm = len(q) >= 4
                if l_ > .05 and not firm: f0 = at - d_ / l_ * .05 * up; d_ = (at - f0) / up
                if np.hypot(*d_) < (.20 if firm else .14) and np.hypot(*(f0 - [tx, ty])) < 1.7: zz = np.arange(.3, up + vs, vs); axis = np.c_[f0[0] + d_[0] * zz, f0[1] + d_[1] * zz, z0 + zz]; T = f0; top = len(zz) - 1; print('stem goes on to %.1f m, foot' % up, T.round(2), 'moved %.2f' % np.hypot(*(f0 - [tx, ty])), 'lean %.1f deg' % np.degrees(np.arctan(np.hypot(*d_))))
            C[C == .02] = .9
            for k in range(top + 1):
                kk = int((axis[k, 2] - lo[2]) / vs); R = dbh / 200 * max(.45, 1.0 - .055 * (axis[k, 2] - z0)); dd = np.hypot(px_ - axis[k, 0], py_ - axis[k, 1]); m = dd < R * 1.05; C[kk][m] = np.minimum(C[kk][m], .9 + 1.6 * dd[m] / R); j, i = np.unravel_index(dd.argmin(), dd.shape); C[kk, j, i] = .02
                if k == 0: src = np.array([(kk * ny + j) * nx + i])
        if fat: m = ndi.distance_transform_edt(F.reshape(nz, ny, nx) < wmin) * vs; core = F.reshape(nz, ny, nx) >= wmin; C = np.where(core, .05, np.where(m < fat, np.minimum(C, .25 + 1.2 * m / fat), C)).astype(np.float32)
    print('dijkstra %.0f s' % (time.time() - t0), 'returns', len(c), flush=True)
    on = np.nonzero(F > 0)[0]; idx = np.full(nz * ny * nx, -1, np.int64); on = on[np.argsort(D[on])]; idx[on] = np.arange(len(on)); par = np.where(P[on] >= 0, idx[np.maximum(P[on], 0)], -1); pos = np.c_[on % nx, (on // nx) % ny, on // (nx * ny)] * vs + lo + vs / 2
    np.savez_compressed(f'{OUT}/{name}_limbs.npz', P=pos, par=par, w=F[on], s=W.ravel()[on], T=(guess if len(q) >= 4 and np.hypot(*(guess - T)) < 1.2 else T), axis=axis[:top + 1], pts=c[:, :3], z0=z0, h=h, r=r, dbh=dbh, base=base); print('skeleton points', len(on), 'ends', len(end), '%.0f s' % (time.time() - t0))
    m = [np.clip(W.max(k), 0, 1) for k in (1, 2, 0)]; g = [(255 * a[::-1] ** .8).astype(np.uint8) for a in m]; f = 3; g = [cv2.resize(a, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC) for a in g]; H_ = max(a.shape[0] for a in g); cv2.imwrite(f'{OUT}/{name}_W.jpg', np.hstack([np.pad(a, ((H_ - a.shape[0], 0), (0, 4))) for a in g]))
if __name__ == '__main__': main()
