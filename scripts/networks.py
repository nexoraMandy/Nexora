"""As redes do site num lugar só (28/12/2026, quando a Ink entrou): nome, explorador, cor e a moeda em dólar de cada uma. Tudo na
página pergunta aqui (`nxNet(rede)`); rede nova = uma linha no NETS, o robô dela e a leitura dela em api/_scan_lib.cjs."""
import json

import features

# n = nome inteiro, s = nome curto, x = explorador, e = nome dele, usd = dólar mais usado, c = cor nas telas escuras, own = tem lista própria no servidor
NETS = {
    'robinhood': {'n': 'Robinhood Chain', 's': 'Robinhood', 'x': 'https://robinhoodchain.blockscout.com', 'e': 'Blockscout', 'usd': 'USDG', 'c': '#31ce81'},
    'base': {'n': 'Base', 's': 'Base', 'x': 'https://basescan.org', 'e': 'Basescan', 'usd': 'USDC', 'c': '#4f6dff', 'own': 1},
    'ink': {'n': 'Ink', 's': 'Ink', 'x': 'https://explorer.inkonchain.com', 'e': 'Ink Explorer', 'usd': 'USDC', 'c': '#9a6bff', 'own': 1},
}
JS = r'''
/*nx-net*/self.NXNETS=__NETS__;self.nxNet=c=>NXNETS[c]||NXNETS.robinhood;self.nxNetL=pt=>{const n=Object.values(NXNETS).map(x=>x.s);return n.slice(0,-1).join(", ")+(pt?" ou ":" or ")+n[n.length-1]};
'''.strip()


def on():
    return {k: v for k, v in NETS.items() if k != 'ink' or features.on('rede_ink')}


def apply(s):
    if s.count('</head>') != 1:
        raise SystemExit('networks: </head> não encontrado ou repetido')
    js = JS.replace('__NETS__', json.dumps(on(), ensure_ascii=False, separators=(',', ':')))
    return s.replace('</head>', f'<script id="nx-net">{js}</script></head>', 1)
