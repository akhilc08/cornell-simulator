#!/bin/bash
# Run on the Mac: copy finished facades into data/refs/_quad/<slug>/ (picture with rulers, relief, plane data).
cd "$(dirname "$0")/.."
tools/darkroom run 'mkdir -p ~/data/quad/pub; cd ~/data/quad/facades; for d in *; do mkdir -p ../pub/$d; for f in $d/facade_*; do case $f in *.npz) ;; *) cp -pu $f ../pub/$f;; esac; done; done; du -sh ../pub'
tools/darkroom pull /home/ubuntu/data/quad/pub/ data/refs/_quad/ ; du -sh data/refs/_quad; ls data/refs/_quad/*/facade_?.jpg | wc -l
