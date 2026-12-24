"""flow_look.py <region> out.jpg x0 y0 x1 y1 [px per m]: depth, speed and foam over the rock"""
import numpy as np, cv2, sys, os
W=os.path.expanduser("~/scratch/gorge"); n=sys.argv[1]; z=np.load(f"{W}/flow_{n}.npz"); x0,y0,x1,y1=map(float,sys.argv[3:7]); pp=float(sys.argv[7]) if len(sys.argv)>7 else 4
X0,Y1=float(z["x0"]),float(z["y1"]); s=np.s_[int((Y1-y1)*4):int((Y1-y0)*4),int((x0-X0)*4):int((x1-X0)*4)]; bed,h,u,v,c=[z[k][s] for k in("bed","h","u","v","foam")]
e=bed+h; gy,gx=np.gradient(bed,.25); nn=np.dstack([-gx,gy,np.ones_like(bed)]); nn/=np.linalg.norm(nn,axis=2,keepdims=True); L=np.array([-.5,.5,.7]); L/=np.linalg.norm(L); sh=np.clip((nn*L).sum(2),.05,1)
im=np.dstack([sh*.5,sh*.52,sh*.55]); a=np.clip(h/.02,0,1)[...,None]; dep=np.clip(h/1.2,0,1)[...,None]; w=np.array([.30,.24,.10])*(1-dep)+np.array([.16,.10,.03])*dep; im=im*(1-.8*a)+a*.8*w; im=im*(1-c[...,None])+c[...,None]
sp=np.hypot(u,v); im2=cv2.applyColorMap((np.clip(sp/4,0,1)*255).astype(np.uint8),cv2.COLORMAP_TURBO).astype(float)/255; im2[h<.01]=np.dstack([sh]*3)[h<.01]*.5
o=np.vstack([im,im2]); o=cv2.resize((np.clip(o,0,1)**(1/2.2)*255).astype(np.uint8),None,fx=pp/4,fy=pp/4,interpolation=cv2.INTER_AREA if pp<4 else cv2.INTER_CUBIC); cv2.imwrite(sys.argv[2],o,[1,90]); print(o.shape)
