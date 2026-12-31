"""Is each token the original, and why it fell (names.py). Run: python3 -m unittest test_names (inside scripts/radar)"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import names  # noqa: E402

A, B, C = ('0x' + x * 40 for x in 'abc')
NOW = 1_800_000_000
ROW = {'symbol': 'OOZE', 'quote': C, 'pool': C, 'priceUsd': 1, 'createdAt': NOW - 9 * 86400, 'drawdownPct': 10}


def new(**kw):
    return {'e': {'mint': {'signer': B, 'tx': '0x1', 'block': 7}, 'deep': {'members': {B: {}}}}, 'st': 'CLEAN', **kw}


class Names(unittest.TestCase):
    def go(self, w, row, answer, now=NOW):
        seen = []

        def node(chain, jobs, budget):
            seen.extend(jobs)
            return {j['token']: answer for j in jobs} if answer is not None else {}
        out = names.run({A: (w, row, {B})}, 'ink', now, 60, lambda *a: None, node)
        return out, seen

    def test_a_new_token_is_read_before_it_is_shown(self):
        w = new()
        self.assertTrue(names.suspect(w))
        out, (job,) = self.go(w, ROW, {'nm': {'v': 'own', 'how': 'launcher', 'n': 44, 'b': 34, 'm': 281, 'no': 'x'}})
        self.assertEqual((out, job['ask'], job['born']['block'], job['mint']['signer']), ({}, 'n', 7, B))
        self.assertEqual({k: w['nm'][k] for k in ('v', 'how', 'n', 'b', 'm')}, {'v': 'own', 'how': 'launcher', 'n': 44, 'b': 34, 'm': 281})
        self.assertFalse(names.suspect(w) or names.unproven(w))
        self.assertEqual(self.go(w, ROW, None, NOW + 3600)[1], [])                   # nothing to ask for a week
        self.assertEqual(len(self.go(w, ROW, None, NOW + 8 * 86400)[1]), 1)
        self.assertNotIn('nx', names.public(w)['nm'])

    def test_one_already_on_the_site_waits_for_nothing(self):
        for k in ('was', 'sh'):
            self.assertFalse(names.suspect(new(**{k: 1})))
        self.assertFalse(names.suspect({'st': 'CLEAN'}))                              # nothing of it was read yet: the scan comes first

    def test_a_source_that_does_not_answer_holds_nobody_for_long(self):
        w = new()
        for i in range(names.TRIES):
            self.assertTrue(names.suspect(w))
            self.go(w, ROW, {'nm': None}, NOW + i * names.CONFIRM_S)
        self.assertFalse(names.suspect(w))
        self.assertEqual(names.public(w), {})

    def test_an_imitation_needs_two_readings(self):
        w, copy = new(was=1), {'nm': {'v': 'copy', 'of': B, 'n': 3, 'b': 1}}
        self.assertEqual(self.go(w, ROW, copy)[0], {})
        self.assertTrue(names.suspect(w))                                             # off the list already
        self.assertEqual(self.go(w, ROW, copy, NOW + 60)[1], [])                      # not at once
        self.assertEqual(self.go(w, ROW, copy, NOW + names.CONFIRM_S)[0], {A: ['IMITATION']})
        w = new(was=1)
        self.go(w, ROW, copy)
        self.assertEqual(self.go(w, ROW, {'nm': {'v': 'own', 'how': 'site', 'n': 3}}, NOW + names.CONFIRM_S)[0], {})
        self.assertFalse(names.suspect(w))                                            # the site was read whole the second time

    def test_no_proof_is_asked_again_within_hours(self):
        w = new()
        self.go(w, ROW, {'nm': {'v': 'open', 'n': 62, 'b': 9}})
        self.assertTrue(names.unproven(w) and not names.suspect(w))
        self.assertEqual(len(self.go(w, ROW, None, NOW + names.OPEN_S)[1]), 1)
        self.go(w, ROW, {'nm': {'v': 'own', 'how': 'site', 'n': 62}}, NOW + names.OPEN_S)
        self.assertFalse(names.unproven(w))

    def test_a_large_fall_asks_both_questions_at_once(self):
        w, low = new(), {**ROW, 'drawdownPct': 72}
        self.go(w, ROW, {'nm': {'v': 'only', 'n': 1}})
        _, (job,) = self.go(w, low, {'nm': {'v': 'only', 'n': 1}, 'fw': {'at': 1, 'to': 2, 'd': 61, 's': 46, 'b': 32, 'us': 6600, 'ub': 2200, 'dev': 0}}, NOW + 60)
        self.assertEqual((job['ask'], job['group'], job['quote']), ('nf', [B], C))
        self.assertEqual((names.public(w)['fw']['d'], names.public(w)['fw']['dev']), (61, 0))
        self.assertEqual(self.go(w, low, None, NOW + 3600)[1], [])                    # the same fall is not a new question
        self.go(w, ROW, None, NOW + 7200)                                             # it came back up
        self.assertEqual(self.go(w, low, None, NOW + 2 * 86400)[1][0]['ask'], 'nf')
        self.assertEqual(names.asks(new(nm={'v': 'only', 'nx': NOW * 2}), {**low, 'quote': None}, NOW), 'n')      # no coin to count in: only the name

    def test_new_ones_first_and_a_few_at_a_time(self):
        items = {'0x' + f'{i:040x}': (new(**({} if i > 9 else {'nm': {'v': 'only', 'nx': 5}})), ROW, set()) for i in range(12)}
        seen = []
        names.run(items, 'ink', NOW, 60, lambda *a: None, lambda c, jobs, b: seen.extend(jobs) or {})
        self.assertEqual((len(seen), {int(j['token'], 16) for j in seen[:2]}), (names.MAX_RUN, {10, 11}))


class Robots(unittest.TestCase):
    def test_the_list_of_the_robinhood(self):
        import json
        import test_top10 as t
        W, top10 = t.Watched(), t.top10
        work = {'tokens': {t.tok(i): W.w(i) for i in range(1, 6)}, 'events': []}
        w = work['tokens']
        w[t.tok(1)]['nm'] = {'v': 'open', 'n': 62, 'b': 9, 'at': 1, 'nx': 9e9}
        w[t.tok(2)]['nm'] = {'v': 'copy', 'n': 3, 'b': 1, 'of': B, 'at': 1, 'nx': 9e9, 'c': 1}
        w[t.tok(3)].update(nm={'v': 'own', 'how': 'site', 'n': 1, 'b': 0, 'at': 1, 'nx': 9e9, 'c': 0}, fw={'at': 1, 'to': 2, 'd': 61, 'nx': 9})
        w[t.tok(4)].pop('was')                               # new, and its name was not read yet
        out, _ = W.turn(work, {t.tok(i): W.row(i) for i in range(1, 6)})
        self.assertEqual([x['token'] for x in out['list']], [t.tok(3), t.tok(5)])
        x = out['list'][0]
        self.assertEqual((x['nm'], x['fw']), ({'v': 'own', 'n': 1, 'b': 0, 'how': 'site', 'at': 1}, {'at': 1, 'to': 2, 'd': 61}))
        obs = {x['token']: (x['rk'], x['why'], x['nm']['v']) for x in out['rejected']}
        self.assertEqual(obs.get(t.tok(1)), ('obs', ['NAME_UNPROVEN'], 'open'))
        self.assertEqual((top10.rej_kind(['IMITATION']), top10.rej_kind(['NAME_UNPROVEN'])), ('perm', 'obs'))
        top10.flag_tokens(work, {t.tok(2): ['IMITATION']}, t.NOW, ())
        self.assertEqual((w[t.tok(2)]['st'], w[t.tok(2)]['why']), ('REJECTED', ['IMITATION']))
        json.dumps(out)


if __name__ == '__main__':
    unittest.main()
