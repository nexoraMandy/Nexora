"""MANDY'S VLOG: CAUGHT BY PAPARAZZI. The lines to record (English only), with the voice and the settings of ../../scripts/mandy_tts.py.
    python3 lines.py            what is missing, how many letters and about how many credits (spends nothing)
    python3 lines.py record     records what is missing in vo/ (the owner adds the credits first)
Not recorded again: 'found' is the catchphrase of the site (assets/vo/en/9af218b9.bt1.mp3) and 'find' is inside "Back already? Let's find something interesting."."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts')
SAID = dict(
    hook="Okay. So... I got caught by the paparazzi.",
    hi="Hi, I'm Mandy, and this is my very first vlog.",
    not_='Not the ones with the cameras. Paparazzi dot fun. A newsroom that never sleeps.',
    how='You catch a story first, you send it in. If it checks out, it runs with your name on it, and you earn stock tokens.',
    me="Wait. Scroll back up. That's me!",
    again='Top of the page, me. Side of the page, me again. On your phone? Also me.',
    post='And they posted about it. "Nexora is now advertising on Paparazzi." They made me a card!',
    ad='Yes, it says sponsored. Let me have this moment.',
    city="And there's a game inside the site. A whole city... and I'm on the billboards.",
    snap='The players get missions... to go and take my picture.',
    so='So now there really are paparazzi.',
    job="If you came from there, welcome. I follow the smart wallets, and I check the dev before you do.",
    bye="Okay, I have to go. I think there's somebody at the window.")
if __name__ == '__main__':
    todo = {k: s for k, s in SAID.items() if not os.path.exists(f'{D}/vo/{k}.mp3')}; n = sum(map(len, todo.values())); print(len(todo), 'lines', n, 'letters, about', round(n * .22), 'credits for one take of each')
    if sys.argv[1:] == ['record']:
        import mandy_tts as T; V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy'); os.makedirs(D + '/vo', exist_ok=True)
        for k, s in todo.items(): open(f'{D}/vo/{k}.mp3', 'wb').write(T.tts(key, V['id'], V['model'], None, V['settings'], s)); print(k)
        print('credits left', T.credits_left(key))
