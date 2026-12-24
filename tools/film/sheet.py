import sys,glob,cv2,numpy as np
# sheet.py out.jpg columns width dir...
o,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); rows=[]
for d in sys.argv[4:]:
    F=sorted(glob.glob(f"out/{d}/*.jpg")); 
    if not F: print("none",d); continue
    I=[cv2.imread(F[i]) for i in np.linspace(0,len(F)-1,n).astype(int)]; h=int(I[0].shape[0]*w/I[0].shape[1]); I=[cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA) for i in I]; cv2.putText(I[0],d.split('/')[-1],(8,26),0,.8,(255,255,255),4); cv2.putText(I[0],d.split('/')[-1],(8,26),0,.8,(0,0,0),2); rows.append(np.hstack(I))
m=max(r.shape[1] for r in rows); cv2.imwrite(o,np.vstack([np.pad(r,((0,0),(0,m-r.shape[1]),(0,0))) for r in rows]),[1,88])
