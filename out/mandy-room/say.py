"""The new lines of Mandy for this video (English only: the owner, 28/12/2026), with the voice and the settings of ../../scripts/mandy_tts.py.   python3 say.py [take]   records what is missing in vo/
The two catchphrases (sold, money) are the recordings of the site, never recorded again."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'room': 'Welcome to my room.', 'show': 'Projects. Wallets. Everything I find, I show you here.', 'lights': 'And when something matters... the lights change.',
        'nets': 'Purple for Ink. Blue for Base. Green for Robinhood.', 'back': "Come back anytime. I'll leave the light on."}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); n = sys.argv[1] if len(sys.argv) > 1 else '1'
if __name__ == '__main__':
    for k, s in SAID.items():
        p = f'{D}/vo/{k}{n}.mp3'
        if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k)
    print('credits', T.credits_left(key))
