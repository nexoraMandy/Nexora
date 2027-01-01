#!/bin/bash
# render.sh N…: every frame of the films, four browsers at a time, into $NXV_WORK/fr/N; run again to fill in what is missing
D=$(cd "$(dirname "$0")" && pwd); export SUB=${SUB:-6}
for N in "$@"; do O=$NXV_WORK/fr/$N; mkdir -p "$O"
  for try in 1 2 3; do for i in 0 1 2 3; do node "$D/rec.js" part "$N" $i 4 "$O" 2>&1 | tail -1 & done; wait; done
  echo "film $N: $(ls "$O" | wc -l) frames $(date +%H:%M)"
done
