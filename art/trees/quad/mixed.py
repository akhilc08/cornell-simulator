"""Not every tree at its peak on the same day: gives about a quarter of the quad trees another place in autumn (after autumn.py). Run in web/public/gen; index2.json is kept beside it as *.before-mixed and always read from there.
time: how far ahead (+) or behind (-) a tree is, about 4.5 of it is the whole turn. cover: -1 has lost half of its leaves.  Oaks, beech, zelkova and young street trees turn late; hickory, linden, buckeye and katsura shed early (photographs of October: Arts-Quad-view-07, 2023_1270_NH_039)."""
import json,os,shutil,math,collections
F='trees/quad/index2.json'
if not os.path.exists(F+'.before-mixed'): shutil.copy(F,F+'.before-mixed')
D=json.load(open(F+'.before-mixed')); C=collections.Counter()
GREEN={'red_oak':.27,'pin_oak':.25,'english_oak':.6,'white_oak':.15,'beech':.35,'zelkova':.3,'elm':.3,'linden':.18,'small':.22,'red_maple':.03,'sugar_maple':.03,'field_maple':.4,'plane':.4,'sweetgum':.25,'magnolia':.4,'cherry':.15,'shingle_oak':.2,'ginkgo':.2}
TURN={'red_oak':.14,'sugar_maple':.05,'red_maple':.04,'elm':.2,'linden':.15,'small':.12,'beech':.2,'zelkova':.2}
BARE={'hickory':.3,'linden':.16,'buckeye':.4,'katsura':.3,'cherry':.12,'small':.08,'elm':.08,'sugar_maple':.04,'black_oak':0.}
SHOWN={'e0687n2093':'green','e0680n2483':'green','e0630n2436':'turning'}      # trees that every view across the quad shows: not left to chance (English oak keeps its green into November)
for t in D['trees']:
    k=t['key']; u=(math.sin(t['foot'][0]*12.9898+t['foot'][1]*78.233)*43758.5453)%1; v=(u*97.13)%1
    g,m,b=GREEN.get(k,.1),TURN.get(k,.1),BARE.get(k,.04)
    g,m=g*.62,m*.62; keep=t['key'] in('red_maple','sugar_maple') and math.hypot(t['foot'][0]-56,t['foot'][1]-205)<75      # the first picture keeps its red
    if keep: g=m=b=0
    if t['h']<7: g*=1.4                                       # young trees hold their green longer
    f=SHOWN.get(t['id'])
    if f: g,m,b=(1,0,0) if f=='green' else (0,1,0)
    if u<g: t['time']=-2.75+.45*v; t['cover']=max(t['cover'],0); C['green']+=1      # olive with the first yellow, not the green of July
    elif u<g+m: t['time']=-1.9+.8*v; C['turning']+=1
    elif u<g+m+b: t['cover']=-1; t['time']=max(t['time'],.5); C['half bare']+=1
    else: C['peak']+=1
json.dump(D,open(F,'w'),separators=(',',':')); n=len(D['trees']); print({k:f'{v} ({100*v//n}%)' for k,v in C.items()})
