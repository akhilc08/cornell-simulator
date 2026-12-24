#!/bin/bash
# Patient download of the Arts Quad photographs. The Internet Archive needs minutes before the first byte
# of an 8.6 GB record arrives, so there is no speed limit here, only a long wait and a retry.
#   photo/fetch_quad.sh <capture> <out>
mkdir -p ~/data/quad && cd ~/data/quad || exit 1
C=$1; O=$2; U=http://vision.soic.indiana.edu/disco_files/ArtsQuad_dataset.tar
for i in $(seq 40); do
  echo "$(date +%T) try $i capture $C have $(stat -c %s "$O" 2>/dev/null || echo 0)"
  curl -sSfL --connect-timeout 60 --max-time 21600 -C - -o "$O" -w '%{http_code} %{size_download} bytes %{time_starttransfer}s to first byte %{speed_download} B/s\n' "https://web.archive.org/web/${C}id_/$U" && { echo DONE; exit 0; }
  sleep 15
done; echo GAVE_UP
