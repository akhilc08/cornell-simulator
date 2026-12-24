#!/bin/bash
# PNG layers -> four KTX2 texture arrays in gen/life. Usage: layers.sh layer_dir gen_dir
set -euo pipefail
export PATH=$HOME/opt/ktx/bin:$PATH LD_LIBRARY_PATH=$HOME/opt/ktx/lib:${LD_LIBRARY_PATH:-}
L=$1; G=$2; mapfile -t B < <(python3 -I -c "import json;[print(n) for n in json.load(open('$L/order.json'))['body']]"); mapfile -t H < <(python3 -I -c "import json;[print(n) for n in json.load(open('$L/order.json'))['hair']]")
lay() { p=$1; shift; for n in "$@"; do echo "$L/${p}_$n.png"; done; }
mk() { out=$1; fmt=$2; shift 2; enc=(); while [ "$1" != -- ]; do enc+=("$1"); shift; done; shift; ktx create --format $fmt --layers $# --generate-mipmap --mipmap-filter lanczos4 --assign-oetf $([[ $fmt == *SRGB ]] && echo srgb || echo linear) --assign-primaries bt709 "${enc[@]}" "$@" "$G/$out.part"; mv "$G/$out.part" "$G/$out"; ls -la "$G/$out" | awk '{print $5, $9}'; }
mk body.ktx2 R8G8B8_SRGB --encode basis-lz --clevel 2 --qlevel ${Q:-190} -- $(lay body "${B[@]}") &
mk head.ktx2 R8G8B8_SRGB --encode uastc --uastc-quality 2 --uastc-rdo --uastc-rdo-l 1.0 --zstd 18 -- $(lay head "${B[@]}") &
mk normal.ktx2 R8G8B8_UNORM --encode uastc --uastc-quality 2 --uastc-rdo --uastc-rdo-l 1.5 --zstd 18 -- $(lay nbody "${B[@]}") $(lay nhead "${B[@]}") &
mk hair.ktx2 R8G8B8A8_SRGB --encode uastc --uastc-quality 2 --uastc-rdo --uastc-rdo-l 1.0 --zstd 18 -- $(lay hair "${H[@]}") &
wait
