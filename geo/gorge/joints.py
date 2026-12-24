import numpy as np
from cfg import *
from scipy.ndimage import gaussian_filter as gf
for n in REG:
    z=np.load(f"{WORK}/base_{n}.npz"); H=gf(z["lidar"].astype(float),1.0/RES); gy,gx=np.gradient(H,RES); s=np.degrees(np.arctan(np.hypot(gx,gy))); m=(s>66)&(z["din"]>0)
    az=np.degrees(np.arctan2(-gy,gx))[m]%180; w=np.hypot(gx,gy)[m]; h,e=np.histogram(az,bins=36,range=(0,180),weights=w); h=h/h.sum()*100
    print(n,"normal azimuth (deg from east, mod 180) share %"); print(" ".join(f"{int(a)}:{v:.1f}" for a,v in zip(e[:-1],h)))
    a90=az%90; h2,e2=np.histogram(a90,bins=30,range=(0,90),weights=w); h2=h2/h2.sum()*100; print("   mod 90:"," ".join(f"{int(a)}:{v:.1f}" for a,v in zip(e2[:-1],h2)))
