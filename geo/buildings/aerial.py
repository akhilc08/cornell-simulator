"""Aerial pictures sampled anywhere.  A = Aerial('2012'); rgb = A.at(x, y) (bilinear, n x 3 display values 0..255); A.chip(f, u0, u1, v0, v1, px) is a crop turned into a building's own frame (u right, v up).
Years in CORE: 2007 2012 (0.15 m) 2015 2018 2023 (0.25 m) naip_2015 naip_2019 naip_2021 naip_2022 naip_2024 (0.5 m)."""
import os, numpy as np, rasterio, math
from rasterio.windows import Window
D = os.path.expanduser("~/data/ortho")
class Aerial:
    def __init__(s, year, path=None): s.r = rasterio.open(path or f"{D}/{year}.tif"); s.t = s.r.transform; s.n = min(4, s.r.count)
    def at(s, x, y, bands=3):
        x, y = np.asarray(x, float), np.asarray(y, float); c = (x-s.t.c)/s.t.a-.5; r = (y-s.t.f)/s.t.e-.5; c0, r0 = int(np.floor(c.min()))-1, int(np.floor(r.min()))-1; w, h = int(np.ceil(c.max()))+2-c0, int(np.ceil(r.max()))+2-r0
        a = s.r.read(list(range(1, bands+1)), window=Window(c0, r0, w, h), boundless=True, fill_value=0).astype("f4"); c = c-c0; r = r-r0; i = np.clip(c.astype(int), 0, w-2); j = np.clip(r.astype(int), 0, h-2); p = c-i; q = r-j
        return ((a[:, j, i]*(1-p)+a[:, j, i+1]*p)*(1-q)+(a[:, j+1, i]*(1-p)+a[:, j+1, i+1]*p)*q).transpose(*range(1, x.ndim+1), 0)
    def chip(s, f, u0, u1, v0, v1, px, shift=(0, 0)):
        """image h x w x 3 (rgb) at px pixels per metre"""
        w, h = int((u1-u0)*px), int((v1-v0)*px); U, V = np.meshgrid(u0+(np.arange(w)+.5)/px, v1-(np.arange(h)+.5)/px); C, S = math.cos(f[2]), math.sin(f[2]); return np.clip(s.at(f[0]+C*U-S*V+shift[0], f[1]+S*U+C*V+shift[1]), 0, 255).astype("u1")
