"""data.json of the film: what is on the screen, from the real scan (data/run_DAWN.json), the card (data/info.json) and the recording (site/*.json)."""
import json
r = json.load(open('data/run_DAWN.json'))['job']; x = r['result']; i = json.load(open('data/info.json')); usd = lambda v: f'${v / 1e3:.1f}K'  # noqa: E731
sale = x['contract']['evm']['sale']; linked = x['deep']['linked']; assert x['passed'] and x['dev']['status'] == x['deep']['status'] == 'CLEAN' and sale['sold'] == sale['tried']
rows = [[5.0, usd(x['market']['liquidity']), 'LIQUIDITY IN THE POOL'], [6.0, f"{sale['sold']} OF {sale['tried']} CAN SELL", 'SALE SIMULATED WITH REAL HOLDERS'], [7.0, f"{x['sellers24h']} REAL SELLERS", 'IN 24 HOURS'], [8.5, 'DEV NEVER SOLD', 'READ ON THE BLOCKCHAIN'], [9.5, f'{linked} SIDE WALLETS' if linked else 'NO WALLET FUNDED', 'LINKED TO THE DEV, NONE SOLD' if linked else 'BY THE DEV AROUND THE LAUNCH']]
found = i.get('found')
front = (f"FOUND BY NEXORA AT  {found}\n{i['on']}\n" if found else '') + (f"ATH SINCE FOUND  {i['ath']} · {i['v']}\n" if i.get('ath') else f"LAST 24 HOURS  {i['v']}\n") + f"VALUE NOW  {i['now']}\nDEV  NEVER SOLD"
post = f"{i['name']}  ·  " + (f"Found by NEXORA at {found}\n" if found else '\n') + (f"ATH since found: {i['ath']} ({i['v']})  ·  Now: {i['now']}\n" if i.get('ath') else f"Now: {i['now']}\n") + i['say'] + '\nCA ' + r['address']
json.dump({'ca': r['address'], 'rows': rows, 'front': front, 'back': 'WHAT IT IS\nTHE BET\nWHAT IS MISSING\nWHAT NEXORA CHECKED\nAND THE RED FLAG', 'post': post,
           'foot': f"A REAL SCAN OF {round((r['doneAt'] - r['startedAt']) / 1000)} SECONDS, SPED UP  ·  28 DEC 2026  ·  THE SCAN OPENS WITH 250,000 $NEXORA  ·  NOT A RECOMMENDATION",
           'ring': ['DAWN', 'QYRON', 'SIPHON', 'STAFFA', 'PAWN', 'PRISM', 'FILLS', 'UNSEE'], 'site': {k: json.load(open(f'site/{k}.json')) for k in ('scan', 'token')}}, open('data.json', 'w'), indent=1)
print(front, '\n--\n', post)
