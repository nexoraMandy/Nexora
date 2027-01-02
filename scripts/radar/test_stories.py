"""The story of each token (stories.py): what a site admits, what the dev did, who recommended it, and one turn of the robot."""
import json
import re
import tempfile
import unittest
from pathlib import Path

import stories

A = lambda n: '0x' + f'{n:040x}'          # noqa: E731
T1, T2, T3 = A(0xa1), A(0xa2), A(0xa3)
quiet = lambda *a, **k: None              # noqa: E731


def codes(t, sym='ABC'):
    return {f[0] for f in stories.flags([('https://a.xyz/', t)], sym)}


class Site(unittest.TestCase):
    def test_what_a_project_admits(self):
        for code, s in {'AUDIT': ['The contracts are open source and have not been audited yet.', 'The escrow has had no outside audit.', 'Unaudited pilot, 50 USDC per task at most.'],
                        'TESTNET': ['Rooq runs on testnet, so tokens have no real value.'], 'PAPER': ['Paper only; real trading is disabled.', 'The paper treasury never touches it.'],
                        'NOTLIVE': ["vRAM isn't live yet.", 'Mainnet is not live.'], 'ONEHAND': ['Prices come from a single-operator testnet relay.'],
                        'NORIGHT': ['Holding $ABC gives no claim on the fees.'], 'TAX': ['There is a 3% tax when you buy or sell ABC.']}.items():
            for x in s:
                self.assertIn(code, codes(x), x)

    def test_what_is_not_an_admission(self):
        for s in ('The vault is audited, and agents have a public paper trading record first.', 'TRANSACTION TAX POLICY 0.00% TAX on every ABC trade', 'deploy me this Tidepool $TIDE, 5% tax, 50% holders',
                  'It shows the order of operations the SDK follows; it is not live protocol activity.', 'On a $1,000 trade with a 5% tax you pay 50 dollars.',
                  'A token is not the share itself, and holding one may not give you the rights of a shareholder.', "The owner's live run on Arc testnet passed 16 of 16 checks.", 'The $ABC coin is not live yet.'):
            self.assertEqual(codes(s), set(), s)
        self.assertEqual(codes('Try it: the demo runs on testnet too.\nThe protocol is live on Robinhood Chain mainnet.'), set())

    def test_a_quote_never_carries_a_link_or_an_address(self):
        self.assertEqual(codes('It has not been audited, see https://evil.xyz for the details.'), set())
        self.assertEqual(codes('The contract 0x1234567890 has not been audited yet.'), set())
        long = 'word ' * 60 + 'the contracts have not been audited ' + 'word ' * 20
        q = stories.quote(long, stories.FLAGS['AUDIT'].search(long))
        self.assertLessEqual(len(q), 192); self.assertIn('not been audited', q)

    def test_text_of_a_page(self):
        t = stories.text('<script>not audited</script><p>One</p><span>No outside audit yet</span><b>The next</b><style>x</style>')
        self.assertEqual(t.split('\n'), ['One', 'No outside audit yet', 'The next'])

    def test_kind_is_silent_when_in_doubt(self):
        self.assertEqual(stories.kind('Rent NVIDIA GPUs from your wallet', 'GPU compute market. Rent a GPU.'), 'gpu')
        self.assertEqual(stories.kind('A community-powered memecoin with its own lore', ''), 'meme')
        self.assertIsNone(stories.kind('Private stock tokens on the blockchain', ''))
        self.assertIsNone(stories.kind(None, 'Welcome. Connect.'))

    def test_a_sentence_that_left_the_site_goes_after_two_whole_readings(self):
        f = ['AUDIT', 'Not audited yet, says the site.', 'https://a.xyz/']
        old = {'u': 'https://a.xyz/', 'len': 1000, 'f': [f]}
        one = stories.keep_flags({'len': 990, 'f': []}, old)
        self.assertEqual((one['f'], one['away']), ([f], {'AUDIT': 1}))
        half = stories.keep_flags({'len': 100, 'f': []}, one)                    # the page came by half: it proves nothing
        self.assertEqual((half['f'], half['away'], half['len']), ([f], {'AUDIT': 1}, 990))
        two = stories.keep_flags({'len': 990, 'f': []}, half)
        self.assertEqual((two['f'], two['away']), ([], {'AUDIT': 2}))
        self.assertEqual(stories.keep_flags({'len': 990, 'f': [f]}, two)['away'], {})      # it is back

    def test_inner_pages_stay_on_the_same_site(self):
        L = stories.inner('<a href="/security">s</a><a href="https://docs.a.xyz/">d</a><a href="https://b.xyz/risk">b</a><a href="/logo.png">x</a><a href="http://a.xyz/faq">h</a>', 'https://a.xyz/')
        self.assertEqual(L, ['https://a.xyz/security', 'https://docs.a.xyz/'])


class People(unittest.TestCase):
    def test_the_dev_in_numbers(self):
        m = {'dev': A(1), 'builtAt': 50, 'launch': {'ts': 10, 'tx': '0xaa'}, 'now': {'pct': 1.5}, 'deep': {'holdPct': 3, 'linked': 2}, 'sold': 1,
             'events': [{'k': 'launch', 'pct': 2}, {'k': 'tok_buy', 'pct': 1, 'tx': '0xbb'}, {'k': 'burn', 'pct': .5}, {'k': 'tok_contract', 'pct': .4}, {'k': 'sell', 'pct': .1}]}
        self.assertEqual(stories.dev(m), {'a': A(1), 'ts': 10, 'at': 50, 'got': 2, 'buys': 1, 'burn': .5, 'lock': .4, 'sold': 1, 'now': 1.5, 'all': 3, 'links': 2})
        m['events'] = [{'k': 'tok_buy', 'pct': 4, 'tx': '0xaa'}]; m['sold'] = 0
        d = stories.dev(m); self.assertEqual((d['got'], d.get('buys'), d['sold']), (4, None, 0))
        self.assertIsNone(stories.dev({'dev': 'x'}))

    def test_what_people_wrote_is_never_kept(self):
        d = {'theses': [{'wallet': A(7), 'ts': 1798000000, 'mcap': 5000, 'text': 'an insult'}, {'wallet': A(7), 'ts': 1798000100, 'mcap': 9000, 'text': 'x'}, {'wallet': 'bad', 'ts': 1798000000}]}
        self.assertEqual(stories.speakers(d), {A(7): [1798000000, 5000, 2]})
        self.assertNotIn('insult', json.dumps(stories.speakers(d)))

    def test_what_the_wallet_did_afterwards(self):
        self.assertEqual([stories.did(*x) for x in ((100, 100), (100, 96), (100, 4), (100, 0), (0, 50), (None, 1), (100, 250))], ['h', 'p', 's', 's', 'n', 'u', 'h'])


class Turn(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()); (self.d / 'dv').mkdir()
        self.lists([T1, T2])
        (self.d / 'dv' / f'{T1}.json').write_text(json.dumps({'dev': A(1), 'launch': {'ts': 5}, 'now': {'pct': 0}, 'events': []}))
        self.map, stories.MAP = stories.MAP, self.d / 'map.json'
        self.read = []

    def tearDown(self):
        stories.MAP = self.map

    def lists(self, L, rejected=()):
        row = lambda t: {'token': t, 'sym': '$S', 'web': f'https://{t[-2:]}.xyz/', 'pj': {'d': 'Says something'}}      # noqa: E731
        (self.d / 'top10.json').write_text(json.dumps({'list': [row(t) for t in L], 'rejected': [row(t) for t in rejected]}))

    def go(self, now, ok=True, **k):
        def read(u, says, sym):
            self.read.append(u)
            if not ok:
                raise OSError('down')
            return {'u': u, 'n': 1, 'len': 10, 'f': []}
        S, W = stories.turn(self.d, now, log=quiet, read=read, talk=lambda c, t, n: None, pays=lambda c, t, n: {'at': int(n), 'o': []},
                            profiles=lambda c, L: {t: {'nm': 'Name', 'web': None, 'x': None} for t in L}, **k)
        (self.d / 'stories.json').write_text(json.dumps(S)); (self.d / 'stories_work.json').write_text(json.dumps(W))
        return S['tokens']

    def test_a_new_token_comes_first_and_the_others_wait_their_time(self):
        S = self.go(1000)
        self.assertEqual((S[T1]['dev']['a'], S[T1]['pay']['at'], S[T1]['site']['at'], len(self.read)), (A(1), 1000, 1000, 2))
        self.lists([T1, T2, T3]); self.read.clear()
        S = self.go(1600)
        self.assertEqual((self.read, S[T3]['pay']['at'], S[T1]['pay']['at'], S[T3]['lk']['nm']), (['https://a3.xyz/'], 1600, 1000, 'Name'))
        self.read.clear(); S = self.go(1000 + stories.SITE_S, sites=1)
        self.assertEqual((self.read, S[T1]['pay']['at']), (['https://a1.xyz/'], 1000 + stories.SITE_S))

    def test_a_site_that_did_not_answer_keeps_the_last_reading(self):
        self.go(1000); S = self.go(1000 + stories.SITE_S, ok=False)
        self.assertEqual(S[T1]['site']['at'], 1000)
        self.read.clear(); self.go(1000 + stories.SITE_S + stories.AGAIN_S)
        self.assertEqual(len(self.read), 2)

    def test_a_token_that_left_stays_three_days_and_a_refused_one_is_still_read(self):
        self.go(1000); self.lists([T2], rejected=[T3])
        S = self.go(2000); self.assertEqual(set(S), {T1, T2, T3})
        S = self.go(1000 + stories.KEEP_S + 1); self.assertEqual(set(S), {T2, T3})

    def test_the_tokens_the_site_was_published_with(self):
        stories.MAP.write_text(json.dumps({T3: ['base', 'OLD', 'https://old.xyz/'], A(9): ['nowhere', 'NO', None]}))
        S = self.go(1000); self.assertEqual((S[T3]['c'], A(9) in S), ('base', False))

    def test_a_token_of_solana_keeps_its_capital_letters(self):
        sol, other = 'So11111111111111111111111111111111111111112', 'so11111111111111111111111111111111111111112'
        (stories.MAP).write_text(json.dumps({sol: ['solana', 'SOLT', 'https://sol.xyz/']}))
        S = self.go(1000); self.assertEqual((S[sol]['c'], other in S), ('solana', False))
        self.assertEqual(stories.dev({'dev': sol, 'events': [], 'now': {'pct': 1}})['a'], sol)
        self.assertIsNone(stories.quote('send it to ' + sol + ' now please', re.search('send', 'send')))


if __name__ == '__main__':
    unittest.main()
