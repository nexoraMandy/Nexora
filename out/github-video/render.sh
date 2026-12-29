#!/bin/bash
# render.sh PASTA SAIDA.mp4   -> 4 filas de pedacos ao mesmo tempo, depois junta com o som (mix.wav)
D=$1; HERE=$(cd "$(dirname "$0")"; pwd); T=$(node -p "JSON.parse(require('fs').readFileSync('$HERE/timeline.json')).total"); P=${P:-20}; mkdir -p $D/seg; rm -f $D/seg/*
for ((i=0; i*29 < ${T%.*}+1; i++)); do a=$((i*29)); b=$(node -p "Math.min($a+29,$T)"); printf '%s %s %s/seg/%03d.mp4\n' $a $b $D $i; done | xargs -P 4 -L 1 node "$HERE/rec.js" $D video | grep -v "^$"
for f in $D/seg/*.mp4; do echo "file '$f'"; done > $D/seg/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/seg/l.txt -i $D/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart -shortest $D/bruto.mp4
ls -l $D/bruto.mp4
