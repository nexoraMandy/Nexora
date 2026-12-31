#!/bin/bash
# the pictures and the sound → a film X takes: thirty a second, no taller than 1900.   bash join.sh FOLDER mix.wav NAME.mp4
set -e; ls "$1"/*.jpg | wc -l
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$1/*.jpg" -i "$2" -map 0:v -map 1:a -vf scale=1008:1792:flags=lanczos:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,setsar=1,format=yuv420p -c:v libx264 -preset medium -profile:v high -level:v 4.0 -crf 16 -maxrate 14M -bufsize 20M -g 60 -keyint_min 30 -bf 2 -flags +cgop -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -ar 44100 -ac 2 -map_metadata -1 -movflags +faststart -brand mp42 "$3"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of csv=p=0 "$3"; ls -la "$3"
