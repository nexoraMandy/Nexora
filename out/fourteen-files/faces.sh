#!/bin/bash
# the faces of the film, three at a time (3 GB each): faces.sh [SHOT …]. What exists is not made again: when faces of a shot change, delete its folders in $NXV_WORK/raw and $NXV_WORK/tex first   (NXV_WORK, BENCH, NXV_MODELS, NXV_OV as in ../mandy-3d/README.md)
cd "$(dirname "$0")"; export TH=1 PYTHONDONTWRITEBYTECODE=1 NXV_VO=$PWD/../the-double/vo; [ $# = 0 ] && set -- g1 g3 g4 g5 g2 g6; N=${PROCS:-3}
for s in gen tex; do F=0; for i in $(seq 0 $((N - 1))); do python3 acting.py $s "$@" x $i $N & done; for p in $(jobs -p); do wait $p || F=1; done; [ $F = 0 ] || { echo "$s FAILED: run it again, it goes on from here"; exit 1; }; echo $s $(date +%T); done
python3 acting.py poses "$@" && echo FACES DONE $(date +%T)
