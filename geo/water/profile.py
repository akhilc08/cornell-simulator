"""Long profiles of the creeks from the lidar: lowest ground across the channel every metre."""
import numpy as np, rasterio, cv2, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import osmw
from shapely.geometry import LineString
from shapely.ops import linemerge
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=os.path.expanduser("~/scratch/water")
d=rasterio.open(os.path.expanduser("~/data/world/dtm.tif")); z=d.read(1); b=d.bounds; r=d.res[0]
def Z(x,y):
    c=np.clip(((x-b.left)/r).astype(int),0,z.shape[1]-1); q=np.clip(((b.top-y)/r).astype(int),0,z.shape[0]-1); return z[q,c]
els=osmw.load("core")
fig,ax=plt.subplots(2,1,figsize=(18,12))
for k,(name,w) in enumerate((("Fall Creek",14),("Cascadilla Creek",5))):
    L=[a for i,t,a in osmw.lines(els,(name,))]
    m=linemerge([LineString(a) for a in L]); m=max(getattr(m,'geoms',[m]),key=lambda g:g.length)
    c=np.array(m.coords); 
    if c[0,0]<c[-1,0]: c=c[::-1]          # start upstream, in the east
    m=LineString(c); s=np.arange(0,m.length,1.0); p=np.array([m.interpolate(v).coords[0] for v in s])
    t=np.gradient(p,axis=0); t=cv2.GaussianBlur(t,(1,0),0,3) if False else t; t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; n=np.c_[-t[:,1],t[:,0]]
    off=np.arange(-w,w+.1,.5); g=np.array([Z(p[:,0]+n[:,0]*o,p[:,1]+n[:,1]*o) for o in off]); lo=np.percentile(g,10,axis=0)
    np.save(f"{S}/prof_{k}.npy",np.c_[s,p,lo])
    ax[k].plot(s,lo,lw=.8); ax[k].plot(s,Z(p[:,0],p[:,1]),lw=.4,alpha=.6); ax[k].set_title(name); ax[k].grid(alpha=.4)
    ax[k].set_xticks(np.arange(0,s[-1],100)); ax[k].tick_params(axis='x',rotation=90,labelsize=7)
    in_=(p[:,0]>-1500)&(p[:,0]<2000)
    # steep places
    dz=lo[:-8]-lo[8:]; i=0
    while i<len(dz):
        if dz[i]>1.0:
            j=i
            while j<len(dz) and dz[j]>.5: j+=1
            a,e=i,min(j+8,len(lo)-1); print(f"{name} s={s[a]:.0f}-{s[e]:.0f} at ({p[a,0]:.0f},{p[a,1]:.0f})->({p[e,0]:.0f},{p[e,1]:.0f}) z {lo[a]:.1f}->{lo[e]:.1f} drop {lo[a]-lo[e]:.1f}"); i=j+8
        i+=1
plt.tight_layout(); plt.savefig(S+"/profile.jpg",dpi=80)
for i,t,p in osmw.polys(els):
    if t.get("name")=="Beebe Lake":
        from rasterio.features import rasterize
        M=rasterize([(p.buffer(-3),1)],out_shape=z.shape,transform=d.transform); v=z[M>0]; print("Beebe level pct 1 5 25 50 75 95 99",np.percentile(v,[1,5,25,50,75,95,99]).round(2))
