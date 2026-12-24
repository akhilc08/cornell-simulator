"""The colour of one tree's leaves in late October, from the aerial of 21 October 2022 (18 October 2024 where that one is better).
A crown seen from above is leaves plus grey: gloss, bark, gaps. The grey is taken off (leaves of any autumn colour reflect little blue), then the
brightness is raised from sunlit crown to single leaf. python october.py prints the table per species and writes out/october.json"""
import json, pickle, glob, numpy as np
from cfg import *
LEAF = 2.2                                        # single leaf over sunlit crown: gaps, leaf angle and shade inside the crown take the rest
def leaf_colour(q):
    """-> leaf albedo (r, g, b), trust 0..1, share of leaves still on the tree 0..1"""
    best = (np.zeros(3), 0., .8)
    for key, w in (("f_202210", 1.), ("f_202410", .8)):
        f = q.get(key)
        if f is None: continue
        d, hi = np.array(f[:3]), np.array(f[9:12]); t = float(np.clip((f[7]-5)/22, .15, 1)*np.clip((f[6]-.3)/.4, 0, 1)*np.clip((f[8]-.35)/.4, 0, 1))
        top = d[:2].max(); rg = d[0]/max(d[1], 1e-3); rho = .10+.16*np.clip((1.08-rg)/.4, 0, 1); g = np.clip((d[2]-rho*top)/(1-rho), 0, .55*d.min()); c = d-g
        leafy = float(np.clip((.66-d[2]/top)/.26, 0, 1)*np.clip((f[3]-.07)/.12, 0, 1)); c = c/c.max()*min(hi.max()*LEAF, .6)
        if t*w > best[1]+.12: best = (c, t*w, leafy)
    return best
if __name__ == "__main__":
    from species import key
    R = [r for f in sorted(glob.glob(f"{OUT}/crown/*.pkl")) for r in pickle.load(open(f, "rb")) if not r.get("unseen")]; G = {}
    for r in R:
        if r["inv"] and r["h"] > 5 and r["r"] > 1.8:
            c, t, l = leaf_colour(r)
            if t > .5: G.setdefault(key(r["inv"]["bot"], r["inv"]["com"])[1], []).append([*c, l])
    o = {}
    for k, v in sorted(G.items(), key=lambda a: -len(a[1])):
        v = np.array(v); rg = v[:, 0]/v[:, 1]; s = np.argsort(rg); pick = lambda p: v[s[int(p*(len(s)-1))], :3].round(3).tolist(); band = lambda a, b: np.median(v[s[int(a*len(s)):max(int(b*len(s)), int(a*len(s))+1)], :3], 0).round(3).tolist()
        o[k] = dict(n=len(v), median=np.median(v[:, :3], 0).round(3).tolist(), greenest=band(0, .2), middle=band(.4, .6), most_turned=band(.8, 1), leaves_left=[round(float(q), 2) for q in np.percentile(v[:, 3], [10, 50, 90])]); print("%-14s n %4d greenest %s middle %s most turned %s  R/G %.2f  leaves left %s" % (k, len(v), o[k]["greenest"], o[k]["middle"], o[k]["most_turned"], np.median(rg), o[k]["leaves_left"]))
    json.dump(o, open(f"{OUT}/october.json", "w"), indent=1)
