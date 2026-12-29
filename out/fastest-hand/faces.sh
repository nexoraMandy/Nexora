#!/bin/bash
# the faces of the film, four at a time: faces.sh [SHOT …]   (NXV_WORK, BENCH, NXV_MODELS, NXV_OV as in ../mandy-3d/README.md)
cd "$(dirname "$0")"; export TH=1 PYTHONDONTWRITEBYTECODE=1 NXV_VO=$PWD/vo; [ $# = 0 ] && set -- f1 f4 f6 f8 f12 f13 f14 f15 f18
for i in 0 1 2 3; do python3 acting.py gen "$@" x $i 4 & done; wait; echo gen $(date +%T); for i in 0 1 2 3; do python3 acting.py tex "$@" x $i 4 & done; wait; echo tex $(date +%T); python3 acting.py poses "$@" && echo FACES DONE $(date +%T)
