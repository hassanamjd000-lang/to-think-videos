#!/bin/bash
# bash build.sh OUT.mp4   (needs timing.json, page.html, render.js, music.py)
set -e
F=$(python3 -c "import json;print(int(json.load(open('timing.json'))['dur']*30))");H=$((F/2));rm -f a.mp4 b.mp4
node render.js r 0 $H a.mp4 & P1=$!; node render.js r $H $F b.mp4 & P2=$!; wait $P1; wait $P2
printf "file a.mp4\nfile b.mp4\n">l.txt
ffmpeg -y -v error -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$1"
ffprobe -v error -show_entries format=duration,size -of compact "$1"
