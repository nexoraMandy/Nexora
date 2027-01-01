"""lines.json: the second of every word she says in the office of the MANDY FILES (the typewriter of cop.js follows them).   NXV_MODELS=… NXV_VO=… python3 lines.py OUT.json"""
import json, sys, acting as A
from align import align, words
o = {}
for k, (h, text, shift, _) in A.VO.items(): W = words(align(h, text)[0]); o[k] = dict(t=text, shift=shift, w=[round(float(p[0]), 3) for p in W], end=round(float(W[-1][1]), 3)); print(k, [round(shift + x, 2) for x in o[k]['w']], 'ends', round(shift + o[k]['end'], 2))
json.dump(o, open(sys.argv[1], 'w'), separators=(',', ':'))
