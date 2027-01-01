"""python3 -m unittest scripts/radar/test_ink.py   (on its own: ink_live.py sets its chain in the shared engines)"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import ink_live as I  # noqa: E402

POLICY = json.loads((I.ROOT / 'risk-intelligence/policy.json').read_text())
NOW = 1_800_000_000
A = '0x' + 'a' * 40


def pair(sym='CAT', fdv=90_000, **o):
    return dict({'baseToken': {'address': A, 'symbol': sym, 'name': 'Cat'}, 'quoteToken': {'address': '0x4200000000000000000000000000000000000006', 'symbol': 'WETH'}, 'pairAddress': '0x' + 'b' * 64, 'dexId': 'uniswap',
                 'url': 'https://dexscreener.com/ink/x', 'priceUsd': '0.01', 'fdv': fdv, 'marketCap': fdv, 'liquidity': {'usd': 20_000, 'base': 1, 'quote': 3}, 'volume': {'h24': 9000}, 'txns': {'h24': {'buys': 50, 'sells': 30}},
                 'priceChange': {'h24': 5}, 'pairCreatedAt': (NOW - 90_000) * 1000, 'chainId': 'ink'}, **o)


def got(reasons=(), passed=True, **g):
    return {'result': {'passed': passed, 'reasons': list(reasons)}, 'row': {'drawdownPct': 12}, 'links': [{'a': A, 'u': 100, 's': 0, 'b': 1, 'n': 0, 'h': 90, 'at': NOW - 50}],
            'gate': dict({'devStatus': 'CLEAN', 'sellers24h': 20, 'traders24h': 40, 'lastTradeAt': NOW - 60, 'sale': {'sold': 6, 'tried': 6}}, **g), 'entry': {'mint': {'signer': '0xd', 'block': 5, 'tx': '0x1'}}}


class Rules(unittest.TestCase):
    def test_big_coins_and_dollars_are_not_tokens_to_read(self):
        self.assertIsNone(I.row_of(A, [pair('USDC')], NOW, POLICY, False))
        self.assertIsNone(I.row_of('0x4200000000000000000000000000000000000006', [pair()], NOW, POLICY, False))
        r = I.row_of(A, [pair()], NOW, POLICY, False)
        self.assertEqual((r['chain'], r['symbol'], r['categories']), ('ink', 'CAT', ['NEW']))

    def test_passes_only_with_the_whole_reading(self):
        r = I.fill(I.row_of(A, [pair()], NOW, POLICY, False), got(), POLICY)
        self.assertEqual(r['gateReasons'], [])
        self.assertEqual(r['gate']['saleTest'], [6, 6])
        self.assertEqual(r['holders'], [{'wallet': A, 'usd': 90}])
        self.assertEqual(I.fill(I.row_of(A, [pair()], NOW, POLICY, False), got(passed=False), POLICY)['gateReasons'], ['DEEP_INCOMPLETE'])

    def test_unread_is_tried_again_soon_and_a_sale_by_the_dev_is_for_good(self):
        self.assertEqual(I.outcome(['CONTRACT_UNREAD']), 'unread')
        self.assertEqual(I.outcome(['SELL_TEST_UNREAD', 'FEW_TRADERS']), 'no')
        self.assertEqual(I.outcome(['DEV_SOLD', 'FEW_TRADERS']), 'veto')
        seen = {A: {'at': NOW - 1800, 'k': 'unread'}, 'v': {'at': NOW - 86400, 'k': 'veto'}}
        self.assertTrue(I.due(seen, A, NOW))
        self.assertFalse(I.due(seen, 'v', NOW))
        self.assertTrue(I.due(seen, 'new', NOW))

    def test_four_launches_by_the_same_wallet_is_a_launch_robot(self):
        self.assertEqual(I.shared({'signers': {str(i): '0xd' if i < 4 else '0xe' for i in range(6)}}), ['0xd'])


class Turn(unittest.TestCase):
    def run_turn(self, work, answers, pairs, d):
        state = Path(d) / 'in/radar'
        state.mkdir(parents=True, exist_ok=True)
        (state / 'ink_work.json').write_text(json.dumps(work)) if work else None
        with mock.patch.object(I.rpc, 'head', lambda c: 1000), mock.patch.object(I, 'traded_now', lambda: set(pairs)), mock.patch.object(I, 'wallets_got', lambda w, h: {}), \
             mock.patch.object(I.top10, 'fetch_accepted', lambda c=None: []), mock.patch.object(I.token_radar, 'dex_pairs', lambda t: {k: pairs[k] for k in t if k in pairs}), \
             mock.patch.object(I.token_radar, 'dex_paid', lambda t: False), mock.patch.object(I, 'scan', lambda t, w, u: {k: answers[k] for k, _ in t if k in answers}), \
             mock.patch.object(I.B, 'check_projects', lambda w, n: None), mock.patch.object(I.token_gate, 'market_reasons', lambda r, p: []), mock.patch.object(I, 'log', lambda *a: None), \
             mock.patch.object(I.time, 'time', lambda: NOW):
            I.main(str(Path(d) / 'in'), str(Path(d) / 'out'))
        return json.loads((Path(d) / 'out/ink.json').read_text()), json.loads((Path(d) / 'out/ink_work.json').read_text())

    def test_a_clean_token_enters_with_its_wallets_and_falls_when_the_dev_sells(self):
        with tempfile.TemporaryDirectory() as d:
            pub, work = self.run_turn(None, {A: dict(got(), entry={'mint': {'signer': '0xd', 'block': 5, 'tx': '0x1'}, 'devStatus': 'CLEAN', 'deep': {'status': 'CLEAN', 'members': {}, 'linked': 0, 'holdPct': 1}})}, {A: [pair()]}, d)
            self.assertEqual([x['token'] for x in pub['list']], [A])
            self.assertEqual(pub['list'][0]['lk'][0]['a'], A)
            self.assertEqual(pub['chain'], 'ink')
            work['tokens'][A]['try'] = 0
            pub, work = self.run_turn(work, {A: got(['DEV_SOLD'], False, devStatus='SOLD')}, {A: [pair()]}, d)
            self.assertEqual(pub['list'], [])
            self.assertEqual((pub['rejected'][0]['token'], pub['rejected'][0]['rk']), (A, 'perm'))

    def test_the_list_the_page_was_published_with_is_read_first_and_only_once(self):
        with tempfile.TemporaryDirectory() as d:
            page, asked = Path(d) / 'page.json', []
            page.write_text(json.dumps({'tokens': [{'token': A}]}))
            clean = dict(got(), entry={'mint': {'signer': '0xd', 'block': 5, 'tx': '0x1'}, 'devStatus': 'CLEAN', 'deep': {'status': 'CLEAN', 'members': {}, 'linked': 0, 'holdPct': 1}})
            other = '0x' + 'c' * 40
            with mock.patch.object(I, 'OUT', page):
                real = self.run_turn
                class Seen(dict):
                    def __contains__(self, k):
                        asked.append(k)
                        return dict.__contains__(self, k)
                pub, work = real(None, Seen({A: clean}), {A: [pair()], other: [dict(pair(), baseToken={'address': other, 'symbol': 'DOG', 'name': 'Dog'})]}, d)
                self.assertEqual(asked[0], A)                      # the one of the page before the new ones
                self.assertEqual([x['token'] for x in pub['list']], [A])
                asked.clear()
                real(work, Seen({}), {A: [pair()]}, d)
                self.assertNotIn(A, asked)                         # read a moment ago: it waits its turn like the others

    def test_a_token_of_the_page_never_read_comes_before_the_whole_list(self):
        rows = dict.fromkeys(('acc', 'p1', 'p2', 'o1', 'o2', 'n1'), {})
        self.assertEqual([t for t, _ in I.order(['acc', 'gone'], {'p2', 'p1', 'no pair'}, ['o1', 'o2'], ['n1'], rows)], ['acc', 'p1', 'p2', 'o1', 'o2', 'n1'])
        self.assertEqual([on for _, on in I.order(['acc'], {'p1'}, ['o1'], ['n1'], rows)], [False, True, True, False])

    def test_a_token_of_the_page_that_is_refused_goes_to_the_rejected_ones(self):
        for why, kind, said in (['WALLET_FARM'], 'perm', 1), (['LIQUIDITY_BELOW_MIN'], 'mkt', 1), (['DEEP_INCOMPLETE'], None, 0):
            with self.subTest(why), tempfile.TemporaryDirectory() as d:
                page = Path(d) / 'page.json'
                page.write_text(json.dumps({'tokens': [{'token': A}]}))
                with mock.patch.object(I, 'OUT', page):
                    pub, work = self.run_turn(None, {A: got(why, False)}, {A: [pair()]}, d)
                    self.assertEqual((pub['list'], len(pub['rejected'])), ([], said))
                    if said:
                        self.assertEqual((pub['rejected'][0]['rk'], pub['rejected'][0]['why'], pub['rejected'][0]['rj']), (kind, why, NOW))
                        self.assertNotIn(A, work['seen'])
                        pub, work = self.run_turn(work, {}, {A: [pair()]}, d)      # and it stays there
                        self.assertEqual(len(pub['rejected']), 1)

    def test_a_farm_refusal_of_the_old_count_is_read_again_once(self):
        s = lambda why, **k: {'at': NOW, 'k': 'veto', 'why': why, 's': 'X', **k}  # noqa: E731
        w = {'st': 'REJECTED', 'why': ['WALLET_FARM'], 'rj': NOW, 'row': {}}
        work = {'events': [{'token': 'c'}, {'token': 'd'}, {'token': 'e'}], 'seen': {'a': s(['WALLET_FARM']), 'b': s(['WALLET_FARM', 'DEV_SOLD']), 'n': s(['WALLET_FARM'], fv=1)},
                'tokens': {'c': w, 'd': dict(w, why=['DEV_SOLD', 'WALLET_FARM']), 'e': dict(w, fv=1)}}
        I.farm_again(work)
        self.assertEqual((set(work['seen']), set(work['tokens']), work['events']), ({'b', 'n'}, {'d', 'e'}, [{'token': 'd'}, {'token': 'e'}]))

    def test_refused_only_by_the_old_contract_reader_is_read_again_once(self):
        s = lambda why, k='veto', **x: {'at': NOW - 90000, 'k': k, 'why': why, 's': 'X', **x}  # noqa: E731
        bad = ['BLACKLIST', 'MINTABLE_BY_OWNER', 'WALLETS_BLOCKED']
        work = {'events': [{'token': 'r'}, {'token': 'q'}], 'seen': {'prim': s(bad), 'sold': s(['DEV_SOLD', 'MINTABLE_BY_OWNER']), 'new': s(bad, cv=1), 'pause': s(['TRANSFER_PAUSABLE'])},
                'tokens': {'r': {'st': 'REJECTED', 'why': ['BLACKLIST'], 'row': {'symbol': 'R'}}, 'q': {'st': 'REJECTED', 'why': ['BLACKLIST', 'DEV_SOLD'], 'row': {'symbol': 'Q'}}}}
        I.contract_again(work, NOW)
        self.assertEqual({t for t in work['seen'] if I.due(work['seen'], t, NOW)}, {'prim', 'r'})
        self.assertEqual((set(work['tokens']), work['events']), ({'q'}, [{'token': 'q'}]))
        work['seen']['prim'].update(at=NOW, k='veto')                                            # refused again by the new reader: it stays out
        I.contract_again(work, NOW + 60)
        self.assertFalse(I.due(work['seen'], 'prim', NOW + 60))

    def test_one_refused_before_this_rule_falls_too(self):
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / 'page.json'
            page.write_text(json.dumps({'tokens': [{'token': A}]}))
            old = {'version': 1, 'tokens': {}, 'events': [], 'seen': {A: {'at': NOW - 900, 'k': 'veto', 'why': ['DEV_SOLD'], 's': 'CAT'}}}
            with mock.patch.object(I, 'OUT', page):
                pub, _ = self.run_turn(old, {A: got()}, {A: [pair()]}, d)            # a veto is not asked again
            self.assertEqual((pub['list'], [x['token'] for x in pub['rejected']]), ([], [A]))

    def test_a_token_that_never_entered_is_not_shown_as_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            pub, work = self.run_turn(None, {A: got(['DEV_SOLD'], False)}, {A: [pair()]}, d)
            self.assertEqual((pub['list'], pub['rejected']), ([], []))
            self.assertEqual(work['seen'][A]['k'], 'veto')


if __name__ == '__main__':
    unittest.main()
