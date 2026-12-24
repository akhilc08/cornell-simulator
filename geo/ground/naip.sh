#!/bin/bash
# USDA NAIP (public domain) from Microsoft's open STAC mirror: leaf-on summer and peak-autumn flights over campus, warped to the campus frame.
#   ~/data/ortho/naip_<year>.tif   uint8, R G B NIR, 0.5 m
D=$HOME/data/ortho; mkdir -p $D/src/naip; cd $D
S="+proj=tmerc +lat_0=42.44757626 +lon_0=-76.48505048 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
TOK=$(curl -s https://planetarycomputer.microsoft.com/api/sas/v1/token/naip | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
B=https://naipeuwest.blob.core.windows.net/naip/v002/ny
get() { y=$1; dir=$2; shift 2; mkdir -p src/naip/$y; for t in "$@"; do f=src/naip/$y/$(basename $t).tif; [ -s $f ] || curl -s -m 600 -o $f "$B/$y/$dir/42076/$t.tif?$TOK"; done
  /usr/bin/gdalwarp -q -overwrite -t_srs "$S" -te -1500 -1500 2000 1500 -tr 0.5 0.5 -r cubic -multi -wo NUM_THREADS=4 -co TILED=YES -co COMPRESS=DEFLATE -co PREDICTOR=2 -co NUM_THREADS=4 src/naip/$y/*.tif naip_$y.tif
  /usr/bin/gdal_translate -q -b 1 -b 2 -b 3 -outsize 3500 3000 -r average -of JPEG naip_$y.tif preview_naip_$y.jpg; echo naip $y; }
get 2024 ny_060cm_2024 m_4207637_{sw,nw}_18_060_20241018 m_4207636_{se,ne}_18_060_20241018 &
get 2022 ny_060cm_2022 m_4207637_{sw,nw}_18_060_20221021 m_4207636_{se,ne}_18_060_20221021 &
get 2021 ny_060cm_2021 m_4207637_{sw,nw}_18_060_20211028 m_4207636_{se,ne}_18_060_20210824 &
get 2019 ny_60cm_2019 m_4207637_{sw,nw}_18_060_20190918 m_4207636_{se,ne}_18_060_20190918 &
get 2015 ny_050cm_2015 m_4207637_{sw,nw}_18_h_20150622 m_4207636_{se,ne}_18_h_20150724 &
wait; ls -la $D/naip_*; echo NAIP_DONE
