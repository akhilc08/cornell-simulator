export P=5704
until [ $(grep -aho 'id":"\(wc\|we\|r6\|r10\|r11\|r1\|r3\|r12\|r4\)"' logs/q-tallfull-5704.log | sort -u | wc -l) = 9 ]; do sleep 5; done
until grep -q ALL4 logs/cuts4.log; do sleep 5; done
python3 edit.py ride-tall.json out/tallfull 1080 1920 final/ride-upright.mp4
echo ALL5
