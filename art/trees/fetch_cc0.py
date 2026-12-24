"""CC0 bark and leaf scans from ambientCG and Poly Haven (2K). Unpacks to ~/scratch/trees/cc0/<asset>/<map>.<ext>."""
import io, json, os, re, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.expanduser('~/scratch/trees/cc0'); os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'asset-fetch/1.0'}
ACG = ['Bark001', 'Bark002', 'Bark003', 'Bark004', 'Bark006', 'Bark007', 'Bark009', 'Bark010', 'Bark011', 'Bark012', 'Bark013', 'Bark014',
       'LeafSet001', 'LeafSet002', 'LeafSet003', 'LeafSet004', 'LeafSet006', 'LeafSet007', 'LeafSet008', 'LeafSet010', 'LeafSet011', 'LeafSet014',
       'LeafSet015', 'LeafSet019', 'LeafSet021', 'LeafSet022', 'LeafSet023', 'LeafSet024', 'LeafSet027', 'LeafSet028', 'LeafSet030']
PH = ['jolcham_oak_bark_01', 'bark_willow_02', 'bark_brown_02', 'trident_maple_bark', 'sakura_bark', 'chinese_hackberry_bark', 'japanese_zelkova_bark',
      'pine_bark', 'knotted_pine_bark', 'chinese_cedar_bark', 'japanese_sycamore', 'bark_platanus', 'metasequoia_bark', 'tree_bark_03']
def get(u):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180) as r: return r.read()
        except Exception as e: err = e; time.sleep(2 + 3 * k)
    print('fail', u, err, flush=True)
def acg(a):
    d = f'{OUT}/{a}'
    if os.path.isdir(d) and len(os.listdir(d)) >= 3: return
    b = get(f'https://ambientcg.com/get?file={a}_2K-JPG.zip')
    if not b: return
    os.makedirs(d, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for n in z.namelist():
            m = re.search(r'_2K-JPG_([A-Za-z]+)\.(jpg|png)$', os.path.basename(n))
            if m: open(f'{d}/{m[1].lower()}.{m[2]}', 'wb').write(z.read(n))
    print(a, sorted(os.listdir(d)), flush=True)
def ph(a):
    d = f'{OUT}/{a}'
    if os.path.isdir(d) and len(os.listdir(d)) >= 4: return
    j = json.loads(get(f'https://api.polyhaven.com/files/{a}')); os.makedirs(d, exist_ok=True)
    for k, n in (('Diffuse', 'color'), ('nor_gl', 'normalgl'), ('Displacement', 'displacement'), ('Rough', 'roughness'), ('AO', 'ambientocclusion')):
        if k not in j: continue
        f = j[k]['2k']; e = 'png' if (k == 'Displacement' and 'png' in f) else ('jpg' if 'jpg' in f else 'png')
        b = get(f[e]['url'])
        if b: open(f'{d}/{n}.{e}', 'wb').write(b)
    print(a, sorted(os.listdir(d)), flush=True)
with ThreadPoolExecutor(6) as ex:
    list(ex.map(acg, ACG)); list(ex.map(ph, PH))
print('done')
