#!/bin/bash
# Fetches the Microsoft Rocketbox files we use (MIT licence) to ~/data/rocketbox on the forge. Usage: fetch.sh <list of repo paths on stdin>
# Files are data only: nothing in the repository is run.
set -euo pipefail
D=$HOME/data/rocketbox; mkdir -p "$D"
get() { p="$1"; o="$2/$p"; [ -s "$o" ] && exit 0; mkdir -p "$(dirname "$o")"; u="https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/$(python3 -I -c 'import sys,urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$p")"
  curl -sfL --retry 3 -o "$o.part" "$u" && mv "$o.part" "$o" || echo "FAILED $p"; }
export -f get
tr '\n' '\0' | xargs -0 -P 10 -I{} bash -c 'get "$1" "$2"' _ {} "$D"
du -sh "$D"
