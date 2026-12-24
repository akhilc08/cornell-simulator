"""Slim conifers of under 7 m in the quad that the lidar list calls Austrian pine: squeezed to a third of its width, a pine shows its needle tufts as hands on a pole. They get the dense, slim shape of an arborvitae. Run in web/public/gen; trees.bin is kept as *.before-court. usage: court.py [species]"""
import json,os,shutil,sys,numpy as np
F='trees/trees.bin'; to=sys.argv[1] if len(sys.argv)>1 else 'arborvitae'
if not os.path.exists(F+'.before-court'): shutil.copy(F,F+'.before-court')
T=json.load(open('trees/trees.json')); b=np.frombuffer(open(F+'.before-court','rb').read(),np.uint8).copy(); a=b[:T['count']*24].reshape(-1,24); u=lambda o:a[:,o].astype(int)|(a[:,o+1].astype(int)<<8)
x=T['origin'][0]+u(0)*.1; y=T['origin'][1]+u(2)*.1; h=a[:,6]*.2; r=a[:,7]*.06; m=(x>-60)&(x<160)&(y>20)&(y<400)&(h<7)&(r/h<.25)&(a[:,9]==T['species'].index('austrian_pine'))
a[m,9]=T['species'].index(to); open(F,'wb').write(b.tobytes()); print(int(m.sum()),'trees',[(round(float(p),1),round(float(q),1)) for p,q in zip(x[m],y[m])],'->',to)
