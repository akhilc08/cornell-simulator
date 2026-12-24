"""Step 5b. What the rock has to know about the water: for every vertex the level of the nearest water, how close it is, how much spray falls there, and seeps that run down the walls.
Also the far level of detail: one plain surface per tile. wet.py [region]"""
import numpy as np, sys, os, glob
from cfg import *
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
from multiprocessing import Pool
G={}
def start(name):
    z=np.load(f"{WORK}/surface_{name}.npz"); f=np.load(f"{WORK}/flow_{name}.npz"); b=np.load(f"{WORK}/base_{name}.npz"); wet=z["wet"]; eta=z["eta"]; d,(jj,ii)=edt(~wet,return_indices=True); E=np.where(wet,np.nan_to_num(eta),0)[jj,ii]
    calm=wet&(f["h"]>.03); d2,(j2,i2)=edt(~calm,return_indices=True); E2=gf(np.nan_to_num(eta)[j2,i2],.8/RES); E=np.where(wet,np.nan_to_num(eta),E2)
    sp=np.hypot(f["u"],f["v"]); src=f["foam"]*np.clip(sp/2.,0,1.5)*np.clip(f["h"]/.08,0,1.5); s=1.-np.exp(-(gf(src,1.2/RES)*2.2+gf(src,3.5/RES)*5.+gf(src,8/RES)*7.))
    H=b["Hs"].astype(np.float64); gy,gx=np.gradient(H,RES); from scipy.ndimage import grey_dilation
    _s=np.hypot(f['u'],f['v']); thin=np.where(wet,f['h']*np.clip(1.15-_s/2.2,.12,1),0)[jj,ii]
    G.update(dep=gf(thin,.35/RES).astype(np.float32),name=name,E=E.astype(np.float32),near=np.exp(-(d*RES/2.6)**2).astype(np.float32),spray=s.astype(np.float32),x0=float(b["x0"]),y1=float(b["y1"]),H=H,gx=gx,gy=gy,din=b["din"],Hc=b["H"])
def one(f):
    g=G; b=open(f,"rb").read(); n,t=np.frombuffer(b,np.uint32,2); P=np.frombuffer(b,np.float32,n*3,8).reshape(-1,3); c=[(g["y1"]-P[:,1])/RES,(P[:,0]-g["x0"])/RES]; s=lambda a,o=1: mc(a,c,order=o,mode="nearest")
    eta=s(g["E"]); near=s(g["near"]); spray=s(g["spray"])*np.exp(-np.maximum(P[:,2]-eta-1.,0)/5.)
    # seeps: water comes out along certain beds and runs down from there
    zs=P[:,2]-dip(P[:,0],P[:,1]); along=np.where(np.abs(s(g["gx"]))>np.abs(s(g["gy"])),P[:,1],P[:,0]); seep=np.zeros(n)
    for k in range(9):
        r=np.random.default_rng(100+k); L=float(r.uniform(5,16)); cell=np.floor(along/L+r.random()); h=lambda q,a: np.modf(np.abs(np.sin(q*12.9898+a*78.233)*43758.5453))[0]; top=Z0+h(cell,k+.1)*(Z1-Z0); mid=(cell+.2+.6*h(cell,k+.3)-r.random()*0)*L; wide=.35+1.6*h(cell,k+.5)**2; u=(along/L+0)*L; m=(np.floor(along/L)*0+mid)
        dx=(along-(cell-0)*L-(.2+.6*h(cell,k+.3))*L)/wide; dz=top-zs; seep=np.maximum(seep,np.exp(-dx*dx)*np.clip(dz/.15,0,1)*np.exp(-np.maximum(dz,0)/(2.5+7*h(cell,k+.7)))*(h(cell,k+.9)>.45))
    A=np.c_[near,spray,np.clip(seep,0,1),np.clip(s(g['dep'])/2.5,0,1)]
    open(f.replace(".raw",".wet"),"wb").write(eta.astype(np.float32).tobytes()+(np.clip(A,0,1)*255).astype(np.uint8).tobytes())
    # far level: the smooth ground pushed out as far as the beds stand out on average, a little beyond the tile so that no gap can open
    tx,ty=[int(v) for v in os.path.basename(f)[:-4].split("_")[1:]]; st=1.6; m=int(TILE/st)+3; X=tx*TILE-st+np.arange(m)*st; Y=(ty+1)*TILE+st-np.arange(m)*st; XX,YY=np.meshgrid(X,Y); cc=[(g["y1"]-YY)/RES,(XX-g["x0"])/RES]; q=lambda a: mc(a,cc,order=1,mode="nearest")
    hx,hy=q(gf(g["gx"],3)) if False else q(g["gx"]),-q(g["gy"]); gr=np.hypot(hx,hy)+1e-6; Z=q(g["Hc"]); D=q(g["din"]); e=np.clip(D/1.6,0,1); e=1-e*e*(3-2*e); push=np.clip(gr-.6,0,1)*(.34-.5*e); Z=Z+.05-.85*e
    V=np.stack([XX-hx/gr*push,YY-hy/gr*push,Z],-1); ok=(D[:-1,:-1]>0)&(D[1:,:-1]>0)&(D[:-1,1:]>0)&(D[1:,1:]>0); j,i=np.nonzero(ok); a=j*m+i; alt=np.abs(Z[j,i]-Z[j+1,i+1])<=np.abs(Z[j,i+1]-Z[j+1,i]); T=np.r_[np.where(alt[:,None],np.c_[a,a+m,a+m+1],np.c_[a,a+m,a+1]),np.where(alt[:,None],np.c_[a,a+m+1,a+1],np.c_[a+m,a+m+1,a+1])].astype(np.uint32)
    N=np.stack([-hx,-hy,np.ones_like(hx)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); et=q(g["E"]); W=np.stack([q(g["near"]),q(g["spray"]),0*Z,np.clip(q(g["dep"])/2.5,0,1)],-1); P2=V.reshape(-1,3).astype(np.float32)
    open(f.replace(".raw",".far"),"wb").write(np.array([len(P2),len(T)],np.uint32).tobytes()+P2.tobytes()+N.reshape(-1,3).astype(np.float32).tobytes()+et.ravel().astype(np.float32).tobytes()+(np.clip(W.reshape(-1,4),0,1)*255).astype(np.uint8).tobytes()+T.tobytes())
if __name__=="__main__":
    for name in ([sys.argv[1]] if len(sys.argv)>1 else list(REG)):
        L=glob.glob(f"{WORK}/tiles/{name}_*.raw")
        with Pool(12,start,(name,)) as p: p.map(one,L,chunksize=4)
        print(name,len(L),"tiles know their water")
