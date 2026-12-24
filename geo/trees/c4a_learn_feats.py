"""Feature vector of one crown, shared by training and prediction. NAMES lines up with feats()."""
import numpy as np
NAMES = ["h", "r", "r/h", "base/h", "elong", "taper", "pen", "gfr", "q25", "q50", "q75", "inten", "dens", "ndvi23", "ndvi23hi", "ev23", "fill"]
for k, n in (("s23", 3), ("cir", 3), ("201909", 4), ("202110", 4), ("202210", 4), ("202410", 4)):
    NAMES += [f"{k}:{a}" for a in ("lum", "r", "g", "rg", "lo/hi", "sd", "rg_lo")]+([f"{k}:ndvi", f"{k}:nir"] if n == 4 else [])
NAMES += ["snow_ndvi", "snow_vis", "bare_ndvi", "bare_vis", "summer_ndvi", "summer_vis"]
for k in ("202210", "202410"): NAMES += [f"{k}:logRG", f"{k}:logBG", f"{k}:Y", f"{k}:N", f"{k}:p20", f"{k}:p80"]
NAMES += ["dRG_oct_sep", "dY_oct_sep"]
def feats(r):
    v = [r["h"], r["r"], r["r"]/max(r["h"], 1), r["base"]/max(r["h"], 1), r["elong"], r["taper"], r["pen"], r["gfr"], r["q25"], r["q50"], r["q75"], r["inten"], r["n"]/max(r["a"], 1), r["ndvi"], r["ndvi_hi"], r["evf"], r["fill"]]
    rg = {}
    for k, n in (("s23", 3), ("cir", 3), ("201909", 4), ("202110", 4), ("202210", 4), ("202410", 4)):
        c = r.get("c_"+k)
        if c is None: v += [np.nan]*(9 if n == 4 else 7); continue
        hi, lo = np.array(c[:n]), np.array(c[n:2*n]); l = hi[:3].sum()+1; rg[k] = ((hi[0]-hi[1])/(hi[0]+hi[1]+1), l/3)
        v += [l/3, hi[0]/l, hi[1]/l, rg[k][0], lo[:3].sum()/l, c[2*n], (lo[0]-lo[1])/(lo[0]+lo[1]+1)]
        if n == 4: v += [(hi[3]-hi[0])/(hi[3]+hi[0]+1), hi[3]]
    v += list(r.get("s2") or [np.nan]*6)
    for k in ("202210", "202410"):
        f = r.get("f_"+k)
        if f is None: v += [np.nan]*6; continue
        v += [np.log(f[0]/f[1]), np.log(f[2]/f[1]), .3*f[0]+.6*f[1]+.1*f[2], f[3], f[4], f[5]]
    v += [rg["202210"][0]-rg["201909"][0], rg["202210"][1]-rg["201909"][1]] if "202210" in rg and "201909" in rg else [np.nan]*2
    return v
