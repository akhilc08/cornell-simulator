"""Step 4. Water over the rock: shallow-water equations on the 25 cm bed (HLL fluxes, hydrostatic reconstruction for the steps, Manning friction), then foam made
where energy is lost and carried along. Run with ~/opt/light/venv/bin/python (CuPy). flow.py <region> [seconds]"""
import numpy as np, cupy as cp, sys, os, glob, time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","gorge"))
WORK=os.path.expanduser("~/scratch/gorge"); RES=.25; TILE=32
name=sys.argv[1]; T_END=float(sys.argv[2]) if len(sys.argv)>2 else 260.
b=np.load(f"{WORK}/base_{name}.npz"); H=b["Hs"]-b["sink"]; bed=H.copy(); chan=b["chan"]; x0,y1=float(b["x0"]),float(b["y1"]); n,m=bed.shape; lid=b["lidar"]
for f in glob.glob(f"{WORK}/tiles/{name}_*.npz"):
    _,tx,ty=os.path.basename(f)[:-4].rsplit("_",2); t=np.load(f)["top"]; i=int((int(tx)*TILE-x0)/RES); j=int((y1-(int(ty)+1)*TILE)/RES); w=bed[j:j+129,i:i+129]; k=np.isfinite(t); w[k]=np.maximum(t[k],w[k])
# discharge in m3/s and where it enters: (east, north, radius, share)
SRC={"fall":(8.,[(431,494,3.0,.50),(452,482,2.2,.10),(461,467,2.,.07)]+[(-534-8*k/9,568+40*k/9,2.4,.033) for k in range(10)])   # the crest of Ithaca Falls is level and wet from side to side
    ,"casc":(.8,[(764,-452,4.,1.)]),"home":(6.5,[(1300,470,9.,1.)])}[name]
q=np.zeros_like(bed); Y,X=np.mgrid[0:n,0:m]; EX=x0+X*RES; NY=y1-Y*RES
for ex,ny,r,s in SRC[1]:
    g=np.exp(-((EX-ex)**2+(NY-ny)**2)/(r*r)); g[g<.02]=0; q+=g/g.sum()/(RES*RES)*SRC[0]*s
start=np.where(chan,np.maximum(0,lid-.06-bed),0).astype(np.float32); start=np.minimum(start,1.6)
code=r"""
#define G 9.81f
struct Fx { float h, u, v, s; };
__device__ inline Fx flux(float zl, float hl, float ul, float vl, float zr, float hr, float ur, float vr) {   // normal direction u; s: pressure correction for the left cell
  float z=fmaxf(zl,zr), a=fmaxf(0.f,hl+zl-z), b=fmaxf(0.f,hr+zr-z); Fx f; f.s=.5f*G*(hl*hl-a*a);
  if (a<1e-5f&&b<1e-5f) { f.h=f.u=f.v=0.f; return f; }
  if (a<1e-5f) ul=vl=0.f; if (b<1e-5f) ur=vr=0.f;
  float cl=sqrtf(G*a), cr=sqrtf(G*b), sl=fminf(ul-cl,ur-cr), sr=fmaxf(ul+cl,ur+cr); if (a<1e-5f) sl=ur-2.f*cr; if (b<1e-5f) sr=ul+2.f*cl;
  float ql=a*ul, qr=b*ur, pl=ql*ul+.5f*G*a*a, pr=qr*ur+.5f*G*b*b;
  if (sl>=0.f) { f.h=ql; f.u=pl; } else if (sr<=0.f) { f.h=qr; f.u=pr; } else { float w=1.f/(sr-sl); f.h=(sr*ql-sl*qr+sl*sr*(b-a))*w; f.u=(sr*pl-sl*pr+sl*sr*(qr-ql))*w; }
  f.v=f.h>0.f?f.h*vl:f.h*vr; return f;
}
extern "C" __global__ void step(const float* z, const float* q, const float* h, const float* hu, const float* hv, float* H, float* U, float* V, int n, int m, float dt, float dx, float man) {
  int i=blockIdx.x*blockDim.x+threadIdx.x, j=blockIdx.y*blockDim.y+threadIdx.y; if (i>=m||j>=n) return; int k=j*m+i;
  int l=i?k-1:k, r=i<m-1?k+1:k, u=j?k-m:k, d=j<n-1?k+m:k;
  if (h[k]<=0.f&&h[l]<=0.f&&h[r]<=0.f&&h[u]<=0.f&&h[d]<=0.f&&q[k]<=0.f) { H[k]=U[k]=V[k]=0.f; return; }
  #define VEL(p,a,b) float a=h[p]>1e-4f?hu[p]/h[p]:0.f, b=h[p]>1e-4f?hv[p]/h[p]:0.f;
  VEL(k,uc,vc) VEL(l,ul,vl) VEL(r,ur,vr) VEL(u,uu,vu) VEL(d,ud,vd)
  float hc=h[k], c=dt/dx, nh=hc, nu=hu[k], nv=hv[k];
  Fx f=flux(z[k],hc,uc,vc,z[r],h[r],ur,vr); nh-=c*f.h; nu-=c*(f.u+f.s); nv-=c*f.v;
  f=flux(z[k],hc,-uc,vc,z[l],h[l],-ul,vl); nh-=c*f.h; nu+=c*(f.u+f.s); nv-=c*f.v;
  f=flux(z[k],hc,vc,uc,z[d],h[d],vd,ud); nh-=c*f.h; nv-=c*(f.u+f.s); nu-=c*f.v;
  f=flux(z[k],hc,-vc,uc,z[u],h[u],-vu,uu); nh-=c*f.h; nv+=c*(f.u+f.s); nu-=c*f.v;
  if (i==0||i==m-1||j==0||j==n-1) { nh*=.5f; nu*=.5f; nv*=.5f; }        // everything may leave
  nh+=dt*q[k]; if (nh<2e-4f) { H[k]=fmaxf(nh,0.f); U[k]=V[k]=0.f; return; }
  float s=sqrtf(nu*nu+nv*nv)/nh, fr=1.f/(1.f+dt*G*man*man*s/powf(fmaxf(nh,.004f),1.33333f)); nu*=fr; nv*=fr; s*=fr; if (s>9.f) { nu*=9.f/s; nv*=9.f/s; }
  H[k]=nh; U[k]=nu; V[k]=nv;
}
extern "C" __global__ void foam(const float* z, const float* h, const float* u, const float* v, const float* C, float* D, int n, int m, float dt, float dx) {
  int i=blockIdx.x*blockDim.x+threadIdx.x, j=blockIdx.y*blockDim.y+threadIdx.y; if (i>=m||j>=n) return; int k=j*m+i; if (h[k]<.004f||i<2||j<2||i>m-3||j>n-3) { D[k]=0.f; return; }
  float x=i-u[k]*dt/dx, y=j-v[k]*dt/dx; x=fminf(fmaxf(x,1.f),m-2.01f); y=fminf(fmaxf(y,1.f),n-2.01f); int a=(int)x, b=(int)y; float s=x-a, t=y-b; int p=b*m+a;
  float w0=(1-s)*(1-t)*(h[p]>.004f), w1=s*(1-t)*(h[p+1]>.004f), w2=(1-s)*t*(h[p+m]>.004f), w3=s*t*(h[p+m+1]>.004f), w=w0+w1+w2+w3, c=w>1e-3f?(w0*C[p]+w1*C[p+1]+w2*C[p+m]+w3*C[p+m+1])/w:C[k];
  float e=z[k]+h[k]+(u[k]*u[k]+v[k]*v[k])/19.62f, sp=sqrtf(u[k]*u[k]+v[k]*v[k]), loss=0.f; if (sp>.05f) { float X=i-u[k]/sp*1.6f, Y=j-v[k]/sp*1.6f; int A=(int)(X+.5f), B=(int)(Y+.5f), P=B*m+A; if (h[P]>.004f) loss=fmaxf(0.f,z[P]+h[P]+(u[P]*u[P]+v[P]*v[P])/19.62f-e); }
  float src=fminf(loss*h[k]*sp*9.f,3.f)*1.6f; c+=dt*(src*(1.f-c)-c/(1.6f+2.2f*fminf(h[k]*2.f,1.f))); D[k]=fminf(fmaxf(c,0.f),1.f);
}
"""
mod=cp.RawModule(code=code); step=mod.get_function("step"); foam=mod.get_function("foam"); B=(16,16); Gd=((m+15)//16,(n+15)//16)
spill=None
z=cp.asarray(bed,cp.float32); Q=cp.asarray(q,cp.float32); h=cp.asarray(start); hu=cp.zeros_like(h); hv=cp.zeros_like(h); h2,u2,v2=cp.empty_like(h),cp.empty_like(h),cp.empty_like(h)
dx=np.float32(RES); man=np.float32(.042); t=0; k=0; dt=.01; t0=time.time(); acc=[cp.zeros_like(h) for _ in range(3)]; na=0
def cfl():
    ok=h>.003; s=cp.where(ok,cp.sqrt(hu*hu+hv*hv)/cp.maximum(h,.003)+cp.sqrt(9.81*h),0); return float(min(.42*RES/max(float(s.max()),.5),.03))
while t<T_END:
    if k%40==0: dt=cfl()
    step(Gd,B,(z,Q,h,hu,hv,h2,u2,v2,np.int32(n),np.int32(m),np.float32(dt),dx,man)); h,h2=h2,h; hu,u2=u2,hu; hv,v2=v2,hv; t+=dt; k+=1
    if t>T_END-40 and k%10==0: acc[0]+=h; acc[1]+=hu; acc[2]+=hv; na+=1
    if k%4000==0: print(f"t {t:.0f} s  dt {dt:.4f}  volume {float(h.sum())*RES*RES:.0f} m3  max speed {.42*RES/dt:.1f}  wall {time.time()-t0:.0f} s",flush=True)
h,hu,hv=[a/na for a in acc]; u=cp.where(h>.002,hu/cp.maximum(h,.002),0); v=cp.where(h>.002,hv/cp.maximum(h,.002),0)
C=cp.zeros_like(h); D=cp.zeros_like(h); 
for _ in range(1500): foam(Gd,B,(z,h,u,v,C,D,np.int32(n),np.int32(m),np.float32(.025),dx)); C,D=D,C
h,u,v,C=[cp.asnumpy(a) for a in (h,u,v,C)]; np.savez(f"{WORK}/flow_{name}.npz",bed=bed,h=h,u=u,v=-v,foam=C,x0=x0,y1=y1)      # v positive to the north
wet=h>.01; print(name,"steps",k,"wet m2",int(wet.sum()*RES*RES),"depth pct 10 50 90 99",np.percentile(h[wet],[10,50,90,99]).round(3),"speed pct",np.percentile(np.hypot(u,v)[wet],[10,50,90,99]).round(2),"foam mean",C[wet].mean().round(3),f"{time.time()-t0:.0f} s")
