"""A narracao: Kokoro (gratis, roda aqui, nao gasta a ElevenLabs). voice.py PASTA_MODELO PASTA_SAIDA [ids]  ·  metade N/M com PART=0/2"""
import os, re, sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from lines import L, SAY
M, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
k, n = map(int, os.environ.get('PART', '0/1').split('/'))
K = Kokoro(M + '/kokoro.onnx', M + '/voices.bin'); V = os.environ.get('VOICE', 'pf_dora'); SP = float(os.environ.get('SPEED', '.96'))
RX = re.compile('|'.join('(?<![\\w.-])' + re.escape(w) + r'(?![\w-])' for w in sorted(SAY, key=len, reverse=True)))
ONE = {'é': 'ɛ', 'O': 'ʊ', 'o': 'ʊ', 'A': 'æ', 'a': 'æ', 'E': 'i', 'e': 'i'}
def ph(t):
    out, at = '', 0
    def esp(s):
        if not s: return ''
        lead = ' ' if s[0] == ' ' else ''; tail = ' ' if s[-1] == ' ' else ''
        c = s.strip()
        if not re.search(r'\w', c): return lead + c + tail
        if c in ONE: return lead + ONE[c] + tail      # letra sozinha: o espeak diria o nome dela ("e agudo")
        return lead + K.tokenizer.phonemize(c, 'pt-br').strip() + tail
    for m in RX.finditer(t):
        out += esp(t[at:m.start()]) + SAY[m[0]]; at = m.end()
    return out + esp(t[at:])
def trim(a, sr):
    e = np.convolve(np.abs(a), np.ones(240) / 240, 'same'); i = np.where(e > .006)[0]
    return a[max(0, i[0] - int(.03 * sr)):min(len(a), i[-1] + int(.09 * sr))]
for j, (i, t, g) in enumerate(L):
    if (only and i not in only) or (not only and j % n != k): continue
    parts = []                                    # uma frase por vez: pausas iguais entre elas
    for s in re.split(r'(?<=[.!?])\s+', t):
        a, sr = K.create(ph(s), voice=V, speed=SP, is_phonemes=True); parts += [trim(a, sr), np.zeros(int(.24 * sr), 'float32')]
    a = np.concatenate(parts[:-1]); sf.write(f'{OUT}/{i}.wav', a, sr); print(i, round(len(a) / sr, 2), flush=True)
