"""shift.json for film.js: each line → [recording, second of the film − second of the recording, where the piece begins]; and for how many hours the quiet wallet has not traded, in the reading of data.json. python3 shift.py"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); os.environ.pop('KIT3', None); import act
d = json.load(open(D + '/data.json')); o = {k: [h, sh, z[0]] for k, (h, _, sh, z) in act.VO.items()}; o['_quiet'] = d['quietH']; json.dump(o, open(D + '/shift.json', 'w'), separators=(',', ':')); print(len(o), d['quietH'])
