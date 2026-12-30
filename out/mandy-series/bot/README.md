# MANDY ON TELEGRAM: a demonstração do bot (30/12/2026)

O dono pediu um vídeo da Mandy influencer mostrando o bot que vamos fazer: o sinal que chega, o acompanhamento, o alerta quando o dev vende, o CA colado, o token da comunidade com o nome de quem achou e a chave dos 250 mil. Depois: "mostra que tem uns 9 filtros… que antes de achar um token ele descarta vários… mesmo sendo bom vai ficar em análise, pode cair… pode voltar… para não dar sinal no topo… a gente quer transparência, mas não vai contar como o sistema funciona… a Mandy no vlog, demonstrando com o telefone… mostrando um pouco do site, um pouco do Telegram".

70 segundos, em pé (1080×1920), 60 quadros por segundo, inglês, com a voz dela e legendas. **Fora do site. O bot ainda não existe:** o celular leva a etiqueta DEMO e o fim diz "coming soon". O plano do bot está em `BOT-TELEGRAM.md`, na raiz.

| Segundo | O que acontece |
|---|---|
| 0 | O quarto, o celular na frente dela: "Mandy joined the group" |
| 4 | Mais de 700 tokens lidos; a lista verdadeira dos recusados, cada um com o motivo |
| 7 | Os nove filtros. Três deles de perto: o dev, os snipers, o grupo que é uma mão só |
| 14 | A lista: o token cai, continua em análise e volta |
| 19 | O preço de verdade do $QYRON: nunca no topo; achado depois de cair 82%; +360% |
| 24 | O celular vibra: NEW SIGNAL |
| 28 | A convicção: GAMBLE, STRONG, HIGH RISK, e o estúdio muda de cor |
| 31,5 | 2X, 4.9X |
| 35,5 | "And if something breaks…": a sala apaga, o alerta, e a página verdadeira do site um dia depois |
| 46 | "Send me any address": um token que o site já conhece, e um novo sendo escaneado |
| 56,5 | O sinal com o nome de quem achou |
| 61 | A chave: 250.000 $NEXORA |
| 65 | "See you in the group", a piscada, o fim com o CA |

## O que é verdade na tela
`facts.json` tem tudo, com as transações. O $STAFFA é um caso real do começo ao fim: achado, 4,9x, uma carteira abastecida pelo dev vendeu, a NEXORA tirou o token três minutos depois, e no dia seguinte ele valia 86% menos. As telas do site são capturas de 30/12/2026 (`site/`). **São exemplos:** as mensagens do bot, o token `0x7c1e…a41b`, "@you" e os tokens A, B e C.
- Nenhum número da régua aparece: só o nome do que é checado.
- $QYRON e $PRISM levam a red flag deles na tela. **Conferir os dois e a página do $STAFFA no dia de postar.**
- Não mostrar um @ do bot antes de ele estar registrado: alguém pode pegar o nome.

## Como é feito
- `lines.py` (as 16 falas novas, ~150 créditos) e `vo/`; bordões: "Here's what I found." e "The dev sold through a side wallet. Out." (este também esteve no filme anterior: é a frase exata do que aconteceu).
- `act.py` (ela), `scene.py` (os lugares e a montagem), `sound.py` (CITY POP e TECHNO do rádio a 120 batidas), como em todo episódio da série.
- **`ui/`: o celular, o Telegram, os filtros e os gráficos são uma página só** (`stage.html`, `stage.js`, tudo em função do segundo), gravada com fundo transparente por `rec.js` e posta por cima. O vídeo redondo dela dentro da conversa sai antes (`scene.py WORK pip i n`).
- Para outro vídeo com celular: uma conversa nova é uma lista de mensagens no `chat(…)`; `hero` mostra o celular grande, `front` o põe na frente dela.

## Refazer
Como no `../README.md`, com duas coisas a mais:
1. **A máquina.** Os rostos usam uma peça do processador (AMX) que nem toda máquina tem (`grep amx /proc/cpuinfo`). Sem ela: precisão `f32` no `face.py` do kit (com `bf16` cada rosto levava dez vezes mais), dois programas com `TH=2`, uns 13 rostos por minuto. Por isso o `keys.py` escolhe quais fazer (um em cada cinco, mais os lábios que fecham, as piscadas e as viradas) e o `mend.py` calcula os do meio: 609 no lugar de 1.245.
2. `WORK/ui` = as fontes, `glassb.png`, as capturas de `site/` e `prices.json`; `scene.py WORK pip 0..3 4`, depois `node ui/rec.js WORK part 0..3 4`, depois `common.py bot WORK part 0..3 4`.
3. **Quatro cuidados que este ensinou:** (a) todos os rostos de uma cena saem da mesma precisão de cálculo: misturar `bf16` e `f32` faz o rosto pular (medir o passo de um quadro ao outro acha isso na hora); (b) não mexer em `raw/` enquanto o `film.py` lê; (c) palavras grandes na parede pedem `ring=0` no `studio` (fica só a luz do anel), e `st.nm` muda o tamanho e a altura da palavra acesa, para o cabelo dela não cobrir; (d) o vídeo redondo dela (`pip`) tem de existir antes da camada do celular.

## Texto do post
```
I'm moving into your Telegram.

Nine filters before a single signal. Then I keep watching.
It doubles, I tell you. A dev wallet sells, I tell you that too.

Find a good one first and the signal goes out with your name on it.

Coming soon.

$NEXORA
0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6
```
