"""Autumn at its peak for the crowns of the quad: writes palette and fall colours from quad/index.json into quad/index2.json. The aerial photograph the colours came from was taken a week or two early (olive);
photographs from the ground show orange to rust. A tree keeps its own difference from its kind. Run in web/public/gen."""
import json,os,shutil,numpy as np
F='trees/quad/index.json'
D=json.load(open(F)); lum=np.array([.3,.6,.1])
O,RU,G,Y,RE=[.47,.142,.012],[.34,.075,.012],[.49,.225,.016],[.52,.33,.022],[.38,.040,.014]
# kind: colours with their share, how far turned (turn[0]), brown leaves (turn[3])
T={'red_oak':([(O,.5),(RU,.35),(G,.15)],.98,.10),'black_oak':([(O,.55),(G,.3),(RU,.15)],.96,.12),'pin_oak':([(RU,.5),(O,.5)],1.,.10),'shingle_oak':([(O,.6),(G,.4)],.95,.12),'white_oak':([(RU,.6),(O,.4)],.98,.14),'english_oak':([(G,1.)],.72,.2),
 'sugar_maple':([(O,.7),(RE,.3)],1.,.03),'red_maple':([(RE,.6),(O,.4)],1.,.04),'field_maple':([(Y,1.)],.8,.02),'sweetgum':([(RE,.4),(O,.6)],1.,.04),'zelkova':([(RU,.6),(O,.4)],1.,.08),'beech':([(G,.7),(O,.3)],.95,.14),'elm':([(Y,.7),(G,.3)],.9,.1),
 'linden':([(Y,1.)],.9,.1),'katsura':([(Y,.5),(G,.5)],.95,.08),'hickory':([(Y,.6),(G,.4)],1.1,.08),'cherry':([(O,.6),(RE,.4)],.98,.04),'magnolia':([(G,1.)],.85,.2),'buckeye':([(G,1.)],.8,.05),'small':([(O,.45),(G,.35),(RE,.2)],.92,.1),'plane':([(G,1.)],.8,.2)}
for k,(cs,t0,br) in T.items():
    if k not in D['kinds']: continue
    p=D['kinds'][k]['look']['palette']; a,b=np.array(cs[0][0]),np.array(cs[-1][0]); p['fall'][0]=(a*.9).round(4).tolist(); p['fall'][1]=((a+b)/2*.95).round(4).tolist(); p['fall'][2]=(np.array(p['fall'][2])*.35+np.array(G)*.45).round(4).tolist(); p['turn'][0]=t0; p['turn'][3]=br
    own=[np.array(t['fall'][:3]) for t in D['trees'] if t['key']==k and sum(t['fall'][:3])>.02]; mean=np.mean(own,0) if own else None; rng=np.random.default_rng(sum(map(ord,k)))
    for t in D['trees']:
        if t['key']!=k: continue
        u=(t['seed']*7.31)%1; c=None
        for col,s in cs:
            if u<s or col is cs[-1][0]: c=np.array(col); break
            u-=s
        f=np.array(t['fall'][:3])
        if mean is not None and f.sum()>.02: c=c*np.clip(f/mean,.72,1.35)**.6
        c=c*(1+(rng.random()-.5)*.16); t['fall']=c.round(4).tolist()+[.8]
json.dump(D,open('trees/quad/index2.json','w'),separators=(',',':')); print('peak colours for',len(D['trees']),'trees')
