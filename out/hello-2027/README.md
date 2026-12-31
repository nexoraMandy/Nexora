# Hello, 2027 (31/12/2026): dois vídeos
1920×1080, 60 quadros por segundo, inglês, 120 BPM (uma batida = 0,5 s). Pedido do dono: "Faz um vídeo so do token que fez os 1300% com o feliz ano novo no final, e faz um que começa com o feliz ano novo e começa 2027 com muitos tokens subindo muito, mostrando os 3 tokens com o maior pnl de 2026"; e, do primeiro: "faz o card dele flutuando em 3d, se revelando como se fosse uma carta lendária sendo achada".

**1. `NEXORA-KIT-Legendary-Find.mp4`** (51 s, `kit13.js`)

| Batida | O que acontece |
|---|---|
| 0 a 8 | +1,390% em fogos · "In 38 hours." · Rewind: tudo corre para trás |
| 8 a 18 | o site de verdade: o mouse acha a bolha do $KIT · achado em 30/12, a $7,124 |
| 18 a 29 | a TESE e a aba DEV · "Let me check this dev's wallet." · "The dev never sold. Not one cent." |
| 29 a 47 | a subida, negociação por negociação: caiu dez horas, acordou, devolveu quase tudo, continuou |
| 47 a 56 | o topo, com o valor de agora ao lado |
| 56 a 75 | a carta: sai fechada do chão de luz, cinco batidas de coração, vira e se revela · "Legendary find." |
| 75 a 102 | a Mandy: 2026 vira 2027, "Happy New Year! New calendar, same wallets." |

**2. `NEXORA-Hello-2027.mp4`** (41 s, `hello.js`)

| Batida | O que acontece |
|---|---|
| 0 a 10 | a Mandy no meio, o relógio em 23:59:57, o 26 vira 27, "Happy New Year!" |
| 10 a 30 | "Here's what I found.": quinze tokens estouram, do menor topo ao maior, cada um com o topo e o agora |
| 30 a 59 | os três maiores de 2026: $PRISM, $QYRON, $KIT |
| 59 a 69 | as três cartas do site em 3D, no palco dele |
| 69 a 81 | "New calendar, same wallets.", a piscada, NEXORA |

- **Os números são de 31/12, 19:55 UTC** (`data.py` → `data/films.json`; a data está na tela) e batem com a carta de cada token no site. A curva dos três (`line.cjs`) foi lida negociação por negociação.
- **"Os três maiores de 2026" = os que continuam na lista.** Entre todos os que já passaram por ela, o $BOHM (+805%) e o $STAFFA (+391%) subiram mais que o 2º lugar, mas o lado do dev vendeu e eles saíram de vez; o $WETO (+262%) também saiu. O filme diz isso na tela ("STILL ON THE LIST. THE ONES WHOSE DEV SOLD ARE OUT").
- **Nunca o topo sem o agora.** Os 18 têm topo de 50% ou mais desde que foram achados; sete deles valem hoje menos do que quando foram achados, e o filme mostra. O $DARWIN ficou fora por ter alerta aberto. O alerta do $QYRON (a MetaMask marcou o site dele como malicioso) está na cena dele.
- **A carta em 3D** (`card3d.js`): a imagem é a carta de verdade do site (`img/*-front.png`); a espessura, a moldura de ouro, a folha holográfica e o verso fechado são desenhados num WebGL próprio. `plate(url, W, H)` devolve uma função: posição, tamanho, giro, brilho.
- **Usa o que está em `../last-24-hours`:** desenho (`kit.js`, `fire.js`), gravação do site (`site.js`, com `CLIPS=…/clips.js`), instrumentos (`synth.py`), luz dos fogos nela (`her.py`), letras, imagens e vozes. O motor do rosto da Mandy está em outras branches (ver o README de lá). A atuação com a câmera no meio é a do `mandy/act.py` daqui; `sky.py` é a lista de fogos do 2º filme.
- **Voz:** nenhuma gravação nova. Bordões: "Let me check this dev's wallet." e "The dev never sold. Not one cent." (1º); "Here's what I found." (2º).
- **Refazer:** `data.py`, `line.cjs`; `NXV_WORK=PASTA CLIPS=$PWD/clips.js node ../last-24-hours/site.js rec CLIPE` (`find`, `dev`, `thesis`, `phone`); `python3 music.py kit13|hello`; `FILM=kit13|hello node rec.js preview b5,b23.5 PASTA` para olhar, `… video 0 4` quatro ao mesmo tempo, `… join SAIDA.mp4`. O texto dos posts está em `LEGENDA.md`.
