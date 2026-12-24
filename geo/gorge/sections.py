"""Cross-sections of the gorges: raw lidar points against the grid."""
import numpy as np, laspy, glob, os, rasterio
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=os.path.expanduser("~/scratch/water")
d=rasterio.open(os.path.expanduser("~/data/world/dtm.tif")); z=d.read(1); b=d.bounds
import json
f=sorted(glob.glob(os.path.expanduser("~/data/lidar/t_*.laz"))); 
import sys; sys.path.insert(0,os.path.expanduser("~/far-above/geo")); from frame import PROJ
l=laspy.open(f[0]); print(len(f),l.header.parse_crs() and l.header.parse_crs().name,l.header.mins,l.header.maxs,l.header.point_count)
SEC=[("Suspension bridge x=-100",(-100,440),(-100,560)),("Below Stewart Ave x=-330",(-330,450),(-330,600)),("Rocky x=60",(20,440),(110,560)),("Thurston x=150",(150,480),(150,590)),("Ithaca Falls along",(-640,600),(-480,565)),("Ithaca falls crest x=-545",(-545,520),(-545,640)),("Cascadilla x=-60",(-60,-560),(-60,-440)),("Cascadilla x=-200",(-200,-540),(-200,-430)),("Cascadilla x=-560",(-560,-580),(-560,-470)),("Triphammer x=425",(425,420),(425,520))]
pts=[]
for q in f:
    h=laspy.open(q).header
    las=None
    for n,p0,p1 in SEC:
        x0,x1=sorted((p0[0],p1[0])); y0,y1=sorted((p0[1],p1[1]))
        if h.maxs[0]<x0-2 or h.mins[0]>x1+2 or h.maxs[1]<y0-2 or h.mins[1]>y1+2: continue
        las=las or laspy.read(q); X=np.c_[las.x,las.y,las.z,las.classification,las.intensity]
        m=(X[:,0]>x0-2)&(X[:,0]<x1+2)&(X[:,1]>y0-2)&(X[:,1]<y1+2); pts.append((n,X[m]))
fig,ax=plt.subplots(5,2,figsize=(20,28)); ax=ax.ravel()
for a,(n,p0,p1) in zip(ax,SEC):
    p0,p1=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(p1-p0); u=(p1-p0)/L; v=np.array([-u[1],u[0]])
    X=np.concatenate([q for m,q in pts if m==n]) if any(m==n for m,_ in pts) else np.zeros((0,5))
    if len(X):
        s=(X[:,:2]-p0)@u; t=(X[:,:2]-p0)@v; k=np.abs(t)<1.0; g=X[:,3]==2
        a.scatter(s[k&~g],X[k&~g,2],s=2,c='#7a7',alpha=.6); a.scatter(s[k&g],X[k&g,2],s=5,c='k')
    r=np.arange(0,L,.25); P=p0+r[:,None]*u; c=((P[:,0]-b.left)/.5).astype(int); q=((b.top-P[:,1])/.5).astype(int); a.plot(r,z[q,c],'r',lw=.8); a.set_title(n); a.set_aspect('equal'); a.grid(alpha=.3)
    zz=z[q,c]; a.set_ylim(zz.min()-3,zz.max()+12)
plt.tight_layout(); plt.savefig(S+"/sections.jpg",dpi=60)
