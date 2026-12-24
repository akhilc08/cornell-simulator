"""Fallen leaves under the trees of the Arts Quad: repaints that part of the two leaf maps (plants/litter.bin.z for the leaves near the eye, terrain-look/masks_a.png for
the ground picture) from the crowns of quad/index.json. Run in web/public/gen of the copy that is to change; the new maps get names of their own (litter-quad, masks_a-quad)."""
import json,zlib,os,shutil,numpy as np
from PIL import Image
L='plants/litter.bin.z'; M='terrain-look/masks_a.png'; L2='plants/litter-quad.bin.z'; M2='terrain-look/masks_a-quad.png'      # new names: the live files are read by other builds
J=json.load(open('plants/litter.json')); w,h=J['w'],J['h']; P=np.cumsum(np.frombuffer(zlib.decompress(open(L,'rb').read()),np.uint8).reshape(7,h,w),axis=2,dtype=np.uint8).copy()
D=json.load(open('trees/quad/index2.json')); X0,X1,Y0,Y1=-70,200,30,410; i0,i1=(X0+1500)//2,(X1+1500)//2; j0,j1=(1500-Y1)//2,(1500-Y0)//2
gx=(np.arange(i0,i1)+.5)*2-1500; gy=1500-(np.arange(j0,j1)+.5)*2; X,Y=np.meshgrid(gx,gy); rng=np.random.default_rng(4)
def noise(s):
    from numpy.fft import fft2,ifft2,fftfreq
    n=rng.normal(size=X.shape); k=np.hypot(*np.meshgrid(fftfreq(X.shape[1]),fftfreq(X.shape[0]))); v=np.real(ifft2(fft2(n)*np.exp(-(k*s)**2*20))); return (v-v.mean())/v.std()
patch=noise(1.6)*.6+noise(4.)*.4
MAPLE={'sugar_maple','red_maple','field_maple','plane','sweetgum'}; OAK={'red_oak','black_oak','pin_oak','white_oak','english_oak','shingle_oak'}
bare=np.ones(X.shape); W=np.zeros(X.shape)+1e-6; C=np.zeros(X.shape+(3,)); K=np.zeros((4,)+X.shape)
for t in D['trees']:
    k=t['key']; r=max(t['r'],1.2); x,y=t['foot'][0]+.22*r,t['foot'][1]+.06*r                     # the west wind carries them a little way
    d=np.hypot(X-x,Y-y)/r; f=np.where(d<.8,1.,np.exp(-((d-.8)/.62)**2)); q=np.clip(.45+.09*r,.45,.97)*f*(1+.13*patch*np.clip(d,0,1.4)); q=np.clip(q,0,.985); bare*=1-q; W+=q
    pal=np.array(D['kinds'][k]['look']['palette']['fall']); own=pal[0]*.45+pal[1]*.55; own=own*(.30/max(own@[.4,.5,.1],.02))**.55*1.12
    C+=q[...,None]*own; K[0 if k in MAPLE else 1 if k in OAK else 2]+=q
A=1-bare; C/=W[...,None]; K/=W; DRY=np.array([.40,.205,.088]); C=C*.42+DRY*.58; C=np.clip(C*(1+.12*patch[...,None]),.02,.8)
s=np.where(C<=.0031308,C*12.92,1.055*C**(1/2.4)-.055)
old=P[:4,j0:j1,i0:i1].astype(float); T=A*1.75*63; new=np.zeros_like(old); left=T
for n in np.argsort(-K.reshape(4,-1).mean(1)): new[n]=np.minimum(T*K[n],63)
rest=T-new.sum(0); new[1]=np.minimum(new[1]+np.maximum(rest,0)*.6,63); new[2]=np.minimum(new[2]+np.maximum(T-new.sum(0),0),63); new[3]=np.minimum(old[3],6)
P[:4,j0:j1,i0:i1]=np.maximum(new,old*.5).round(); 
for c in range(3): P[4+c,j0:j1,i0:i1]=np.clip(s[...,c]*63,0,63).round()
b=np.diff(P,axis=2,prepend=np.zeros((7,h,1),np.uint8)).astype(np.uint8); open(L2,'wb').write(zlib.compress(b.tobytes(),9)); json.dump({**J,'file':'litter-quad.bin.z'},open('plants/litter-quad.json','w'))
m=np.asarray(Image.open(M)).copy(); z0=1500
def tile_xy(x,z):
    qx,qz=(x+1500)/1000,(z+1500)/1000; cx,cz=int(qx),int(qz); return cx,cz
from collections import defaultdict
for cz in range(3):
    for cx in range(4):
        # texel centres of this tile in metres (6 px of border on every side)
        tx=((np.arange(512)+.5-6)/500+cx)*1000-1500; tz=((np.arange(512)+.5-6)/500+cz)*1000-1500
        u=(tx+1500)/2-.5-i0; v=(1500+tz)/2-.5-j0; iu=np.where((u>=0)&(u<X.shape[1]-1))[0]; iv=np.where((v>=0)&(v<X.shape[0]-1))[0]
        if not len(iu) or not len(iv): continue
        uu,vv=np.meshgrid(u[iu],v[iv]); a0,b0=uu.astype(int),vv.astype(int); fu,fv=uu-a0,vv-b0
        def bil(F): return (F[b0,a0]*(1-fu)+F[b0,a0+1]*fu)*(1-fv)+(F[b0+1,a0]*(1-fu)+F[b0+1,a0+1]*fu)*fv
        S=np.ix_(cz*512+iv,cx*512+iu); o=m[S].astype(float); na=bil(A)*255; o[...,3]=np.maximum(na,o[...,3]*.45)
        for c in range(3): o[...,c]=np.sqrt(bil(C[...,c]))*255
        m[S]=o.round().astype(np.uint8)
Image.fromarray(m).save(M2); print('carpet: mean',A.mean().round(3),'share over .8:',(A>.8).mean().round(3),'colour',C[A>.8].mean(0).round(3))
