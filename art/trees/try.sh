#!/bin/bash
# Try seeds: try.sh <key> <variant> <seed>...   writes raw/try_<key>_<variant>_<seed>.*
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1; k=$1; v=$2; shift 2
printf '%s\n' "$@" | xargs -P 8 -I{} sh -c "\$GEO tree.py $k $v {} try_${k}_${v}_{} 2>&1 | tail -1"
