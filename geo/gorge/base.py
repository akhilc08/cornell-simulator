"""Step 1. For each gorge at 25 cm: smoothed lidar ground, where it is bare rock, the carved channel, and how far the terrain has to sink under the rock."""
import numpy as np, rasterio, cv2, os, json, sys
from cfg import *
import osmw
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt, map_coordinates, label, binary_closing, binary_opening, median_filter, minimum_filter
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
d=rasterio.open(os.path.expanduser("~/data/world/dtm.tif")); DT=d.read(1).astype(np.float32); B=d.bounds
els=osmw.load("core"); W={i:p for i,t,p in osmw.polys(els)}
river=unary_union([W[i] for i in (300405641,15031230,19255950,1123211190,1121469178) if i in W])
lines=unary_union([LineString(a) for i,t,a in osmw.lines(els,("Fall Creek","Cascadilla Creek"))])
bld=[Polygon(b["p"]).buffer(.8) for b in json.load(open(os.path.expanduser("~/far-above/web/public/gen/greybox.json"))) if len(b["p"])>2]
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
sink=np.zeros_like(DT); rockall=np.zeros(DT.shape,np.uint8)
for name,(x0,y0,x1,y1) in REG.items():
    n,m=int((y1-y0)/RES)+1,int((x1-x0)/RES)+1; X=x0+np.arange(m)*RES; Y=y1-np.arange(n)*RES        # row 0 is north, nodes on the tile corners
    J,I=np.meshgrid((B.top-Y)/.5-.5,(X-B.left)/.5-.5,indexing="ij")
    med=median_filter(DT,3); src=np.where(np.abs(DT-med)>.6,med,DT)
    H=map_coordinates(src,[J,I],order=1,mode="nearest").astype(np.float32); Hs=gaussian_filter(H,.55/RES); Hw=gaussian_filter(H,1.1/RES)
    gy,gx=np.gradient(Hw,RES); slope=np.degrees(np.arctan(np.hypot(gx,gy)))
    tr=from_origin(x0-RES/2,y1+RES/2,RES,RES); R=lambda g,**k: rasterize([(g,1)],out_shape=(n,m),transform=tr,**k)>0 if not g.is_empty else np.zeros((n,m),bool)
    water=R(river.buffer(.0)); near=R(lines.buffer(62)); built=rasterize([(b,1) for b in bld if b.intersects(__import__('shapely.geometry').geometry.box(x0,y0,x1,y1))] or [(Polygon([(1e6,1e6),(1e6+1,1e6),(1e6,1e6+1)]),1)],out_shape=(n,m),transform=tr)>0
    # bare rock: steep, near the creek, not a building. Close small gaps, drop crumbs.
    noise=gaussian_filter(np.random.default_rng(3).normal(size=(n//8+2,m//8+2)),1.2); noise=cv2.resize((noise/noise.std()).astype(np.float32),(m,n),interpolation=cv2.INTER_CUBIC)
    k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*r/RES)+1,)*2)
    rock=((slope+2.5*noise)>50)&near&~built; rock=cv2.morphologyEx(rock.astype(np.uint8),cv2.MORPH_CLOSE,k(1.6)); rock=cv2.morphologyEx(rock,cv2.MORPH_OPEN,k(.8))
    chan=water|R(lines.buffer(2.2 if name=="casc" else 4.)); bank=edt(~chan)*RES
    low=Hw-minimum_filter(np.where(chan,Hw,1e6),size=int(14/RES)+1)                                    # height above the nearest water
    if name=="fall":                                                                                  # the dam and the lake behind it are not rock
        lake_=[p_ for i_,t_,p_ in osmw.polys(els) if t_.get("name")=="Beebe Lake"][0]; dam_=unary_union([LineString(a_) for i_,t_,a_ in osmw.lines(els,("Beebe Dam",),("dam",))]); no=R(lake_.buffer(7.5).union(dam_.buffer(2.2)).union(Polygon([(462,440),(512,440),(512,500),(470,500),(462,470)])))
        chan&=~no; bank=edt(~chan)*RES; rock=((rock>0)&~no).astype(np.uint8)
    else: no=np.zeros_like(chan)
    rock=(rock>0)|(chan&~built)|((bank<3.2)&(low<3.5)&~built&~no)                                                       # the floor and the feet of the banks are rock too
    l,c=label(rock); a=np.bincount(l.ravel())*RES*RES; keep=a>45; keep[0]=False; rock=keep[l]; l,c=label(~rock); a=np.bincount(l.ravel())*RES*RES; fill=(a<30); fill[0]=False; rock|=fill[l]
    din=edt(rock)*RES
    # carve the channel: lidar only saw the top of the water
    along=gaussian_filter(np.where(chan,Hw,0),6/RES)/np.maximum(gaussian_filter(chan.astype(np.float32),6/RES),1e-3); ay,ax=np.gradient(along,RES); steep=gaussian_filter(np.hypot(ax,ay),2/RES)
    inside=edt(chan)*RES; big=1. if name!="casc" else .55
    depth=big*(.40+.95*np.exp(-steep/.022)*sm(.0,5.*big,inside))*sm(.0,1.4,inside)*(1-.75*sm(.12,.4,steep)); depth*=1.+.35*np.clip(noise,-1.5,1.5)*sm(0,3,inside)
    depth=gaussian_filter(depth.astype(np.float32),.7/RES)
    Hc=Hs-depth
    s=2.6*sm(.9,2.6,din)+depth*sm(.0,.9,din); 
    np.savez(f"{WORK}/base_{name}.npz",H=Hc.astype(np.float32),Hs=Hs.astype(np.float32),lidar=H,din=din.astype(np.float32),chan=chan,slope=slope.astype(np.float32),depth=depth,sink=s.astype(np.float32),x0=x0,y1=y1)
    # 50 cm cells of the ground: nodes to cell centres
    ci=((X[1:-1:2]-B.left)/.5).astype(int); cj=((B.top-Y[1:-1:2])/.5).astype(int); ok=(ci>=0)&(ci<DT.shape[1]); sink[np.ix_(cj,ci[ok])]=np.maximum(sink[np.ix_(cj,ci[ok])],s[1:-1:2,1:-1:2][:,ok]); rockall[np.ix_(cj,ci[ok])]|=(din[1:-1:2,1:-1:2][:,ok]>.9).astype(np.uint8)
    print(name,(n,m),"rock m2",int(rock.sum()*RES*RES),"channel m2",int(chan.sum()*RES*RES),"tiles",int(sum(rock[j:j+129,i:i+129].any() for j in range(0,n-1,128) for i in range(0,m-1,128))))
    im=np.dstack([np.clip(slope/90,0,1)*255]*3).astype(np.uint8); im[rock]=im[rock]//2+np.array([0,60,110],np.uint8); im[chan]=im[chan]//2+np.array([120,70,0],np.uint8)
    c,_=cv2.findContours(R(river).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,c,-1,(255,200,60),1); cv2.imwrite(f"{WORK}/base_{name}.png",im[::2,::2])
p=d.profile; p.update(dtype="float32",count=1,compress="deflate",predictor=3,nodata=None)
with rasterio.open(f"{DATA}/sink.tif","w",**p) as f: f.write(sink,1)
p.update(dtype="uint8",predictor=1)
with rasterio.open(f"{DATA}/rock_mask.tif","w",**p) as f: f.write(rockall,1)
print("sink written",sink.max(),"m max, cells",int((sink>.01).sum()))
