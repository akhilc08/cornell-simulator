"""The column of beds as a texture: rows go up through the rock (2 cm each), columns are different places along the gorge.
R, G, B dry colour (sRGB coded), A = how far the bed stands out (0 soft and set back, 1 hard)."""
import numpy as np, cv2
from cfg import *
from scipy.ndimage import gaussian_filter1d as g1
Z,H,U,B=beds(); r=np.random.default_rng(12); n=8192; w=64; dz=(Z1-Z0)/n; z=Z0+(np.arange(n)+.5)*dz
# colours of the Ithaca formation, dry, linear reflectance: blue-grey shale, grey siltstone, buff and rusty weathering
shale=np.array([.178,.172,.156]); silt=np.array([.262,.248,.215]); buff=np.array([.285,.25,.19]); rust=np.array([.215,.158,.10]); dark=np.array([.105,.102,.096])
nb=B.max()+1; bh=np.array([H[B==b].mean() for b in range(nb)]); a=r.random((nb,4)); col=np.zeros((nb,3))
for b in range(nb):
    c=shale*(1-bh[b])+silt*bh[b]; c=c*(.9+.2*a[b,0]); c=c*(1-.45*(a[b,1]>.72)*a[b,2])+buff*(.45*(a[b,1]>.72)*a[b,2]); 
    if a[b,3]>.95: c=c*.6+rust*.4
    if a[b,3]<.08: c=c*.5+dark*.5
    col[b]=c
k=np.clip(np.searchsorted(Z,z,side="right")-1,0,len(H)-1); img=np.zeros((n,w,4))
lam=r.normal(size=(n,1))*.6+g1(r.normal(size=(n,1)),2,axis=0)*1.6
for i in range(w):
    j=k; c=col[B[j]]; img[:,i,:3]=c; img[:,i,3]=H[j]
side=cv2.GaussianBlur(r.normal(size=(n,w*3)),(0,0),sigmaX=5,sigmaY=3)[:,w:2*w]; side/=side.std(); fine=cv2.GaussianBlur(r.normal(size=(n,w*3)),(0,0),sigmaX=3,sigmaY=.9)[:,w:2*w]; fine/=fine.std()
# columns wrap around
for f in (side,fine): t=np.linspace(0,1,8)[None]; f[:,-8:]=f[:,-8:]*(1-t)+f[:,:8][:,::1]*t
img[...,:3]*=np.clip(1+.10*side+.07*fine+.05*lam,.45,1.7)[...,None]; img[...,3]=np.clip(img[...,3]+.05*fine+.05*side,0,1)
s=np.clip(img[...,:3],0,1); s=np.where(s<=.0031308,12.92*s,1.055*s**(1/2.4)-.055); o=np.dstack([s[...,::-1],img[...,3]])
cv2.imwrite(f"{GEN}/strata.png",(np.clip(o,0,1)*255+.5).astype(np.uint8)); print("strata",o.shape,"mean dry reflectance",img[...,:3].mean((0,1)).round(3))
