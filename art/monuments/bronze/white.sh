#!/bin/bash
# White, from the fitted figure (fit.py: white_f2.npz) to the finished surface white_hi.npz. Darkroom.
set -e; cd ~/scratch/bronze; C=~/far-above/art/monuments/bronze; R="./py $C/refine.py white"
./py $C/relief.py white relief.npz rl.jpg
$R white_f2.npz white_low.npz 3 -.24,.74,-.68,.66,.15,1.10 6
$R white_f2.npz white_legs.npz 3 -1.14,-.04,-.68,.66,.15,1.34 6 60 2.2
$R white_f2.npz white_top.npz 2.8 -.50,.74,-.80,.80,.96,1.78 6 60 2.2
$R white_top.npz white_hands.npz 2 -.52,.02,-.62,.36,.96,1.30 8 35 2.6
./py $C/headwork.py white ears white_f2.npz white_f3.npz
$R white_f3.npz white_h0.npz 1.8 -.10,.50,-.22,.42,1.54,2.20 8 35 3.2
./py $C/headwork.py white eyes white_h0.npz white_head.npz
bash $C/compose_white.sh 2.5; ./py $C/tomesh.py white_c.npz white_hi.npz
