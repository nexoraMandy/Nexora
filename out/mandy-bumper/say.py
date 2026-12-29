"""The new lines of Mandy for this video (English only: the owner, 28/12/2026).   python3 say.py [take]   records what is missing in vo/
Two tones: `ROOM`, the friendly one of the site; `FILES`, flat, slow, close to the microphone. The catchphrases (Back already? · Here's what I found.) and "Welcome to my room." are recordings that already existed."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
ROOM = dict(long='This dev is in it for the long term!', group='Great community, though!', jazz='Does anybody else hear... jazz?')
FILES = dict(sec='Nineteen seconds.', no='No.')
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); n = sys.argv[1] if len(sys.argv) > 1 else '1'
if __name__ == '__main__':
    print('credits', T.credits_left(key))
    for S, o in ((ROOM, dict(stability=.38, style=.45)), (FILES, dict(stability=.80, style=0., speed=.86))):
        for k, s in S.items():
            p = f'{D}/vo/{k}{n}.mp3'
            if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, {**V['settings'], **o}, s)); print(k)
    print('credits', T.credits_left(key))
