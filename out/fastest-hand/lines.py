"""lines.json: what Mandy says in the film, the second it starts and the second of every word (the captions follow them). NXV_MODELS=… python3 lines.py"""
import json, os, acting as A
from align import align, words
o = {}
for k, (h, text, shift, (a, b)) in {**A.VO, 'mine': ('mine1', 'And this one? This one is mine.', A.g(34) + .10, (.05, 1.95)), 'lose': ('7639922e', A.LOSE, 37.80, (.05, 5.32))}.items(): L = align(h, text)[0]; o[k] = dict(h=h, t=text, shift=round(shift, 3), w=[p for p, *_ in words(L)], use=[a, b]); print(k, o[k]['shift'], o[k]['w'])
json.dump(o, open(A.D + '/lines.json', 'w'), separators=(',', ':'))
