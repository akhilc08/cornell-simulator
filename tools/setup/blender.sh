#!/bin/bash
set -e
mkdir -p ~/opt && cd ~/opt; R=Blender5.2
for M in https://mirrors.ocf.berkeley.edu/blender/release https://mirror.clarkson.edu/blender/release https://ftp.nluug.nl/pub/graphics/blender/release; do
 F=$(curl -sSL -m 15 $M/$R/ | grep -oE 'blender-[0-9.]+-linux-x64\.tar\.xz' | sort -uV | tail -1) || true
 [ -n "$F" ] || continue; echo "using $M/$R/$F"
 curl -sSfL -o "$F" "$M/$R/$F" && curl -sSfL -o sums "$M/$R/${F%-linux-x64.tar.xz}.sha256" && grep " $F" sums | sha256sum -c - && break
done
tar xJf "$F" && ln -sfn ~/opt/${F%.tar.xz} ~/opt/blender && rm -f "$F" sums
~/opt/blender/blender --version | head -1; echo BLENDER_DONE
