"""CC0 scans from Poly Haven into ~/data/tex/ph/<name>/{col,hgt,nor,rgh,ao}.*      usage: fetch.py [name[:4k] ...]     (no names: everything in scans.tsv)
Everything on Poly Haven is CC0. 16-bit displacement, JPG colour. scans.tsv lists name, real width in metres, resolution fetched."""
import json, os, sys, urllib.request, concurrent.futures as cf
OUT = os.path.expanduser('~/data/tex/ph'); UA = {'User-Agent': 'texture-research/1.0'}; HERE = os.path.dirname(os.path.abspath(__file__)); TSV = f'{HERE}/scans.tsv'
MAPS = {'Diffuse': ('col', 'jpg'), 'Displacement': ('hgt', 'png'), 'nor_gl': ('nor', 'png'), 'Rough': ('rgh', 'jpg'), 'AO': ('ao', 'jpg')}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
def one(a):
    n, res = a; d = f'{OUT}/{n}'; os.makedirs(d, exist_ok=True)
    try: f = json.loads(get(f'https://api.polyhaven.com/files/{n}')); w = json.loads(get(f'https://api.polyhaven.com/info/{n}'))['dimensions'][0] / 1000
    except Exception as e: return n, None, f'{n}: {e}'
    for k, (s, ext) in MAPS.items():
        if k not in f: continue
        e = f[k].get(res) or f[k].get('2k'); e = e.get(ext) or e.get('png') or e.get('jpg'); p = f"{d}/{s}.{e['url'].rsplit('.', 1)[1]}"
        if not os.path.exists(p):
            open(p + '.part', 'wb').write(get(e['url'])); os.rename(p + '.part', p)
    return n, (w, res), None
have = {l.split()[0]: l.split()[1:] for l in open(TSV)} if os.path.exists(TSV) else {}
want = [((a.split(':') + ['2k'])[:2]) for a in sys.argv[1:]] or [(n, v[1]) for n, v in have.items()]
with cf.ThreadPoolExecutor(12) as ex:
    for n, v, bad in ex.map(one, want):
        if bad: print(bad)
        else: have[n] = (f'{v[0]:.3f}', v[1])
open(TSV, 'w').write(''.join(f'{n} {v[0]} {v[1]}\n' for n, v in sorted(have.items()))); print(len(have), 'sets')
