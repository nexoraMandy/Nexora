"""The lines of the voice (Brittney, as in ../../scripts/mandy_tts.py), English only: the credits left are for this.   python3 say.py   records what is missing in vo/."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'checked': 'Seven hundred and forty-two tokens, checked.', 'fell': 'Six hundred and eighty-one fell.', 'left': 'Sixty-one are still standing.', 'enough': 'But going up is not enough.'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    print('credits before', T.credits_left(key))
    for k in SAID:
        p = f'{D}/vo/{k}.mp3'
        if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], SAID[k])); print(k, os.path.getsize(p))
    print('credits after', T.credits_left(key))
