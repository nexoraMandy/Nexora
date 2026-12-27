"""The fall from the top (price_path.py). Run: python3 -m unittest scripts/radar/test_price_path.py"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import price_path as P  # noqa: E402
import token_gate  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TH = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())['thresholds']
POLICY = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
NOW = 1_798_336_000
H = 3600


def flat(hours, price, end=NOW, high=None):
    return [[end - (hours - i) * H, price, high or price, price, price, 1] for i in range(hours)]


def row(price, **chg):
    return {'token': '0x' + '1' * 40, 'pool': '0x' + 'a' * 64, 'quote': '0x' + '2' * 40, 'priceUsd': price, 'createdAt': NOW - 5 * 86400,
            'change': {'h1': 0, 'h6': 0, 'h24': 0, **chg}}


def run(r, c, chain=None):
    with mock.patch.object(P, 'hours', return_value=chain or []) as m:
        return P.measure(r, c, 'base', '0xpm', TH, NOW), m.called


class Fall(unittest.TestCase):
    def test_rattle(self):
        """The candles said US$ 0.00043, flat; the quote says 0.0000285 and -38% in 24 h: the chain is read, and it is out."""
        wrong = flat(114, .00043)
        true = [[NOW - (120 - i) * H, 0, .00050 if i < 24 else .00008, .00002, .00045 if i < 24 else .00006, 1] for i in range(120)]
        r = row(2.85e-05, h1=1.26, h6=-30.7, h24=-38.3)
        ok, read = run(r, wrong, true)
        self.assertTrue(ok and read)
        self.assertEqual(r['pathFrom'], 'chain')
        self.assertGreater(r['lifeDropPct'], 93)
        self.assertLess(r['drawdownPct'], 80)                    # the 72 h rule alone had already forgotten the top
        self.assertTrue(P.fell(r, TH))

    def test_wrong_candles_and_no_chain_is_not_read(self):
        ok, _ = run(row(2.85e-05, h6=-30.7, h24=-38.3), flat(114, .00043))
        self.assertFalse(ok)                                     # never "4% below the top" again

    def test_good_candles_are_enough(self):
        r = row(1.0)
        ok, read = run(r, flat(200, 1.0, high=1.1))
        self.assertTrue(ok and not read)
        self.assertEqual(r['pathFrom'], 'candles')
        self.assertFalse(P.fell(r, TH))

    def test_a_crash_of_the_last_minutes_is_not_a_wrong_candle(self):
        self.assertTrue(P.agrees(flat(50, 1.0), .3, {'h1': -70, 'h6': -70, 'h24': -70}, NOW))

    def test_one_wick_is_not_a_top(self):
        c = flat(100, 1.0)
        c[50][2] = c[50][4] = 40.0
        r = row(1.0)
        run(r, c)
        self.assertFalse(P.fell(r, TH))

    def test_72h_and_life(self):
        r = row(.15)
        run(r, flat(60, 1.0, end=NOW - 6 * H) + flat(6, .15))
        self.assertTrue(P.fell(r, TH))                           # 85% below the top of three days
        r = row(.12)
        run(r, flat(200, 1.0, end=NOW - 80 * H) + flat(80, .12))
        self.assertFalse(P.fell(r, TH))                          # 88% below, long ago: under the 90% of its whole life
        r = row(.09)
        run(r, flat(200, 1.0, end=NOW - 80 * H) + flat(80, .09))
        self.assertTrue(P.fell(r, TH))

    def test_floor_takes_it_out_between_scans(self):
        r = row(1.0)
        run(r, flat(100, 1.0))
        self.assertAlmostEqual(r['floor'], .2)
        base = {'token': r['token'], 'fdv': 50_000, 'liquidity': 20_000, 'volume': {'h24': 20_000}, 'txns': {'h24': {'buys': 50, 'sells': 50}}, 'change': {}, 'on': 1}
        self.assertNotIn('DRAWDOWN_ABOVE_MAX', token_gate.market_reasons({**base, 'priceUsd': .3, 'floor': r['floor']}, POLICY))
        self.assertIn('DRAWDOWN_ABOVE_MAX', token_gate.market_reasons({**base, 'priceUsd': .19, 'floor': r['floor']}, POLICY))


class Swaps(unittest.TestCase):
    def test_direction(self):
        s = int(2 ** 96 * 3)
        lg = {'topics': [P.SWAP_V4], 'blockNumber': '0x10', 'data': '0x' + ''.join(hex(x)[2:].zfill(64) for x in (1, 2, s, 4, 5))}
        self.assertAlmostEqual(P.swaps([lg], True)[0][1], 9)
        self.assertAlmostEqual(P.swaps([lg], False)[0][1], 1 / 9)

    def test_hours_are_scaled_by_the_price_of_now(self):
        def lg(b, x):
            return {'topics': [P.SWAP_V4], 'blockNumber': hex(b), 'data': '0x' + ''.join(hex(v)[2:].zfill(64) for v in (0, 0, int(2 ** 96 * x ** .5), 0, 0))}
        head = 10_000_000
        with mock.patch.object(P.rpc, 'head', return_value=head), mock.patch.object(P.rpc, 'block_times', side_effect=lambda c, n: {b: NOW - (head - b) * .2 for b in n}), \
                mock.patch.object(P.rpc, 'logs', return_value=[lg(head - 72_000, 50), lg(head - 71_000, 60), lg(head - 100, 5)]):
            c = P.hours('base', '0x' + 'a' * 64, '0x1', '0x2', .001, NOW - 86400, NOW, '0xpm')
        self.assertEqual(len(c), 2)
        self.assertAlmostEqual(c[0][2], .012, 6)
        self.assertAlmostEqual(c[-1][4], .001, 9)


if __name__ == '__main__':
    unittest.main()
