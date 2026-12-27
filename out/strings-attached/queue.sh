#!/bin/bash
# every piece of the film, by K browsers at once; each one takes the next piece nobody has: NXV_WORK=… bash queue.sh [K]
cd "$(dirname "$0")"; mkdir -p $NXV_WORK/seg $NXV_WORK/lock; N=$(node -e "console.log((require('fs').readFileSync('rec.js','utf8').match(/const CUT = \[([^\]]*)\]/)[1].split(',').length)-1)")
for k in $(seq ${1:-4}); do (sleep $((k * 3)); for i in $(seq 0 $((N - 1))); do [ -f $NXV_WORK/seg/$i.mp4 ] && continue; mkdir $NXV_WORK/lock/$i 2>/dev/null || continue; for a in 1 2 3; do node rec.js part $i 2>&1 | grep -v "GL Driver\|GL_CLOSE\|^$" | tail -4; [ -f $NXV_WORK/seg/$i.mp4 ] && break; done; done) & done; wait; echo ALL DONE; ls $NXV_WORK/seg | wc -l
