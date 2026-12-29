"""As falas que os filmes usam (já gravadas no site): audio/v_<nome>.f32 e voice.json (duração e altura da voz, 60 por segundo)."""
import json, subprocess
import numpy as np
V = {'volume': ('fa3dc884', None), 'sold': ('c2b78348', None), 'side': (None, None), 'pool': ('7b0b182b', None), 'names': ('42301682', None), 'back': ('9b9db65d', None), 'tomorrow': ('d52c4e80', None), 'check': ('0e5ae4b8', None), 'keep': ('2e4d5db0', None)}
B = json.load(open('../../data/mandy_bordoes.json'))['b']; V['side'] = (next(b for b in B if b['en'].startswith('The dev sold through a side'))['som']['en'][0].split('/')[-1][:8], None)
out = {}
for k, (h, _) in V.items():
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'../../assets/vo/en/{h}.bt1.mp3', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
    e = np.array([np.sqrt(np.mean(x[i:i + 800] ** 2)) for i in range(0, len(x) - 799, 800)]); e /= e.max()
    if k == 'back':      # "Back already? Let's find something interesting.": only the question
        q = [i for i in range(20, len(e) - 6) if e[i:i + 6].max() < .05]; cut = q[0] + 3; x = x[:cut * 800]; x[-1600:] *= np.linspace(1, 0, 1600); e = e[:cut]
    if k == 'keep':      # "Some of them are still holding. I keep watching.": only the second sentence
        q = [i for i in range(40, len(e) - 30) if e[i:i + 6].max() < .05]; x, e = x[q[-1] * 800:], e[q[-1]:]
    on = np.nonzero(e > .06)[0]; a = max(0, on[0] - 1); x, e = x[a * 800:], e[a:]; on = np.nonzero(e > .06)[0]
    x.tofile(f'audio/v_{k}.f32'); out[k] = {'d': round((on[-1] + 2) / 60, 3), 'e': [round(float(v), 3) for v in e]}; print(k, h, out[k]['d'])
json.dump(out, open('voice.json', 'w'))
