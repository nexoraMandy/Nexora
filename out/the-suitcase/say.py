"""The new lines of Mandy for this film (English only), with the voice and settings of ../../scripts/mandy_tts.py.   python3 say.py 2   records what is missing in vo/, two takes of each."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'aud': 'Look at the audience. The same faces, every single night.', 'door': 'And every one of them was paid at the door.', 'had': 'He never had to.'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    print('credits before', T.credits_left(key))
    for k, s in SAID.items():
        for n in range(1, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 2):
            p = f'{D}/vo/{k}{n}.mp3'
            if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k, n)
    print('credits after', T.credits_left(key))
