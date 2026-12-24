"""Tighter packs of the quad trees, format 2 (read by unpack2 in quad-mesh.ts). Reads the format 1 files, writes
  trees/quad/start2.qp   light skeletons of the trees that the start view shows or that stand within 120 m of it
  trees/quad/rest2.qp    those of all others
  trees/quad/near2/<id>.qt   the full skeleton of one tree
File (gzip): uint32 length of the JSON head, the head, then byte planes over all trees of the file. Head: v, s (metres of one step), trees [[head, chains, nodes]..], planes [[name, bytes]..].
Per chain: count, limb, order, pr (radius code), pd (2), f (first node: step from the first node of the chain before, zigzag, low bytes then high bytes, x y z). Per node: d (step along the chain, the same way, x y z),
r (radius code 16*log2(r/2e-5), step along the chain), ao and swing (steps along the chain, coarser), n (2, coarser, steps along the chain).
Bends smaller than TOL are left out. Branches that run into a building (outlines of gen/greybox.json) end at the wall, with everything that grows on them; a building whose outline holds the foot of the tree does not count.
usage: repack.py [web/public/gen/trees/quad]"""
import numpy as np, json, gzip, glob, os, sys, math
G=sys.argv[1] if len(sys.argv)>1 else 'web/public/gen/trees/quad'
EYE=(56.2,205.4); LOOK=(0,205.4); HALF=58                                           # the start, where it looks, half the width of the picture plus a margin, degrees
def read(b):
    n=int(np.frombuffer(b[:4],'<u4')[0]); h=json.loads(b[4:4+n]); return h,{k:np.frombuffer(b,t,c,4+n+o) for k,t,o,c in h['arrays']}
DEEP=.45; WOOD=('x','y','z','r','ao','swing')                                        # how far inside an outline a branch may be: outlines are not exact to the centimetre
def houses(f):
    H=[]
    for b in json.load(open(f)):
        q=np.array(b['p'],float)
        if len(q)>2 and q[:,0].max()>-140 and q[:,0].min()<270 and np.abs(q[:,1]).min()<500: H.append((q,b['t'],np.r_[q.min(0),q.max(0)]))
    return H
def inside(q,X,Y):
    a,b=q[:,0],q[:,1]; c,d=np.roll(a,1),np.roll(b,1); x,y=X[:,None],Y[:,None]
    with np.errstate(divide='ignore',invalid='ignore'): return (((b>y)!=(d>y))&(x<(c-a)*(y-b)/(d-b)+a)).sum(1)%2==1
def deep(q,X,Y,m): return np.all([inside(q,X+u*m,Y+v*m) for u,v in ((0,0),(1,0),(-1,0),(0,1),(0,-1))],0)
LOST={}
def cut(h,A,H):
    """the tree without the wood that is inside a building"""
    fx,fy,fz=h['foot'][:3]; R=h.get('r',12)+6; cnt=A['count'].astype(int); st=np.r_[0,np.cumsum(cnt)]; D=np.stack([A[k].astype(np.int64) for k in 'xyz'],1); P=np.concatenate([np.cumsum(D[st[c]:st[c+1]],0) for c in range(len(cnt))])*1e-3
    X,Y,Z=fx+P[:,0],fy-P[:,2],fz+P[:,1]; bad=np.zeros(len(P),bool)
    for q,top,bb in H:
        if bb[2]<fx-R or bb[0]>fx+R or bb[3]<fy-R or bb[1]>fy+R or inside(q,np.array([fx]),np.array([fy]))[0]: continue
        k=np.nonzero(~bad&(X>bb[0])&(X<bb[2])&(Y>bb[1])&(Y<bb[3])&(Z<top-.4))[0]
        if len(k): bad[k]=deep(q,X[k],Y[k],DEEP)
    bad&=np.repeat(A['order'],cnt)>0                                                   # never the trunk
    if not bad.any(): return h,A
    from scipy.spatial import cKDTree
    rad=A['r']*2e-5; end=st[1:].copy(); T=cKDTree(P[st[:-1]]); new=[]
    for c in np.unique(np.searchsorted(st,np.nonzero(bad)[0],'right')-1): e=st[c]+int(np.argmax(bad[st[c]:st[c+1]])); end[c]=e if e-st[c]>1 else st[c]; new.append(c)
    while new:                                                                         # what stood on removed wood goes too, and what stood on that
        Q=[]
        for c in new:
            a,b,e=st[c],st[c+1],end[c]; i=np.arange(max(e-1,a),b); q=np.c_[P[i],rad[i]]; Q+=[q[:-1]+(q[1:]-q[:-1])*t for t in (.25,.5,.75,1)]+([q[:1]] if e==a else [])
        Q=np.concatenate(Q); hit=np.unique(np.array([c for L in T.query_ball_point(Q[:,:3],Q[:,3]+.03) for c in L],int)); new=[c for c in hit if A['order'][c] and end[c]>st[c] and c not in new]
        for c in new: end[c]=st[c]
    keep=np.zeros(len(P),bool)
    for c in range(len(cnt)): keep[st[c]:end[c]]=True
    if (~keep&~bad).mean()>.15:                                                        # too much of the crown that one sees would go with it: only what is mostly inside
        share=np.add.reduceat(bad.astype(float),st[:-1])/cnt; keep=np.repeat(share<.5,cnt)
    n=np.array([keep[st[c]:st[c+1]].sum() for c in range(len(cnt))]); ok=n>0; B={}
    for k,v in A.items():
        m=len(v)//len(P) if len(v)%len(P)==0 and k in WOOD+('n',) else 0
        if m: B[k]=v.reshape(len(P),-1)[keep].reshape(-1)
        else: B[k]=v.reshape(len(cnt),-1)[ok].reshape(-1)
    B['count']=n[ok].astype(A['count'].dtype); LOST[h['id']]=(int(len(P)),int(keep.sum()),int((~keep&~bad).sum())); g=dict(h); g['chains']=int(ok.sum()); g['nodes']=int(keep.sum()); return g,B
zz=lambda a:np.where(a>=0,2*a,-2*a-1).astype(np.int64)
def simplify(P,R,tol):
    """indices of the nodes that stay: Douglas and Peucker in space, with radius"""
    n=len(P); keep=np.zeros(n,bool); keep[0]=keep[-1]=True; st=[(0,n-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        d=P[b]-P[a]; L=d@d; t=np.clip((P[a+1:b]-P[a])@d/L,0,1) if L>0 else np.zeros(b-a-1); e=np.linalg.norm(P[a+1:b]-P[a]-t[:,None]*d,axis=1)+1.5*np.abs(R[a+1:b]-(R[a]+t*(R[b]-R[a]))); k=int(e.argmax())
        if e[k]>tol*max(1.,R[a+1+k]/.02): keep[a+1+k]=True; st+=[(a,a+1+k),(a+1+k,b)]
    return np.nonzero(keep)[0]
def pack(items,s,tol,out,sh=2,nq=6):
    C={k:[] for k in ('count','limb','order','pr','pd','f')}; N={k:[] for k in ('d','r','ao','swing','n')}; T=[]; before=after=0
    rc=lambda r:np.clip(np.round(16*np.log2(np.maximum(r,2e-5)/2e-5)),0,255).astype(int)
    for h,A in items:
        cnt=A['count'].astype(int); st=np.r_[0,np.cumsum(cnt)]; D=np.stack([A[k].astype(np.int64) for k in 'xyz'],1); last=np.zeros(3,int); nodes=0; pd=A['pd'].reshape(-1,2); nn=A['n'].reshape(-1,2)
        for c in range(len(cnt)):
            a,b=st[c],st[c+1]; P=np.cumsum(D[a:b],0)*1e-3; R=A['r'][a:b]*2e-5; k=simplify(P,R,tol) if tol else np.arange(b-a)
            while len(k)>255: k=np.r_[k[:-1][::2],k[-1]]
            Q=np.round(P[k]/s).astype(int); F=Q[0]-last; last=Q[0]; q=rc(R[k]); ao=A['ao'][a:b][k].astype(int)>>sh; sw=A['swing'][a:b][k].astype(int)>>sh; nm=np.round(nn[a:b][k]/nq).astype(int)
            C['count'].append(len(k)); C['limb'].append(A['limb'][c]); C['order'].append(A['order'][c]); C['pr'].append(rc(np.array([A['pr'][c]*2e-5]))[0]); C['pd'].append(np.round(pd[c]/4).astype(int)); C['f'].append(F)
            N['d'].append(np.diff(Q,axis=0,prepend=Q[:1])); N['r'].append(np.diff(q,prepend=0)); N['ao'].append(np.diff(ao,prepend=0)); N['swing'].append(np.diff(sw,prepend=0)); N['n'].append(np.diff(nm,axis=0,prepend=np.zeros((1,2),int))); nodes+=len(k); before+=b-a
        T.append([{k:v for k,v in h.items() if k!='arrays'},len(cnt),nodes]); after+=nodes
    pl=[]
    def two(name,a): z=zz(a); pl.append((name+'0',(z&255).astype('u1').T.ravel())); pl.append((name+'1',(z>>8).astype('u1').T.ravel()))
    one=lambda name,a:pl.append((name,np.asarray(a).astype('u1').T.ravel()))
    one('count',C['count']); one('limb',C['limb']); one('order',C['order']); one('pr',C['pr']); one('pd',zz(np.array(C['pd']))); two('f',np.array(C['f'])); two('d',np.concatenate(N['d'])); one('r',np.concatenate(N['r'])&255); one('ao',zz(np.concatenate(N['ao']))); one('swing',zz(np.concatenate(N['swing']))); one('n',zz(np.concatenate(N['n'])))
    j=json.dumps(dict(v=2,s=s,sh=sh,nq=nq,trees=T,planes=[[k,len(a)] for k,a in pl]),separators=(',',':')).encode(); j+=b' '*(-len(j)%4); z=gzip.compress(np.array([len(j)],'<u4').tobytes()+j+b''.join(a.tobytes() for _,a in pl),9,mtime=0); os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(z); return before,after,len(z)
H=houses(os.path.join(G,'../../greybox.json')); b=gzip.open(G+'/far.qp').read(); n=int(np.frombuffer(b[:4],'<u4')[0]); L=json.loads(b[4:4+n]); S,Rr=[],[]
for i,o,l in L:
    h,A=read(b[4+n+o:4+n+o+l]); h,A=cut(h,A,H); x,y=h['foot'][0]-EYE[0],h['foot'][1]-EYE[1]; d=math.hypot(x,y); a=abs((math.degrees(math.atan2(y,x)-math.atan2(LOOK[1]-EYE[1],LOOK[0]-EYE[0]))+180)%360-180); (S if d<120 or a<HALF+math.degrees(math.atan2(h['r']+4,max(d,1))) else Rr).append((h,A))
for nm,I in (('start2.qp',S),('rest2.qp',Rr)): p=pack(I,.007,.010,G+'/'+nm,3,10); print('K',nm,len(I),'trees, nodes %d to %d, %.2f MB'%(p[0],p[1],p[2]/1e6))
print('K cut at walls:',len(LOST),'trees',sorted(((round(1-b/a,3),round(o/a,3),i) for i,(a,b,o) in LOST.items()),reverse=True)[:12],'(all wood lost, of it outside the walls)')
if '--near' in sys.argv:
    from concurrent.futures import ProcessPoolExecutor
    def one(f): h,A=cut(*read(gzip.open(f).read()),H); p=pack([(h,A)],.001,.0012,G+'/near2/'+os.path.basename(f)); return os.path.getsize(f),p[2]
    with ProcessPoolExecutor() as ex: Z=list(ex.map(one,sorted(glob.glob(G+'/*.qt')),chunksize=4))
    print('K near',len(Z),'files, %.1f to %.1f MB, largest %.2f'%(sum(a for a,_ in Z)/1e6,sum(b for _,b in Z)/1e6,max(b for _,b in Z)/1e6))
