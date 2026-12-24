#!/bin/bash
set -e
V=$(curl -s https://nodejs.org/dist/index.json | python3 -c "import json,sys; print(next(r['version'] for r in json.load(sys.stdin) if r['lts'] and int(r['version'][1:].split('.')[0])<=24))")
mkdir -p ~/opt && curl -sSL https://nodejs.org/dist/$V/node-$V-linux-x64.tar.xz | tar xJ -C ~/opt && ln -sfn ~/opt/node-$V-linux-x64 ~/opt/node
export PATH=$HOME/opt/node/bin:$PATH
npm i -g --silent pnpm @gltf-transform/cli gltfpack 2>&1 | tail -2 || true
~/opt/node/bin/node -v; echo NODE_DONE
