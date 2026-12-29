"""The new lines of Mandy for this video (English only: the owner, 28/12/2026), with the voice and the settings of ../../scripts/mandy_tts.py.   python3 say.py   records what is missing in vo/ (two takes of each were made; these are the ones that were kept)
The two catchphrases (found, check) are the recordings of the site, never recorded again."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'story2': 'Every token on the map has a story.', 'tap2': "Tap one, and I'll tell it to you.", 'what2': "What it is. What it's betting on. And what's still missing.",
        'dev2': 'When it launched. What it bought. And if it ever sold.', 'calls2': "Who's shilling it... and who already sold.", 'flag1': "And if there's a red flag, it's right here.", 'end1': 'Every token. Always up to date.'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    for k, s in SAID.items():
        p = f'{D}/vo/{k}.mp3'
        if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k)
    print('credits', T.credits_left(key))
