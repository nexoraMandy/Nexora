# COFFEE FIRST: o vlog da Mandy (01/01/2027)

O dono: "Quero um vídeo da Mandy no estilo vlog respondendo dúvidas". **Fora do site.** Em inglês, em pé (1008×1792, 30 quadros por segundo, o que o X aceita), 51,3 s, com a voz dela, música e legendas. `NEXORA-Coffee-First.mp4` é a cópia leve; a inteira foi mandada no chat e se refaz como está embaixo.

**A ideia:** um dia inteiro com ela segurando o celular. Ela acorda, sai, sobe no terraço, volta para casa, e a cada parada responde o que as pessoas perguntam. A frase da manhã ("Coffee first, then the files.") é paga no fim: à meia-noite a luz do quarto se apaga e acende a do MANDY FILES.

| Segundo | Onde | O que acontece |
|---|---|---|
| 0,0–2,7 | os quatro lugares | Uma pergunta por batida: o filme abre com o primeiro instante de quatro das respostas |
| 2,7–7,2 | quarto, 7:04 AM | "Good morning! Coffee first, then the files." Ela levanta a caneca |
| 7,2–10,0 | quarto | **who are you, btw?** |
| 10,0–12,7 | quarto | **is it free?** (no pé: o premium abre com 250.000 $NEXORA na carteira) |
| 12,7–20,3 | rua, 1:20 PM | O celular é jogado para o lado e para na rua. **can I trust the numbers?** |
| 20,3–24,0 | rua | **but look at that VOLUME:** ela sai para o canto e fica espiando, o foco vai para trás, e a multidão é o mesmo homem doze vezes, com a etiqueta SAME WALLET |
| 24,0–28,0 | terraço, 6:52 PM | **just tell me what to buy** |
| 28,0–33,3 | terraço | **has a wallet ever fooled you?** (o caso 013 do MANDY FILES) |
| 33,3–37,3 | quarto, 11:58 PM | Ela tem uma regra simples para dormir bem |
| 37,3–43,3 | quarto | **and YOUR dev? sold yet?** A pergunta queima no papel enquanto ela responde |
| 43,3–46,0 | quarto | A prova: uma saída da carteira, desde sempre, e foi a queima |
| 46,0–50,0 | MANDY FILES | "New day…": a luz da detetive acende |
| 50,0–51,3 | fundo preto | "then the files." |

## O que está escrito na tela, e de onde vem
- **"1 transfer out. Ever. 41,546,707 burned on Dec 22. The wallet holds 252,350 today."** Lido na Robinhood Chain em 01/01/2027 (bloco 151.149.564): a carteira que lançou o $NEXORA (`0xc7cc…20c5`) mandou o token para fora uma vez só, para o endereço de queima (`0xa30cd860…6ccb`, 22/12, 23:23 UTC). **Depois da queima ela comprou 252.350 $NEXORA** (`0x92fdaa15…c1da`): por isso o filme não diz mais "He burned everything he kept", que era verdade até ali. Antes de postar em outro dia, ler de novo.
- **"premium opens with 250,000 $NEXORA in your wallet"**: o mínimo de `scripts/premium.py`.
- **O caso 013**: a carteira que era a nº 1 do mapa e saiu dele (STRINGS ATTACHED).
- A multidão repetida é uma imagem: nenhum token é apontado, e a etiqueta só explica por que volume não é gente.
- Nenhuma nota, peso ou régua é dito; ela diz que não escolhe o que a pessoa compra.

## A voz
**Nenhuma fala nova:** tudo já estava gravado no site (0 crédito; a conta só volta a ter crédito em 25/01/2027). As perguntas foram escolhidas aqui a partir do que ela já sabia responder. Com crédito, dá para trocar por perguntas de verdade: é só mudar `VO` e `ASK`.
Bordões: "The dev never sold. Not one cent." e "Let's find something interesting.".

## O que é novo aqui (serve para outro vlog)
- **A mão que segura o celular** (`hand`, `whip` no `scene.py`): a câmera treme, caminha e é jogada de um lugar para o outro; o lugar se mexe mais do que ela, porque está mais longe. O corte fica escondido no meio do borrão.
- **Quatro lugares em 3D** (`places.py`): o quarto da série de manhã e de madrugada, uma rua ao meio-dia e um terraço no fim da tarde. Tudo é feito nítido; a lente abre depois, no `scene.py`, e por isso o foco pode ir dela para a rua e voltar.
- **A luz dela é a do lugar** (`S_`), inclusive a do papel pegando fogo.
- **A legenda fica sempre embaixo do papel,** nunca em cima (`C.Y0`, no `paper`).
- **Objeto na mão sem mão:** a caneca entra pelo canto, com a alça e o fundo fora do quadro. No meio da tela ela parecia flutuar.
- **Ela lê a pergunta antes de responder:** desce os olhos, pisca, volta e reage (`ask` no `act.py`).

## Refazer
O motor da série mora no branch `claude/brave-wozniak-lb3za0` (`out/mandy-presents`, `mandy-series`, `mandy-room`, `mandy-set`); os rostos vêm de `out/mandy-3d` e `out/mandy-kit/setup.sh`. Copie essas pastas para fora do repositório e aplique `film.patch` no `mandy-presents/film.py` (recorte maior do que o filme, para a mão poder andar).
As palavras novas: `phones.py learn cmudict.dict are as asleep beginning by changed coffee count day dollars estimates explore favorites few files financial fire host house interesting investigated learned left "let's" long mandy map mine morning or own people pick promise public radio real rules same scores smart so sphere tap trades volume was yes`.
1. **Os lugares** (Blender, `bpy`; `SETS`, `SCREEN` e `TH=1` no ambiente): `places.py NOME SAÍDA.exr .55 48` para `room-day room-sun room-sign room-neon room-night roof`, `places.py mug mug.png`, e a rua, um quadro por vez: `places.py street PASTA .3 8 i n 2 372 728` (de dois em dois, fora de foco) e `.5 12 i n 1 654 714` (o pedaço em foco). Uma hora ao todo.
2. **Ela:** `EVEN=1`, `ACT=` esta pasta, `KIT3`, `NXV_WORK`, `PIC=b07` (e de novo com `b04`): `move.py`, `words.py`, `faces.py gen i 3`, `mend.py base | part | judge`, `film.py track | part`. ~870 rostos, ~20 min.
3. **O filme:** `PLACES=` a pasta dos lugares; `common.py` esta pasta `WORK still FOLHA.jpg 0.3 3.4 5.2 …` para olhar, `part i 4` para gravar; `mix.py` (daqui) para o som; `join30.sh WORK NOME.mp4`; `python3 scripts/pack_video.py NOME.mp4`.
Dois cuidados que custaram tempo: rodar `film.py one 47` sozinho antes dos `part` de cada foto (os programas juntos brigam pelo mesmo arquivo de apoio), e dar limite longo aos trabalhos em segundo plano (o ambiente corta em 30 minutos).

## Legenda para postar
```
You keep asking me things, so I took you with me for a day.

7:04 AM. Who am I? Is it free?
1:20 PM. Can you trust the numbers? Volume is not people.
6:52 PM. Just tell me what to buy. No.
11:58 PM. And our own dev? One transfer out, ever. It was a fire.

Coffee first. Then the files.

Ask me something. The next one is yours.

$NEXORA
0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6
```
