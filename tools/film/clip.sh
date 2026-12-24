#!/bin/bash
# clip.sh <shot folder under out/> <name> [w:h of the upload file]
set -e; cd ~/film; D=out/$1 N=$2 S=${3:-1920:1080}; mkdir -p final; node sound.mjs ${P:-5701} $D/track.json $D/s.wav
G=$(ffmpeg -hide_banner -i $D/s.wav -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;t=sys.stdin.read();j=json.loads(t[t.rindex('{'):]);print(round(-18-float(j['input_i']),1))")
L=$(python3 -c "import json;print(len(json.load(open('$D/track.json'))['rows'])/60)"); A="volume=${G}dB,alimiter=limit=0.8,afade=t=in:d=0.25,afade=t=out:st=$(python3 -c "print($L-.5)"):d=0.5"; C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest -map_metadata -1"
ffmpeg -v error -y -framerate 60 -i $D/%05d.jpg -i $D/s.wav -vf "scale=$S:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709" -af "$A" -c:v libx264 -profile:v high -preset slow -crf 17 -maxrate 22M -bufsize 44M $C final/$N.mp4
ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,duration,pix_fmt -show_entries format=size -of compact final/$N.mp4; echo gain $G
