#!/bin/bash
# both takes of her face, 4 at a time (3 GB each); then poses.json, iris.json and the lashes
cd "$(dirname "$0")"; export TH=1 SITE_OV=$PWD; python3 acting.py takes
for s in ${@:-k1 k2}; do for i in 0 1 2 3; do python3 acting.py gen $s $i 4 & done; wait; for i in 0 1 2 3; do python3 acting.py tex $s $i 4 & done; wait; echo "$s $(ls $NXV_WORK/tex/$s | wc -l) $(date +%T)"; done
python3 acting.py poses && python3 ../../strings-attached/lash.py && echo FACES DONE
