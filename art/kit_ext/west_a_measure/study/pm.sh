#!/bin/bash
# pm.sh job.json photo.jpg  : straighten a photograph
B=/private/tmp/claude-501/s/615895575180/scratchpad/landmarks/west-a; cd /Users/sickle/Coding/demos/far-above
tools/on2 tools/forge run "mkdir -p ~/scratch/west-a/ph && cat > ~/scratch/west-a/pm.py" < $B/bin/pm.py; tools/on2 tools/forge run "cat > ~/scratch/west-a/job.json" < $1
[ -n "${2:-}" ] && tools/on2 tools/forge run "cat > ~/scratch/west-a/ph/$(basename $2)" < $2
tools/on2 tools/forge run "\$GEO ~/scratch/west-a/pm.py ~/scratch/west-a/job.json" && tools/on2 tools/forge pull 'scratch/west-a/pm_*.jpg' $B/pm/
