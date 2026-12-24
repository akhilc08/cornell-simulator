#!/bin/bash
# Ezra, from the fitted surface (ezra.sh: ezra_f2.npz) to the finished one ezra_hi.npz. Darkroom. First set the odd cameras: ./py silhouette.py ezra 2542 2543 2538 4140 1859
set -e; cd ~/scratch/bronze; C=~/far-above/art/monuments/bronze; R="./py $C/refine.py ezra"
./py $C/ezra_head.py make ezra_heade.npz 1.8
./py $C/ezra_start.py start ezra_f2.npz ezra_p.npz; $R ezra_p.npz ezra_up.npz 3 -.42,.66,-.92,.62,.80,2.50 8 60 1.3      # sleeves and shoulders
./py $C/ezra_body.py start ezra_b.npz 3.5
$R ezra_b.npz ezra_l2.npz 3 -.42,.66,-.62,.68,.17,1.40 6 28 1.6; $R ezra_b.npz ezra_u2.npz 3 -.36,.66,-.92,.62,1.20,2.52 6 28 1.6
./py $C/ezra_body.py final ezra_l2.npz ezra_u2.npz -- ezra_c.npz 2.6; ./py $C/tomesh.py ezra_c.npz ezra_hi.npz --fill
