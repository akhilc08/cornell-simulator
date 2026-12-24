#!/bin/bash
# PNG mips in ~/scratch/quadtrees/tex -> KTX2 in gen/trees/quad/tex.   usage: pack_leaf.sh [name...]   for example leaf_oak_a
set -u; T=~/scratch/quadtrees/tex; O=~/far-above/web/public/gen/trees/quad/tex; mkdir -p $O; cd $T
one() { n=$1; case $n in *a) f="--format R8G8B8A8_SRGB --assign-tf srgb";; *) f="--format R8G8B8A8_UNORM --assign-tf linear";; esac
  l=$(ls $n.*.png | wc -l); fs=$(for i in $(seq 0 $((l-1))); do echo $n.$i.png; done)
  ~/opt/ktx/bin/ktx create $f --assign-primaries bt709 --levels $l --encode uastc --uastc-quality 2 --uastc-rdo --uastc-rdo-l 1.0 --zstd 19 --threads 2 $fs $O/$n.ktx2.tmp && mv $O/$n.ktx2.tmp $O/$n.ktx2 && echo "$n $(stat -c %s $O/$n.ktx2)"; }
export -f one; export T O
if [ $# -gt 0 ]; then printf '%s\n' "$@"; else ls *.0.png | sed 's/\.0\.png$//'; fi | xargs -P 6 -I{} bash -c 'one {}'
