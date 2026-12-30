#!/bin/bash
# the even pictures (EVEN=1) and the sound → a film X takes: thirty a second, no taller than 1900, level 4.0.   bash join30.sh WORK NAME.mp4        (the owner, 30/12/2026: X refused 1080x1920 at sixty)
set -e; ls "$1"/v/*.jpg | wc -l
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$1/v/*[02468].jpg" -i "$1/mix.wav" -map 0:v -map 1:a -vf scale=1008:1792:flags=lanczos:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,setsar=1,format=yuv420p -c:v libx264 -preset medium -profile:v high -level:v 4.0 -crf 17 -maxrate 12M -bufsize 18M -g 60 -keyint_min 30 -bf 2 -flags +cgop -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -ar 44100 -ac 2 -map_metadata -1 -movflags +faststart -brand mp42 "$2"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of csv=p=0 "$2"; ls -la "$2"
