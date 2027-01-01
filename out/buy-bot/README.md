# As imagens do robô de compras do Telegram (01/01/2027)

Pedido do dono: "Eu tenho um buy bot no Telegram, que vai apitando sempre que entra uma compra. Mas a imagem está muito feia… uma imagem, 1 por 1, bem bonita"; depois: "faz algumas imagens widescreen também, faz bastante variação para escolher uma… foca na imagem, esquece GIF".

Oito ideias, cada uma quadrada (1600×1600) e widescreen (1920×1080). `Choose-Square.jpg` e `Choose-Wide.jpg` mostram todas juntas, com o número.

| Nº | Cena (`scenes.py` / `post.py`) | O que mostra |
|---|---|---|
| 1 | `hype` | a Mandy comemorando, letras em 3D e moedas no ar |
| 2 | `hand` | a moeda do $NEXORA em cima da mão dela, com anéis de luz |
| 3 | `neon` | o letreiro de neon na parede de tijolo, e ela na luz dele |
| 4 | `candle` | a vela verde, bem maior do que ela |
| 5 | `node` | o mapa de bolhas: a carteira nova acende e tudo corre para ela (a identidade do banner oficial) |
| 6 | `psst` | a detetive do MANDY FILES contando um segredo |
| 7 | `pop` | adesivo de quadrinhos |
| 8 | `moon` | só a moeda, no escuro, e duas palavras |

- **Nada que envelhece está escrito:** nem valor, nem quantidade, nem promessa. Isso quem diz é o texto do robô, embaixo da imagem.
- **A moeda do $NEXORA** (`coin` no `kit.py`) é em 3D de verdade: esmalte azul, o hexágono com o N do ícone do site em prata e borda de ouro. Serve para outros vídeos e imagens.
- **Refazer:** `bash out/buy-bot/make.sh PASTA` (Blender por `pip install bpy`). Uma cena só: `python scenes.py hype sq 1 40 && python post.py hype sq`; prévia rápida: `python scenes.py hype sq .3 16`.
- **Aprendido:** a luz na borda da Mandy é uma linha fina e forte mais uma larga e fraca (`relit.py`); só a larga vira um contorno borrado, com cara de recorte. Bolha de vidro só soma luz, nunca escurece o que está atrás. Para a prata não ficar preta, há um painel de luz exatamente onde a parte lisa da moeda reflete (`catch`).
