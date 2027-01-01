"""The four new lines of GOOD COP, BAD COP (English only), with the voice of ../../scripts/mandy_tts.py. There were 16 credits left in the month, so they are four very short ones, one take each; `before` is only context for the tone (it is not spoken, and not charged).
    python3 say.py [name …]   records what is missing in vo/"""
import json, os, sys, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../scripts'); import mandy_tts as T
SAID = {'dump': ('Where were you during the dump?', 'She leans over the table. The lamp is in his face. Her voice is low and cold.'),
        'talk': ('Talk.', 'She leans over the table. The lamp is in his face. Her voice is low and cold.'),
        'oops': ('Oops!', 'She giggles, very sweet and cheerful, as something pops.'),
        'juice': ('Juice?', 'She smiles, very sweet and cheerful, and offers him a little box.')}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    for k in sys.argv[1:] or SAID:
        p = f'{D}/vo/{k}1.mp3'
        if os.path.exists(p): continue
        b = {'text': SAID[k][0], 'model_id': V['model'], 'voice_settings': V['settings'], 'previous_text': SAID[k][1]}
        r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V['id']}?output_format=mp3_44100_128", data=json.dumps(b).encode(), headers={'xi-api-key': key, 'Content-Type': 'application/json'})
        open(p, 'wb').write(T._post(r, k)); print(k, os.path.getsize(p))
    print('credits after', T.credits_left(key))
