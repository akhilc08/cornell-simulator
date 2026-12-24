"""Close-up skin of the rock, made with the same recipe as the big beds, only finer. Both repeat.
face: laminae of 4 mm to 6 cm seen from the side, 3 m x 3 m. top: a bedding plane with thin flakes and hairline joints, 4 m x 4 m.
Channels: R, G normal (x along, y up), B occlusion, A brightness of the stone (0.5 = as the bed)."""
import numpy as np, cv2, os, subprocess, sys
from cfg import *
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
r=np.random.default_rng(4); N=2048
def noise(sx,sy,seed,n=N): a=np.random.default_rng(seed).normal(size=(n,n)); a=gf(a,(sy,sx),mode="wrap"); return a/a.std()
def fbm(s,seed,o=5,g=.55,asp=1.,n=N):
    a=np.zeros((n,n)); w=1.; t=0
    for k in range(o): a+=w*noise(s*asp/2**k,s/2**k,seed+k,n); t+=w*w; w*=g
    return a/np.sqrt(t)
def finish(h,mm,size,alb,name,strength=1.):
    """h: relief in millimetres."""
    px=size*1000/N; gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px); gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px)          # rows run down
    n=np.dstack([-gx*strength,gy*strength,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    ao=np.ones_like(h)
    for s,w in ((3,.35),(9,.4),(28,.45)): ao*=1-w*np.clip((gf(h,s,mode="wrap")-h)/(mm*(s/14)**.5),0,1)
    ao=np.clip(ao*1.06,0,1); o=np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,ao,np.clip(alb,0,1)]); im=(np.clip(o,0,1)*255+.5).astype(np.uint8)
    cv2.imwrite(f"{WORK}/{name}.png",im[...,[2,1,0,3]]); L=np.array([-.45,.6,.66]); sh=np.clip((n*L).sum(2),0,1)*ao*(alb*2)*.6+.12*ao; cv2.imwrite(f"{WORK}/{name}_look.jpg",(np.clip(sh,0,1)**(1/2.2)*255).astype(np.uint8)[:1024,:1024]); print(name,"relief mm",np.percentile(h,[1,50,99]).round(1),"ao",ao.mean().round(2),"brightness",alb.mean().round(2))
# ---- face
size=3.; z=[0.]
while z[-1]<size: z.append(z[-1]+float(np.clip(r.lognormal(np.log(.021),.8),.004,.085)))
z=np.array(z)*size/z[-1]; K=len(z)-1; hard=r.random(K); x=np.arange(N); th=np.diff(z)
def line(sig,seed): w=gf(np.random.default_rng(seed).normal(size=N),sig,mode="wrap"); return w/w.std()
share=line(170,1)*.010+line(60,2)*.004
B=np.stack([z[i]+share+(0 if i in(0,K) else min(th[i-1],th[i%K])*.34*np.clip(line(95,10+i)*.8+line(26,400+i)*.35,-1.3,1.3)) for i in range(K+1)])      # partings wander and pinch
yy=(np.arange(N)+.5)/N*size; kk=np.empty((N,N),np.int64); dl=np.empty((N,N)); du=np.empty((N,N))
for c in range(N):
    v=B[:,c]; q=np.where(yy<v[0],yy+size,np.where(yy>=v[-1],yy-size,yy)); k=np.clip(np.searchsorted(v,q,side="right")-1,0,K-1); kk[:,c]=k; dl[:,c]=q-v[k]; du[:,c]=v[k+1]-q
def chips(seed,mean):                                                     # broken edge of one lamina: pieces of uneven length
    q=np.random.default_rng(seed); e=np.sort(q.random(max(3,int(size/mean))))*N; v=q.normal(size=len(e)); return gf(v[np.searchsorted(e,x,side="right")%len(e)],1.5,mode="wrap")
prof=np.stack([(hard[i]-.5)*15+(chips(1000+i,.12+th[i]*5)*.8+chips(5000+i,.03+th[i]*1.4)*.45)*(1.2+3.2*hard[i])+line(60,3000+i)*1.6 for i in range(K)])
slant=r.uniform(-1.3,1.3,K); xs=(x[None]+slant[kk]*(dl/size*N)*.8+noise(7,4,60)*3.2+noise(22,9,61)*5); h=mc(prof,[kk,np.mod(xs,N)],order=1,mode="grid-wrap")
open_=np.stack([np.clip(.35+line(120,7000+i)*.55+line(30,8000+i)*.25,0,1) for i in range(K+1)]); od=open_[kk,x[None]]; ou=open_[kk+1,x[None]]; dl*=1000; du*=1000
part=np.maximum(od*np.exp(-dl/1.1),ou*np.exp(-du/1.1)); worn=np.maximum((.35+.65*od)*np.clip(1-dl/4.5,0,1)**2,(.35+.65*ou)*np.clip(1-du/4.5,0,1)**2); h=h-3.4*worn-3.2*part
# lenses: flakes that broke off, long and low
for i,(sx,sy,am) in enumerate(((120,15,3.4),(46,7,2.2),(18,3.4,1.1))):
    f=noise(sx,sy,900+i)+.45*noise(sx/3,sy/2.2,930+i); lev=np.floor(f*2.4)/2.4; h+=gf(lev,.7,mode="wrap")*am
crack=np.zeros((N,N))
for c in range(5):                                                        # joints: straight, stepping aside at some partings
    xc=r.random()*N; j=np.cumsum(r.normal(size=K)*(r.random(K)<.16)*14); path=xc+j[kk]*(1-.0)+ (np.arange(N)[:,None]-N/2)*r.normal()*.03; k0=r.integers(0,K); L=r.integers(K//6,K//2); m=((kk-k0)%K)<L; dx=np.abs((x[None]-path+N/2)%N-N/2); crack=np.maximum(crack,np.exp(-(dx/1.25)**2)*m*(.5+.5*(noise(9,40,970+c)>-.4)))
h=gf(h,.6,mode="wrap")+fbm(20,60,6,.62,1.9)*1.0-crack*4
alb=.5+.055*(r.random(K)[kk]-.5)*2+.05*fbm(50,70,5,.6,2.4)+.04*(hard[kk]-.5)-.15*part-.05*worn-.17*crack+.012*np.clip(h-gf(h,24,mode="wrap"),-6,6); alb+=.09*np.clip(noise(5,4,80)-1.8,0,1)*(noise(60,60,81)>.3)
finish(h,7.,size,alb,"face")
# ---- top
size=4.; f=fbm(120,200,7,.56); h=np.zeros((N,N)); 
for i,t in enumerate(np.arange(-2.2,2.3,.34)): e=1/(1+np.exp(-(f+.12*noise(5,5,300+i)-t)*42)); h+=e*(1.6+2.2*np.random.default_rng(i).random())
g=fbm(200,240,4)*4.; 
from scipy.spatial import cKDTree
p=r.random((34,2)); t=cKDTree(p,boxsize=1); wx,wy=fbm(60,250,4)*.012,fbm(60,260,4)*.012; q=np.c_[np.mod((x[None]+.5)/N+wx,1).ravel(),np.mod((x[:,None]+.5)/N+wy,1).ravel()]; dd,_=t.query(q,k=2); jo=(dd[:,1]-dd[:,0]).reshape(N,N)*size*1000*.5
line=np.exp(-(jo/2.2)**2)*(noise(50,50,270)>-.3); h=h+g+fbm(14,280,6,.6)*.7-line*5; pits=np.clip(noise(2.2,2.2,290)-2.2,0,2); h-=pits*2.5
alb=.5+.055*fbm(110,310,6,.62)+.02*(h-gf(h,40,mode="wrap"))-.17*line-.05*pits+.05*np.clip(noise(7,7,320)-1.6,0,1)
finish(h,5.,size,alb,"top")
