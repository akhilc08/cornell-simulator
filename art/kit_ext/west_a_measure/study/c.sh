#!/bin/bash
# c.sh <refs-relative photo or absolute> x0 y0 x1 y1 scale outname [step]
B=/private/tmp/claude-501/s/615895575180/scratchpad/landmarks/west-a; f=$1; [ -f "$f" ] || f=/Users/sickle/Coding/demos/far-above/data/refs/$1; [ -f "$f" ] || f=$B/$1; python3 $B/bin/crop.py "$f" $2 $3 $4 $5 $6 $B/$7 ${8:-20}
