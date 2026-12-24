"""Download the state orthoimage tiles over CORE (JPEG2000, NY State Plane Central, US feet) for each flight year.
  2023, 2018, 2015: 12 inch 4-band.  2012: 6 inch 4-band.  2007: 6 inch colour.   ->  ~/data/ortho/src/<year>/*.jp2"""
import json, os, sys, zipfile, io, urllib.request, concurrent.futures as cf
D = os.path.expanduser("~/data/ortho"); I = json.load(open(D + "/index.json"))
Y = {"2023": "ind23c_one_ft_4bd", "2018": "ind18c_one_ft_4bd", "2015": "ind15c_one_ft_4bd", "2012": "ind12c_half_ft_4bd", "2007": "ind07c_half_ft_color"}
def job(a):
    y, u = a; o = f"{D}/src/{y}"; os.makedirs(o, exist_ok=True); n = os.path.basename(u)[:-4]
    if any(f.startswith(n) and f.endswith(".jp2") for f in os.listdir(o)): return n, "cached"
    for k in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u, timeout=180).read()))
            for m in z.namelist():
                b = os.path.basename(m)
                if b and not m.endswith("/"): open(f"{o}/{b}", "wb").write(z.read(m))
            return n, z.namelist()
        except Exception as e: err = str(e)
    return n, "ERR " + err
with cf.ThreadPoolExecutor(10) as ex:
    for r in ex.map(job, [(y, a["DIRECT_DL"]) for y, l in Y.items() for a in I[l]]): print(*r, flush=True)
print("ORTHO_FETCH_DONE")
