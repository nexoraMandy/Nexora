"""The four lines of Mandy recorded for GOOD MORNING (English; the voice and the settings of ../../scripts/mandy_tts.py).   python3 lines.py   records what is missing in vo/ (two takes of each were made; the ones in vo/ were kept)"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'gm1': 'Good morning!', 'gblock2': "I've been up since the first block.", 'grule2': 'Rule of the day: check the dev first.', 'gone1': 'Have a good one!'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    for k, s in SAID.items():
        p = f'{D}/vo/{k}.mp3'
        if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k)
    print('credits', T.credits_left(key))
