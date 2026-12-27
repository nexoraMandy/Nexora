#!/bin/bash
# Every take of her face, from the score in acting.py, four hands at a time (about 3 GB each; nothing else of the face beside it). STEP=2: every other frame.
#   source PASTA/env.sh; STEP=2 bash faces.sh [take …]      a take with a line only goes on when her mouth is in time with the voice (sync.py)
set -o pipefail; cd "$(dirname "$0")"; export TH=1; [ $# -gt 0 ] || set -- $(python3 -c "from acting import SHOTS; print(*SHOTS)")
python3 acting.py takes || exit 1
for s in "$@"; do
  for i in 0 1 2 3; do python3 acting.py gen $s $i 4 & done; wait; python3 sync.py $s || { echo "$s: the mouth is not in time, stopped here"; exit 1; }
  for i in 0 1 2 3; do python3 acting.py tex $s $i 4 & done; wait; echo "$s $(ls $NXV_WORK/tex/$s | wc -l) frames $(date +%T)"
done
python3 acting.py poses && echo FACES DONE
