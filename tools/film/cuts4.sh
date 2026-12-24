export P=5703
until grep -q ALL4K logs/cuts2.log && grep -q ALLTALL logs/cuts3.log && grep -aq 'id":"r1' logs/q-full-5703.log; do sleep 4; done
python3 edit.py ride.json out/full 1920 1080 final/ride-1080p.mp4
echo RIDE1080
bash clip.sh full/r2 ride-past-goldwin-smith
PRESET=medium python3 edit.py ride.json out/full 3840 2160 final/ride-4k.mp4
echo '{"cut":[{"wipe":["wa","wr","wd","wc","we"],"a":0,"b":6.35}]}' > five.json; python3 edit.py five.json out/full 1920 1080 final/five-weathers-one-ride.mp4
until grep -aq 'id":"r11b' logs/q-full-5701.log; do sleep 4; done
bash clip.sh full/r11b into-the-snow
echo ALL4
