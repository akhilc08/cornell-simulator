#!/bin/bash
# impostor PNGs -> gen/trees/impostor-{a,b,c}.ktx2 texture arrays. Basis LZ (small files: about 0.5 MB per tree); FMT=uastc for the large, better one.
set -eu; cd ~/scratch/trees/imp/png; O=~/far-above/web/public/gen/trees
one() { k=$1; l=$(ls $k.*.000.png | wc -l); n=$(ls $k.0.*.png | wc -l); fs=$(for v in $(seq 0 $((l-1))); do ls $k.$v.*.png; done)
  if [ "${FMT:-}" = uastc ]; then e="--encode uastc --uastc-quality 2 --uastc-rdo --uastc-rdo-l 1.5 --zstd 19"; else e="--encode basis-lz --clevel 2 --qlevel 225 --no-endpoint-rdo --no-selector-rdo"; fi
  ~/opt/ktx/bin/ktx create --format R8G8B8A8_UNORM --assign-tf linear --assign-primaries bt709 --layers $n --levels $l $e --threads 8 $fs $O/impostor-$k.ktx2.tmp && mv $O/impostor-$k.ktx2.tmp $O/impostor-$k.ktx2 && ls -la $O/impostor-$k.ktx2; }
export -f one; export O FMT; printf 'a\nb\nc\n' | xargs -P 3 -I{} bash -c 'one {}'
