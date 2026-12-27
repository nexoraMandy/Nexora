"""Mandy's lines of this film (Brittney, the same voice and settings as scripts/mandy_tts.py). python3 voice.py records only what is missing → audio/vo/NN.mp3
Two catchphrases are never recorded: 'found' and 'side' come from the recordings of the site (scripts/mandy_bordoes.py)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../..'); sys.path.insert(0, ROOT + '/scripts')
import mandy_bordoes as mb, mandy_tts as mt
LINES = {
    'prism': "Prism. Up a hundred and ten percent at its peak.",
    'sori': "Sori, up a hundred and four.",
    'ntr': "N.T.R., up eighty-one.",
    'five': "The five biggest climbs of the last twenty-four hours.",
    'easy': "But that's the easy part.",
    'read': "Five hundred and seventy-six tokens came through. Five hundred and fifteen never got in.",
    'door': "Dead market. Empty pool. Bad contract. A dev who already sold. Stopped at the door.",
    'in': "Sixty-one made it in. And I never stop checking.",
    'nineteen': "Nineteen got in, and got thrown out.",
    'up': "Forty-two are still standing. Seventeen are up.",
    'sharp': "And now, the filter is even sharper.",
    'rug': "If a token rugs fast, it's out. Right away. Red flag.",
    'points': "The wallets caught in it lose points.",
    'file': "And the dev goes on file.",
    'memory': "If that wallet ever comes back with a new token... I'll remember.",
    'end': "NEXORA. Live on Pons.",
}
if __name__ == '__main__':
    v = mt.VOICES['en']; n = 0
    for k, t in LINES.items():
        f = f'{HERE}/audio/vo/{k}.mp3'
        if not os.path.exists(f): open(f, 'wb').write(mt.tts(os.environ.get('ELEVENLABS_API_KEY', 'proxy'), v['id'], v['model'], None, v['settings'], t)); n += len(t); print(k, len(t))
    for k in ('found', 'side'):
        b = next(b for b in mb.BORDOES if b['k'] == k); src = f"{ROOT}/assets/vo/en/{mt.vk(mb.full(b, 'en'))}.bt1.mp3"; c = (b.get('corte') or {}).get('en')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src] + (['-ss', str(c[0]), '-t', str(c[1] - c[0])] if c else []) + ['-ar', '44100', '-b:a', '128k', f'{HERE}/audio/vo/{k}.mp3'], check=True)
    print('characters', n)
    for k in ['found', 'side', *LINES]: print(k, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{HERE}/audio/vo/{k}.mp3'], capture_output=True, text=True).stdout.strip())
