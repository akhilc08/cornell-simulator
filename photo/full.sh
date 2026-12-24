#!/bin/bash
# The whole chain on all photographs: features, labels, pairs, matches, database, cameras.
cd ~/far-above; sp=~/opt/bin/sp; sf=~/opt/bin/sf; date
$sp photo/feats.py extract 2>&1 | tail -1; date
$sf photo/sfm.py pairs 2>&1 | tail -1
($sp photo/masks.py 2>&1 | tail -1; date) &
$sp photo/feats.py match 2>&1 | tail -1; date
$sf photo/sfm.py importdb 2>&1 | grep -v "^[IWE][0-9]"; date
cp ~/data/quad/sfm/cams.npz ~/data/quad/sfm/cams_2074.npz
$sp photo/gba.py --init ~/data/quad/sfm/cams_2074.npz --out cams_full.npz 2>&1 | grep -v "Warn\|def set"; wait; date
