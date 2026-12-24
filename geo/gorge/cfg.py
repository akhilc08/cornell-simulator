"""The gorges: regions, tiles and the column of rock beds. Campus frame, metres. Tiles are 32 m, named by floor(x/32), floor(y/32)."""
import numpy as np, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "water"))
RES=.25; TILE=32
REG={"fall":(-768,384,512,672),"casc":(-896,-640,768,-416),"home":(928,416,1312,736)}
WORK=os.path.expanduser("~/scratch/gorge"); DATA=os.path.expanduser("~/data/world/gorge"); GEN=os.path.expanduser("~/far-above/web/public/gen/gorge")
for d in (WORK,DATA,GEN): os.makedirs(d,exist_ok=True)
Z0,Z1=104.,264.
JOINT=np.radians(1.5)           # measured from the lidar: cliff faces here run within a few degrees of east-west and north-south
def beds(seed=5):
    """Boundaries from bottom to top. Returns z (n+1), hardness (n), unit id (n), bed id (n): thin laminae share the bed they belong to."""
    r=np.random.default_rng(seed); z=[Z0]; hard=[]; unit=[]; bed=[]; u=b=0
    while z[-1]<Z1:
        n=int(r.integers(4,12))                                   # soft shales below, one hard siltstone cap on top
        for i in range(n):
            t=float(np.clip(r.lognormal(np.log(.17),.45),.07,.5)); h=float(np.clip(r.normal(.36,.2),.0,.85)); m=max(1,int(round(t/.2)))
            for q in range(m): z.append(z[-1]+t/m); hard.append(h+r.normal(0,.02)); unit.append(u); bed.append(b)
            b+=1
        t=float(np.clip(r.lognormal(np.log(.34),.45),.14,.95)); h=float(np.clip(r.normal(.9,.09),.7,1.)); m=max(1,int(round(t/.22)))
        for q in range(m): z.append(z[-1]+t/m); hard.append(h+r.normal(0,.015)); unit.append(u); bed.append(b)
        b+=1; u+=1
    return np.array(z),np.array(hard),np.array(unit),np.array(bed)
def dip(x,y):
    """The beds are almost level (the crest of Ithaca Falls is wet from side to side), with a slight fall to the south and a gentle roll."""
    return .0015*y+.07*np.sin(x/173.+.7)*np.cos(y/140.)+.03*np.sin(x/61.+y/83.)
