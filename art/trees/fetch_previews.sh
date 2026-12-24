#!/bin/bash
# Fetch small previews of the CC0 bark and leaf candidates, and make contact sheets to choose from.
set -u
mkdir -p ~/scratch/trees/prev/{ph,acg} && cd ~/scratch/trees/prev
UA="asset-fetch/1.0"
for k in bark_bluegum bark_brown_01 bark_brown_02 bark_platanus bark_willow bark_willow_02 chinese_cedar_bark chinese_hackberry_bark japanese_camphor_bark japanese_cedar_bark japanese_hackberry_bark japanese_sycamore japanese_zelkova_bark jolcham_oak_bark_01 knotted_pine_bark metasequoia_bark pine_bark sakura_bark tree_bark_03 trident_maple_bark; do
  [ -s ph/$k.png ] || curl -s -A "$UA" -o ph/$k.png "https://cdn.polyhaven.com/asset_img/primary/$k.png?height=400" &
done; wait
for i in $(seq -w 1 16); do k=Bark0$i; [ -s acg/$k.jpg ] || curl -sL -A "$UA" -o acg/$k.jpg "https://acg-media.struffelproductions.com/file/ambientCG-Web/media/thumbnail/512-JPG-242424/$k.jpg" & done
for i in $(seq -w 1 30); do k=LeafSet0$i; [ -s acg/$k.jpg ] || curl -sL -A "$UA" -o acg/$k.jpg "https://acg-media.struffelproductions.com/file/ambientCG-Web/media/thumbnail/512-JPG-242424/$k.jpg" & done; wait
montage -label '%t' ph/*.png -tile 7x -geometry 220x220+4+4 -background '#ddd' ../prev_ph.jpg
montage -label '%t' acg/Bark*.jpg -tile 6x -geometry 256x256+4+4 -background '#ddd' ../prev_acgbark.jpg
montage -label '%t' acg/LeafSet*.jpg -tile 6x -geometry 256x256+4+4 -background '#ddd' ../prev_leaf.jpg
ls -la ph acg | head -80
