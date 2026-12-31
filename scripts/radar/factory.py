"""Tokens made by a factory that keeps the contract, and the launches of Bankr (30/12/2026, owner, of $FYP: "deve ter um toque a mais de pesquisa… quem controla e o Deployer").

The robots' side of api/_scan_factory.cjs, where the whole story is told. Two false alarms are taken away here:
  1. sealed(): the factory of Doppler stays as the owner of what it makes, and GoPlus says "the owner can mint / pause". It is tried on the chain, in the name of the owner: when the
     mint refuses and the pool is locked for good, the alarm is dropped (reasons()). What cannot be shown to be closed keeps it.
  2. A launch of Bankr is signed by a robot of Bankr. Who asked for it and who receives the fees are written in the launch transaction: scan() has the token read by the analysis of the
     scan queue (scan_tokens.cjs), which knows how to find them, and puts what it read in the format of the robots, with `fac`: 1. From then on that token is always read there.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402
from keccak import topic  # noqa: E402

AIRLOCK = {'base': '0x660eaaedebc968f8f3694354fa8ec0b4c5ba8d12', 'robinhood': '0xeb7c034704ef8dcd2d32324c1545f62fb4ad0862'}
FALSE_ALARMS = {'MINTABLE_BY_OWNER', 'TRANSFER_PAUSABLE'}
sel = lambda s: topic(s)[:10]                              # noqa: E731
OWNER, ASSET, MINT, MIGRATE = sel('owner()'), sel('getAssetData(address)'), sel('mintInflation()'), sel('migrate(address)')
NOT_STARTED, WRONG_STATUS, LOCKED, NO_HEIR = sel('MintingNotStartedYet()'), sel('WrongPoolStatus(uint8,uint8)'), 2, sel('NewOwnerIsZeroAddress()')
BURN = {'0x' + '0' * 40, '0x000000000000000000000000000000000000dead'}
SUFFIX = 'ba3'                                             # every token of Bankr ends like this
SCANNER = Path(__file__).with_name('scan_tokens.cjs')
WHO = {'DEV_SHARED_DEPLOYER', 'DEV_UNKNOWN'}               # what the robots say of a launch signed by Bankr, or older than the public nodes keep


def ask(chain, to, data, frm=None):
    """{'ok': hex} or {'no': hex of the refusal}; None = not read"""
    urls = rpc.FAST.get(chain) or rpc.RPC[chain]
    for i in range(4):
        q = {'to': to, 'data': data, **({'from': frm} if frm else {})}
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(urls[i % len(urls)], headers=rpc.UA, data=json.dumps(
                {'jsonrpc': '2.0', 'id': 1, 'method': 'eth_call', 'params': [q, 'latest']}).encode()), timeout=12))
        except Exception:  # noqa: BLE001
            r = {}
        if isinstance(r.get('result'), str):
            return {'ok': r['result']}
        e = r.get('error') or {}
        why = e.get('data') if isinstance(e.get('data'), str) else (e.get('data') or {}).get('data') if isinstance(e.get('data'), dict) else None
        if isinstance(why, str) and why.startswith('0x'):
            return {'no': why.lower()}
        time.sleep(.4 + .6 * i)
    return None


def judge(lock, asset, mint, move):
    """What the four answers prove (pure). '' = closed for good; else what is still open."""
    if not asset or not asset.get('ok') or not mint or not move:
        return 'unread'
    w = lambda i: '0x' + asset['ok'][2 + 64 * i + 24:2 + 64 * i + 64]      # noqa: E731
    if len(asset['ok']) < 2 + 64 * 10 or w(4) == '0x' + '0' * 40:
        return 'not of the factory'
    if w(1) not in BURN or w(2) not in BURN:
        return 'governance'
    no = mint.get('no')
    if no is None or not (no == '0x' or no.startswith(NOT_STARTED)):
        return 'mint'                                      # '0x' = the contract has no such function: a token that never had a mint
    go = move.get('no') or ''
    if not (go.startswith(NO_HEIR) or go.startswith(WRONG_STATUS) and int(go[10 + 64:10 + 128] or '0', 16) == LOCKED):
        return 'pool'
    return ''


def sealed(chain, token):
    lock = AIRLOCK.get(chain)
    own = ask(chain, token, OWNER) if lock else None
    if not own or len(own.get('ok') or '') < 66 or rpc.unpad(own['ok']) != lock:
        return False
    arg = rpc.pad(token)[2:]
    return judge(lock, ask(chain, lock, ASSET + arg), ask(chain, token, MINT, lock), ask(chain, lock, MIGRATE + arg)) == ''


def reasons(chain, token, why, gp):
    """The reasons of GoPlus without the two false alarms, when they are shown to be false."""
    owner = str((gp or {}).get('owner_address') or '').lower()
    if set(why) & FALSE_ALARMS and owner in ('', AIRLOCK.get(chain)) and sealed(chain, token):
        return [c for c in why if c not in FALSE_ALARMS]
    return why


def ours(token, entry, why=()):
    """Is this token read by the analysis of the queue?"""
    return bool((entry or {}).get('fac')) or token.endswith(SUFFIX) and bool(set(why) & WHO)


def scan(chain, token, on, until, folder=None, log=print):
    """One token through scan_tokens.cjs. {'why': reasons, 'entry', 'gate', 'row'} or None = not read this time (what was read is kept in `folder` for the next)."""
    left = until - time.time()
    if left < 45:
        return None
    kept = lambda: sum(1 for _ in Path(folder).glob('old_*')) if folder and Path(folder).exists() else 0      # noqa: E731
    had, t0 = kept(), time.time()
    env = {**os.environ, 'SCAN_EACH_MS': str(int(left * 1000)), **({'SCAN_STORE': str(folder)} if folder else {})}
    with tempfile.TemporaryDirectory() as d:
        jobs, out = Path(d) / 'jobs.json', Path(d) / 'out.json'
        jobs.write_text(json.dumps({'chain': chain, 'until': int(until * 1000), 'tokens': [{'token': token, 'on': 1 if on else 0}]}))
        try:
            subprocess.run(['node', str(SCANNER), str(jobs), str(out)], timeout=left + 90, check=False, env=env)
            got = json.loads(out.read_text()).get(token) or {}
            log(f'  factory: {token[:10]} {time.time() - t0:.0f}s, {kept() - had} old pieces read ({had} before)')
        except (subprocess.TimeoutExpired, OSError, ValueError) as e:
            log('  factory:', token[:10], type(e).__name__)
            return None
    res = got.get('result')
    if not res or got.get('late') or not got.get('entry') or not (res.get('factory') or {}).get('bankr'):
        return None                                        # out of time, or not shown to be a launch of Bankr: what the robot found stays
    why = [c for c in res['reasons'] if c != 'SCAN_TIMEOUT']
    if not why and not res.get('passed'):
        why = ['DEEP_INCOMPLETE']                          # never passes without the whole reading
    entry = {**got['entry'], 'fac': 1, 'who': res['factory'], 'checkedAt': int(time.time()), **({'map': got['map']} if got.get('map') else {})}
    entry['scan'] = {'cluster': {a: 0 for a, m in ((entry.get('deep') or {}).get('members') or {}).items() if not isinstance(m, dict) or m.get('via') == 'seed'}, 'sold': [], 'moved': [], 'burned': entry.get('burned') or 0}
    return {'why': why, 'entry': entry, 'gate': got.get('gate') or {}, 'row': got.get('row') or {}}


def put(row, got, excused):
    """What was read goes on the row, in the format of the robots."""
    g = got['gate']
    row.update({k: got['row'][k] for k in ('drawdownPct', 'lifeDropPct', 'floor', 'realUsd') if got['row'].get(k) is not None})
    row['gateReasons'] = sorted(set(excused(row, got['why'])))
    row['gate'] = {k: g.get(k) for k in ('devStatus', 'sellers24h', 'traders24h', 'lastTradeAt', 'holders', 'burns', 'checkedAt')} | {'dev': got['entry']['mint']['signer'], 'cluster': len(got['entry']['scan']['cluster'])}
    d = got['entry'].get('deep') or {}
    row['deep'] = {'status': d.get('status'), 'linked': d.get('linked'), 'holdPct': d.get('holdPct'), 'checkedAt': d.get('checkedAt')}
    return row
