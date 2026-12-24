import sys, json, collections, numpy as np
sys.path[:0]=['/home/ubuntu/far-above/geo/buildings/facades','/home/ubuntu/far-above/geo']
import dress, make, houses, shell
from parts import T
K=json.load(open('/home/ubuntu/data/facades/porch_class.json')); M={m['id']:m for m in dress.load()}; c=collections.Counter(); ex=[]
for i,k in K.items():
    if k not in ('roof','none','block','has'): continue
    m=M.get(i)
    if not m or m['use']!='house' or hash(i)%3: continue
    d=dress.building(m,make.ground); por=any(t==T['porch'] for t,_ in d['elements']); B=d['blocks']; main=houses.biggest(B); low=[b for b in B if b is not main and b.eave-b.g<4.4 and b.tag!='open']; fr=[b for b in low if houses.chain_of(b) and max([houses.street_side(m,w) for w in houses.chain_of(b) if w.L>1.2] or [0])>.72]
    e=main.eave-main.g; c[k,'porch' if por else 'no porch','main eave low' if e<4.4 else 'tall','front low block' if fr else 'none in front']+=1
    if k=='roof' and not por and e>4.4: ex.append((i,m['addr'],round(e,1),[(round(b.eave-b.g,1),round(b.area)) for b in low][:3]))
for q,n in sorted(c.items(),key=lambda a:(a[0][0],-a[1])): print(n,q)
print(ex[:12])
