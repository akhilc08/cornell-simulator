import numpy as np, rasterio, cv2, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import osmw
from rasterio.windows import from_bounds
S=os.path.expanduser("~/scratch/water"); os.makedirs(S,exist_ok=True)
els=osmw.load("core")
d=rasterio.open(os.path.expanduser("~/data/world/dtm.tif")); print(d.bounds,d.res,d.shape)
z=d.read(1)[::2,::2]; b=d.bounds; r=d.res[0]*2
gy,gx=np.gradient(z,r); 
l=np.array([-.5,.5,.7]); l/=np.linalg.norm(l)
n=np.dstack([-gx,gy,np.ones_like(z)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
h=np.clip((n*l).sum(2),0,1)*255
im=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_GRAY2BGR)
P=lambda a: np.round(np.c_[(a[:,0]-b.left)/r,(b.top-a[:,1])/r]).astype(np.int32)
for i,t,p in osmw.polys(els):
    for g in getattr(p,'geoms',[p]):
        if g.is_empty: continue
        cv2.polylines(im,[P(np.array(g.exterior.coords))],True,(255,120,0),1)
    print('poly',i,t.get('name'),t.get('water'),round(p.area),[round(v) for v in p.bounds] if not p.is_empty else None)
for i,t,a in osmw.lines(els):
    cv2.polylines(im,[P(a)],False,(255,255,0) if t.get('name') in('Fall Creek','Cascadilla Creek') else (180,180,0),1)
for i,t,p in osmw.nodes(els):
    q=P(p[None])[0]; cv2.circle(im,tuple(int(v) for v in q),6,(0,0,255),2); cv2.putText(im,f"{p[0]:.0f},{p[1]:.0f}",(int(q[0])+8,int(q[1])-6),0,.5,(0,0,255),1)
    print('fall',i,t.get('name'),p.round(1),t)
for i,t,a in osmw.lines(els,kinds=("dam",)): print('dam',i,t.get('name'),a.round(1).tolist())
cv2.imwrite(S+"/overview.jpg",im,[1,88]); print(im.shape)
