"""Aerial picture in a place's own axes: straight edges come out straight, so they can be read off to a pixel. Runs on a forge.
  lib_b_rect.py <out.jpg> ox oy turn u0 v0 u1 v1 [--px 24] [--years 2012,2018,2023] [--grid 1]     u to the right (east turned by `turn` degrees anticlockwise), v up. Panels side by side."""
import sys, os, argparse, math, numpy as np, rasterio, cv2
H = os.path.expanduser('~'); p = argparse.ArgumentParser(); p.add_argument('out'); [p.add_argument(k, type=float) for k in ('ox', 'oy', 'turn', 'u0', 'v0', 'u1', 'v1')]; p.add_argument('--px', type=float, default=24); p.add_argument('--years', default='2012,2018,2023'); p.add_argument('--grid', type=float, default=1); p.add_argument('--sharp', type=float, default=.6); p.add_argument('--gain', type=float, default=1); p.add_argument('--stack', action='store_true'); a = p.parse_args()
c, s = math.cos(math.radians(a.turn)), math.sin(math.radians(a.turn)); W, Hh = int((a.u1 - a.u0) * a.px), int((a.v1 - a.v0) * a.px); u, v = np.meshgrid(a.u0 + (np.arange(W) + .5) / a.px, a.v1 - (np.arange(Hh) + .5) / a.px); x, y = a.ox + u * c - v * s, a.oy + u * s + v * c; out = []
for yr in a.years.split(','):
    with rasterio.open(f'{H}/data/ortho/{yr}.tif') as d:
        t = ~d.transform; i, j = t * (x, y); i0, j0 = int(i.min()) - 3, int(j.min()) - 3; w = rasterio.windows.Window(i0, j0, int(i.max()) - i0 + 4, int(j.max()) - j0 + 4); A = d.read([1, 2, 3], window=w, boundless=True, fill_value=0).transpose(1, 2, 0)[..., ::-1].astype('f4')
    im = cv2.remap(np.ascontiguousarray(A), (i - i0 - .5).astype('f4'), (j - j0 - .5).astype('f4'), cv2.INTER_CUBIC) * a.gain; im = im + a.sharp * (im - cv2.GaussianBlur(im, (0, 0), a.px * .15)); im = np.clip(im, 0, 255).astype('u1').copy()
    for g in np.arange(math.ceil(a.u0 / a.grid) * a.grid, a.u1, a.grid): k = min(W - 1, int((g - a.u0) * a.px)); im[:, k] = im[:, k] * .7 + 76; [cv2.putText(im, f'{g:g}', (k + 2, 11), 0, .36, q, w_, cv2.LINE_AA) for q, w_ in (((0, 0, 0), 3), ((0, 255, 255), 1))]
    for g in np.arange(math.ceil(a.v0 / a.grid) * a.grid, a.v1, a.grid): k = min(Hh - 1, int((a.v1 - g) * a.px)); im[k] = im[k] * .7 + 76; [cv2.putText(im, f'{g:g}', (2, k - 2), 0, .36, q, w_, cv2.LINE_AA) for q, w_ in (((0, 0, 0), 3), ((0, 255, 255), 1))]
    cv2.putText(im, yr, (W - 60, Hh - 8), 0, .6, (0, 0, 0), 4); cv2.putText(im, yr, (W - 60, Hh - 8), 0, .6, (255, 255, 255), 1); out += [im, np.full((Hh, 6, 3) if not a.stack else (6, W, 3), 255, 'u1')]
r = (np.vstack if a.stack else np.hstack)(out[:-1]); cv2.imwrite(a.out, r, [1, 91]); print(a.out, r.shape)
