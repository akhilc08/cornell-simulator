"""Path-traced look at the raw rock: look.py out.jpg ex ey ez tx ty tz [fov] [reach] [w h]   (campus metres)"""
import sys, glob, os, numpy as np, mitsuba as mi
from cfg import *
mi.set_variant("cuda_ad_rgb")
out=sys.argv[1]; e=np.array(list(map(float,sys.argv[2:5]))); t=np.array(list(map(float,sys.argv[5:8]))); fov=float(sys.argv[8]) if len(sys.argv)>8 else 60; reach=float(sys.argv[9]) if len(sys.argv)>9 else 120; w,h=(int(sys.argv[10]),int(sys.argv[11])) if len(sys.argv)>11 else (1280,800)
sc={"type":"scene","integrator":{"type":"path","max_depth":4},"sensor":{"type":"perspective","fov":fov,"fov_axis":"x","near_clip":.1,"far_clip":3000,"to_world":mi.ScalarTransform4f().look_at(origin=e.tolist(),target=t.tolist(),up=[0,0,1]),"film":{"type":"hdrfilm","width":w,"height":h},"sampler":{"type":"independent","sample_count":64}},
"sky":{"type":"constant","radiance":{"type":"rgb","value":[.5,.62,.85]}},"sun":{"type":"directional","direction":[float(v) for v in os.environ.get("SUN","-.55,.45,-.7").split(",")],"irradiance":{"type":"rgb","value":[3.4,3.1,2.6]}}}
n=0
for f in glob.glob(f"{WORK}/tiles/*.npz"):
    b=os.path.basename(f)[:-4].split("_"); tx,ty=int(b[1]),int(b[2]); c=np.array([tx*32+16,ty*32+16])
    if np.linalg.norm(c-e[:2])>reach and np.linalg.norm(c-t[:2])>reach: continue
    z=np.load(f); m=mi.Mesh(b[0]+str(tx)+"_"+str(ty),len(z["P"]),len(z["I"]),has_vertex_normals=False,has_vertex_texcoords=False); p=mi.traverse(m); p["vertex_positions"]=z["P"].ravel(); p["faces"]=z["I"].ravel(); p.update()
    pr=mi.Properties(); m.write_ply(f"/dev/shm/r_{b[1]}_{b[2]}.ply"); sc[f"t{n}"]={"type":"ply","filename":f"/dev/shm/r_{b[1]}_{b[2]}.ply","face_normals":True,"bsdf":{"type":"twosided","b":{"type":"diffuse","reflectance":{"type":"rgb","value":[.26,.24,.2]}}}}; n+=1
print(n,"tiles"); im=mi.render(mi.load_dict(sc)); mi.util.write_bitmap(out,im); [os.remove(f) for f in glob.glob("/dev/shm/r_*.ply")]
