#!/bin/bash
# the cards of the film, from the site (or another address: ./cards.sh http://127.0.0.1:8766): the front, the back and the picture of the link of $DAWN, its numbers, and the fronts of the others
B=${1:-https://nexorapons.app}; cd "$(dirname "$0")"; T=0xca37c9314bf9e57bd19027987fb7509748b18ec8; G() { curl -s -m 50 -A nexora-research/0.1 -o "$2" "$B/api/card?k=t&a=$1&s=$3"; }
G $T img/front.png front & G $T img/back.png back & G $T img/link.png "" & G $T data/info.json info &
while read s a; do G $a img/ring_$s.png front & done <<R
DAWN $T
QYRON 0x480400115cd265dea4f2e692537dcc3dc6378c27
STAFFA 0xa27fcf47e2fbf82c342f10ce57de7dee3c6bcccc
SIPHON 0xecfef29306bfc7b8d4ce714a289a54f251e06338
PAWN 0xf5a34b640d5ec57b96bf947fd638899a1256e798
FILLS 0xa91f07645310e42c3dd6dcef4b434a2fe6db1418
UNSEE 0x9b25ba0d6f1bf59e4b42c8a3253a074501cd1d88
PRISM 0x5fd0489393f1219c36d24df9452a1016b03919ed
R
wait; for f in img/front img/back img/link; do ffmpeg -v error -y -i $f.png -q:v 2 $f.jpg; done; for f in img/ring_*.png; do ffmpeg -v error -y -i $f -vf scale=540:-1 -q:v 3 ${f%.png}.jpg; done; cat data/info.json
