"""The new lines of the three episodes after GOOD COP, BAD COP (../EPISODIOS.md): English only, the voice of ../../../scripts/mandy_tts.py. The good one is sweet and quick, the bad one low and cold; `before` is only context for the tone (never spoken, never charged).
    python3 say.py FOLDER [takes] [name …]   records what is missing: FOLDER/<name>.<take>.mp3; the ones that were chosen are in vo/"""
import json, os, sys, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../../scripts'); import mandy_tts as T
GOOD, BAD = dict(stability=.34, similarity_boost=.8, style=.38, use_speaker_boost=True), dict(stability=.55, similarity_boost=.8, style=.18, use_speaker_boost=True)
S_, H_ = 'She smiles, very sweet and cheerful: ', 'She leans over the table. The lamp is in his face. Her voice is low, slow and cold: '
SAID = {
 # 2 TOO EARLY
 'some': ('g', 'Do you want some butter?', S_), 'butter': ('g', 'Butter?', 'He answered before she finished. She is puzzled, and still sweet: '), 'where': ('b', 'Where were you last night?', H_), 'notdone': ('b', "I wasn't finished.", 'He interrupted her. She does not raise her voice. Very low, very slow, a threat: '),
 'earlier': ('b', 'You sold one second earlier.', H_), 'lawyer': ('g', 'Do you want a lawyer?', S_), 'fast': ('g', "Oh! He's fast too.", 'She notices that the lawyer is already sitting there. Surprised and delighted: '), 'ask': ('b', "I didn't ask anything.", 'A long silence. He confessed by himself. Flat, cold: '),
 'confess': ('b', 'That was the confession.', 'Her partner has just eaten the evidence. Deadpan, cold: '), 'needed': ('g', 'It needed butter.', 'With her mouth full, perfectly happy: '),
 # 3 THE RUG
 'soft': ('g', 'Look at you! So soft.', 'She is charmed, as if it were a puppy: '), 'hadyou': ('b', "He didn't have to. He had you.", H_), 'money': ('g', "So where's the money?", S_), 'sock': ('g', 'I found a sock!', 'She looks under the rug. Proud and delighted: '),
 'no': ('b', 'No.', 'She looks at the lawyer for a long time. Flat: '), 'nobody': ('b', 'Nobody leaves this room.', H_), 'crooked': ('g', "Hmm. It's crooked.", 'She tilts her head and looks at the rug: '), 'dont': ('b', "Don't.", 'She understands what is going to happen. Very low: '),
 'there': ('g', 'There! Perfect.', 'She has just straightened the rug. Very pleased with herself: '), 'standing': ('b', 'I was standing on that.', 'From the floor, without moving. Deadpan, cold: '),
 # 4 WHO PAID YOU?
 'same': ('g', 'Aww! Same name!', 'She is charmed: '), 'paid': ('b', 'Who paid you.', 'She leans over the table. The lamp is in his face. It is not a question. Very low, very slow, a threat: '), 'askq': ('b', 'I ask the questions.', H_), 'working': ('b', 'Working.', 'For the first time somebody asks her something. A pause. Cold: '), 'try': ('g', 'Let me try. Say: I did it!', S_),
 'nice': ('g', 'See? You just have to be nice.', S_), 'notconf': ('b', "That's not a confession.", 'Flat, cold: '), 'back2': ('g', 'Oh no. He took it back.', 'Disappointed, like a child: '), 'honest': ('g', "He's so honest!", 'Flattered and delighted: '),
 'best': ('g', 'Mandy is the best!', 'Very loud and cheerful, like a parrot: '), 'did': ('g', 'I did it!', 'Very loud and cheerful, like a parrot: '), 'moon': ('g', 'To the moon! To the moon!', 'Very loud and cheerful, like a parrot: ')}
V = T.VOICES['en']; key = os.environ.get('ELEVENLABS_API_KEY', 'proxy')
if __name__ == '__main__':
    out, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4; os.makedirs(out, exist_ok=True); print('credits before', T.credits_left(key))
    for k in sys.argv[3:] or SAID:
        who, text, before = SAID[k]
        for i in range(n):
            p = f'{out}/{k}.{i}.mp3'
            if os.path.exists(p): continue
            b = {'text': text, 'model_id': V['model'], 'voice_settings': GOOD if who == 'g' else BAD, 'previous_text': before, 'seed': 100 + i * 37}
            r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V['id']}?output_format=mp3_44100_128", data=json.dumps(b).encode(), headers={'xi-api-key': key, 'Content-Type': 'application/json'}); open(p, 'wb').write(T._post(r, k))
    print('credits after', T.credits_left(key))
