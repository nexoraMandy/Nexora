#!/bin/bash
# join.sh N NAME: the frames and the sound of one film → NEXORA-Inside-TV-N-NAME.mp4 (H.264, the one to post; pack_video.py comes after)
D=$(cd "$(dirname "$0")" && pwd); F="NEXORA-Inside-TV-$1-$2.mp4"; O="$NXV_WORK/$F"
ffmpeg -v error -y -framerate 60 -i "$NXV_WORK/fr/$1/%04d.jpg" -i "$NXV_WORK/audio/mix-$1.wav" -map 0:v -map 1:a -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -preset ${PRESET:-medium} -crf ${CRF:-15} -maxrate 24M -bufsize 48M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -shortest -movflags +faststart "$O" || exit 1
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of compact "$O"; ls -la "$O" | awk '{print $5/1e6, "MB"}'
mv "$O" "$D/$F"   # only a finished file enters the folder; then: python3 scripts/pack_video.py
