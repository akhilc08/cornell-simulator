"""Middle level of one landmark, between the finest one and LOD1.
    1. FA_MID=1 in a tree of its own (art and web/public/gen linked or copied, gen/heroes an own folder):   python art/midbuild.py <slug>
    2. its weather map, in the same tree:                                                                   python art/weather/bake.py <slug> --size 1.3
    3. own names and the entry for mids.json:                                                               python art/midpack.py <slug> <that gen/heroes> <live manifest.json> <out>
It is the finest level drawn with the same random numbers, so every stone stays where it is, but thinned wherever the drawing code asks `g.mid`: no bevels, one face to a hewn stone,
coarser stain grids. Rooms and panes come from the coarse level; hardware under 12 cm is left out, lettering stays. NEVER run it in the live tree: step 1 writes <slug>.lod0.glb.
heroes.ts uses an entry only while its hash is that of the live landmark: rebuild the landmark, and this has to run again."""
import os,sys,re; os.environ["FA_MID"]="1"; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import numpy as np, build_hero as bh; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from kit import Building,export
def thin(b,B,least=.12):
    P,I=B["P"],B["I"]; _,v=np.unique((P*1000).round().astype(np.int64),axis=0,return_inverse=True); v=v.ravel(); r=np.r_[v[I[:,0]],v[I[:,1]]]; c=np.r_[v[I[:,1]],v[I[:,2]]]; n,lab=connected_components(coo_matrix((np.ones(len(r)),(r,c)),shape=(v.max()+1,)*2),False); l=lab[v[I[:,0]]]; T=P[I]; lo=np.full((n,3),9e9); hi=-lo
    for k in range(3): np.minimum.at(lo,l,T[:,k]); np.maximum.at(hi,l,T[:,k])
    let=np.array([str(b.g.src.get(int(k),"")).startswith(("letters", "words")) for k in B["K"]]); keep=((hi-lo).max(1)>=least)[l]|let; B["I"],B["K"]=I[keep],B["K"][keep]; print("small parts left out:",int((~keep).sum()),"triangles; letters kept:",int(let.sum())); return B
def main(slug,out):
    assert not os.path.exists(bh.GEN+"/manifest.json") or os.environ.get("FA_MID_TREE")=="1", "this looks like a live tree: "+bh.GEN+" (set FA_MID_TREE=1 in a tree of its own)"
    m=bh.load(slug); info=getattr(m,"INFO",{}); b=Building(slug,0,info); m.build(b); b.finish(); B=thin(b,export.buffers(b,cull=True)); c=Building(slug,1,info); m.build(c); c.finish()
    for a in ("clear_","room_","tint_"):
        if hasattr(c,a): setattr(b,a,getattr(c,a))
    os.makedirs(bh.GEN,exist_ok=True); print("opaque",len(B["I"]),"glass",len(B["gI"]),"KB",export.write(b,B,f"{bh.GEN}/{slug}.lod0.glb")//1024)
main(sys.argv[1],None)
