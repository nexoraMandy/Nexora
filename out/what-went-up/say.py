"""The lines recorded for this video (Brittney, as in ../../scripts/mandy_tts.py), English only.   python3 say.py   records what is missing in vo/.
The two catchphrases are never recorded again: found = assets/vo/en/9af218b9.bt1.mp3, sold = The dev never sold. Not one cent. (see SACRED)."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts')
SAID = {'top': 'These three went up the most today.', 'more': "And they weren't the only ones.", 'down': "But the biggest one of all? It's down today.", 'back': 'Now look further back.', 'here': 'I found it here. Seven thousand dollars. Twenty-five holders.', 'why': 'So why did it make my list?',
        'real': 'Real money in the pool. A clean contract. People who could actually sell.', 'side': 'Neither did the wallets the dev paid.', 'hold': 'And nobody was holding too much.', 'not': "Notice what's not on the list? How much it went up.", 'end': "Up today doesn't mean up tomorrow. That's why I never stop checking."}
if __name__ == '__main__':
    import mandy_tts as T; V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); print('credits before', T.credits_left(key))
    for k in sys.argv[1:] or SAID:
        for n in (1, 2):
            p = f'{D}/vo/{k}{n}.mp3'
            if not os.path.exists(p): open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], SAID[k])); print(k, n, os.path.getsize(p))
    print('credits after', T.credits_left(key))
