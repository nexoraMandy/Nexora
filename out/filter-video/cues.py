"""Where every line of hers falls (seconds) and how loud her voice is in each picture → data/cues.json"""
import json, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; END = 71.0
AT = [('found', .45), ('prism', 4.20), ('sori', 8.10), ('ntr', 10.55), ('five', 13.10), ('easy', 17.15), ('read', 18.95, 0, 2.35), ('door', 21.90), ('read', 27.25, 2.62, 2.1), ('in', 30.20), ('side', 35.39), ('nineteen', 39.05), ('up', 41.55), ('sharp', 45.30), ('rug', 47.95), ('points', 53.20), ('file', 55.35), ('memory', 59.95), ('end', 65.50)]
def load(k):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/audio/vo/{k}.mp3', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); return x
def track():
    v = np.zeros(int((END + 1) * SR)); out = []
    for a in AT:
        k, t = a[0], a[1]; o = a[2] if len(a) > 2 else 0; x = load(k)[int(o * SR):]; x = x[:int(a[3] * SR)] if len(a) > 3 else x; f = int(.02 * SR); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        i = int(t * SR); v[i:i + len(x)] += x; out.append([k, t, o, round(len(x) / SR, 3)])
    return v, out
if __name__ == '__main__':
    v, out = track(); n = SR // 60; e = np.sqrt(np.mean(v[:len(v) // n * n].reshape(-1, n) ** 2, 1)); e = np.convolve(e, np.ones(5) / 5, 'same'); e = np.clip(e / np.percentile(e[e > .005], 92), 0, 1)
    for a, b in zip(out, out[1:]): assert a[1] + a[3] <= b[1] + .02, (a, b)
    json.dump(dict(end=END, voice=out, env=[round(float(x), 3) for x in e]), open(HERE + '/data/cues.json', 'w'), separators=(',', ':')); print(out)
