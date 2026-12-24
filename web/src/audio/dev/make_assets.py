#!/usr/bin/env python3
"""Cuts, cleans, loops and levels the CC0 field recordings (Freesound previews in <src>/<id>.ogg) into web/src/audio/files.
  python make_assets.py <src folder> <out folder> [only name,name]
Loops: the file is [lead][loop][tail] and the sound is periodic across both seams, so a player may loop anywhere inside it and codec delay does not matter.
Birds and steps are packed into one file each, with a marker pulse at the start (to measure codec delay) and an index in index.json."""
import sys, os, json, subprocess, numpy as np
from scipy import signal
SR=48000; src,out=sys.argv[1],sys.argv[2]; only=sys.argv[3].split(',') if len(sys.argv)>3 else None; os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(3)
def load(i,ch=2): r=subprocess.run(['ffmpeg','-v','error','-i',f'{src}/{i}.ogg','-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,ch).T.astype(np.float64)
def hp(x,f,o=4): return signal.sosfiltfilt(signal.butter(o//2,f,'high',fs=SR,output='sos'),x)
def lp(x,f,o=4): return signal.sosfiltfilt(signal.butter(o//2,f,'low',fs=SR,output='sos'),x)
def shelf(x,f,db,high=True):   # gentle shelf in the frequency domain
    X=np.fft.rfft(x); w=np.fft.rfftfreq(x.shape[-1],1/SR); s=1/(1+(f/np.maximum(w,1))**2) if high else 1/(1+(w/f)**2); return np.fft.irfft(X*10**(db*s/20),x.shape[-1])
def lufs(x):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ac',str(x.shape[0]),'-ar',str(SR),'-i','-','-af','ebur128','-f','null','-'],input=np.float32(x.T).tobytes(),capture_output=True).stderr.decode(); import re
    v=re.findall(r'I:\s+(-?[\d.]+) LUFS',p); return float(v[-1])
def gate(x,amount=1.6,floor=.06,pct=25,noise=None):
    """Takes out steady background: each band is let through as far as it stands above its own quiet level."""
    n,h=2048,512; f,t,S=signal.stft(x,SR,'hann',n,n-h); M=np.abs(S); ref=M if noise is None else M[...,(t>=noise[0])&(t<noise[1])]; N=np.percentile(ref,pct,axis=-1,keepdims=True); N=signal.convolve(N,np.ones((1,)*(N.ndim-2)+(9,1))/9,'same')
    g=np.clip(1-(amount*N/(M+1e-9))**1.5,0,1); k=np.ones((1,)*(g.ndim-2)+(5,5))/25; g=signal.convolve(g,k,'same'); g=floor+(1-floor)*np.clip(g*1.25-.12,0,1); _,y=signal.istft(S*g,SR,'hann',n,n-h); return y[...,:x.shape[-1]]
def ride(x,keep=.5,win=5.0):
    """Holds slow swells back to a share of their size, so that a loop has no loud and no dead stretch."""
    e=np.sqrt(signal.fftconvolve((x**2).mean(0),np.hanning(int(win*SR))/np.hanning(int(win*SR)).sum(),'same').clip(1e-12)); g=(np.median(e)/e)**(1-keep); return x*np.clip(g,.25,4)
def loop(x,cross=3.0):
    """Periodic sound: the end is faded into what came before the beginning."""
    c=int(cross*SR); n=x.shape[-1]-c; a=np.linspace(0,1,c); fi,fo=np.sin(a*np.pi/2),np.cos(a*np.pi/2); y=x[...,c:].copy(); y[...,-c:]=y[...,-c:]*fo+x[...,:c]*fi; return y   # length n
def write(name,y,db,br):
    y=y*10**((db-lufs(np.concatenate([y,y],-1) if y.shape[-1]<SR*8 else y))/20); pk=np.abs(y).max()
    if pk>.89: y=np.tanh(y/.89*1.0)*.89/np.tanh(1.0) if pk<1.6 else y*.89/pk
    L=y.shape[-1]; lead=int(.15*SR); z=np.concatenate([y[...,-lead:],y,y[...,:lead*2]],-1); enc(name,z,br); META[name]=dict(loop=[lead/SR,round(L/SR,5)],lufs=db); print(f'{name:12s} {L/SR:6.1f} s  peak {20*np.log10(np.abs(y).max()):.1f} dB',flush=True)
def enc(name,z,br):
    ch=z.shape[0]; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac',str(ch),'-ar',str(SR),'-i','-','-c:a','libmp3lame','-b:a',f'{br}k','-ar',str(SR),f'{out}/{name}.mp3'],input=np.float32(z.T).tobytes(),check=True)
MF=f'{out}/index.json'; META=json.load(open(MF)) if os.path.exists(MF) else {}
def cut(i,a,b,ch=2): x=load(i,ch); return x[:,int(a*SR):int(b*SR)]
want=lambda n: only is None or n in only

# ---- beds ---- (rate: what the page decodes them to, to save memory)
def bed(name,y,db,br,rate): write(name,y,db,br); META[name]['rate']=rate
if want('leaves'): bed('leaves',loop(ride(hp(cut('575380',3,52),180),.62),4),-26,112,32000)                      # broadleaf canopy, natural gusts
if want('rustle'): bed('rustle',loop(ride(hp(cut('793516',3,32),700),.4,3),3),-26,112,32000)                     # dry beech leaves: the rattle of late autumn
if want('bare'): bed('bare',loop(ride(hp(cut('81794',28,77),70),.5),4),-26,96,24000)                             # wind through dry branches
if want('creek'): bed('creek',loop(hp(cut('236978',2,29),110),3),-26,112,32000)
if want('falls'): bed('falls',loop(hp(cut('717155',6,29),45),3),-26,96,24000)
if want('spray'): bed('spray',loop(hp(cut('623797',10,28),900),3),-26,112,32000)                                 # the hiss of falling water close by
if want('rain'): bed('rain',loop(ride(hp(cut('667775',8,37),150),.5),3),-26,112,32000)
if want('crickets'): bed('crickets',loop(ride(hp(cut('402733',100,129),1900,8),.3),3),-26,96,24000)              # Kingston, New York, midnight
if want('cricket'): bed('cricket',loop(ride(hp(lp(cut('522298',26,45,1),9000),2600,8),.4,3),1.5),-26,64,24000)   # one alone, for October
if want('peepers'): bed('peepers',loop(ride(hp(cut('394966',9,40),1500,8),.4,3),3),-26,80,24000)                 # small frogs by the pond, end of April
if want('voices'): bed('voices',loop(ride(hp(cut('407051',40,88),160),.55),4),-26,96,24000)                      # students on a college path
if want('crowd'): bed('crowd',loop(ride(hp(cut('455694',10,50),160),.5),4),-26,96,24000)                         # talk in a park, many people

# ---- one-shots, packed ----
def pack(name,items,br,ch=1,gap=.18):
    pos=.5; parts=[np.zeros((ch,int(.5*SR)))]; parts[0][:,int(.1*SR):int(.1*SR)+24]=.7; idx={}
    for k,y in items:
        y=np.atleast_2d(y); idx.setdefault(k,[]).append([round(pos,4),round(y.shape[1]/SR,4)]); parts+= [y,np.zeros((ch,int(gap*SR)))]; pos+=(y.shape[1]+int(gap*SR))/SR
    enc(name,np.concatenate(parts,1),br); META[name]=dict(mark=.1,items=idx); print(name,{k:len(v) for k,v in idx.items()},f'{pos:.1f} s')
def shape(y,a=.03,b=.12): n,m=int(a*SR),int(b*SR); y=y.copy(); y[:n]*=np.sin(np.linspace(0,np.pi/2,n))**2; y[-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2; return y
def bird(i,a,b,lo,hi,am=1.8,pk=.5,noise=None):
    x=load(i,1)[0]; A,B=max(0,a-1.2),min(len(x)/SR,b+1.2); y=x[int(A*SR):int(B*SR)]; y=lp(hp(y,lo),hi); y=gate(y,am,.03,30); y=y[int((a-A)*SR):int((b-A)*SR)]; return shape(y*pk/np.abs(y).max())
if want('birds'):
    B=[]
    for a,b in [(9.8,13.6),(20.4,24.8),(34.3,38.0),(46.6,51.0),(61.6,65.4),(75.9,79.8),(97.8,102.0),(116.0,120.4)]: B.append(('robin',bird('616529',a,b,1700,5200)))
    B.append(('cardinal',bird('737543',.12,3.95,1400,8200,1.3)))
    for a,b in [(14.0,18.0),(38.6,42.8),(65.6,69.9)]: B.append(('cardinal',bird('572738',a,b,1400,8200)))
    for a,b in [(4.6,8.8),(30.2,33.6)]: B.append(('cardinal',bird('616883',a,b,1600,8200)))
    for a,b in [(.95,2.35),(4.05,5.4),(8.1,9.4),(12.25,13.7),(16.75,17.45),(22.3,23.75)]: B.append(('jay',bird('572717',a,b,900,9000)))
    for a,b in [(1.1,2.5),(4.3,5.5),(7.05,8.45),(9.7,11.15),(17.45,18.8)]: B.append(('chickadee',bird('574255',a,b,2400,10500)))
    for a,b in [(1.05,3.15),(28.75,30.9)]: B.append(('chickadee',bird('616954',a,b,2400,10500)))
    for a,b in [(.75,1.95),(6.25,8.05),(14.55,16.35),(22.55,23.7)]: B.append(('crow',bird('616975',a,b,650,7000)))
    for a,b in [(1.2,3.2),(4.0,7.1),(7.6,9.9),(10.2,12.8)]: B.append(('crow',bird('673545',a,b,650,7000,1.2)))
    for a,b in [(1.45,4.0),(10.1,13.5),(21.7,24.3)]: B.append(('sparrow',bird('574402',a,b,2000,9000)))
    for a,b in [(1.1,4.1),(7.8,10.4),(13.2,16.4)]: B.append(('sparrow',bird('572722',a,b,2000,9000)))
    for a,b in [(3.0,5.35),(16.0,18.6),(24.7,26.8),(31.3,33.9)]: B.append(('whitethroat',bird('577332',a,b,2300,5200)))
    for a,b in [(5.6,7.9),(12.6,15.4)]: B.append(('whitethroat',bird('683955',a,b,2700,6500)))
    pack('birds',B,96)
if want('geese'):   # a skein going over: rises and fades by itself
    x=load('568803',1)[0][int(84*SR):int(142*SR)]; y=lp(hp(x,260),6500); y=gate(y,1.3,.08,20); y=shape(y*.6/np.abs(y).max(),4,8); enc('geese',y[None],64); META['geese']=dict(items={'geese':[[0,round(len(y)/SR,2)]]}); print('geese',len(y)/SR)

def steps(i,n,hpf,length,thr=2.6,lpf=None,gap=.28,pre=.018,skip=()):
    """The n cleanest separate footfalls of a walk: strong, and quiet before and after."""
    x=load(i,1)[0]; x=hp(x,hpf); x=lp(x,lpf) if lpf else x; e=np.sqrt(signal.fftconvolve(x**2,np.hanning(480)/np.hanning(480).sum(),'same').clip(1e-14)); d=np.log(e[::48]+1e-7); pk,_=signal.find_peaks(e[::48],height=np.median(e)*thr,distance=int(gap*1000)); C=[]
    for p in pk:
        a=p; 
        while a>p-90 and a>0 and e[a*48]>e[p*48]*.12: a-=1
        s=a*48-int(pre*SR); L=int(length*SR)
        if s<SR//4 or s+L+SR//10>len(x) or any(u<=s/SR<=v for u,v in skip): continue
        before=e[s-SR//12:s].mean(); after=e[s+L-SR//25:s+L+SR//25].mean(); C.append(((np.log(e[p*48])-.6*np.log(before+1e-6)-.4*np.log(after+1e-6)),s,L,e[p*48]))
    med=np.median([c[3] for c in C]); C=[c for c in C if .45*med<c[3]<2.2*med]; C.sort(reverse=True); pick=sorted(C[:n],key=lambda c:c[1]); R=[]
    for _,s,L,_ in pick:
        y=shape(x[s:s+L],.006,min(.16,length*.4)); y=gate(np.pad(y,2048),1.2,.1,15)[2048:2048+L]; R.append(y)
    k=np.sqrt(np.mean([np.mean(r**2) for r in R])); return [np.clip(r/k*(k/np.sqrt(np.mean(r**2)))**.6*.075,-.95,.95) for r in R]     # nearly even, not quite
if want('steps'):
    S=[]
    for k,a in [('path',('272259',10,60,.34)),('stone',('677069',8,70,.36)),('grass',('331167',9,70,.42)),('leaves',('636833',10,120,.5)),('dirt',('750797',10,60,.42)),('snow',('611277',10,60,.5)),('wood',('273375',9,55,.42))]:
        r=steps(*a); S+=[(k,y) for y in r]; print(k,len(r))
    pack('steps',S,112)
json.dump(META,open(MF,'w'),indent=0); print('total',round(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))/1e6,2),'MB')
