"""The new lines of Mandy for this film (English only: the owner, 28/12/2026: "o crédito que sobra é das falas em inglês dos vídeos"): the same voice and settings as ../../scripts/mandy_tts.py.
    python3 say.py            records what is missing in vo/ (takes: how many of each, to choose from)"""
import json, os, sys, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'buy': 'How many did you buy?', 'keep': 'And how many did you keep?', 'name': 'Did you ever read a name?', 'mine': 'And this one? This one is mine.', 'owner': 'Who owns you?', 'closed': 'Case closed.'}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    print('credits before', T.credits_left(key))
    for k, s in SAID.items():
        for n in range(1, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 2):
            p = f'{D}/vo/{k}{n}.mp3'
            if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k, n)
    print('credits after', T.credits_left(key))
