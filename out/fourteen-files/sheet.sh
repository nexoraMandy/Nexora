#!/bin/bash
# the pictures of these seconds on one sheet: sheet.sh OUT.jpg 1.2,3.4,… [samples]
cd "$(dirname "$0")"; node rec.js preview $2 ${3:-2} 2>&1 | grep -v "404\|ms$"; montage $(for t in ${2//,/ }; do printf "$NXV_WORK/prev/%05.2f.jpg " $t; done) -tile ${COLS:-3}x -geometry ${GEO:-640x}+3+3 $1
