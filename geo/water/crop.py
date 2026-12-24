"""Side-by-side crops of aerials and lidar: crop.py out.jpg x0 y0 x1 y1 [px per m] [layers...]"""
import sys, os, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
out=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); pp=float(sys.argv[6]) if len(sys.argv)>6 else 6; lay=sys.argv[7:] or ["2012","2007","2023","naip_2022","hs"]
W,H=int((x1-x0)*pp),int((y1-y0)*pp); ims=[]
def rd(p,b=(1,2,3)):
    d=rasterio.open(p); w=from_bounds(x0,y0,x1,y1,d.transform); return d.read(list(b),window=w,out_shape=(len(b),H,W),resampling=Resampling.cubic,boundless=True,fill_value=0)
for l in lay:
    if l in("hs","dtm","dsm"):
        z=rd(os.path.expanduser(f"~/data/world/{'dsm' if l=='dsm' else 'dtm'}.tif"),(1,))[0].astype(np.float32); gy,gx=np.gradient(z,1/pp); n=np.dstack([-gx,gy,np.ones_like(z)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
        L=np.array([-.5,.5,.7])/np.linalg.norm([-.5,.5,.7]); im=cv2.cvtColor((np.clip((n*L).sum(2),0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
        lo,hi=np.floor(z.min()),np.ceil(z.max())
        for k in np.arange(lo,hi,2 if hi-lo<60 else 5):
            c,_=cv2.findContours((z>k).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,c,-1,(0,90,255) if k%10==0 else (160,120,60),1)
    elif l=="inten":
        z=rd(os.path.expanduser("~/data/world/inten.tif"),(1,))[0].astype(np.float32); im=cv2.cvtColor((np.clip(z/np.nanpercentile(z,99),0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    else: im=np.dstack(rd(os.path.expanduser(f"~/data/ortho/{l}.tif"))[::-1]).copy()
    im=im.copy(); st=20 if x1-x0<300 else 100
    for gx_ in np.arange(np.ceil(x0/st)*st,x1,st): cv2.line(im,(int((gx_-x0)*pp),0),(int((gx_-x0)*pp),6),(0,255,255),1); cv2.putText(im,f"{gx_:.0f}",(int((gx_-x0)*pp)+2,16),0,.4,(0,255,255),1)
    for gy_ in np.arange(np.ceil(y0/st)*st,y1,st): cv2.line(im,(0,int((y1-gy_)*pp)),(6,int((y1-gy_)*pp)),(0,255,255),1); cv2.putText(im,f"{gy_:.0f}",(8,int((y1-gy_)*pp)+4),0,.4,(0,255,255),1)
    cv2.putText(im,l,(10,H-10),0,.7,(255,255,255),2); ims.append(im)
cols=int(os.environ.get("COLS","2")); rows=[]
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
for i in range(0,len(ims),cols): rows.append(np.hstack(ims[i:i+cols]))
cv2.imwrite(out,np.vstack(rows),[1,88])
