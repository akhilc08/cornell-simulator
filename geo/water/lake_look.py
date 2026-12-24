import numpy as np, rasterio, cv2, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import osmw
from rasterio.features import rasterize
from shapely.geometry import Point, box
V=os.path.expanduser("~/data/valley"); S=os.path.expanduser("~/scratch/water")
W=osmw.polys(osmw.load("wide"))
lake=[p for i,t,p in W if t.get("name")=="Cayuga Lake"][0]
print("lake area km2",lake.area/1e6,"bounds",[round(v) for v in lake.bounds],"nearest to tower",round(lake.distance(Point(0,0))), "parts",len(getattr(lake,'geoms',[lake])), "holes",sum(len(g.interiors) for g in getattr(lake,'geoms',[lake])))
for i,t,p in W:
    if p.area>4000: print(i,t.get("name"),t.get("water"),round(p.area),[round(v) for v in p.bounds],"d lake",round(p.distance(lake)))
# level from 3DEP and lidar
for l in ("L1","L2"):
    d=rasterio.open(f"{V}/dem13_{l}.tif"); z=d.read(1); M=rasterize([(lake.buffer(-60),1)],out_shape=z.shape,transform=d.transform); v=z[M>0]; print(l,"lake level pct",np.percentile(v,[1,25,50,75,99]).round(2),v.size)
# measured colour of the water, Sentinel-2 surface reflectance, by distance from the south shore
for s in ("summer","spring","autumn","autumn24","bare","snow"):
    for l in ("L1","L2"):
        d=rasterio.open(f"{V}/s2_{s}_{l}.tif"); a=d.read().astype(np.float32); M=rasterize([(lake.buffer(-80 if l=="L1" else -150),1)],out_shape=a.shape[1:],transform=d.transform)>0
        yy=np.arange(a.shape[1])*-d.res[1]+d.bounds.top; ok=M&(a[0]>0); r=[]
        for y0,y1 in ((2000,4000),(4000,8000),(8000,16000),(16000,60000)):
            m=ok&(yy[:,None]>y0)&(yy[:,None]<=y1); r.append(np.median(a[:4,m],axis=1).round(0).astype(int).tolist() if m.sum()>50 else None)
        print(s,l,"scl",np.bincount(a[4][M].astype(int)).tolist() if a.shape[0]>4 else '',r)
