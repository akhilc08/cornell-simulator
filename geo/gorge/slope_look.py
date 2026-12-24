import numpy as np, rasterio, cv2, os
from rasterio.windows import from_bounds
from scipy.ndimage import gaussian_filter
S=os.path.expanduser("~/scratch/water"); d=rasterio.open(os.path.expanduser("~/data/world/dtm.tif"))
for n,(x0,y0,x1,y1) in {"fall":(-760,400,520,660),"casc":(-860,-640,760,-420),"home":(940,420,1290,740)}.items():
    z=d.read(1,window=from_bounds(x0,y0,x1,y1,d.transform)); zs=gaussian_filter(z,1.2); gy,gx=np.gradient(zs,.5); a=np.degrees(np.arctan(np.hypot(gx,gy)))
    im=np.zeros(z.shape+(3,),np.uint8); im[...]=(np.clip(a/90,0,1)*255)[...,None]
    im[(a>45)&(a<=55)]=(0,140,200); im[(a>55)&(a<=68)]=(0,60,255); im[a>68]=(255,60,255)
    print(n,z.shape,"area m2 >45",int((a>45).sum()*.25),">55",int((a>55).sum()*.25),">68",int((a>68).sum()*.25),"true area >55",int((1/np.cos(np.radians(np.minimum(a,85)))*(a>55)).sum()*.25))
    for gx_ in range(int(np.ceil(x0/100)*100),x1,100): cv2.putText(im,str(gx_),(int((gx_-x0)*2),12),0,.4,(0,255,255),1); cv2.line(im,(int((gx_-x0)*2),0),(int((gx_-x0)*2),z.shape[0]),(60,60,60),1)
    for gy_ in range(int(np.ceil(y0/50)*50),y1,50): cv2.putText(im,str(gy_),(2,int((y1-gy_)*2)),0,.4,(0,255,255),1)
    cv2.imwrite(f"{S}/slope_{n}.png",im)
