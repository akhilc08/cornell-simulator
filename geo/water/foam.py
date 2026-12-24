"""White water as textures that repeat (1024 px):
 foam.png  R lace on pools (strands that part and dissolve), G strings and beads of falling water (y = down), B clumps of heavy falling water, A fine bubbles"""
import numpy as np, cv2, os
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
OUT=os.path.expanduser("~/far-above/web/public/gen/water"); N=1024; r=np.random.default_rng(8); y,x=np.mgrid[0:N,0:N]/N
def noise(sx,sy,seed):
    a=np.random.default_rng(seed).normal(size=(N,N)); a=gf(a,(sy,sx),mode="wrap"); return a/a.std()
def warp(a,dx,dy): return mc(a,[(y*N+dy)%N,(x*N+dx)%N],order=1,mode="grid-wrap")
def cells(n,sq=1.,seed=1):
    p=np.random.default_rng(seed).random((n,2)); t=cKDTree(p*[1,sq],boxsize=[1,sq]); d,_=t.query(np.c_[x.ravel(),y.ravel()*sq],k=2); d=d.reshape(N,N,2)*np.sqrt(n/sq); return d[...,0],d[...,1]
sm=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
# lace: walls between bubbles of several sizes, bent by the flow
L=np.zeros((N,N)); wx,wy=noise(26,26,1)*14,noise(26,26,2)*14
for n,w,s in ((70,.20,1.),(260,.24,.8),(900,.30,.55),(3200,.4,.3)):
    f1,f2=cells(n,seed=n); L=np.maximum(L,s*(1-sm(0,w,f2-f1)))
L=warp(L,wx,wy); L=L*(.62+.38*sm(-1.,1.2,noise(40,40,3)))+.16*noise(1.2,1.2,4)*L; R=np.clip(L,0,1)
# strings and beads: one metre and a half wide, three high
G=np.zeros((N,N),np.float32); px=N/1.5; py=N/3.
def stamp(cx,cy,w,l,a,bend=0.):
    W=int(max(2,np.ceil(w*2.6))); H=int(np.ceil(l*1.05)); jj=np.arange(-H,H+1); ii=np.arange(-W,W+1); t=jj/max(l,1); prof=np.clip(1-np.abs(t)**2.2,0,1); ww=w*(.45+.55*prof)*(1-.35*t); k=np.exp(-.5*((ii[None]-bend*np.sin(t*2.)[:,None]*w*3)/ww[:,None])**2)*prof[:,None]*a
    J=(int(cy)+jj)%N; I=(int(cx)+ii)%N; G[np.ix_(J,I)]=np.maximum(G[np.ix_(J,I)],k)
lines=np.sort(r.random(230))*N
for c in lines:                                                                      # threads that hold together for a while
    a=.35+.65*r.random(); w=(.0035+.007*r.random()**2)*px; yy=r.random()*N
    for _ in range(r.integers(2,5)): l=(.10+.42*r.random()**1.5)*py; stamp(c+r.normal(0,2.2),yy,w,l,a*(.6+.4*r.random()),r.normal(0,.5)); yy+=l*2+r.random()*.35*py
for _ in range(9000):                                                                # beads and torn drops
    c=lines[r.integers(len(lines))]+r.normal(0,9) if r.random()<.6 else r.random()*N; stamp(c,r.random()*N,(.0022+.0045*r.random()**2)*px,(.006+.03*r.random()**2)*py,.3+.7*r.random())
G=np.clip(gf(G,(1.1,.5),mode="wrap")*1.15,0,1)
# heavy water: fingers that fall together and tear at the lower end
B=np.zeros((N,N))
for k,(sx,sy,w) in enumerate(((22,60,.5),(9,30,.33),(4,13,.22),(1.6,5,.12))): B+=w*noise(sx,sy,20+k)
yy=np.clip(warp(B,noise(12,24,31)*8,noise(12,24,32)*20),-3,3); B=sm(-1.1,1.5,yy); B=B*(.8+.2*sm(-1,1,noise(1.,2.4,33)))
f1,f2=cells(9000,seed=5); A=np.clip(1-f1*1.1,0,1)*(.7+.3*np.clip(noise(1,1,6),-1,1)); A=np.clip(A,0,1)
o=np.dstack([B,G,R,A]); cv2.imwrite(f"{OUT}/foam.png",(np.clip(o,0,1)*255+.5).astype(np.uint8)); v=np.hstack([np.dstack([c]*3) for c in (R,G,B,A)]); cv2.imwrite(os.path.expanduser("~/scratch/gorge/foam_look.jpg"),(cv2.resize(v,(2400,600),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)); print("means",[round(float(c.mean()),3) for c in(R,G,B,A)])
