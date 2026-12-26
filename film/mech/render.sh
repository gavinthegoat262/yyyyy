# render.sh NAME : full film at final quality on 4 cores -> ../out/NAME.mp4
. /tmp/claude-0/s/973943387363/scratchpad/menv.sh; o=$S/mf; rm -rf $o; mkdir -p $o; for i in 0 1 2 3; do $S/bv/bin/python film.py $o ${W:-2880} all $i 4 > $S/mf_$i.log 2>&1 & done; wait; grep -hE "Error|line [0-9]+|CUT|^done" $S/mf_*.log
ffmpeg -v error -y -framerate 24 -i $o/%04d.jpg -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart ../out/$1.mp4; ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv=p=0 ../out/$1.mp4
