"""Junta as duracoes da narracao no tempo de cada fala: timeline.py PASTA_VO -> timeline.json"""
import sys, json, soundfile as sf
from lines import L, CH
t, out, prev = .5, [], None
for i, s, g in L:
    if prev and i[0] != prev: t += .35
    d = sf.info(f'{sys.argv[1]}/{i}.wav').duration; out.append({'id': i, 'a': round(t, 3), 'b': round(t + d, 3), 's': s}); t += d + g; prev = i[0]
json.dump({'lines': out, 'total': round(t + .3, 2), 'ch': CH}, open('timeline.json', 'w'), ensure_ascii=False, indent=0); print('total', round(t + .3, 1), 's')
