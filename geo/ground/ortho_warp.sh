#!/bin/bash
# Mosaic each flight year and warp it into the campus frame (metres, origin at McGraw Tower) over CORE.
#   ~/data/ortho/<year>.tif   uint8, bands R G B (NIR), tiled, with overviews
# System GDAL is used because the conda build has no JPEG2000 driver.
set -e; D=$HOME/data/ortho; cd $D
S="+proj=tmerc +lat_0=42.44757626 +lon_0=-76.48505048 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
one() { y=$1; r=$2
  /usr/bin/gdalbuildvrt -q -overwrite src/$y.vrt src/$y/*.jp2
  /usr/bin/gdalwarp -q -overwrite -t_srs "$S" -te -1500 -1500 2000 1500 -tr $r $r -r cubic -multi -wo NUM_THREADS=4 -wm 2000 -co TILED=YES -co COMPRESS=DEFLATE -co PREDICTOR=2 -co BIGTIFF=YES -co NUM_THREADS=4 src/$y.vrt $y.tif
  /usr/bin/gdaladdo -q -r average $y.tif 2 4 8 16
  /usr/bin/gdal_translate -q -b 1 -b 2 -b 3 -outsize 3500 3000 -r average -of JPEG $y.tif preview_$y.jpg; echo $y done; }
for a in "2023 0.25" "2018 0.25" "2015 0.25" "2012 0.15" "2007 0.15"; do one $a & done; wait; ls -la $D/*.tif; echo WARP_DONE
