"""Step 2. Bed by bed rock. A bed is the area where the ground stands higher than the bed, cut into joint blocks, pushed out where it is hard and back where it is soft.
Emits treads (flat), risers (upright) and undersides, one file per 32 m tile, and the top surface at 25 cm for the water.
  rock.py [region] [tx ty]      one region or one tile"""
import numpy as np, sys, os, math, time
from numba import njit
from multiprocessing import Pool
from cfg import *
Zb,HARD,UNIT,BED=beds(); NB=len(HARD); bedmid=np.zeros(NB)
for b in np.unique(BED): m=np.where(BED==b)[0]; bedmid[m]=(Zb[m[0]]+Zb[m[-1]+1])/2
CJ,SJ=math.cos(JOINT),math.sin(JOINT); N=int(TILE/RES); MG=14; VZ=.16
@njit(cache=True)
def h1(a,b,c):
    v=((a*73856093)^(b*19349663)^(c*83492791))&0xffffffff; v=((v^(v>>13))*1274126177)&0xffffffff; v^=v>>16; return (v&0xffffff)/16777216.
@njit(cache=True)
def bil(H,j,i):
    n,m=H.shape; j=min(max(j,0.),n-1.001); i=min(max(i,0.),m-1.001); a=int(j); b=int(i); u=i-b; v=j-a
    return (H[a,b]*(1-u)+H[a,b+1]*u)*(1-v)+(H[a+1,b]*(1-u)+H[a+1,b+1]*u)*v
@njit(cache=True)
def vn(x,y,s):
    a=int(math.floor(x)); b=int(math.floor(y)); u=x-a; v=y-b; u=u*u*(3-2*u); v=v*v*(3-2*v)
    return (h1(a,b,s)*(1-u)+h1(a+1,b,s)*u)*(1-v)+(h1(a,b+1,s)*(1-u)+h1(a+1,b+1,s)*u)*v-.5
@njit(cache=True)
def cell(q,seed):
    """Uneven joint spacing: which gap between two joints holds q (in mean spacings), how far its middle is, and its number."""
    i=int(math.floor(q)); e0=i+.62*(h1(i,seed,21)-.5); e1=i+1+.62*(h1(i+1,seed,21)-.5)
    if q<e0: i-=1; e1=e0; e0=i+.62*(h1(i,seed,21)-.5)
    elif q>=e1: i+=1; e0=e1; e1=i+1+.62*(h1(i+1,seed,21)-.5)
    return i,(e0+e1)*.5-q,min(q-e0,e1-q)
@njit(cache=True)
def block(a,b,s,seed):
    """Middle of the joint block that holds (a,b), as a shift in both joint directions, and one random number per block. Blocks are longer along one joint set."""
    jb,db,_=cell(b/s+h1(seed,11,0)*7,seed); ja,da,_=cell(a/(s*1.35)+h1(jb,seed,3)*9,seed+jb*31)
    return da*s*1.35,db*s,h1(ja,jb,seed+17)
@njit(cache=True)
def field(H,G,SL,AL,DIN,DIP,jo,io,x0,y1,n,hard,unit,bed,zm,zbm,cj,sj,out):
    lo=9; hi=-9
    for j in range(n):
        for i in range(n):
            J=jo+j; I=io+i; d=DIN[J,I]
            if d<=0: out[j,i]=-9.; continue
            h=H[J,I]; g=min(G[J,I],9.); st=min(max((SL[J,I]-20.)/20.,0.),1.); st=st*st*(3-2*st); thr=zm*(1-st)+zbm*st+DIP[J,I]
            if h-thr>5.+g*2.6: out[j,i]=9.; hi=9; continue
            if thr-h>5.+g*2.6: out[j,i]=-9.; lo=-9; continue
            x=x0+I*.25; y=y1-J*.25; al=AL[J,I]
            a=x*cj+y*sj+1.3*vn(x/9.,y/9.,7)*(1-st*.7); b=-x*sj+y*cj+1.3*vn(x/9.,y/9.,8)*(1-st*.7)
            # joints cut slabs with straight edges on the floor and on the steps of the falls
            da,db,r1=block(a,b,5.2,1000+unit//5); da2,db2,r2=block(a,b,1.7,3000+unit)
            wall=min(max((SL[J,I]-54.)/14.,0.),1.); wall=wall*wall*(3-2*wall); v=h
            if wall<1.:
                c1=bil(H,J-(da*sj+db*cj)*4,I+(da*cj-db*sj)*4); c2=bil(H,J-(da2*sj+db2*cj)*4,I+(da2*cj-db2*sj)*4)
                v=h+(1-wall)*((.5*(1-st)+.42*st)*(c1-h)+(.22*(1-st)+.24*st)*(c2-h))+(1-st)*(.26*vn(x/7.,y/7.,41)+.16*vn(x/2.6,y/2.6,42))
            # cliffs: flat panels between joints, some standing out, some fallen away; ragged where they were broken across the joints
            rag=min(max(1.05-.8*al+.8*vn(x/13.,y/13.,5),.13),1.15)
            chip=vn(x/1.1+bed*3.1,y/1.1,bed)+.6*vn(x/.42+bed*1.7,y/.42,bed+500); swell=vn(x/6.+unit*7.3,y/6.,unit)
            B=rag*(.66*(hard-.46)+.22*chip+.14*(r2-.5))+wall*(.55*(r1-.5)+(.3*(r2-.5) if r2>.8 or r2<.2 else 0.))+.16*swell+.26
            e=min(d/1.6,1.); e=1-e*e*(3-2*e); f=v+B*g-thr-(.85+.5*g)*e
            out[j,i]=f
            if f>=0: hi=9
            else: lo=-9
    return lo,hi
@njit(cache=True)
def clip(P,A,B,m,Q,QA,QB,ge):
    c=0
    for q in range(m):
        r=q+1 if q+1<m else 0; a0=A[q]; a1=A[r]; i0=(a0>=0)==ge; i1=(a1>=0)==ge
        if i0: Q[c,0]=P[q,0]; Q[c,1]=P[q,1]; QA[c]=a0; QB[c]=B[q]; c+=1
        if i0!=i1:
            u=a0/(a0-a1); Q[c,0]=P[q,0]+(P[r,0]-P[q,0])*u; Q[c,1]=P[q,1]+(P[r,1]-P[q,1])*u; QA[c]=0.; QB[c]=B[q]+(B[r]-B[q])*u; c+=1
    return c
@njit(cache=True)
def mesh(fZ,fA,fB,ok,zb,zt,n,T,cnt):
    """Bed A from zb to zt with bed B on top of it. x and y in cells from the tile's north-west corner, y to the south."""
    P=np.empty((8,2)); Q=np.empty((8,2)); R=np.empty((8,2)); a=np.empty(8); b=np.empty(8); w=np.empty(8); qa=np.empty(8); qb=np.empty(8); ra=np.empty(8); rb=np.empty(8)
    # corners counter-clockwise seen from above, for both ways to cut the cell
    C=np.array([[[[0,0],[0,1],[1,1]],[[0,0],[1,1],[1,0]]],[[[0,0],[0,1],[1,0]],[[0,1],[1,1],[1,0]]]])
    for j in range(n):
        for i in range(n):
            if not ok[j,i]: continue
            sa=(fA[j,i]>=0)+(fA[j,i+1]>=0)+(fA[j+1,i]>=0)+(fA[j+1,i+1]>=0); sb=(fB[j,i]>=0)+(fB[j,i+1]>=0)+(fB[j+1,i]>=0)+(fB[j+1,i+1]>=0)
            if (sa==0 and sb==0) or (sa==4 and sb==4): continue
            for t in range(2):
                for q in range(3):
                    ii=C[(i+j)&1,t,q,0]; jj=C[(i+j)&1,t,q,1]; P[q,0]=i+ii; P[q,1]=j+jj; a[q]=fA[j+jj,i+ii]; b[q]=fB[j+jj,i+ii]; w[q]=fZ[j+jj,i+ii]
                if cnt+16>=T.shape[0]: return -1
                na=(a[0]>=0)+(a[1]>=0)+(a[2]>=0)
                if na==1 or na==2:
                    ex=ey=nx=ny=be=bn=we=wn=0.
                    for q in range(3):
                        r=(q+1)%3
                        if (a[q]>=0)!=(a[r]>=0):
                            u=a[q]/(a[q]-a[r]); px=P[q,0]+(P[r,0]-P[q,0])*u; py=P[q,1]+(P[r,1]-P[q,1])*u; pb=b[q]+(b[r]-b[q])*u; pw=w[q]+(w[r]-w[q])*u
                            if a[q]>=0: ex=px; ey=py; be=pb; we=pw
                            else: nx=px; ny=py; bn=pb; wn=pw
                    xt=(be>=0)!=(bn>=0); xb=(we>=0)!=(wn>=0)
                    if xt: u=be/(be-bn); tx=ex+(nx-ex)*u; ty=ey+(ny-ey)*u
                    if xb: u=we/(we-wn); bx=ex+(nx-ex)*u; by=ey+(ny-ey)*u
                    if xt and xb: T[cnt]=(ex,ey,zb,bx,by,zb,tx,ty,zt); T[cnt+1]=(ex,ey,zb,tx,ty,zt,ex,ey,zt); T[cnt+2]=(bx,by,zb,nx,ny,zb,nx,ny,zt); T[cnt+3]=(bx,by,zb,nx,ny,zt,tx,ty,zt); cnt+=4
                    elif xt: T[cnt]=(ex,ey,zb,nx,ny,zb,tx,ty,zt); T[cnt+1]=(nx,ny,zb,nx,ny,zt,tx,ty,zt); T[cnt+2]=(ex,ey,zb,tx,ty,zt,ex,ey,zt); cnt+=3
                    elif xb: T[cnt]=(ex,ey,zb,bx,by,zb,ex,ey,zt); T[cnt+1]=(bx,by,zb,nx,ny,zt,ex,ey,zt); T[cnt+2]=(bx,by,zb,nx,ny,zb,nx,ny,zt); cnt+=3
                    else: T[cnt]=(ex,ey,zb,nx,ny,zb,nx,ny,zt); T[cnt+1]=(ex,ey,zb,nx,ny,zt,ex,ey,zt); cnt+=2
                m=clip(P,a,b,3,Q,qa,qb,True)
                if m>2:
                    m=clip(Q,qb,qa,m,R,rb,ra,False)
                    for q in range(1,m-1): T[cnt]=(R[0,0],R[0,1],zt,R[q,0],R[q,1],zt,R[q+1,0],R[q+1,1],zt); cnt+=1
                m=clip(P,b,a,3,Q,qb,qa,True)
                if m>2:
                    m=clip(Q,qa,qb,m,R,ra,rb,False)
                    for q in range(1,m-1): T[cnt]=(R[0,0],R[0,1],zt,R[q+1,0],R[q+1,1],zt,R[q,0],R[q,1],zt); cnt+=1
    return cnt
@njit(cache=True)
def rough(x,y):
    """Treads are never quite flat."""
    o=np.empty(len(x))
    for i in range(len(x)): o[i]=.05*vn(x[i]/2.7,y[i]/2.7,91)+.026*vn(x[i]/.8,y[i]/.8,92)
    return o
G_={}
def start(name):
    z=np.load(f"{WORK}/base_{name}.npz"); H=z["H"].astype(np.float64); gy,gx=np.gradient(H,RES); g=np.hypot(gx,gy); x0,y1=float(z["x0"]),float(z["y1"])
    n,m=H.shape; X,Y=np.meshgrid(x0+np.arange(m)*RES,y1-np.arange(n)*RES)
    from scipy.ndimage import gaussian_filter as gf
    hy,hx=np.gradient(gf(H,2.2/RES),RES); az=np.arctan2(-hy,hx)-JOINT; al=np.abs(np.cos(2*az))**3        # 1 where the wall runs along a joint set
    G_.update(AL=al,H=H,G=g,SL=z["slope"].astype(np.float64),DIN=z["din"].astype(np.float64),DIP=dip(X,Y),x0=x0,y1=y1,name=name)
def tile(a):
    tx,ty=a; g=G_; n=N+1; io=int((tx*TILE-g["x0"])/RES); jo=int((g["y1"]-(ty+1)*TILE)/RES)
    if io<0 or jo<0 or io+n>g["H"].shape[1] or jo+n>g["H"].shape[0]: return None
    D=g["DIN"][jo:jo+n,io:io+n]>0; ok=D[:-1,:-1]&D[1:,:-1]&D[:-1,1:]&D[1:,1:]
    if ok.sum()<20: return None
    h=(g["H"]-g["DIP"])[jo:jo+n,io:io+n][D]; k0=max(0,np.searchsorted(Zb,h.min()-3)-1); k1=min(NB-1,np.searchsorted(Zb,h.max()+3))
    T=np.empty((2_600_000,9),np.float32); c=0; fZ=np.full((n,n),9.); fA=np.full((n,n),9.); fB=np.empty((n,n)); top=np.full((n,n),-1e9)
    Mj,Mi=min(jo,MG),min(io,MG); jw,iw=jo-Mj,io-Mi; nw=n+2*MG; pad={k_:np.pad(g[k_][jw:jw+nw,iw:iw+nw],((MG-Mj,0),(MG-Mi,0)),mode="edge") for k_ in ("H","G","SL","AL","DIN","DIP")}
    for k_ in pad: a_=pad[k_]; pad[k_]=np.ascontiguousarray(np.pad(a_,((0,max(0,nw-a_.shape[0])),(0,max(0,nw-a_.shape[1]))),mode="edge")[:nw,:nw])
    wide=np.empty((nw,nw)); X0,Y1=tx*TILE-MG*RES,(ty+1)*TILE+MG*RES
    def F(k,o): field(pad["H"],pad["G"],pad["SL"],pad["AL"],pad["DIN"],pad["DIP"],0,0,X0,Y1,nw,HARD[k],int(UNIT[k]),int(BED[k]),(Zb[k]+Zb[k+1])/2,bedmid[k],CJ,SJ,wide); o[:]=wide[MG:MG+n,MG:MG+n]
    zv0=Zb[k0]; nz=int((Zb[k1+1]-zv0)/VZ)+1; vox=np.zeros((nz,nw,nw),np.float32); ground=(pad["H"]-pad["DIP"]); outside=pad["DIN"]<=0
    for k in range(k0,k1+1):
        F(k,fB); c=mesh(fZ,fA,fB,ok,Zb[k-1] if k else Zb[0],Zb[k],N,T,c)
        if c<0: raise RuntimeError("too many triangles")
        top[(fB>=0)&D]=Zb[k+1]; a_,b_=int(math.ceil((Zb[k]-zv0)/VZ-.5)),int(math.ceil((Zb[k+1]-zv0)/VZ-.5))
        if b_>a_: vox[max(a_,0):b_]=np.where(outside,ground>(Zb[k]+Zb[k+1])/2,wide>=0)
        fZ,fA,fB=fA,fB,fZ
    c=mesh(fZ,fA,np.full((n,n),-9.),ok,Zb[k1],Zb[k1+1],N,T,c); T=T[:c].reshape(-1,3).astype(np.float64)
    x=tx*TILE+T[:,0]*RES; y=(ty+1)*TILE-T[:,1]*RES; V=np.c_[x,y,T[:,2]+dip(x,y)+rough(x,y)]
    q=np.round(V*2000).astype(np.int64); u,inv=np.unique(q[:,0]*(1<<42)+(q[:,1]%(1<<21))*(1<<21)+q[:,2]%(1<<21),return_inverse=True); first=np.empty(len(u),np.int64); first[inv[::-1]]=np.arange(len(inv))[::-1]
    P=V[first].astype(np.float32); I=inv.reshape(-1,3).astype(np.uint32); I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    E=np.r_[I[:,[0,1]],I[:,[1,2]]].astype(np.int64); nc,lab=connected_components(coo_matrix((np.ones(len(E),np.int8),(E[:,0],E[:,1])),shape=(len(P),)*2),directed=False)
    if nc>1:
        size=np.bincount(lab[I[:,0]],minlength=nc); keep=size[lab[I[:,0]]]>900; I=I[keep]; used=np.unique(I); re_=np.zeros(len(P),np.uint32); re_[used]=np.arange(len(used)); P=P[used]; I=re_[I]
    # occlusion: how much solid stands within reach of each vertex. Half a sphere of rock is an open flat face.
    from scipy.ndimage import uniform_filter, map_coordinates
    cz=(P[:,2]-dip(P[:,0],P[:,1])-zv0)/VZ-.5; cj=(Y1-P[:,1])/RES; ci=(P[:,0]-X0)/RES; ao=np.ones(len(P))
    for r,w in ((.5,.55),(1.4,.6),(3.2,.5)):
        f=uniform_filter(vox,(max(3,int(2*r/VZ)|1),max(3,int(2*r/RES)|1),max(3,int(2*r/RES)|1)),mode="nearest"); v=map_coordinates(f,[cz,cj,ci],order=1,mode="nearest"); ao*=1-w*np.clip(2*v-1.,0,1)
    gy_,gx_=np.gradient(pad["H"],RES); b1=map_coordinates(gx_,[cj,ci],order=1,mode="nearest"); b2=map_coordinates(-gy_,[cj,ci],order=1,mode="nearest"); nb=np.c_[-b1,-b2,np.ones(len(P))]; nb/=np.linalg.norm(nb,axis=1,keepdims=True)      # smooth normal of the ground
    rag=1-map_coordinates(pad["AL"],[cj,ci],order=1,mode="nearest")
    j,i=np.mgrid[0:n,0:n]; X=tx*TILE+i*RES; Y=(ty+1)*TILE-j*RES; t=np.where(top>-1e8,top+dip(X,Y)+rough(X.ravel().astype(float),Y.ravel().astype(float)).reshape(n,n),np.nan)
    np.savez(f"{WORK}/tiles/{g['name']}_{tx}_{ty}.npz",top=t.astype(np.float32))
    at=np.c_[np.clip(ao*255,0,255),np.clip(rag*255,0,255)].astype(np.uint8); fn=f"{WORK}/tiles/{g['name']}_{tx}_{ty}.raw"
    with open(fn,"wb") as fh: fh.write(np.array([len(P),len(I)],np.uint32).tobytes()+P.tobytes()+np.c_[nb].astype(np.float32).tobytes()+at.tobytes()+(b"\0"*((4-(2*len(P))%4)%4))+I.tobytes())
    return tx,ty,len(P),len(I)
if __name__=="__main__":
    os.makedirs(f"{WORK}/tiles",exist_ok=True); names=[sys.argv[1]] if len(sys.argv)>1 and sys.argv[1]!="all" else list(REG); one=[(int(sys.argv[2]),int(sys.argv[3]))] if len(sys.argv)>3 else None
    for nme in names:
        t0=time.time(); x0,y0,x1,y1=REG[nme]; L=one or [(a,b) for a in range(x0//TILE,x1//TILE) for b in range(y0//TILE,y1//TILE)]
        if one: start(nme); R=[tile(one[0])]
        else:
            with Pool(12,start,(nme,)) as p: R=p.map(tile,L,chunksize=2)
        R=[r for r in R if r]; print(nme,len(R),"tiles",sum(r[2] for r in R),"vertices",sum(r[3] for r in R),"triangles, most in one tile",max(r[3] for r in R),f"{time.time()-t0:.0f} s",flush=True)
