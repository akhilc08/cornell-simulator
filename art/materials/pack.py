"""Maps to KTX2 texture arrays.   pack.py [--only color,normal,orh] [--sizes 256,1024]
Reads ~/scratch/textures/maps/*.npz, writes web/public/gen/tex/{color,normal,orh}-<size>.ktx2 and arrays.json. Row 0 of every image is v = 0, as in glTF.
Colour and orh are ETC1S (small), normals UASTC (clean) with the height in blue; orh carries occlusion and roughness. Layers follow the order of materials.json, variants in a row."""
import sys, os, json, subprocess, time, shutil
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.expanduser('~/scratch/textures/maps'); GEN = os.path.abspath(f'{HERE}/../../web/public/gen/tex'); KTX = os.path.expanduser('~/opt/ktx/bin/ktx'); TMP = f'/dev/shm/textures-{os.getpid()}'
ENC = {'color': 'R8G8B8A8_SRGB --assign-tf srgb --encode basis-lz --clevel 2 --qlevel 255', 'normal': 'R8G8B8_UNORM --assign-tf linear --encode uastc --uastc-quality 1 --zstd 12', 'orh': 'R8G8B8_UNORM --assign-tf linear --encode basis-lz --clevel 2 --qlevel 255'}
def layers(M):
    out = []; mats = {}
    for m in M:
        t = 0
        while os.path.exists(f"{D}/{m['name']}.{t}.npz"): out.append((m['name'], t)); t += 1
        if t: mats[m['name']] = dict(layer=len(out) - t, variants=t)
    return out, mats
def main():
    a = sys.argv[1:]; only = a[a.index('--only') + 1].split(',') if '--only' in a else list(ENC); sizes = [int(v) for v in a[a.index('--sizes') + 1].split(',')] if '--sizes' in a else [256, 1024]
    M = json.load(open(f'{HERE}/../materials.json'))['materials']; L, mats = layers(M); os.makedirs(GEN, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    try:
        def write(i):
            n, t = L[i]; z = np.load(f'{D}/{n}.{t}.npz'); top = z['c0'].shape[-1]
            for k in range(20):
                if f'c{k}' not in z: break
                s = top >> k; c, nn, o = z[f'c{k}'], z[f'n{k}'], z[f'o{k}']
                for q, v in (('color', c[[2, 1, 0, 3]]), ('normal', np.stack([o[2], nn[1], nn[0]])), ('orh', np.stack([o[0], o[1], o[0]]))):
                    if q in only: cv2.imwrite(f'{TMP}/{q}-{s}-{i}.png', v.transpose(1, 2, 0), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        with ThreadPoolExecutor(12) as ex: list(ex.map(write, range(len(L))))
        for q in only:
            for s in sizes:
                t0 = time.time(); lv = s.bit_length(); files = [f'{TMP}/{q}-{s >> k}-{i}.png' for k in range(lv) for i in range(len(L))]; out = f'{TMP}/{q}-{s}.ktx2'
                r = subprocess.run([KTX, 'create', '--format', *ENC[q].split(), '--layers', str(len(L)), '--levels', str(lv), '--threads', '12', *files, out], capture_output=True, text=True)
                if r.returncode: sys.exit(r.stdout + r.stderr)
                shutil.move(out, f'{GEN}/{q}-{s}.ktx2.new'); os.replace(f'{GEN}/{q}-{s}.ktx2.new', f'{GEN}/{q}-{s}.ktx2'); print(f'{q}-{s}  {len(L)} layers  {os.path.getsize(f"{GEN}/{q}-{s}.ktx2") / 1e6:.1f} MB  {time.time() - t0:.0f} s', flush=True)
    finally: shutil.rmtree(TMP, ignore_errors=True)
    index(L, mats)
def index(L, mats):
    """arrays.json: only sizes that exist for all three maps are listed, small first"""
    import glob; have = [{int(p.rsplit('-', 1)[1][:-5]) for p in glob.glob(f'{GEN}/{q}-*.ktx2')} for q in ENC]; sz = sorted(set.intersection(*have))
    with open(f'{GEN}/arrays.json.new', 'w') as o: json.dump(dict(version=int(time.time()), height='normal', size=max(sz), layers=len(L), files={q: [f'tex/{q}-{s}.ktx2' for s in sz] for q in ENC}, materials=mats), o, indent=0)
    os.replace(f'{GEN}/arrays.json.new', f'{GEN}/arrays.json'); print('arrays.json', len(L), 'layers', len(mats), 'materials', sz)
if __name__ == "__main__": main()
