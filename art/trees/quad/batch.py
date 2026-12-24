"""Every tree of the quad through the whole line: photographs -> limbs -> growth -> file. usage: batch.py [--jobs 4] [--from evidence|limbs|grow|pack] [id...]   log: ~/scratch/quadtrees/log/<id>.log"""
import os, sys, subprocess, json, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from quad import trees, S, HABIT
a = sys.argv[1:]; jobs = 4; first = 'evidence'; ids = []
while a:
    x = a.pop(0)
    if x == '--jobs': jobs = int(a.pop(0))
    elif x == '--from': first = a.pop(0)
    else: ids.append(x)
STEP = ['evidence', 'limbs', 'grow', 'pack'].index(first); GEO = os.environ.get('GEO', sys.executable); os.makedirs(S + 'log', exist_ok=True); env = {**os.environ, 'NUMBA_NUM_THREADS': str(max(1, 14 // jobs)), 'OMP_NUM_THREADS': '2'}
CON = ('larch', 'white_pine', 'scots_pine', 'arborvitae')          # conifers stay with trees.ts
T = [t for t in trees() if t['kind'] not in CON and (not ids or t['id'] in ids)]; T.sort(key=lambda t: (-(t['kind'].endswith('oak')) * 1, -t['h'] * t['r']))
def run(t):
    t0 = time.time(); L = open(f"{S}log/{t['id']}.log", 'w'); g = lambda *c: subprocess.run([GEO, *map(str, c)], stdout=L, stderr=subprocess.STDOUT, env=env, cwd=os.path.dirname(os.path.abspath(__file__))).returncode; f = (t['fx'], t['fy'], t['z'], t['h'], t['r'], t['girth']); how = 'photographs'; big = t['h'] > 9 and t['r'] > 3.2 and t['dbh'] >= 34 and not t['fill']
    if STEP <= 1:
        ok = big
        if ok and STEP == 0: ok = g('evidence.py', t['id'], *f, .10) == 0
        if ok: ok = g('limbs.py', t['id'], *f, t['stem'], t['base']) == 0
        if big and not ok: how = 'LIMBS FAILED,'
        if not ok: how = (how if big else '') + ' simple'; g('simple.py', t['id'])
    if STEP <= 2 and g('grow.py', t['id'], HABIT.get(t['kind'], 'red_oak'), abs(hash(t['id'])) % 9999 if False else sum(map(ord, t['id'])) * 7 % 9973): return t['id'], 'GROW FAILED'
    if g('pack.py', t['id']): return t['id'], 'PACK FAILED'
    L.close(); return t['id'], t['kind'], f"{t['dbh']} cm", f"{t['h']} m", how, f'{time.time() - t0:.0f} s'
t0 = time.time()
with ThreadPoolExecutor(jobs) as ex:
    for k, r in enumerate(ex.map(run, T)): print(k + 1, 'of', len(T), *r, flush=True)
print('BATCH DONE %.0f s' % (time.time() - t0))
