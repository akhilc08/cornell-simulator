export P=5704
until grep -aq d0 logs/q-tallfull-5704.log; do sleep 3; done
python3 edit.py demo-many-tall.json out/tallfull 1080 1920 final/demo-with-people-upright.mp4
python3 edit.py demo-tall.json out/tallfull 1080 1920 final/demo-upright.mp4
echo ALLTALL
