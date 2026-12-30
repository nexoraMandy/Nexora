"""The seven new lines of the three videos about what the bot solves (English only; the credits left are for these lines: the owner, 28/12/2026).   python3 lines.py   records what is missing in ../<episode>/vo/. It spends credits."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../../scripts'); import mandy_tts as T
SAID = dict(told=dict(uthree='Three minutes ago. Did anybody tell you?', uwould='I would have.', usleep="And I don't sleep."),
            tabs=dict(utabs='How many tabs do you open for one token?', uclose='Close them.'),
            calls=dict(ucalls='Everybody calls the top. Nobody calls back.', uido='I do.'))
if __name__ == '__main__':
    V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); print('letters', sum(len(s) for e, L in SAID.items() for k, s in L.items() if not os.path.exists(f'{D}/../{e}/vo/{k}.mp3')))
    for e, L in SAID.items():
        os.makedirs(f'{D}/../{e}/vo', exist_ok=True)
        for k, s in L.items():
            p = f'{D}/../{e}/vo/{k}.mp3'
            if os.path.exists(p): continue
            open(p, 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(e, k, round(os.path.getsize(p) / 1e3), 'kB')
