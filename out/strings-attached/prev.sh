#!/bin/bash
# a few frames at once: prev.sh 2.6,5.9 7,11 …  (each group is one browser) → $NXV_WORK/prev and a sheet of them
cd "$(dirname "$0")"; bash build.sh; for g in "$@"; do timeout ${LIM:-100} node rec.js preview $g ${N:-3} 2>&1 | grep -v "GL Driver\|GL_CLOSE" & done; wait
