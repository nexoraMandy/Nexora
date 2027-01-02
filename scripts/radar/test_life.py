"""python3 -m unittest scripts/radar/test_life.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402
import wallet_life as wl  # noqa: E402
import wallet_rotation as wr  # noqa: E402

A, B, C, D = ('0x' + x * 40 for x in 'abcd')
WETH, USDG = wl.QUOTES['robinhood'][0][0], wl.QUOTES['robinhood'][1][0]
RELAY = next(iter(wl.BRIDGES))
NOW = 1_800_000_000


def tx(to, value=0.0, data='0x'):
    return {'to': to, 'value': hex(int(value * 1e18)), 'input': data}


class State(unittest.TestCase):
    def test_active(self):
        self.assertEqual(wl.decide({'c': 900, 'h': 0, 'la': NOW - 3600}, NOW), 'on')

    def test_empty_only_after_an_hour_and_back_at_once(self):
        r = {'c': 1.0, 'h': 0.0, 'la': NOW - 600}
        r['low'] = wl.empty_since(r, NOW)
        self.assertEqual(wl.decide(r, NOW), 'on')                       # between two trades
        self.assertEqual(wl.decide(r, NOW + 3601), 'zero')
        r |= {'c': 250.0, 'la': NOW + 4000}
        self.assertIsNone(wl.empty_since(r, NOW + 4000))                # money again: no longer empty
        r.pop('low')
        self.assertEqual(wl.decide(r, NOW + 4000), 'on')

    def test_everything_in_tokens_is_not_empty(self):
        self.assertIsNone(wl.empty_since({'c': 0.2, 'h': 480.0, 'la': NOW - 9000}, NOW))

    def test_unread_is_never_empty(self):
        self.assertIsNone(wl.empty_since({'c': 0.2, 'h': None, 'la': NOW - 9000}, NOW))
        self.assertIsNone(wl.empty_since({'h': 0.0, 'la': NOW - 9000}, NOW))

    def test_idle_with_money(self):
        self.assertEqual(wl.decide({'c': 900, 'h': 0, 'la': NOW - 4 * 86400}, NOW), 'idle')
        self.assertEqual(wl.decide({'c': 900, 'h': 0, 'la': NOW - 60}, NOW), 'on')

    def test_someone_elses_money_wins(self):
        self.assertEqual(wl.decide({'c': 0, 'h': 0, 'low': NOW - 9999, 'box': C, 'la': NOW}, NOW), 'box')


class Hands(unittest.TestCase):
    def test_pays_with_its_own(self):
        moved = {'address': WETH, 'topics': [rpc.TRANSFER, rpc.pad(A), rpc.pad(B)], 'data': '0x1'}
        got = {'address': D, 'topics': [rpc.TRANSFER, rpc.pad(B), rpc.pad(A)], 'data': '0x1'}
        self.assertTrue(wl.paid_itself(tx(C, 0.1), {'logs': [got]}, A, D))
        self.assertTrue(wl.paid_itself(tx(C), {'logs': [moved, got]}, A, D))
        self.assertFalse(wl.paid_itself(tx(C), {'logs': [got]}, A, D))
        self.assertFalse(wl.paid_itself(tx(C), {'logs': [{**moved, 'address': D}]}, A, D))     # the token itself is not a payment

    def test_together_needs_five_after_the_launch(self):
        late = {f't{i}': NOW + i * 1000 for i in range(5)}
        launch = {t: at - 600 for t, at in late.items()}
        a, b = dict(late), {t: at + 3 for t, at in late.items()}
        self.assertEqual(wl.together({A: a, B: b}, launch), [(A, B, 5, 5)])
        b.pop('t4')
        self.assertEqual(wl.together({A: a, B: b}, launch), [])

    def test_the_rush_of_a_launch_says_nothing(self):
        at = {f't{i}': NOW + i * 1000 for i in range(9)}
        near = {t: x + 5 for t, x in at.items()}
        self.assertEqual(wl.together({A: at, B: near}, {t: x - 10 for t, x in at.items()}), [])
        self.assertEqual(wl.together({A: at, B: near}, {}), [])                    # launch unknown: nobody is accused

    def test_the_first_one_stays_and_comes_back(self):
        pairs = [(A, B, 9, 9), (B, C, 6, 0)]
        rows = {A: {'c': 50, 'h': 0, 'la': NOW, 's': 60}, B: {'c': 50, 'h': 0, 'la': NOW, 's': 80}, C: {'c': 50, 'h': 0, 'la': NOW, 's': 70}}
        self.assertEqual(wl.copies(pairs, rows, NOW), {B: A, C: A})
        rows[A]['la'] = NOW - 9 * 86400                                            # the original stopped: the next one takes its place
        self.assertEqual(wl.copies(pairs, rows, NOW), {A: C, B: C})


class Side(unittest.TestCase):
    """The case that taught the rule (27/12/2026): one transaction pays who creates the token and the wallet that buys a second later."""
    def one(self, who, *paid, value=1.0, to=D):
        return {**tx(to, value, '0x24856bc3' + ''.join(rpc.pad(a)[2:] for a in paid)), 'from': who}

    def test_who_paid_it_before_the_launch(self):
        self.assertEqual(wl.payers(A, B, [self.one(C, B, A), self.one(D, A)]), {C: True, D: False})
        self.assertEqual(wl.payers(A, B, [self.one(A, B, A), self.one(C, B, A, value=0)]), {})   # its own transaction, or no money in it
        self.assertEqual(wl.payers(A, B, [{**tx(A, 1), 'from': B}]), {B: True})                  # the creator itself paid it
        self.assertEqual(wl.payers(A, A, [self.one(C, A)]), {C: False})                          # it launches its own tokens: another thing

    def test_once_is_a_coincidence(self):
        self.assertIsNone(wl.side_of([{C: True}, {}, {D: True}]))
        self.assertIsNone(wl.side_of([{C: False}, {C: False}, {C: False}]))                      # a faucet, an exchange
        self.assertEqual(wl.side_of([{C: True}, {}, {C: True, D: False}]), C)
        self.assertIsNone(wl.side_of([]))

    def test_it_never_comes_back(self):
        self.assertEqual(wl.decide({'c': 900, 'h': 0, 'la': NOW, 'side': C}, NOW), 'side')


class Money(unittest.TestCase):
    def test_where_it_went(self):
        self.assertEqual(wl.money_sent(tx(B, 0.5), 'robinhood', 2000), {'a': B, 'u': 1000.0, 'k': 'wallet'})
        self.assertEqual(wl.money_sent(tx(RELAY, 0.5, '0x49290c1c'), 'robinhood', 2000)['k'], 'bridge')
        send = '0xa9059cbb' + rpc.pad(B)[2:] + f'{25_000_000:064x}'
        self.assertEqual(wl.money_sent(tx(USDG, 0, send), 'robinhood', 2000), {'a': B, 'u': 25.0, 'k': 'wallet'})
        self.assertEqual(wl.money_sent(tx(USDG, 0, send.replace(B[2:], RELAY[2:])), 'robinhood', 2000)['k'], 'bridge')
        self.assertIsNone(wl.money_sent(tx(D, 0, send), 'robinhood', 2000))         # a lookalike token is not money
        self.assertEqual(wl.money_sent(tx(C, 0.1, '0x3593564c00'), 'robinhood', 2000)['k'], 'contract')
        self.assertIsNone(wl.money_sent(tx(C, 0, '0x3593564c00'), 'robinhood', 2000))

    def test_one_transaction_that_pays_many(self):
        def pay(*rows):
            n = len(rows)
            words = [0x40, 0x60 + 0x20 * n, n, *(int(a, 16) for a, _ in rows), n, *(int(v * 1e18) for _, v in rows)]
            return wl.SPREAD + ''.join(f'{w:064x}' for w in words)
        self.assertEqual(wl.money_sent(tx(D, 1, pay((B, 1))), 'robinhood', 2000), {'a': B, 'u': 2000.0, 'k': 'wallet'})
        self.assertEqual(wl.money_sent(tx(D, 1, pay((A, .25), (B, .75))), 'robinhood', 2000), {'a': B, 'u': 2000.0, 'k': 'wallet', 'm': 2})
        self.assertEqual(wl.money_sent(tx(D, 1, wl.SPREAD + '00'), 'robinhood', 2000)['k'], 'contract')

    def test_a_drop_worth_following(self):
        self.assertTrue(wl.fell(900, 100, 0))
        self.assertFalse(wl.fell(900, 100, 780))                                    # it bought tokens with it
        self.assertFalse(wl.fell(900, 860, 0))
        self.assertFalse(wl.fell(5000, 4900, 0))


class Eyes(unittest.TestCase):
    """The wallets that are never let out of sight: what they send is written, and who gets it is watched too."""
    def setUp(self):
        self.keep = {k: getattr(wl, k) for k in ('EYES', 'read_money', 'signed', 'who_is')}
        self.money, self.txs = {}, {}
        wl.EYES = (A,)
        wl.read_money = lambda who, eth: {a: {c: self.money.get((a, c), (0, 0)) for c in wl.CHAINS} for a in who}
        wl.signed = lambda c, jobs, spans, end: ({j: self.txs[c, *j] for j in jobs if (c, *j) in self.txs}, {j for j in jobs if (c, *j) in self.txs})
        wl.who_is = lambda c, a, x, eth, end: {'x': 'service' if a == D else 'wallet', 'n': 3, 'c': 5.0, 'new': 1 if a == C else 0}

    def tearDown(self):
        for k, v in self.keep.items():
            setattr(wl, k, v)

    def send(self, who, n, to, eth, at, h):
        self.txs['robinhood', who, n] = ({**tx(to, eth), 'hash': h, 'blockNumber': hex(at)}, at)

    def go(self, eyes, head):
        wl.keep_eyes(eyes, {}, {}, 2000, head, NOW, NOW + 9)

    def test_the_trail_goes_on_when_it_changes_wallet(self):
        eyes = {}
        self.money[A, 'robinhood'] = (900, 7)
        self.go(eyes, 100)
        self.assertEqual((eyes[A]['w'][A]['n']['robinhood'], eyes[A]['log']), (7, []))        # the past is not told again
        self.money[A, 'robinhood'] = (1, 9)
        self.send(A, 8, D, .2, 150, '0x8')                                                     # to a service: written, not watched
        self.send(A, 9, C, .3, 160, '0x9')
        self.go(eyes, 200)
        self.assertEqual([(q['a'], q['u']) for q in eyes[A]['log']], [(D, 400.0), (C, 600.0)])
        self.assertEqual(sorted(eyes[A]['w']), sorted([A, C]))
        self.assertEqual(eyes[A]['w'][C]['b'], 159)                                            # a new wallet is read from its first transaction
        self.money[C, 'robinhood'] = (0, 1)
        self.send(C, 1, B, .25, 230, '0xc1')
        self.go(eyes, 300)
        self.assertEqual(eyes[A]['log'][-1]['from'], C)
        self.assertIn(B, eyes[A]['w'])

    def test_money_that_comes_in_is_written_with_who_sent_it(self):
        eyes, keep = {}, wl.who_paid
        wl.who_paid = lambda w, lo, hi, eth: {'from': D, 'tx': '0xd', 'at': 210}
        try:
            self.money[A, 'robinhood'] = (900, 7)
            self.go(eyes, 100)
            self.money[A, 'robinhood'] = (920, 7)                                              # the price of ETH moved
            self.go(eyes, 200)
            self.money[A, 'robinhood'] = (1500, 7)
            self.go(eyes, 300)
        finally:
            wl.who_paid = keep
        self.assertEqual([(q['k'], q['from'], q['a'], q['u']) for q in eyes[A]['log']], [('in', D, A, 580)])

    def test_what_was_not_read_waits(self):
        eyes = {}
        self.money[A, 'robinhood'] = (900, 7)
        self.go(eyes, 100)
        self.money[A, 'robinhood'] = (1, 8)
        self.go(eyes, 200)                                                                     # the transaction was not found in time
        self.assertEqual((eyes[A]['w'][A]['n']['robinhood'], eyes[A]['w'][A]['b'], eyes[A]['log']), (7, 100, []))
        self.send(A, 8, C, .3, 160, '0x8')
        self.go(eyes, 300)
        self.assertEqual((eyes[A]['w'][A]['n']['robinhood'], eyes[A]['w'][A]['b'], len(eyes[A]['log'])), (8, 300, 1))


class OneMap(unittest.TestCase):
    """The page has one list of wallets for every network; this robot reads the EVM ones."""
    SOL = '9duE21Pvu1j2fbnHB378encL9NtkaStkedLMGJiR52CJ'

    def test_a_wallet_of_solana_is_not_on_the_list_of_this_robot(self):
        import json
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'api').mkdir()
            (Path(d) / 'api/_share_wallets.json').write_text(json.dumps({'scoresAt': 'A', 'list': [[A, 80, 'robinhood'], [self.SOL, 65.1, 'solana'], [B, 70, 'ink']]}))
            with mock.patch.object(wl, 'ROOT', Path(d)):
                self.assertEqual(wl.roster(None), [(A, 80, 'robinhood'), (B, 70, 'ink')])

    def test_an_address_of_another_kind_is_never_sent_to_an_evm_server(self):
        asked = []
        batch, multi = rpc.batch, rpc.multicall
        self.addCleanup(lambda: (setattr(rpc, 'batch', batch), setattr(rpc, 'multicall', multi)))
        rpc.batch = lambda chain, calls, **k: asked.extend(c[1][0] for c in calls) or ['0x1'] * len(calls)
        rpc.multicall = lambda chain, calls: asked.extend(c[1] for c in calls) or ['0x' + '0' * 64] * len(calls)
        got = wl.read_money([A, self.SOL], 3000.0)
        self.assertEqual(sorted(got[A]), sorted(wl.CHAINS), 'the wallet that can be read is read on every network')
        self.assertEqual(got[self.SOL], {}, 'the other one has no reading, which is not the same as zero')
        self.assertFalse([x for x in asked if self.SOL in x or self.SOL[2:].lower() in x])


class Turn(unittest.TestCase):
    def test_an_emptied_wallet_waits_two_weeks_and_a_shared_box_does_not(self):
        cur = {A: {'s': 83.7, 'tokens': ['x']}, B: {'s': 66.0, 'tokens': ['x']}, C: {'s': 90.0, 'tokens': ['x']}}
        life = {A: {'k': 'zero', 'at': NOW - 86400}, B: {'k': 'box', 'at': NOW}, C: {'k': 'on', 'at': NOW}}
        weak = wr.weak_list(cur, {}, {A: 0}, {}, {'x'}, life, NOW)
        self.assertEqual([(w['a'], w['why']) for w in weak], [(B, 'SHARED_BOX')])
        weak = wr.weak_list(cur, {}, {A: 0}, {}, {'x'}, life, NOW + 20 * 86400)
        self.assertEqual([(w['a'], w['why']) for w in weak], [(B, 'SHARED_BOX'), (A, 'EMPTIED')])
        self.assertEqual(wr.turn([{'a': D, 's': 65.5, 'live': 0}], weak[1:])[0][1]['a'], A)      # the place is empty: a lower score may take it


if __name__ == '__main__':
    unittest.main()
