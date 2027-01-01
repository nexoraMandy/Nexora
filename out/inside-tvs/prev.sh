#!/bin/bash
# prev.sh N [STEP]: a fast and rough look at the whole film (one look per frame, one frame in STEP) → $NXV_WORK/prev/N.mp4 and a sheet of it
N=$1; ST=${2:-6}; D=$(dirname $0); O=$NXV_WORK/prev/$N; rm -rf $O; mkdir -p $O; for i in 0 1 2 3; do (F=(); for ((k=i*ST; k<1640; k+=ST*4)); do F+=($k); done; SUB=1 node $D/rec.js list $N $O ${F[@]}) & done; wait
ffmpeg -v error -y -framerate $((60/ST)) -pattern_type glob -i "$O/*.jpg" -vf scale=960:-2 -c:v libx264 -crf 22 -pix_fmt yuv420p $NXV_WORK/prev/$N.mp4; echo done $N
