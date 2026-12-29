"""The new lines of Mandy for THE LAST SHOW (case 013 closed; English only), with the voice and settings of ../../scripts/mandy_tts.py.   python3 say.py 2   records what is missing in vo/, two takes of each."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'over': 'The show is over. So I came to talk to the cast.', 'shows': 'How many shows?', 'fooled': 'The last crowd fooled me. So I counted it again.', 'ticket': 'How many bought a ticket?',
        'one': 'One ticket. Everybody else was the cast.', 'till': 'Every string led to a till. And the tills are empty.', 'hand': 'I never saw the hand. But there is nobody left on the strings.'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    print('credits before', T.credits_left(key))
    for k, s in SAID.items():
        for n in range(1, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 2):
            p = f'{D}/vo/{k}{n}.mp3'
            if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k, n)
    print('credits after', T.credits_left(key))
