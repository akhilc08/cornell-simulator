#!/bin/bash
# One long stream from a chosen byte offset of a chosen capture: stream.sh <capture> <offset> <out>. Resumes where it stopped.
# The archive seems to unpack the record from its start to reach an offset, and its gateway gives up after 120 s, so deep offsets fail and one stream has to run through.
C=$1; O=$2; F=$3; U=http://vision.soic.indiana.edu/disco_files/ArtsQuad_dataset.tar; SIZE=8718817280
for i in $(seq 300); do
  h=$(stat -c %s "$F" 2>/dev/null || echo 0); [ $((O+h)) -ge $SIZE ] && { echo COMPLETE; exit 0; }
  curl -sSf -L --connect-timeout 60 --speed-limit 500 --speed-time 300 -r $((O+h))-$((SIZE-1)) -w "$(date +%T) try $i from $((O+h)) http %{http_code} got %{size_download} first byte %{time_starttransfer}s speed %{speed_download}\n" "https://web.archive.org/web/${C}id_/$U" -o "$F.part" >> "$F.log" 2>&1; cat "$F.part" >> "$F" 2>/dev/null; rm -f "$F.part"
  sleep $((5 + RANDOM % 15))
done
