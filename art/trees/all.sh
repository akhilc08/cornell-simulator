#!/bin/bash
# Grow every variant, or those of the species given, 10 at a time. all.sh [species...]
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1; $GEO -c "import tree" 2>/dev/null
$GEO -c "
import sys; from species import SPECIES
for k, s in SPECIES.items():
    if len(sys.argv) < 2 or k in sys.argv[1:]:
        for i in range(len(s['v'])): print(k, i + 1)" "$@" | xargs -P 10 -L 1 sh -c '$GEO tree.py $0 $1 2>&1 | tail -1'
