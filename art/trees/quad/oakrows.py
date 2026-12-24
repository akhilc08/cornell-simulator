"""Distant pictures of the red oaks. Picture 2 was made of an earlier red_oak_3, a forest tree of 26.7 m (its size record says so); the models were made anew after it. The table took it for today's red_oak_3 of 16.3 m
and stretched all that borrow it up to 1.64 times: tall brown columns without trunks. Every shape now takes the picture that is nearest to it, at its true size. Run in web/public/gen; species.json is kept as *.before-oakrows."""
import json,os,shutil
F='trees/species.json'
if not os.path.exists(F+'.before-oakrows'): shutil.copy(F,F+'.before-oakrows')
raw=open(F+'.before-oakrows').read(); S=json.loads(raw); R=S['impostor']['rows']; V={q['file']:q for q in S['species']['red_oak']['variants']}
SIZE={0:(V['red_oak_1']['r'],V['red_oak_1']['h']),1:(V['red_oak_2']['r'],V['red_oak_2']['h']),2:(V['red_oak_4']['r'],V['red_oak_4']['h'])}      # what the pictures really show: r, h
assert abs(2*S['impostor']['size'][2][0]/V['red_oak_4']['h']-1)<.03
for f,l in (('red_oak_3',1),('red_oak_4',2),('red_oak_5',1),('red_oak_6',0)):
    q=V[f]; old=R[q['impostor']]; R[q['impostor']]=[l,round(q['r']/SIZE[l][0],4),round(q['h']/SIZE[l][1],4)]; print(f,'h',q['h'],old,'->',R[q['impostor']])
json.dump(S,open(F,'w'),separators=(',',':') if raw[:200].find(': ')<0 else None)
