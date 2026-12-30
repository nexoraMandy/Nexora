"""The case of SAME WALLET?, from the transactions kept in risk-intelligence/poison-hydra.json, with the hour of each block asked to the node of Base -> facts.json.   python3 facts.py"""
import json, pathlib, subprocess, time
D = pathlib.Path(__file__).resolve().parent; P = json.loads((D / '../../risk-intelligence/poison-hydra.json').read_text()); USDC = '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913'
def rpc(m, p):
    for u in ('https://mainnet.base.org', 'https://base-rpc.publicnode.com', 'https://base.gateway.tenderly.co'):
        try: return json.loads(subprocess.run(['curl', '-s', '-m', '20', '-H', 'content-type: application/json', '-d', json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': m, 'params': p}), u], capture_output=True).stdout)['result']
        except Exception: pass
when = lambda r: int(rpc('eth_getBlockByNumber', [r['blockNumber'], False])['timestamp'], 16); hms = lambda t: time.strftime('%H:%M:%S UTC', time.gmtime(t))
real, fake = P['five'], P['poison']; a = '0x' + real['logs'][0]['topics'][2][-40:]; lg = {l['address']: l for l in fake['logs']}; b = '0x' + lg[USDC]['topics'][2][-40:]
assert real['logs'][0]['address'] == USDC and int(real['logs'][0]['data'], 16) == 5_000_000 and int(lg[USDC]['data'], 16) == 0 and real['logs'][0]['topics'][1] == lg[USDC]['topics'][1] and fake['from'] != '0x' + lg[USDC]['topics'][1][-40:]
coin = next(l for k, l in lg.items() if k != USDC); assert int(coin['data'], 16) == 5_000_000; h = rpc('eth_call', [{'to': coin['address'], 'data': '0x95d89b41'}, 'latest'])[2:]; sym = bytes.fromhex(h[128:128 + 2 * int(h[64:128], 16)]).decode()
t1, t2 = when(real), when(fake); s = t2 - t1; o = {'real': a, 'fake': b, 'different': sum(x != y for x, y in zip(a, b)), 't1': hms(t1), 't2': hms(t2), 'day': time.strftime('%d %b %Y', time.gmtime(t1)), 'later': f'{s // 60} MIN {s % 60} S', 'txReal': real['transactionHash'], 'txFake': fake['transactionHash'], 'stranger': fake['from'], 'symbol': sym,
     'read': 178, 'fakes': len(json.loads((D / '../../api/_false_links.json').read_text())), 'tokens': len({x.split(':')[0] for x in json.loads((D / '../../api/_false_links.json').read_text())})}   # 178: the reading of 29/12/2026 (CLAUDE.md, NENHUMA CARTEIRA LIGADA AO DEV SEM PROVA)
(D / 'facts.json').write_text(json.dumps(o, ensure_ascii=False, indent=1)); print(o, [hex(ord(x)) for x in sym])
