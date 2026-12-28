"""When each letter of a recorded line is said: wav2vec2 (Apache 2.0, ONNX) and a forced alignment, one step every 20 ms. The mouth in acting.py
follows these times. English: wav2vec2-base-960h; Portuguese (recordings `pt_…`): wav2vec2-large-xlsr-53-portuguese, also Apache 2.0. python3 align.py HASH "text" → prints [second, letter] and the words"""
import json, os, re, subprocess, sys, unicodedata
import numpy as np, onnxruntime as ort
D = os.path.dirname(os.path.abspath(__file__)); M = os.environ['NXV_MODELS']; EN = json.load(open(f'{M}/w2v_vocab.json')); PT = {k.upper() if len(k) == 1 else k: v for k, v in json.load(open(f'{M}/w2v_pt_vocab.json')).items()} if os.path.exists(f'{M}/w2v_pt_vocab.json') else None
EAR, PTS = {}, 'ÀÁÂÃÇÉÊÍÓÔÕÚÜ'


def file(h):
    """a line of the site by its hash, or one recorded for a film (NXV_VO = the folder where it is, NAME.mp3)"""
    f = f"{os.environ.get('NXV_VO', '')}/{h}.mp3"; return f if os.environ.get('NXV_VO') and os.path.exists(f) else f"{D}/../../assets/vo/{'pt/' + h[3:] + '.js3' if h.startswith('pt_') else 'en/' + h + '.bt1'}.mp3"


def wav(h, sr=16000): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', file(h), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)


def lips_pt(A):
    """the letters of a Portuguese line as the lips say them: the o at the end of a word is a u, the e an i; an m that only makes the vowel nasal does not shut the lips; the u of que and gui is not said"""
    o = [[a, b, unicodedata.normalize('NFD', c)[0]] for a, b, c in A]; c = [x[2] for x in A] + ['|'] * 3
    for i, x in enumerate(o):
        end = c[i + 1] == '|' or c[i + 1] == 'S' and c[i + 2] == '|'
        if end and c[i] in 'OE': x[2] = 'UI'['OE'.index(c[i])]
        if c[i] == 'M' and (c[i + 1] == '|' or c[i + 1] not in 'AEIOUPB' + PTS): x[2] = 'N'
        if c[i] == 'U' and i and c[i - 1] in 'QG' and c[i + 1] in 'EIÉÊÍ': x[2] = 'G'
    return [tuple(x) for x in o]


def align(h, text):
    pt = h.startswith('pt_'); f = 'w2v_pt_model.onnx' if pt else 'w2v_model_quantized.onnx'; S = [EAR.setdefault(f, None) or EAR.__setitem__(f, ort.InferenceSession(f'{M}/{f}', providers=['CPUExecutionProvider'])) or EAR[f]]; V = PT if pt else EN
    x = wav(h); z = S[0].run(None, {S[0].get_inputs()[0].name: ((x - x.mean()) / (x.std() + 1e-7))[None].astype(np.float32)})[0][0]
    p = z - np.log(np.exp(z - z.max(1, keepdims=True)).sum(1, keepdims=True)) - z.max(1, keepdims=True); s = re.sub(r' +', '|', re.sub(rf"[^A-Z' {PTS if pt else ''}]", '', text.upper().replace('-', ' ')).strip()); ids = [0]
    for c in s: ids += [V[c], 0]
    T, N = len(p), len(ids); C = np.full((T, N), -1e9); B = np.zeros((T, N), int); C[0, :2] = p[0, ids[:2]]
    for t in range(1, T):
        for j in range(N):
            o = [(C[t - 1, j], j)] + ([(C[t - 1, j - 1], j - 1)] if j else []) + ([(C[t - 1, j - 2], j - 2)] if j > 1 and ids[j] and ids[j] != ids[j - 2] else [])
            m = max(o); C[t, j] = m[0] + p[t, ids[j]]; B[t, j] = m[1]
    j = N - 1 if C[-1, -1] > C[-1, -2] else N - 2; path = []
    for t in range(T - 1, -1, -1): path.append(j); j = B[t, j]
    path = path[::-1]; out = []; d = len(x) / 16000 / T
    for i, c in enumerate(s): f = [t for t, q in enumerate(path) if q == 2 * i + 1]; out.append((round(f[0] * d, 3), round((f[-1] + 1) * d, 3), c))
    return lips_pt(out) if pt else out, float(C[-1].max() / T), len(x) / 16000


def words(A): w, o = '', []; [o.append((q[0], q[1], ''.join(c for *_, c in q[2]))) for q in [(g[0][0], g[-1][1], g) for g in [list(g) for g in _split(A)]]]; return o
def _split(A):
    g = []
    for a in A:
        if a[2] == '|':
            if g: yield g
            g = []
        else: g.append(a)
    if g: yield g


if __name__ == '__main__':
    for h, t in zip(sys.argv[1::2], sys.argv[2::2]): A, s, L = align(h, t); print(h, f'{L:.2f}s score {s:.2f}'); print('  ' + '  '.join(f'{a:.2f}-{b:.2f} {w}' for a, b, w in words(A)))
