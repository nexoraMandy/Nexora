#!/bin/bash
# sheet.sh OUT WIDTH COLS t t t … : the previews of these seconds on one sheet
o=$1; w=$2; c=$3; shift 3; cd "$NXV_WORK/prev"; a=(); f=""; i=0; for t in "$@"; do a+=(-i "$(printf '%05.2f.jpg' $t)"); f+="[$i]scale=$w:$((w*9/16))[v$i];"; i=$((i+1)); done; while [ $((i % c)) != 0 ]; do f+="color=black:s=${w}x$((w*9/16)):d=1[v$i];"; i=$((i+1)); done
l=""; e=""; for ((k=0;k<i;k++)); do l+="$([ $k -gt 0 ] && echo "|")$(( (k%c)*w ))_$(( (k/c)*(w*9/16) ))"; e+="[v$k]"; done; ffmpeg -v error -y "${a[@]}" -filter_complex "$f${e}xstack=inputs=$i:layout=$l" -frames:v 1 "$o"
