#!/bin/bash
# the four parts of rec.js and the sound → the video.   bash join.sh OUT.mp4 MIX.wav
set -e; cd "$NXV_OUT"; printf "file '%s'\n" v0.mkv v1.mkv v2.mkv v3.mkv > v.txt
ffmpeg -v error -y -f concat -safe 0 -i v.txt -i "$2" -map 0:v -map 1:a -vf scale=in_range=tv:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p -c:v libx264 -preset slow -crf 16 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -shortest -movflags +faststart "$1"
