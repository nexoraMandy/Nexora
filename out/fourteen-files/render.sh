#!/bin/bash
# NXV_WORK=… OVER=… [ORDER="0 3 16"] ./render.sh [workers]: every piece of cut.json, a few browsers at a time (each one fills a single core and ~1.6 GB); what is already in $NXV_WORK/seg is kept
cd "$(dirname "$0")"; N=$(node -p "JSON.parse(fs.readFileSync('cut.json')).length - 1"); rm -rf "$NXV_WORK/lock"; mkdir -p "$NXV_WORK/lock" "$NXV_WORK/seg"
work() { for i in ${ORDER:-} $(seq 0 $((N - 1))); do [ -f "$NXV_WORK/seg/$i.mp4" ] && continue; mkdir "$NXV_WORK/lock/$i" 2>/dev/null || continue; for k in 1 2 3; do node rec.js part $i 2>&1 | grep -v "GL Driver\|GL_CLOSE"; [ -f "$NXV_WORK/seg/$i.mp4" ] && break; echo "piece $i again"; done; done; }
for w in $(seq 1 ${1:-4}); do work & sleep 3; done; wait; echo "PIECES $(ls "$NXV_WORK/seg" | grep -c '^[0-9]*\.mp4$') of $N"
