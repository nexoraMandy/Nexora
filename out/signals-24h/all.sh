#!/bin/sh
# The three films from data.json, facts.json and stay.json: music, frames (four at the same time), the join.   sh all.sh [signals wallet stay]   (signals: python3 data.py && node line.cjs first)
mkdir -p full; for f in ${@:-signals wallet stay}; do python3 music.py $f & for i in 0 1 2 3; do node rec.js $f video $i 4 & done; wait; done
for f in ${@:-signals wallet stay}; do case $f in signals) n=NEXORA-Top-Signals-By-Network;; wallet) n=NEXORA-Same-Wallet;; stay) n=NEXORA-How-Long-Do-They-Stay;; esac; node rec.js $f join full/$n.mp4; done
