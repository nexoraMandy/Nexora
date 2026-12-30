#!/bin/bash
# the pictures and the sound → the video, full quality.   bash join.sh WORK pronto/NAME.mp4        then: python3 ../../scripts/pack_video.py pronto/NAME.mp4 (the light copy takes the name, the full one stays as NAME.full.mp4)
set -e; n=$(ls "$1"/v/*.jpg | wc -l)
ffmpeg -v error -y -framerate 60 -i "$1/v/%04d.jpg" -i "$1/mix.wav" -map 0:v -map 1:a -vf scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p -c:v libx264 -preset medium -crf 18 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart "$2"
echo "$n pictures"; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of csv=p=0 "$2"
