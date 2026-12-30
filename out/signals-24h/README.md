# Três vídeos de 30/12/2026: os sinais por rede, o endereço parecido e quanto tempo as carteiras ficam
1920×1080, 60 quadros por segundo, inglês, sem voz, 120 batidas por minuto. Pedido do dono: "Faça 1 vídeo com a identidade do site no estilo motion mostrando os sinais que mais subiram em cada rede nas últimas 24 horas. E mais 2 conteúdos sobre algo relacionado ao site. Legendas juntos um poucos maiores". Nada foi publicado no site.

| Vídeo | O que acontece |
|---|---|
| `NEXORA-Top-Signals-By-Network` (41 s) | A Mandy no palco com o primeiro de cada rede; depois, em cada rede, uma corrida de 24 horas (uma batida = três horas de preço de verdade), o primeiro com o valor de antes, o de agora e a red flag, e o segundo e o terceiro; no fim, todos os sinais da lista: quantos subiram e quantos caíram |
| `NEXORA-Same-Wallet` (28 s) | Dois endereços iguais na forma curta; o meio abre e 29 de 40 letras são diferentes; o caso real de 22/12 na Base; o histórico em que só uma linha é verdadeira; NO MONEY MOVED, NO LINK |
| `NEXORA-How-Long-Do-They-Stay` (30 s) | As operações das carteiras do mapa em 24 horas, cada pulso uma operação; um cronômetro em que cada bolha é uma entrada e apaga quando a carteira sai |

## O que é verdade na tela
- **Um sinal conta de quando a NEXORA achou o token,** ou de 24 horas atrás, o que for mais novo (`data.py`). O lançamento não conta: em 30/12 o $COLLECTIVE estava +1.464% "em 24 horas" na DEX Screener e −14% desde que foi achado, e por isso não aparece. Só token que está na lista, com a red flag junto.
- **A corrida é cada negociação do pool, lida na blockchain** (`line.cjs`, com o leitor do site). Os gráficos da GeckoTerminal chegam umas 4 horas atrasados na Ink, e a primeira versão ligava o buraco com uma reta: não era preço. Entre duas negociações o preço não anda, e a linha fica parada. Só o $YB, negociado contra $DGUY, usa os gráficos em dólar.
- **`facts.json`**: as duas transações do golpe, com a hora lida no bloco. O pagamento de 5 USDC é às 04:47:58; às 04:50:22 um estranho escreve "0 USDC" para a carteira parecida, junto com uma moeda falsa chamada USDC em letras de outros alfabetos. Os 178 tokens e as 8 falsas são da leitura de 29/12 (`CLAUDE.md`).
- **`stay.json`**: tudo o que o robô das carteiras gravou no dia (só a Robinhood Chain). Uma estadia vai da primeira compra à última venda do mesmo token pela mesma carteira. Os tokens não têm nome no vídeo: a maioria nunca passou pelo filtro.
- **O dos sinais envelhece em horas.** Antes de postar outro dia, refazer; e conferir na lista se nenhum dos nove saiu.

## Refazer
```
python3 facts.py; python3 mandy.py                  # uma vez
python3 data.py && node line.cjs                    # os sinais e o caminho de cada um; se ele pedir WRITE A SHORT ONE, escrever a red flag curta em SHORT
git clone --bare --single-branch --branch nexora-radar-state --shallow-since="25 hours ago" <repositório> HIST; python3 stay.py HIST
node rec.js signals preview b0,b17,b25 PASTA; python3 sheet.py PASTA folha.jpg        # quadros soltos (b = batida)
sh all.sh                                           # música, quadros e montagem dos três (~8 min) → full/
```
`kit.js` tem o palco do site, as bolhas de vidro com a foto do token, as letras e a passagem de uma rede para outra: serve para outros vídeos com a cara do site. `synth.py` são os instrumentos (feitos aqui, por síntese) e `music.py` a música de cada um: o preço do primeiro é a melodia da corrida, cada letra diferente e cada operação são uma nota. Fontes: Barlow Condensed e IBM Plex Mono (OFL).

## Textos dos posts
Em `LEGENDAS.md`. Terminam com o CA e nunca levam o link do site.
