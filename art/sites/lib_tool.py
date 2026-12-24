#!/usr/bin/env python3
"""Build a place from the Mac. Work happens on the second machine, results go to the main one.
  python3 art/sites/lib_tool.py bailey                       build all levels, publish to the app
  python3 art/sites/lib_tool.py bailey --quick --view eye:405,110,+1.6,405,160,+2,62 [--view ...]     level 0 only and path-traced pictures, nothing published
      also: --sun az,alt  --spp 64  --size 1500x940  --with bailey-hall (landmarks built on that machine)  --all-parts  --no-publish  --fresh (new survey)
Pictures arrive in $FA_OUT or the session scratchpad under sites-a/look. Then look in the app: tools/shot --pos ... --look ..."""
import os, re, subprocess, sys, time
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); C = os.path.expanduser('~/.cache/far-above/sites'); OUT = os.environ.get('FA_OUT', '/private/tmp/claude-501/s/615895575180/scratchpad/sites-a/look'); os.makedirs(C, exist_ok=True); os.makedirs(OUT, exist_ok=True); F = f'{R}/tools/forge'; T2 = dict(os.environ, FA_IID='i-0cc464a64d9ca872c', FA_BOX='-2')
def sh(a, env=None, quiet=False):
    r = subprocess.run(a, env=env, cwd=R, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); t = '\n'.join(l for l in r.stdout.splitlines() if not re.search(r'mux_client|ControlSocket', l))
    if t and (not quiet or r.returncode): print(t, flush=True)
    if r.returncode: sys.exit(r.returncode)
    return t
def rsync(src, dst, box, *more):
    c = os.path.expanduser('~/.cache/far-above' + box); ip = open(c + '/ip').read().strip(); fix = lambda p: f'ubuntu@{ip}:{p[1:]}' if p[0] == ':' else p
    sh(['rsync', '-az', *more, '-e', f'ssh -i {os.path.expanduser("~/.ssh/far-above")} -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile={c}/known_hosts -o LogLevel=ERROR', fix(src), fix(dst)])
def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return
    files = []; rest = []; i = 0
    while i < len(a):
        if a[i] in ('--view', '--sun', '--spp', '--size', '--with', '--lod'): rest += a[i:i + 2]; i += 2; continue
        (rest if a[i].startswith('--') else files).append(a[i]); i += 1
    pub = '--no-publish' not in rest and '--quick' not in rest; fresh = '--fresh' in rest; rest = [r for r in rest if r not in ('--no-publish', '--fresh')]; P = []
    for f in files:
        t = open(f'{R}/art/sites/{f.replace(".py", "")}.py').read(); P += [(m.group(1), [float(v) for v in m.group(2).split(',')]) for m in re.finditer(r"dict\(slug='([^']+)'[^\n]*?box=\(([^)]*)\)", t)]
    for d in ('art/kit', 'art/materials.json', 'art/sites'): sh([F, 'push', d], T2, True)
    sh([F, 'push', 'art/sites/lib_ground.py'], quiet=True); stamp = sh([F, 'run', 'stat -c %Y data/world/ground/terrain.tif ~/data/world/ground/terrain.tif 2>/dev/null | tail -1'], quiet=True).strip(); new = []
    for s, b in P:
        k = f'{C}/{s}.stamp'; v = f'{stamp} {b}'
        if fresh or not os.path.exists(k) or open(k).read() != v or not os.path.exists(f'{C}/{s}.npz'): new.append((s, b, k, v))
    if new:
        sh([F, 'run', ' && '.join(f'$GEO art/sites/lib_ground.py {s} ' + ' '.join(str(v) for v in b) for s, b, _, _ in new)])
        for s, b, k, v in new: rsync(f':scratch/sites/{s}.npz', C + '/', ''); open(k, 'w').write(v)
    sh([F, 'run', 'mkdir -p ~/scratch/sites'], T2, True); [rsync(f'{C}/{s}.npz', ':scratch/sites/', '-2') for s, _ in P]
    q = ' '.join("'" + r.replace("'", "") + "'" for r in files + rest); sh([F, 'run', f'nice -n 3 $GEO art/sites/lib_build.py {q}'], T2)
    if '--view' in rest: rsync(':scratch/sites/look/*.jpg', OUT + '/', '-2'); print('->', OUT)
    if pub:
        g = C + '/gen'; os.makedirs(g, exist_ok=True); rsync(':far-above/web/public/gen/sites/', g + '/', '-2', '--exclude=.lock', '--exclude=*.new', '--exclude=*.old', '--delete'); rsync(g + '/', ':far-above/web/public/gen/sites/', ''); print('published to the app')
main()
