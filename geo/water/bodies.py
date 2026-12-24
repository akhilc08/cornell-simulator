"""Still water of the whole valley: Cayuga Lake with its inlet, Beebe Lake, ponds and reservoirs.
Writes gen/water/bodies.{json,bin} (triangles in scene metres, curvature of the earth baked in),
gen/water/horizon.bin (how high the hills stand around every point of the lake, 16 directions)
and ~/data/world/water/level_{core,L0,L1}.tif (water level in metres, NaN on land) for whoever draws the ground."""
import numpy as np, rasterio, os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "valley"))
import osmw, shapely
from grid import LEVELS, transform, size, profile
from rasterio.features import rasterize
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
V=os.path.expanduser("~/data/valley"); GEN=os.path.expanduser("~/far-above/web/public/gen/water"); OUT=os.path.expanduser("~/data/world/water")
os.makedirs(GEN,exist_ok=True); os.makedirs(OUT,exist_ok=True)
K=14.9e6                      # curvature with refraction: drop = d*d/K
LAKE=116.5; BEEBE=238.12
CORE=box(-1500,-1500,2000,1500)
wide=osmw.polys(osmw.load("wide")); core=osmw.polys(osmw.load("core"))
seen={i for i,_,_ in wide}; allp=wide+[c for c in core if c[0] not in seen]
by={i:(t,p) for i,t,p in allp}
lake=by[253831][1]
# everything that stands at lake level and touches it
LEVEL_WITH_LAKE=[3767373,108629028,1101821525,108628994,107643127]
flat_lake=unary_union([lake.buffer(.5)]+[by[i][1].buffer(.5) for i in LEVEL_WITH_LAKE if i in by])
# creeks are made elsewhere (geo/water/creeks.py)
CREEKS={300405641,15031230,14706533,19255950,1112773967,1121469178,1123211190,15353925,1121469179,1121469177}
SKIP=CREEKS|set(LEVEL_WITH_LAKE)|{253831,1530035,580249148}
d0=rasterio.open(f"{V}/dem13_L0.tif"); z0=d0.read(1); d1=rasterio.open(f"{V}/dem13_L1.tif"); z1=d1.read(1)
def level(p):
    for d,z in((d0,z0),(d1,z1)):
        b=d.bounds; m=p.bounds
        if m[0]>b.left+5 and m[2]<b.right-5 and m[1]>b.bottom+5 and m[3]<b.top-5:
            q=p.buffer(-d.res[0]) ; q=q if not q.is_empty else p
            x0=int((m[0]-b.left)/d.res[0])-1; x1=int((m[2]-b.left)/d.res[0])+2; y0=int((b.top-m[3])/d.res[0])-1; y1=int((b.top-m[1])/d.res[0])+2
            w=z[y0:y1,x0:x1]; M=rasterize([(q,1)],out_shape=w.shape,transform=rasterio.transform.from_origin(b.left+x0*d.res[0],b.top-y0*d.res[0],d.res[0],d.res[0]),all_touched=True)
            v=w[M>0]
            if v.size: return float(np.percentile(v,30))
    return None
def cells(p,s):
    """Cut along a grid so that long triangles cannot flatten the curve of the earth. Points on shared edges are identical."""
    x0,y0,x1,y1=p.bounds
    if max(x1-x0,y1-y0)<=s: return [p]
    out=[]; shapely.prepare(p)
    for i in range(math.floor(x0/s),math.floor(x1/s)+1):
        for j in range(math.floor(y0/s),math.floor(y1/s)+1):
            b=box(i*s,j*s,(i+1)*s,(j+1)*s)
            if p.contains(b): out.append(b)
            elif p.intersects(b):
                q=p.intersection(b); out+= [g for g in getattr(q,'geoms',[q]) if g.geom_type=="Polygon" and g.area>.01]
    return out
V_,I_,bodies=[],[],[]
def add(name,p,lvl,kind,cell=400,**kw):
    start=len(I_)*3; vi={}; base=len(V_); bd=p.boundary; shapely.prepare(bd); pts=[]
    for c in cells(p,cell):
        tr=shapely.constrained_delaunay_triangles(c)
        for t in getattr(tr,'geoms',[tr]):
            q=np.array(t.exterior.coords)[:3]; 
            if (q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])<0: q=q[::-1]
            ids=[]
            for x,y in q:
                k=(round(x*100),round(y*100))
                if k not in vi: vi[k]=len(V_); V_.append([x,y,lvl-(x*x+y*y)/K if kind!='pond_core' else lvl,0.]); pts.append((x,y))
                ids.append(vi[k])
            if len(set(ids))==3: I_.append(ids)
    if pts:
        dd=shapely.distance(bd,shapely.points(np.array(pts)))
        for k,v in enumerate(dd): V_[base+k][3]=min(float(v),2000.)
    b=p.bounds; bodies.append(dict(name=name,kind=kind,level=round(lvl,3),start=start,count=len(I_)*3-start,box=[round(v,1) for v in b],area=round(p.area),**kw))
for g in sorted(getattr(flat_lake,'geoms',[flat_lake]),key=lambda g:-g.area)[:6]:
    g=g.simplify(.6) if g.area>1e7 else g; add("Cayuga Lake",g,LAKE,"lake")
beebe=by[1530035][1]; add("Beebe Lake",beebe,BEEBE,"beebe",cell=60)
shapes_lvl=[(flat_lake,LAKE),(beebe,BEEBE)]
for i,t,p in allp:
    if i in SKIP or p.is_empty or p.area<60: continue
    if t.get("water") in("river","stream","canal"): continue
    l=level(p)
    if l is None: continue
    for g in getattr(p,'geoms',[p]):
        if g.area>60: add(t.get("name") or f"pond {i}",g,l+.05,"pond",cell=200); shapes_lvl.append((g,l+.05))
v=np.array(V_,np.float64); idx=np.array(I_,np.uint32)
P=np.c_[v[:,0],v[:,2],-v[:,1],v[:,3]].astype(np.float32)     # scene axes, w = distance to the shore
open(f"{GEN}/bodies.bin","wb").write(P.tobytes()+idx.tobytes())
json.dump(dict(vertices=len(P),indices=int(idx.size),stride=16,lake=LAKE,beebe=BEEBE,bodies=bodies),open(f"{GEN}/bodies.json","w"))
print("bodies",len(bodies),"vertices",len(P),"triangles",len(idx),"bytes",os.path.getsize(f"{GEN}/bodies.bin"))
# levels for the ground
for name,(prof,tr,sh) in {"L0":(profile("L0"),transform("L0"),size("L0")[::-1]),"L1":(profile("L1"),transform("L1"),size("L1")[::-1])}.items():
    a=rasterize([(g,l) for g,l in shapes_lvl],out_shape=sh,transform=tr,fill=np.nan,dtype="float32",all_touched=True)
    with rasterio.open(f"{OUT}/level_{name}.tif","w",**{**prof,"nodata":np.nan}) as f: f.write(a,1)
    print(name,"water cells",int(np.isfinite(a).sum()))
# ---- hills around the lake -------------------------------------------------
d2=rasterio.open(f"{V}/dem13_L2.tif"); z2=d2.read(1); cov=rasterio.open(f"{V}/cover_L2.tif").read(1); z2=z2+np.where(cov==10,17.,0.)      # trees stand on the hills
z1c=z1+np.where(rasterio.open(f"{V}/cover_L1.tif").read(1)==10,17.,0.)
def samp(x,y):
    b=d1.bounds; i=((x-b.left)/d1.res[0]).astype(int); j=((b.top-y)/d1.res[0]).astype(int); ok=(i>=0)&(j>=0)&(i<z1c.shape[1])&(j<z1c.shape[0])
    B=d2.bounds; I=np.clip(((x-B.left)/d2.res[0]).astype(int),0,z2.shape[1]-1); J=np.clip(((B.top-y)/d2.res[0]).astype(int),0,z2.shape[0]-1)
    o=z2[J,I]; o=np.where(ok,z1c[np.clip(j,0,z1c.shape[0]-1),np.clip(i,0,z1c.shape[1]-1)],o); return o
S=200.; x0,y0,x1,y1=lake.bounds; x0=math.floor(x0/S)*S-S; y0=math.floor(y0/S)*S-S; W=int((x1-x0)/S)+3; H=int((y1-y0)/S)+3
X,Y=np.meshgrid(x0+(np.arange(W)+.5)*S,y0+(np.arange(H)+.5)*S); A=16
hor=np.zeros((A,H,W),np.float32); dist=np.geomspace(40,32000,220)
for a in range(A):
    az=2*np.pi*a/A; dx,dy=np.sin(az),np.cos(az); best=np.zeros((H,W),np.float32)      # azimuth clockwise from north
    for r in dist:
        h=samp(X+dx*r,Y+dy*r)-LAKE-r*r/K; best=np.maximum(best,np.arctan2(h,r))
    hor[a]=best
# points on land would give nonsense: fill them from the nearest water
from scipy.ndimage import distance_transform_edt
wet=rasterize([(lake.buffer(80),1)],out_shape=(H,W),transform=rasterio.transform.Affine(S,0,x0,0,S,y0),all_touched=True)>0
_,(jj,ii)=distance_transform_edt(~wet,return_indices=True); hor=hor[:,jj,ii]
q=np.clip(np.sqrt(np.clip(hor,0,.6)/.6)*255+.5,0,255).astype(np.uint8)      # square root: fine steps near the horizon
q.reshape(4,4,H,W).transpose(0,2,3,1).tofile(f"{GEN}/horizon.bin")          # 4 layers RGBA, rows from south to north
m=json.load(open(f"{GEN}/bodies.json")); m["horizon"]=dict(w=W,h=H,x0=x0,y0=y0,step=S,directions=A,max=.6,encoding="sqrt"); json.dump(m,open(f"{GEN}/bodies.json","w"))
print("horizon",hor.shape,"deg pct",np.degrees(np.percentile(hor[:,wet],[5,50,95])).round(2))
