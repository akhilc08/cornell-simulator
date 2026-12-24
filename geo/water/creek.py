"""Step 5. The surface of the running water, in the same 32 m tiles as the rock. Raw meshes for pack.mjs.
Per vertex: position, depth, velocity (m/s, east and north), foam 0..1, how much it is falling 0..1.   creek.py <region>"""
import numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","gorge"))
from cfg import *
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, maximum_filter, minimum_filter, uniform_filter, binary_dilation, label
name=sys.argv[1]; z=np.load(f"{WORK}/flow_{name}.npz"); bed,h,u,v,foam=[z[k].astype(np.float32) for k in("bed","h","u","v","foam")]; x0,y1=float(z["x0"]),float(z["y1"]); n,m=h.shape
q=np.hypot(u,v)*h; wet=(h>.012)&((q>.0015)|(h>.05)); l,c=label(wet); a=np.bincount(l.ravel())*RES*RES; big=a>6; big[0]=False; wet=big[l]                     # no crumbs
eta=np.where(wet,bed+h,np.nan)
def fill(a,k):                                                                   # spread values outwards from the wet cells
    a=a.copy()
    for _ in range(k):
        b=np.isnan(a); s=np.zeros_like(a); w=np.zeros_like(a); g=np.where(b,0,a); o=(~b).astype(np.float32)
        for dj in(-1,0,1):
            for di in(-1,0,1):
                if dj or di: s+=np.roll(g,(dj,di),(0,1)); w+=np.roll(o,(dj,di),(0,1))
        a=np.where(b&(w>0),s/np.maximum(w,1),a)
    return a
# level water where it is slow, real shape where it runs; the sheet leaves every lip on a short flight of its own
E=fill(eta,3); sp=np.hypot(u,v); W=np.isfinite(E); w8=np.where(wet,1.,0.)
def smooth(a,s): return gf(np.where(W,np.nan_to_num(a),0),s/RES)/np.maximum(gf(W.astype(np.float32),s/RES),1e-3)
calm=np.clip(1.-sp/.7,0,1)*np.clip(h/.12,0,1); step=maximum_filter(np.nan_to_num(E,nan=-1e3),3)-minimum_filter(np.where(W,E,1e3),3); flat=np.clip(1-step/.25,0,1)
Es=np.where(W,np.nan_to_num(E)*(1-.92*calm*flat)+smooth(E,1.1)*.92*calm*flat,np.nan)
Uf,Vf=fill(np.where(wet,u,np.nan),3),fill(np.where(wet,v,np.nan),3); Uf=np.nan_to_num(Uf); Vf=np.nan_to_num(Vf); sf=np.hypot(Uf,Vf)+1e-3
J,I=np.mgrid[0:n,0:m].astype(np.float32); fly=np.where(W,Es,-1e3)
for k in range(1,9):                                                             # look upstream: water that left the lip d metres back has fallen g/2 (d/v)^2
    d=k*.2; pj,pi=J+Vf/sf*d/RES,I-Uf/sf*d/RES; e=mc(np.where(W,Es,-1e3),[pj,pi],order=0,mode="nearest"); s_=np.maximum(mc(sf,[pj,pi],order=1,mode="nearest"),.55); f=e-4.905*(d/s_)**2-.01; fly=np.where(f>-500,np.maximum(fly,np.minimum(f,e)),fly)
hang=np.where(W,np.clip(fly-Es,0,3),0); Es=np.where(W,Es+hang,np.nan)
drop=np.where(W,maximum_filter(np.nan_to_num(Es,nan=-1e3),3)-minimum_filter(np.where(W,Es,1e3),3),0); fall=np.clip((drop-.22)/.5,0,1)
D=np.where(wet,h,0)+hang*.0; D=np.where(W,gf(D,.6),0); F=np.where(W,np.nan_to_num(fill(np.where(wet,foam,np.nan),3)),0)
cell=wet[:-1,:-1]|wet[1:,:-1]|wet[:-1,1:]|wet[1:,1:]; cell&=W[:-1,:-1]&W[1:,:-1]&W[:-1,1:]&W[1:,1:]; N=int(TILE/RES); os.makedirs(f"{WORK}/creek",exist_ok=True); tot=0; nt=0
for f in os.listdir(f"{WORK}/creek"):
    if f.startswith(name+"_"): os.remove(f"{WORK}/creek/{f}")
for tj in range((n-1)//N):
    for ti in range((m-1)//N):
        s=np.s_[tj*N:(tj+1)*N+1,ti*N:(ti+1)*N+1]; c=cell[tj*N:(tj+1)*N,ti*N:(ti+1)*N]
        if c.sum()<8: continue
        j,i=np.nonzero(c); k=N+1; a=j*k+i; e=Es[s]; alt=np.abs(e[j,i]-e[j+1,i+1])<=np.abs(e[j,i+1]-e[j+1,i]); t1=np.where(alt[:,None],np.c_[a,a+k,a+k+1],np.c_[a,a+k,a+1]); t2=np.where(alt[:,None],np.c_[a,a+k+1,a+1],np.c_[a+k,a+k+1,a+1]); T=np.r_[t1,t2]
        used=np.unique(T); re=np.zeros(k*k,np.uint32); re[used]=np.arange(len(used)); T=re[T].astype(np.uint32); jj,ii=used//k,used%k; X=x0+(ti*N+ii)*RES; Y=y1-(tj*N+jj)*RES; g=lambda a:a[s][jj,ii]
        P=np.c_[X,Y,g(Es)].astype(np.float32); A=np.c_[g(D),g(Uf),g(Vf),g(F),g(fall)].astype(np.float32); tx,ty=int(round((x0+ti*TILE)/TILE)),int(round((y1-(tj+1)*TILE)/TILE))
        open(f"{WORK}/creek/{name}_{tx}_{ty}.raw","wb").write(np.array([len(P),len(T)],np.uint32).tobytes()+P.tobytes()+A.tobytes()+T.tobytes()); tot+=len(T); nt+=1
print(name,nt,"tiles",tot,"triangles, falling share",(fall[wet]>.5).mean().round(3))
np.savez(f"{WORK}/surface_{name}.npz",eta=Es.astype(np.float32),wet=wet,x0=x0,y1=y1)
# ---- level pools (what can be a mirror) and the places where water strikes (spray and mist)
import json
sp=np.hypot(u,v); level=wet&(h>.1)&(sp<.75)&(drop<.10); level=gf(level.astype(np.float32),1.)>.6; l,c=label(level); a=np.bincount(l.ravel())*RES*RES; pools=[]
for k in np.argsort(-a):
    if k==0 or a[k]<35: continue
    jj,ii=np.nonzero(l==k); e=Es[jj,ii]; lv=float(np.median(e)); near=np.abs(e-lv)<.12; pools.append(dict(level=round(lv,3),area=round(float(near.sum()*RES*RES)),box=[round(float(x0+ii.min()*RES),1),round(float(y1-jj.max()*RES),1),round(float(x0+ii.max()*RES),1),round(float(y1-jj.min()*RES),1)]))
eh=np.nan_to_num(Es)+sp*sp/19.62; q=sp*h; hit=np.zeros_like(h)
for k in (2,4,7):                                                                # energy lost over the last half metre to two metres, times the discharge
    pj,pi=J+Vf/sf*k,I-Uf/sf*k; hit=np.maximum(hit,np.clip(mc(np.where(wet,eh,0),[pj,pi],order=0)-eh,0,4)*q*mc(wet.astype(np.float32),[pj,pi],order=0))
hit=np.where(wet,hit,0); hit[hit<.012]=0; r=np.random.default_rng(3); jj,ii=np.nonzero(hit); w=hit[jj,ii]; n_=min(len(w),{'fall':3600,'casc':1000,'home':200}.get(name,300)); pick=r.choice(len(w),size=n_,replace=False,p=w/w.sum()); jj,ii,w=jj[pick],ii[pick],w[pick]
em=np.c_[x0+ii*RES+r.uniform(-.12,.12,n_),np.nan_to_num(Es)[jj,ii],-(y1-jj*RES)+r.uniform(-.12,.12,n_),np.clip(w*7,.15,1.6),Uf[jj,ii],-Vf[jj,ii]].astype(np.float32); em.tofile(f"{WORK}/creek/{name}.spray"); json.dump(pools,open(f"{WORK}/creek/{name}.pools","w")); print(name,len(pools),"pools, largest",[p["area"] for p in pools[:6]],"spray points",n_)
