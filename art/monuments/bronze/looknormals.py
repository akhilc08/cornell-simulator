import sys, os, glob, numpy as np, cv2
B=os.path.expanduser('~/scratch/bronze'); w,n=sys.argv[1:3]; box=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None
d=np.load(f'{B}/{w}/n_{n}.npz'); im=cv2.imread(glob.glob(os.path.expanduser(f'~/scratch/monuments/{w}/dense/images/{n}*'))[0]); R=[im]
for k in ('fg','N'):
    a=d[k].astype('f4')
    if a.ndim==3: a=a/np.maximum(np.linalg.norm(a,axis=2,keepdims=True),1e-6); R.append(((a[:,:,::-1]*.5+.5)*255).clip(0,255).astype('u1'))
    else: R.append(np.repeat((a*255).clip(0,255).astype('u1')[...,None],3,2))
if box: x,y,W,H=box; R=[r[y:y+H,x:x+W] for r in R]
s=900/R[0].shape[0]; R=[cv2.resize(r,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC) for r in R]; cv2.imwrite(f'{B}/look.jpg',np.concatenate(R,1))
