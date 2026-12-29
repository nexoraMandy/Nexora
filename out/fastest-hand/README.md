# THE FASTEST HAND — o caso 010, fechado (28/12/2026)

Pedido do dono: "Faz um vídeo fechando o caso 10, quero o vídeo com a Mandy nova e estética completa do Mandy files, deixando a bem bonita com sombras luzes reflexos e etc". E, da ideia: "Lembra do caso que você fez o vídeo e tinha robôs que conversavam?".

`NEXORA-The-Fastest-Hand-en.mp4`: 64 s, inglês, 1920×1080, 30 quadros por segundo. A Mandy nova (../mandy-3d) interroga um crupiê de latão que mora numa cabine de vidro. O roteiro, cena a cena, está no `ROTEIRO.md`.

- **O crupiê é de latão, não de lata, de propósito.** Nada na blockchain liga este robô aos do caso 013; rosto, voz e cenário são outros para o filme não sugerir isso.
- **O que o filme não diz:** quem controla o robô, nem que ele é crime. Endereço não é pessoa. Ele continua ligado; o caso fecha porque a vida inteira dele foi lida.
- **Todo número** sai de `data/research/robot-close-2026-12-28.json` (`scripts/radar/case_robot.py`, 28/12/2026, 21:40 UTC). A fita na mesa é um trecho das trocas de verdade (`tape.json`: token, pagou, recebeu, ganhou ou perdeu), com a do $NEXORA no meio.
- **Bordões:** "Low lights, slow bass, nothing to worry about." e "Here's what I found.".

| Arquivo | O que é |
|---|---|
| `machine.js` | o crupiê, a cabine, os braços e as 24 mãos (as de cinco dedos de `../mandy-3d/hands.js`, em latão) |
| `table.js` | o sino, as moedas (estrela = um token qualquer, N = o nosso), a fita, a pasta, a tinta do carimbo |
| `film.js`, `type.js`, `film.html` | as cenas, as letras |
| `acting.py`, `faces.sh`, `lines.py` | a atuação da Mandy, os rostos, o segundo de cada palavra |
| `say.py`, `vo/` | as seis falas novas dela (ElevenLabs, só em inglês; ~50 créditos), duas tomadas de cada |
| `brassvoice.py`, `robot.json` | a voz do crupiê, feita aqui sem custo (espeak-ng passado por uma garganta de latão); não é a voz de lata do caso 013 |
| `mix.py` | a banda do site (assets/band), as vozes e os ruídos, todos feitos ali |
| `rec.js`, `cut.json`, `lab.js`, `sheet.py` | gravação em pedaços, a bancada do crupiê, folhas de prova |

## Refazer
Com o ambiente de `../mandy-3d` (o `README.md` de lá): `NXV_WORK` (rostos e texturas), `BENCH` (as poses deste filme), `NXV_MODELS`, `NXV_OV`.
1. `python3 acting.py takes`, `./faces.sh` (~15 min), `python3 acting.py sync` (a boca contra cada letra), `python3 lines.py`.
2. `python3 brassvoice.py test`, `python3 mix.py`.
3. `OVER=$BENCH node rec.js preview 5.6,15.9` (provas), `OVER=$BENCH node rec.js part 0,1,2` (pedaços de `cut.json`), `node rec.js join`.
Quatro geradores de rosto e um navegador não cabem juntos em 16 GB de memória: primeiro os rostos, depois as imagens.
