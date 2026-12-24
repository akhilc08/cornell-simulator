"""Aerial beside the outlines before (surf0) and after burn.py. burn_look.py x0 y0 x1 y1 scale year out.jpg"""
import sys,os,pickle,numpy as np,rasterio,cv2
O=os.path.expanduser("~/scratch/ground2/"); x0,y0,x1,y1,s=[float(v) for v in sys.argv[1:6]]; yr=sys.argv[6]
f=rasterio.open(f"/home/ubuntu/data/ortho/{yr}.tif"); w=f.read((1,2,3),window=rasterio.windows.from_bounds(x0,y0,x1,y1,f.transform)); im=np.moveaxis(w,0,-1)[...,::-1].copy(); W,H=int((x1-x0)*s),int((y1-y0)*s); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC); out=[im.copy()]
COL={9:(255,200,0),10:(0,160,255),11:(0,0,255),12:(0,0,160),13:(60,60,220),14:(255,80,80),5:(0,120,0),8:(200,200,200)}
for d in ("surf0","surf"):
    a=im.copy()
    for ix in range(14):
        for iy in range(12):
            if -1250+250*ix<x0 or -1500+250*ix>x1 or -1250+250*iy<y0 or -1500+250*iy>y1: continue
            for p,c in pickle.load(open(f"{O}{d}/{ix}_{iy}.pkl","rb"))["hard"]:
                for r in [p.exterior,*p.interiors]:
                    q=np.array(r.coords)[:,:2]; cv2.polylines(a,[np.round(np.stack([(q[:,0]-x0)*s,(y1-q[:,1])*s],1)*8).astype(np.int32)],True,COL.get(c,(255,255,255)),1,cv2.LINE_AA,3)
    out.append(a)
cv2.imwrite(sys.argv[7],np.hstack(out),[1,90])
