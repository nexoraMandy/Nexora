# Scan it. Share it. (28/12/2026)
24 s, 1920×1080, 60 quadros por segundo, inglês, sem voz. Pedido do dono: "um vídeo escaneando algum token da rede nova que foi adicionado, mostrando o cartão também. Tipo, a pessoa escaneando, aí mostra o token e mostra o cartão para ser compartilhado".

| Tempo | O que acontece |
|---|---|
| 0,0 | FOUND A TOKEN ON INK? |
| 1,0 | um celular em 3D com o site de verdade: a Mandy abre e o CA do $DAWN é colado |
| 3,9 | o scan roda (os 43 s dele em 5,8 s), e cada checagem entra ao lado quando aparece na tela |
| 10,0 | PASSED |
| 11,5 | a página do token e o toque em SHARE |
| 13,2 | o card sai do celular; em 15,5 vira (a tese e o que foi conferido) e em 17,5 volta |
| 18,5 | o post com o card e o texto do botão POST ON X, em menos linhas |
| 21,5 | SCAN IT. SHARE IT., com os cards de outros sete tokens |

- **Tudo é de verdade:** `scan_run.cjs` passou o $DAWN pela fila do site (`data/run_DAWN.json`, um retrato a cada meio segundo) e `site.js` gravou a página do site num celular, quadro a quadro, com esse scan. Os cards vêm do site oficial (`cards.sh`). A tela diz que o scan está acelerado, que ele abre com 250 mil $NEXORA e que não é recomendação.
- `film.js`: tudo calculado a partir do tempo (`__frame(t)`); a tinta é a do `../ink-video`.
- **Refazer:** cópia local do site com as funções de `api/` na porta 8766; `node scan_run.cjs 0xTOKEN SYM` (com `SCAN_LIVE_MS=600`); `node site.js rec scan` e `node site.js rec token`; `./cards.sh`; `python3 data.py`; quadros soltos com `node rec.js preview 5,14.4`; pedaços ao mesmo tempo com `node rec.js video 0 260` …
  até 1440; o som (`render_station.js` no alto do `mix.py`, `node render_sfx.js pulse swoosh tick blip token rise chime`, `python3 mix.py`) e `node rec.js join`.
- **Por que o $DAWN:** o robô do site já tinha achado ele, então o card traz o FOUND BY NEXORA AT. Token que acabou de ser escaneado e ainda não entrou na lista ao vivo sai sem esse número.
