"""Writes what was measured on the finished maps (mean colour, roughness, relief in mm) back into art/materials.json, number by number, without touching the rest of the file.   facts.py [facts.json]"""
import sys, os, json, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)); J = f'{HERE}/../materials.json'; src = sys.argv[1] if len(sys.argv) > 1 else None
if src and os.path.exists(src): F = json.load(open(src))
else:
    F = {}
    for p in sorted(glob.glob(os.path.expanduser('~/scratch/textures/maps/*.json'))):
        n = os.path.basename(p).split('.')[0]; F.setdefault(n, []).append(json.load(open(p)))
    F = {n: dict(albedo=[round(sum(v['mean'][k] for v in l) / len(l), 3) for k in range(3)], rough=round(sum(v['rough'] for v in l) / len(l), 2), relief=round(max(v['relief'] for v in l) * 1000, 1)) for n, l in F.items()}
    json.dump(F, open(os.path.expanduser('~/scratch/textures/facts.json'), 'w'), indent=0)
if src:
    out = []; ch = 0
    for l in open(J).read().split('\n'):
        m = re.search(r'"name": "([a-z_0-9]+)"', l)
        if m and m[1] in F:
            f = F[m[1]]; q = re.sub(r'"albedo": \[[^\]]*\]', '"albedo": [%.3f, %.3f, %.3f]' % tuple(f['albedo']), l); q = re.sub(r'"rough": [0-9.]+', '"rough": %.2f' % f['rough'], q, count=1); r = f['relief']; q = re.sub(r'"relief": [0-9.]+', '"relief": %s' % (('%.1f' % r) if r < 10 else '%d' % round(r)), q); ch += q != l; l = q
        out.append(l)
    s = '\n'.join(out); json.loads(s); open(J, 'w').write(s); print(ch, 'lines changed')
