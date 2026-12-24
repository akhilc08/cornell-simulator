import sys,cv2,numpy as np
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f);P=[]
    while True:
        ok,i=c.read()
        if not ok: break
        P.append(cv2.cvtColor(cv2.resize(i,(320,180) if i.shape[1]>i.shape[0] else (180,320),interpolation=3),6).astype(np.float32))
    d=np.array([abs(a-b).mean() for a,b in zip(P,P[1:])]); m=np.array([np.median(d[max(0,i-8):i+9]) for i in range(len(d))]); r=d/(m+.3); hot=[(round((i+1)/60,2),round(float(r[i]),1)) for i in range(len(d)) if r[i]>1.7]; same=int((d<.02).sum()); print(f,len(P),'cuts or jumps:',hot,'| repeated pictures:',same)
