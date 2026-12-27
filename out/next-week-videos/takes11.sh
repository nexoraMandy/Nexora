#!/bin/bash
# the takes of the detective (assets/noir, 720×690) → twice the size, a little sharper, WebP with their mask: clips/f-NAME/0000.webp …
: "${NXV_WORK:?where the takes go}"; W=$NXV_WORK; R="$(cd "$(dirname "$0")/../../assets/noir" && pwd)"
one() { n=$1; d=$W/clips/f-$n; mkdir -p $d; rm -f $d/*; f=$(ls $R/c-$n.avc.*.mp4); ffmpeg -v error -y -i $f -filter_complex "[0]crop=720:690:0:0,format=yuv444p,hqdn3d=1.2:1:2:2,scale=1440:1380:flags=lanczos,unsharp=7:7:0.55:5:5:0[c];[0]crop=720:690:0:690,format=gray,scale=1440:1380:flags=bicubic[a];[c][a]alphamerge" -c:v libwebp -quality 90 -start_number 0 $d/%04d.webp; echo $n $(ls $d | wc -l); }
for n in "$@"; do one $n & done; wait
