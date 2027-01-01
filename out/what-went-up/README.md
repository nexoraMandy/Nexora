# WHAT WENT UP: os tokens que mais subiram no dia (01/01/2027)

O dono: "Faz um vídeo mostrando os tokens que mais subiram nas 24 horas dando destaque para os principais logo no início. Mostrando depois vários cards de outros tokens. Faça com a identidade do site junto com a Mandy e Motion com widescreen. Se tiver algum token que subiu muito além das 24 horas mostre, tem que mostrar aonde a Nexora achou e quais foram os critérios". E, no meio: "Respeite a estética do site". **Fora do site.**

`NEXORA-What-Went-Up.mp4`: 68 s, 1920×1080, 60 quadros por segundo, inglês, 120 BPM (uma batida = 0,5 s). É a cópia leve; a inteira foi mandada no chat. O texto do post está em `LEGENDA.md`.

| Segundo | O que acontece |
|---|---|
| 0–4 | TODAY'S TOP 3: as três bolhas do mapa, numeradas, uma por batida, e a Mandy de perto |
| 4–13 | O 3º, o 2º e o 1º: o painel do site, as 24 horas de cada um na blockchain, quanto valia, quanto vale, e com quanto a NEXORA achou |
| 13–21 | "And they weren't the only ones.": as cartas do site passam pelos dois lados dela, e no fim quantos subiram e quantos caíram |
| 21–27 | "But the biggest one of all? It's down today.": o $KIT no vermelho, e o relógio volta |
| 27–36 | FOUND HERE: o dia, a hora, o valor e os donos daquele minuto; a subida inteira, o topo e o valor de agora |
| 36–56,5 | "So why did it make my list?": as seis conferências, com o que o robô leu no minuto em que achou ele. O que não está entre elas: quanto ele subiu |
| 56,5–61 | BEYOND 24 HOURS: mais quatro achados cedo, nas telas do site, com a red flag de cada um |
| 61–68 | "Up today doesn't mean up tomorrow. That's why I never stop checking." · NEXORA |

## Os números, e de onde vêm
- **Uma leitura só do site no ar** (`data.py` → `data/film.json`; a hora está escrita na tela): a lista das três redes, a cotação da DEX Screener, a carta de cada token. O gráfico é de cada negociação do pool, lida na blockchain (`line.cjs`).
- **Quem entra:** token que está na lista agora, com o dev limpo e sem grupo segurando demais. **Token achado há menos de 24 horas conta a partir da hora em que a NEXORA achou ele,** e não do lançamento: a coluna de 24 h do site mostra, para um token lançado hoje, a subida desde que ele nasceu. Em 01/01 isso deixou de fora o $OMARK (+335% na coluna, −25% desde o achado) e o $RATSOL (+51% e −36%).
- **O topo nunca aparece sem o valor de agora,** e a red flag aparece junto do token. Nenhum tem nome de outro projeto (`name` no `film.json`).
- **As seis conferências do $KIT** (`data/found.json`): o que o robô da Base tinha gravado quando achou ele (30/12, 00:38 UTC; histórico do branch `nexora-radar-state`). São as verificações que o site já mostra; **nenhum corte, peso ou nota está no filme.**
- **Os números envelhecem em horas.** Para postar em outro dia: `python3 data.py check` diz o que mudou. As falas não dizem nome nem número do dia, mas duas dependem do $KIT: "It's down today" (ele precisa estar negativo nas 24 h) e "Seven thousand dollars… Twenty-five holders".

## A Mandy
A original (a foto que atua), sempre de perto; de corpo inteiro, só os clipes que já são do site (`loops.py`). Atuação em `mandy/act.py`, palavras com a hora de cada uma em `mandy/words.json`. A luz dela (`her.py`) é a da página: a cor da rede de cada carta que passa, vermelho na queda, verde em cada conferência, dourado no achado.
Falas: onze novas (`say.py`, duas tomadas de cada) e dois bordões já gravados: "Here's what I found." e "The dev never sold. Not one cent.".

## Refazer com os números de outro dia
1. `python3 data.py`, `node line.cjs`. Se mudou o token em destaque: refazer `data/found.json` e as falas dele.
2. `./sfx.sh` (os sons do site), `NXV_VO=PASTA python3 score.py` (a música segue os preços e a hora do topo).
3. `her.py part i 4` (as cores das redes mudam com os tokens), `node rec.js preview 1,5.9,19.9 PASTA` e `sheet.py` para olhar, `node rec.js video 0 4` … quatro ao mesmo tempo, `node rec.js join SAIDA.mp4`, `python3 scripts/pack_video.py SAIDA.mp4`.

Os rostos só precisam ser feitos de novo se ela disser outra coisa. O motor deles está em `out/mandy-presents`, `out/mandy-series`, `out/mandy-room` e `out/mandy-set` (branch `claude/brave-wozniak-lb3za0`, com o `film.patch` do COFFEE FIRST): `EVEN=1`, `ACT=` a pasta `mandy/` daqui, `PIC=b07`, `keys.py`, `faces.py gen i 3`, `mend.py base | part | judge`, `lips.py` (a boca contra cada letra), `film.py one 1` e `film.py part i 4`. 594 rostos, cerca de 20 minutos; o recorte, mais 20.
