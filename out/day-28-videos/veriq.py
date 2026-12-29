"""$VERIQ, 23 a 24/12: as compras de cada hora nas 24 horas antes de ele sair da lista (24/12, 17:10 UTC), lidas no pool. Grava data/veriq.json."""
import json, sys, urllib.request
sys.path.insert(0, '../../scripts/radar')
import rpc, token_gate
T = '0x66c090e327a147122b36a83f729c03e3418efeac'; END = 1798132200
P = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.dexscreener.com/tokens/v1/robinhood/{T}', headers={'user-agent': 'nexora-research/0.1'}), timeout=30))
P = [p for p in P if len(p['pairAddress']) == 66]; print([(p['pairAddress'][:10], p['quoteToken']['symbol']) for p in P])
head = rpc.head('robinhood'); c = rpc.block_times('robinhood', [head, head - 5_000_000]); (b1, t1), (b0, t0) = sorted(c.items(), reverse=True)[:2]; rate = (b1 - b0) / (t1 - t0)
at = lambda t: int(b1 - (t1 - t) * rate)      # noqa: E731
lo, hi = at(END - 86400) - 40_000, at(END) + 40_000
q = rpc.block_times('robinhood', [lo, (lo + hi) // 2, hi]); K = sorted(q.items())
def when(b):
    for (x, tx), (y, ty) in zip(K, K[1:]):
        if b <= y: return tx + (ty - tx) * (b - x) / (y - x)
    return K[-1][1]
H = [0] * 24; n = 0; last = 0
for p in P:
    first = T < p['quoteToken']['address'].lower()
    for l in rpc.logs('robinhood', lo, hi, ['0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f', p['pairAddress']], address=token_gate.POOL_MANAGER, span=400_000, workers=3):
        d = l['data'][2:]; v = int(d[0:64] if first else d[64:128], 16); v -= (1 << 256) if v >> 255 else 0; t = when(int(l['blockNumber'], 16))
        if v > 0 and END - 86400 <= t < END: H[int((t - (END - 86400)) // 3600)] += 1; n += 1; last = max(last, t)
print(n, H, 'última compra', round((END - last) / 60), 'min antes'); json.dump({'h': H, 'n': n, 'quiet': round((END - last) / 60)}, open('data/veriq.json', 'w'))
