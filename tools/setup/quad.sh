#!/bin/bash
# Arts Quad photographs (Crandall, Owens, Snavely, Huttenlocher), full-resolution capture from the Internet Archive
mkdir -p ~/data/quad && cd ~/data/quad || exit 1
W=https://web.archive.org/web; H=http://vision.soic.indiana.edu/disco_files; SIZE=8631240107
( for i in $(seq 20); do curl -sSfL -C - -o results.zip $W/2020id_/$H/ArtsQuad_dataset_results.zip && break; sleep 5; done; unzip -qo results.zip -d results && echo RESULTS_OK ) &
for i in $(seq 200); do
  s=$(stat -c %s ArtsQuad_dataset.tar 2>/dev/null || echo 0); [ "$s" -ge $SIZE ] && break
  curl -sSfL --speed-limit 20000 --speed-time 60 -C - -o ArtsQuad_dataset.tar $W/20200713205836id_/$H/ArtsQuad_dataset.tar; sleep 4
done; wait; ls -la; echo QUAD_DONE
