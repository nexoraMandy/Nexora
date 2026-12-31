"""The new lines of Mandy for THE DOUBLE (case 014; English only), with the voice and settings of ../../scripts/mandy_tts.py. There were 63 credits left in the month: five short lines, one take each; everything else she says was already recorded.
    python3 say.py [name …]   records what is missing in vo/"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'middle': 'Read the middle.', 'told': 'I told you to read the end of the address. So somebody copied the end.', 'sent': 'Three hundred dollars, to a stranger with the same face.',
        'same': 'Same beginning. Same end.', 'still': 'And it is still in there.'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    print('credits before', T.credits_left(key))
    for k in sys.argv[1:] or SAID:
        p = f'{D}/vo/{k}1.mp3'
        if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], SAID[k])); print(k, os.path.getsize(p))
    print('credits after', T.credits_left(key))
