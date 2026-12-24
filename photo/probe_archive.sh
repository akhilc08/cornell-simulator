#!/bin/bash
# Ask the Internet Archive, patiently and one request at a time, whether any later capture of the tarball will serve a byte range.
U=http://vision.soic.indiana.edu/disco_files/ArtsQuad_dataset.tar
for i in $(seq 200); do for c in 20200713205836 20201027234807 20230510163216; do
  r=$(curl -sS -m 300 -L -r 1500000000-1500999999 -o /tmp/probe_$c.bin -w '%{http_code} %{size_download} %{time_starttransfer}' "https://web.archive.org/web/${c}id_/$U" 2>&1 | tail -1)
  echo "$(date +%T) $c $r"; case "$r" in "206 1000000"*) echo "GOOD $c"; exit 0;; esac; sleep 20
done; sleep 60; done
