#!/bin/bash
# all the pieces of the site, three at a time: bash rec_site.sh [names…]
cd "$(dirname "$0")"; L=${@:-homeO homeN tokO tokN list gal price thes flag neu meet tvs scan phO phN}
printf '%s\n' $L | xargs -P ${P:-3} -I{} sh -c 'rm -rf "$NXV_WORK/site/{}"; node site.js rec {} 2>&1 | grep -v arning'
