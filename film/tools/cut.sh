#!/bin/bash
# cut.sh NAME [WIDTH] : whole film from a frozen copy of film/mech -> film/out/NAME.mp4. 1440 = draft (~9 min for 800 frames), 2880 = final (~23 min). Run in the background
. "$(dirname "$0")/env.sh"; W=${2:-1440}; o=$S/cut_$1; O=$T/../out; rm -rf "$o" "$S/snap_$1"; mkdir -p "$o" "$S/snap_$1" "$O"; cp *.py "$S/snap_$1/"; cd "$S/snap_$1"
for i in 0 1 2 3; do py film.py "$o" $W all $i 4 > "$S/cut_$1_$i.log" 2>&1 & done; wait
grep -hE "Error|line [0-9]+|CUT|^done" "$S"/cut_$1_?.log | sort | uniq -c
q=17; [ $W -ge 2880 ] && q=14
ffmpeg -v error -y -framerate 24 -i "$o/%04d.jpg" -c:v libx264 -crf $q -preset slow -pix_fmt yuv420p -movflags +faststart "$O/$1.mp4"; ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv=p=0 "$O/$1.mp4"
