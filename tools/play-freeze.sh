# On the build machine: gives one build its own fixed copy of the generated data.   bash tools/play-freeze.sh ~/play/1223-030630
# A build used to read web/public/gen of the shared source, so a new model changed the game under somebody who was playing. Real copies, not hard links: some tools write into files in place.
# The links public/gen, data and fonts are swapped in one step each, so a running server never misses a file.
set -euo pipefail; R=$(readlink -f "$1"); F=~/far-above/web/public; D=$R/data; [ -d "$R/web/public" ] || { echo "no build in $R"; exit 1; }
[ ! -e "$D/done" ] || { echo "$(basename "$R") has its own data already"; exit 0; }
need=$(du -smL --exclude=_lab --exclude=heroes-dev $F/gen | cut -f1); free=$(df -m --output=avail ~ | tail -1)
[ "$free" -gt $((need + 20000)) ] || { echo "NOT ENOUGH DISK: $free MB free, $need MB needed and 20 GB kept free"; exit 1; }
mkdir -p "$D"; copy() { rsync -aL --delete --exclude=/gen/trees/_lab --exclude=/gen/heroes-dev --exclude=/gen/build.txt "$@" $F/gen $F/data $F/fonts "$D/"; }
copy; for i in 1 2 3 4 5; do n=$(copy -i | wc -l); [ "$n" = 0 ] && break; echo "$n files changed while copying, once more"; sleep 3; done; [ "$n" = 0 ] || { echo 'SOMEBODY IS WRITING INTO gen, no fixed copy made'; exit 1; }
basename "$R" > "$D/gen/build.txt"; find "$D" -type f -exec chmod a-w {} +; touch "$D/done"
for x in gen data fonts; do ln -s "$D/$x" "$R/web/public/.$x.new"; mv -T "$R/web/public/.$x.new" "$R/web/public/$x"; done
echo "$(basename "$R") has its own data: $(du -sh "$D" | cut -f1), $(find "$D" -type f | wc -l) files"
