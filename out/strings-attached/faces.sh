#!/bin/bash
# every take of her face, from the score in acting.py: 4 at a time (3 GB each). NXV_WORK, NXV_MODELS, NXV_OV as in ../mandy-kit
cd "$(dirname "$0")"; export TH=1
python3 acting.py takes
for s in ${@:-m1 m2 m3 m4 m5}; do
  for i in 0 1 2 3; do python3 acting.py gen $s $i 4 & done; wait
  for i in 0 1 2 3; do python3 acting.py tex $s $i 4 & done; wait
  echo "$s $(ls $NXV_WORK/tex/$s | wc -l) frames $(date +%T)"
done
python3 acting.py poses && python3 lash.py && echo FACES DONE
