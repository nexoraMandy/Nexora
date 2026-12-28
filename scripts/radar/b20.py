"""B20, the native token standard of Base (address 0xb2000…): who can act on the token, read on chain (28/12/2026).

GoPlus does not read these tokens, so none could ever pass the contract check (GOPLUS_NO_DATA). What the issuer can do is in the roles
and policies of the token (docs.base.org/specifications/b20). The same reading as api/_scan_b20.cjs (the scan queue): the birth in the
factory, every role given or taken since, who still holds one, the lists that block transfers and what is paused. Somebody who can give
roles, mint, pause, block or seize = ISSUER_POWERS, out for good. A token born with no administrator can never get one, so a clean
reading is kept for ever. Not read whole = GOPLUS_NO_DATA, as before: it never passes for lack of an answer.
"""
import time

import rpc
import token_gate

CHAIN = 'base'
PREFIX = '0xb2000000000000000000'
FACTORY = '0xb20f000000000000000000000000000000000000'
T_CREATED = '0xfd9bf2730513a1709722ff379a0844dfd8f997d600693c2bcc659e188bbdba0d'
T_GRANTED = '0x2f8788117e7eff1d82e926ec794901d17c78024a50270940304540a733656f0d'
T_REVOKED = '0xf6391f5c32d9c69d2a47ea670b442974b53935d1edc7fd64eb21e047a839171b'
T_ROLE_ADMIN = '0xbd79b86ffe0ab8e8776151514217cd7cacd52c909f66475c3af44e129f0b00ff'
# metadata (name, logo), burning its own balance and the display multiplier cannot hurt a holder
HARMLESS = {'0x6bd6b5318a46e5fff572d5e4258a20774aab40cc35ac7680654b9081fcc82f80', '0xe97b137254058bd94f28d2f3eb79e2d34074ffb488d042e3bc958e0a57d2fa22',
            '0x97667070c54ef182b0f5858b034beac1b6f3089aa2d3188bb1e8929f4fa9b929'}
POLICIES = ('0xb81736c875ab819dd97f59f2a6542cfb731ad52b4ae15a6f24df2fb02b0327f5', '0x8a4b3fa2d8b921852bc0089c6ef0958aa6961897be36fd731330fe2cd23f8363',
            '0x10be5173aff2a44e748bd9acd8b19fe34689581398a9db7ba2fb671e786ff7d8')      # who can send, receive and move (0 = everybody)
PAUSED, POLICY, HAS_ROLE = '0xde9997e3', '0xdb3de624', '0x91d14854'


def is_b20(token):
    return token.startswith(PREFIX)


def born(token, oldest, head):
    """The block where the token appeared; None when it already existed in the oldest state the nodes keep (or they did not answer)."""
    def there(blocks):
        res = rpc.batch(CHAIN, [('eth_getCode', [token, hex(b)]) for b in blocks], size=10, workers=1)
        return None if any(r is None for r in res) else [len(r) > 2 for r in res]
    lo, hi = oldest, head
    if there([lo, hi]) != [False, True]:
        return None
    while hi - lo > 1:
        cut = sorted({lo + (hi - lo) * i // 10 for i in range(1, 10)} - {lo, hi})
        got = there(cut)
        if got is None:
            return None
        i = got.index(True) if True in got else len(cut)
        lo, hi = (cut[i - 1] if i else lo), (cut[i] if i < len(cut) else hi)
    return hi


def holders(rows):
    """{role: wallets that hold it}, after the grants and revocations in the order of the chain."""
    out = {}
    for x in sorted(rows, key=lambda x: (int(x['blockNumber'], 16), int(x['logIndex'], 16))):
        s = out.setdefault(x['topics'][1], set())
        (s.add if x['topics'][0] == T_GRANTED else s.discard)(rpc.unpad(x['topics'][2]))
    return out


def powers(token, oldest, head):
    """{'roles': {role: [wallet]}, 'lists': n, 'paused': n}, or None when it was not read whole."""
    b = born(token, oldest, head)
    if b is None:
        return None
    made = rpc.logs(CHAIN, b, b, [T_CREATED, rpc.pad(token)], address=FACTORY, span=50_000)
    if len(made) != 1:
        return None
    rows = rpc.logs(CHAIN, b, head, [[T_GRANTED, T_REVOKED, T_ROLE_ADMIN]], address=token, span=50_000)
    moved = any(x['topics'][0] == T_ROLE_ADMIN for x in rows)
    ask = [(r, w) for r, ws in holders([x for x in rows if x['topics'][0] != T_ROLE_ADMIN]).items() for w in sorted(ws)]
    def call(data):
        return 'eth_call', [{'to': token, 'data': data}, 'latest']
    res = rpc.batch(CHAIN, [call(PAUSED)] + [call(POLICY + p[2:]) for p in POLICIES] + [call(HAS_ROLE + r[2:] + rpc.pad(w)[2:]) for r, w in ask], size=20, workers=2)
    if any(not r or len(r) < 66 for r in res) or len(res[0]) < 130:
        return None
    roles = {}
    for (r, w), v in zip(ask, res[4:]):
        if int(v, 16) == 1 and (r not in HARMLESS or moved):
            roles.setdefault(r, []).append(w)
    return {'roles': roles, 'lists': sum(int(v, 16) != 0 for v in res[1:4]), 'paused': int(res[0][66:130], 16)}


def check(token, entry, oldest, head):
    """(what GoPlus would have said, reasons). The first is None when there is no answer."""
    p = entry.get('b20')
    if not (p or {}).get('free'):
        try:
            p = powers(token, oldest, head)
        except Exception as e:  # noqa: BLE001   not read: it does not pass today
            print(time.strftime('%H:%M:%S'), '  b20 not read', token[:12], type(e).__name__, str(e)[:100], flush=True)
            p = None
        if p is None:
            return None, ['GOPLUS_NO_DATA']
        p['free'] = 0 if p['roles'] or p['lists'] or p['paused'] else 1
        entry['b20'] = {**p, 'at': int(time.time())}
    d = token_gate._get(f'https://api.gopluslabs.io/api/v1/token_security/{token_gate.CHAIN_ID}?contract_addresses={token}', 'gp', 0.7) or {}
    gp = {'holder_count': ((d.get('result') or {}).get(token) or {}).get('holder_count'), 'buy_tax': '0', 'sell_tax': '0', 'transfer_tax': '0'}
    return gp, [] if p['free'] else ['ISSUER_POWERS']
