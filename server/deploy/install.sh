#!/bin/bash
# On the new machine, as root: ./install.sh        (next to far-above-live.mjs, far-above-live.service and a filled in far-above-live.env)
# Expects node 24 at /usr/local/bin/node. Run it again to put a newer server in place: everybody is back within seconds.
set -euo pipefail; cd "$(dirname "$0")"
/usr/local/bin/node -e 'if (+process.versions.node.split(".")[0] < 22) { console.error("node 22 or newer, please"); process.exit(1) }'
install -d /opt/far-above-live; install -m 644 far-above-live.mjs /opt/far-above-live/; install -m 644 far-above-live.service /etc/systemd/system/
[ -f far-above-live.env ] && install -m 600 far-above-live.env /etc/far-above-live.env
grep -q '^EDGE_SECRET=................' /etc/far-above-live.env || { echo "EDGE_SECRET in /etc/far-above-live.env is missing or short"; exit 1; }
systemctl daemon-reload; systemctl enable far-above-live; systemctl restart far-above-live; 
for i in $(seq 1 30); do curl -fsS -m 2 http://127.0.0.1:8080/health 2>/dev/null && { echo; systemctl --no-pager status far-above-live | head -5; exit 0; }; sleep .5; done      # a small machine needs some seconds
echo "no answer after 15 s:"; journalctl -u far-above-live -n 20 --no-pager; exit 1
