# O GitHub da NEXORA, pasta por pasta (29/12/2026)

Aula em vídeo para o dono: o que é cada pasta, o que quer dizer cada termo (.md, build, commit, branch, deploy…), como mexer e o que está errado no repositório.
9 min 40 s, 1920×1080, português, narrado e com legenda. O vídeo está aqui na versão leve (`scripts/pack_video.py`): foi o primeiro a entrar assim, pela regra que o dono deu no mesmo dia.

- **A ideia:** a NEXORA é um restaurante. scripts = cozinha, data = despensa, build = cozinhar, index.html = prato pronto, api = garçom, .github = turno da noite, risk-intelligence = fiscalização, wallet-rainbow = embalagem, out = estúdio de vídeo.
- **De um lado a tela de verdade** (fotos das páginas do GitHub, com o mouse e o marcador), **do outro o desenho** que se desenha sozinho.
- **Voz:** Kokoro (`pf_dora`), grátis, roda no computador; não usa a ElevenLabs. Quem fala é o Claude, não a Mandy. A Mandy só aparece com uma gravação que já existia.

## Refazer
Numa pasta de trabalho `P` (fora do repositório), com `npm i roughjs @fontsource/patrick-hand @fontsource/caveat-brush` e as fontes em `P/fonts`:
1. `cd P && node shot.js` e `node shot_checks.js`: fotografa as páginas (`P/shots`, `P/rects.json`).
2. `python3 voice.py MODELO P/vo` (kokoro-onnx; `lines.py` tem o roteiro e a pronúncia dos nomes em inglês) e `python3 timeline.py P/vo`.
3. Ligar em `P` os arquivos `film.html`, `film.js`, `engine.js`, `icons.js`, `timeline.json`, e pôr `mandy.webp` (de `assets/mt/b00.*`).
4. `node rec.js P info`, `python3 mix.py P REPOSITORIO` (`P/lofi.f32` = `out/update-video/render_station.js "LO-FI BEATS" 100 P/lofi.f32 97`).
5. `./sheet.sh P 10,20,30 folha.jpg` para conferir quadros; `./render.sh P` grava tudo em 4 filas (~5 min).

Mudou uma fala: `voice.py MODELO P/vo ID`, `timeline.py`, e as cenas acompanham sozinhas (elas procuram a palavra dentro da fala).

## De onde vêm os números (29/12/2026, 11 h UTC)
618 commits, 109 branches (56 sem nada a mais que o main), 9 robôs, 301 arquivos em `scripts`, 1.366 gravações em `assets/vo`, 582 testes passando (337 em JavaScript, 245 em Python).
Peso: 6,97 GB pela API do GitHub; o máximo que ele recomenda é 10 GB. `out/` tem 2,2 GB. Custo se fosse privado: 5 robôs × 43.200 min por mês × US$ 0,006 = US$ 1.296.
Chaves vazadas: procuradas nos arquivos de hoje e em 9.428 versões antigas de arquivos com até 150 KB. Nenhuma.
