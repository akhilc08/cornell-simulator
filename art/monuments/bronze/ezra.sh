#!/bin/bash
# Ezra, from posed photographs to a start surface (darkroom)
cd ~/scratch/bronze; A=~/far-above/art/monuments; M=~/scratch/monuments; SF=~/opt/bin/sf
$SF $A/measure.py ezra mvs fuse 2>&1 | grep -a "dense\|fused\|rror" ; cp $M/ezra/ezra.ply $M/ezra_strict.ply
$SF - <<'X'
import pycolmap,os,numpy as np
V=os.path.expanduser('~/scratch/monuments/ezra/dense'); o=pycolmap.StereoFusionOptions(); o.min_num_pixels=2; o.max_reproj_error=3.; o.max_depth_error=.02; o.max_normal_error=35
r=pycolmap.stereo_fusion(os.path.expanduser('~/scratch/monuments/ezra_loose.ply'),V,options=o,output_type='ply'); print('loose',len(r.points3D))
X
$SF $A/surface.py ezra $M/ezra_strict.ply,$M/ezra_loose.ply $M/ezra_s1 9 2>&1 | grep -v "^[IW]2"
./py $A/volume.py ezra $M/ezra_vol.npz 4 geometric; ./py $A/carve.py $M/ezra_vol.npz $M/ezra_s1.npz /tmp/xe.npz ezra_start.npz
./py $A/bronze/normals.py ezra | tail -n 1
./py $A/bronze/fit.py ezra ezra_start.npz ezra_f2.npz 5 | grep -v "px/m" | tail -n 5; echo DONE
