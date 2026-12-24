export P=5703
until grep -aq 'id":"we' logs/q-full-5703.log; do sleep 4; done
python3 edit.py demo-many.json out/full 1920 1080 final/demo-with-people-1080p.mp4
python3 edit.py demo.json out/full 1920 1080 final/demo-1080p.mp4
echo ALL1080
PRESET=medium python3 edit.py demo-many.json out/full 3840 2160 final/demo-with-people-4k.mp4
PRESET=medium python3 edit.py demo.json out/full 3840 2160 final/demo-4k.mp4
echo ALL4K
