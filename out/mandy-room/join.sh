#!/bin/bash
# the 1,200 pictures and the sound → the video.   bash join.sh WORK MIX.wav OUT.mp4 [light]      light: the small copy that stays in the repository (HEVC, compressed as far as it still looks clean)
set -e; V=(-framerate 60 -i "$1/v/%04d.jpg" -i "$2" -map 0:v -map 1:a -vf scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p); C=(-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -t 20 -movflags +faststart)
if [ "$4" = light ]; then ffmpeg -v error -y "${V[@]}" -c:v libx265 -preset slow -crf 28 -tag:v hvc1 -x265-params log-level=error "${C[@]}" -c:a aac -b:a 96k "$3"
else ffmpeg -v error -y "${V[@]}" -c:v libx264 -preset medium -crf 20 -profile:v high "${C[@]}" -c:a aac -b:a 256k "$3"; fi
