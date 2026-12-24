#!/bin/bash
# raw source data: lidar, elevation, Arts Quad photos
mkdir -p ~/data/lidar ~/data/quad ~/data/raw; cd ~/data
B=https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/NY_FingerLakes_2020_A20/NY_FingerLakes_1_2020/LAZ
for n in 3765 3780 3795; do for e in 069800 069950 070100; do
 f=USGS_LPC_NY_FingerLakes_2020_A20_u_$n$e.laz; [ -s lidar/$f ] || curl -sSf -o lidar/$f $B/$f & done; done; wait
ls -la lidar | awk '{print $5,$9}'; echo LIDAR_DONE
