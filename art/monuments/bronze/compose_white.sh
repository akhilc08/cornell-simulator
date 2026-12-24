#!/bin/bash
cd ~/scratch/bronze; C=~/far-above/art/monuments/bronze; ./py $C/compose.py white white_f2.npz white_c.npz white_low.npz white_legs.npz white_top.npz white_hands.npz white_head.npz --vox ${1:-3}
