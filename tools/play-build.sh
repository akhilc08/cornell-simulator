# On the build machine: see tools/play-build
set -e; F=~/far-above/web; R=~/play/$(date +%m%d-%H%M%S); N=$R/web; mkdir -p $N/public ~/.config/systemd/user
# FROM=<build>: source and data of that earlier build, and of the shared source only the files named in ONLY (below web/). For a small repair of something already tested.
[ -z "${FROM:-}" ] || { O=~/play/$FROM; [ -e $O/data/done ] || { echo "no complete build $FROM"; exit 1; }; }
rsync -a $F/src $F/index.html $F/credits.html $F/vite.config.ts $F/tsconfig.json $F/package.json $N/; [ ! -f $F/licences.txt ] || cp $F/licences.txt $N/; mkdir -p $R/docs $R/art; cp ~/far-above/docs/*.json $R/docs/; cp ~/far-above/art/*.json $R/art/; ln -sfn $F/node_modules $N/node_modules; for x in $(ls $F/public); do ln -sfn $F/public/$x $N/public/$x; done
if [ -n "${FROM:-}" ]; then rsync -a --delete $O/web/src $O/web/index.html $O/web/vite.config.ts $O/web/tsconfig.json $O/web/package.json $N/; rsync -a --delete $O/docs $O/art $R/; for x in $ONLY; do cp ${SRC:-$F}/$x $N/$x; done; echo "from $FROM, new: $ONLY"; cp -al $O/data $R/data; rm -f $R/data/gen/build.txt; basename $R > $R/data/gen/build.txt; for x in gen data fonts; do ln -sfn $R/data/$x $N/public/$x; done; fi
# From here on the build reads its own copy of the models, textures and maps: later changes under gen/ need a new build.
bash ~/far-above/tools/play-freeze.sh $R
# A part that is half written (a missing export) must not keep the client from the rest: it becomes a warning here, and that part fails by itself in the page.
grep -q shimMissingExports $N/vite.config.ts || sed -i "s/build: { target: 'es2022',/build: { target: 'es2022', rolldownOptions: { shimMissingExports: true },/" $N/vite.config.ts
! grep -q 'hillImpulse' $N/src/audio/index.ts || grep -q 'hillImpulse' $N/src/audio/bells.ts || { echo 'SOUND LEFT OUT: src/audio/index.ts needs hillImpulse, which bells.ts does not have'; echo 'export const Sound = null' > $N/src/audio/index.ts; }
cd $N; export VITE_LIVE=${VITE_LIVE-wss://d11mq07t9wnvoh.cloudfront.net/live}; npx vite build 2>&1 | tail -4; [ -f dist/index.html ] || { echo "BUILD FAILED: the player still gets the build before"; exit 1; }; cp -rL $F/public/fonts dist/fonts 2>/dev/null || true
# A test build has its own address (5179). The client's address (5174) moves only by `tools/play-build release`.
cat > ~/.config/systemd/user/fa-play-test.service <<U
[Unit]
Description=Far Above, test build (not the one the client plays)
[Service]
WorkingDirectory=%h/play/test
Environment=PATH=%h/opt/node/bin:/usr/bin:/bin
ExecStart=%h/opt/node/bin/node node_modules/vite/bin/vite.js preview --port 5179 --strictPort
Restart=always
RestartSec=1
[Install]
WantedBy=default.target
U
ln -sfn $N ~/play/test
systemctl --user daemon-reload; systemctl --user enable -q fa-play-test; systemctl --user restart fa-play-test; sleep 2
curl -s -o /dev/null -w "test build %{http_code}\n" http://127.0.0.1:5179/; curl -s -o /dev/null -w "assets %{http_code}\n" http://127.0.0.1:5179/gen/tex/arrays.json; du -sh $N/dist | cut -f1; echo $N; echo "client still plays: $(readlink ~/play/now)"
# Keep the last three builds, and in any case those that are played, tested or one step back.
cd ~/play; keep=$(for l in now before test; do basename "$(dirname "$(readlink -f $l)")"; done; ls -d [0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9][0-9][0-9] | sort | tail -3)
for b in $(ls -d [0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9][0-9][0-9]); do grep -qx "$b" <<< "$keep" || { rm -rf -- "$HOME/play/$b"; echo "removed old build $b"; }; done
