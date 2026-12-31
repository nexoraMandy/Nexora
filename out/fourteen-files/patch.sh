#!/bin/bash
# only the first pictures of some pieces are drawn again and put back in front of the rest: patch.sh PICTURES PIECE …   (NXV_WORK, OVER as in render.sh; the old pieces stay in $NXV_WORK/old)
cd "$(dirname "$0")"; n=$1; shift; mkdir -p "$NXV_WORK/old"; J=()
for i in "$@"; do a=$(node -p "Math.round(JSON.parse(fs.readFileSync('cut.json'))[$i]*30)"); J+=("$i:$a:$((a + n))"); done
printf '%s\n' "${J[@]}" | xargs -P ${PROCS:-4} -I{} node rec.js part {} | grep -v "GL Driver"
for j in "${J[@]}"; do i=${j%%:*}; p="$NXV_WORK/seg/${j//:/_}.mp4"; [ -f "$p" ] || { echo "piece $i: not drawn"; exit 1; }; [ -f "$NXV_WORK/old/$i.mp4" ] || cp "$NXV_WORK/seg/$i.mp4" "$NXV_WORK/old/$i.mp4"
  ffmpeg -v error -y -i "$p" -i "$NXV_WORK/old/$i.mp4" -filter_complex "[1:v]trim=start_frame=$n,setpts=PTS-STARTPTS[b];[0:v]setpts=PTS-STARTPTS[a];[a][b]concat=n=2:v=1,setsar=1" -r 30 -c:v libx264 -preset medium -crf 9 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 30 "$NXV_WORK/seg/$i.new.mp4" && mv "$NXV_WORK/seg/$i.new.mp4" "$NXV_WORK/seg/$i.mp4"; echo "piece $i $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$NXV_WORK/seg/$i.mp4") frames"; done
