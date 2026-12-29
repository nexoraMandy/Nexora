#!/bin/bash
# the faces of a take with a line, thirty pictures a second, four at a time: BENCH=<folder> bash talkfaces.sh m1 m2      (nothing else of the face beside it: about 3 GB each)
cd "$(dirname "$0")"; export TH=1 ODD=1 PYTHONDONTWRITEBYTECODE=1; python3 acting.py takes || exit 1
for s in "$@"; do for i in 0 1 2 3; do python3 acting.py gen $s $i 4 & done; wait; echo "gen $s $(date +%T)"; python3 sync.py $s; for i in 0 1 2 3; do python3 acting.py tex $s $i 4 & done; wait; echo "tex $s $(date +%T)"; done
python3 acting.py poses "$(IFS=,; echo "$*")" && echo FACES DONE $(date +%T)
