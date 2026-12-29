#!/bin/bash
# NXV_WORK=… OVER=… look.sh OUT WIDTH COLS SAMPLES t t t … : these seconds of the film, three browsers at a time, on one sheet (the seconds are moved to the pictures that the film really uses)
cd "$(dirname "$0")"; o=$1; w=$2; c=$3; n=$4; shift 4; T=($(python3 -c "import sys,math; print(*['%.4f' % ((math.floor(float(x)*30)+.5)/30) for x in sys.argv[1:]])" "$@")); rm -f "$NXV_WORK"/prev/*.jpg
for k in 0 1 2; do l=""; for ((i=k;i<${#T[@]};i+=3)); do l+="${l:+,}${T[$i]}"; done; [ -n "$l" ] && (timeout 170 node rec.js preview $l $n 2>&1 | grep -v "GL Driver\|GL_CLOSE\|404\|ms$") & done; wait
S=(); for t in "${T[@]}"; do S+=($(node -p "(+$t).toFixed(2)")); done; ./sheet.sh "$o" $w $c "${S[@]}"
