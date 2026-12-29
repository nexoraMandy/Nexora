"""The new lines of Mandy for this film (English only), with the voice and settings of ../../scripts/mandy_tts.py.   python3 say.py 3 [name …]   records what is missing in vo/, three takes of each."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'open': 'So many hands in the air. Everybody wants this token. Then I followed the sleeves. The house was bidding against itself.'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    print('credits before', T.credits_left(key)); n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    for k in sys.argv[2:] or SAID:
        for i in range(1, n + 1):
            p = f'{D}/vo/{k}{i}.mp3'
            if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], SAID[k])); print(k, i)
    print('credits after', T.credits_left(key))
