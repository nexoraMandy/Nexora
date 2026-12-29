#!/bin/bash
# sheet.sh PASTA t1,t2,... SAIDA [colunas]  -> folha de quadros
D=$1; IFS=, read -ra T <<< "$2"; export LOOK=$D/look_$$; N=${#T[@]}; for k in 0 1 2; do L=""; for ((i=k;i<N;i+=3)); do L="$L,${T[i]}"; done; [ -n "$L" ] && node "$(dirname "$0")/rec.js" $D look ${L#,} & done; wait
ffmpeg -v error -y -pattern_type glob -i "$LOOK/*.jpg" -vf "scale=860:-1,tile=${4:-3}x$(( (N + ${4:-3} - 1) / ${4:-3} ))" -frames:v 1 -q:v 4 $3; rm -rf "$LOOK"
