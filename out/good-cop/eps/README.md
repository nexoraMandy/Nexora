# O motor dos episódios de GOOD COP, BAD COP (01/01/2027)

O dono: "aí você faz mais vídeos do policial bom e policial mal, pense em algo enquanto isso e crie os diálogos"; e, com a ElevenLabs paga: "Monta os vídeos que eleven labs tá pago". **Fora do site.** Em inglês, em pé (1008×1792, 30 quadros por segundo). Os diálogos estão em `../EPISODIOS.md`.

| Episódio | Pasta | Suspeito | A virada | Bordões |
|---|---|---|---|---|
| TOO EARLY (34 s) | `../../too-early` | uma torradeira, o robô que sempre chega antes: a resposta pula antes da pergunta | ela confessa, e a boa come a prova | "Let's find something interesting." e "Red flag: the dev sold." |
| THE RUG (38 s) | `../../the-rug` | um tapete enrolado, o *rug pull* | a má está em pé nele quando a boa resolve deixar ele reto | "Low lights, slow bass, nothing to worry about." e "The dev never sold." |
| WHO PAID YOU? (40 s) | `../../who-paid-you` | um papagaio, quem elogia porque foi pago | ele vira o interrogador; os biscoitos são da boa | "Names can be faked. Addresses can't." (a única frase que ele não repete) e "Follow the money." |

**A regra da série:** as duas são a mesma pessoa; a boa é doce o tempo todo e é sempre ela quem faz o estrago; a má nunca perde o rosto frio. Nenhum token, preço ou pessoa é citado, e nada promete alta.

## Como um episódio é feito
Cada pasta tem as mesmas peças:
- `paint.py` = o que é impresso nas coisas, para o dia e para a noite; `things.py` = as coisas em 3D, feitas uma vez só (Blender) e usadas pelos dois mundos;
- `plan.py` = onde cada coisa está em cada instante; `act.py` = a atuação da boa; `acting.py` = a da má; `cop.js` = as cenas do escritório; `scene.py` = as da sala clara e os cartões; `jazz.py` e `mix.py` = o som.

O que é comum está aqui: `bl.py` (modelar e desenhar a mesa clara, e o chão das duas salas visto de cima), `night.js` e `rec.js` (o escritório), `badcop.py`, `day.py`, `put.py` (mola, lugar e a lista dos desenhos), `sound.py` e `jz.py` (mistura e jazz), `join.py` (junta tudo), `say.py` e `vo/` (32 falas novas, só em inglês), `fx.py` e `fx/` (21 ruídos da ElevenLabs).

**O custo, medido:** as falas e os ruídos dos três juntos gastaram cerca de 1.200 dos 30 mil créditos do mês.

## Refazer
Precisa do mesmo que o primeiro filme (`../README.md`, parte "Refazer"). `EPD` = a pasta do episódio, `TEXD` = onde `paint.py` escreveu, `OUTD` = a pasta de trabalho dele.
1. `paint.py TEXD`; `things.py export PASTA`; `plan.py day day.json`; `plan.py night PASTA/night.json`; `SCALE=.7 SPP=14 things.py draw TABELA day.json i n`. No papagaio, antes: `bird.py words`.
2. **A má:** `acting.py takes`, `gen x i 2`, `tex x i 2`, `poses`, `sync`; `lines.py PASTA/lines.json`; `OVER=<poses>:<PASTA> Q=nm=4&sc=.72 node rec.js part i n`. Nas poses vão também os arquivos do sobretudo (`wardrobe.bin` e `.json`).
3. **A boa:** `words.py` (com o `act.py` do episódio), `keys.py 3`, `faces.py gen`, `mend.py base | part | judge`, `film.py one 1 | track | part`, e `EVEN=1 common.py EPD WORK part i n`.
4. `jazz.py PASTA`, `mix.py WORK PASTA`, `EPD=… join.py WORK OUTD NOME.mp4` (com um número no fim, faz a folha de conferência) e `python3 scripts/pack_video.py`.

**Memória:** cada processo de rosto usa 3 GB. Mais de três juntos, com a mesa clara sendo desenhada, e o sistema mata um deles.

## O que serve para outro filme
- **O tapete:** enrolado (com a franja), deitado, e o advogado dele, um tapetinho de banheiro felpudo; as botas da detetive vistas de cima.
- **O papagaio:** cabeça, bico, asas e topete separados. O bico segue a voz (`bird.py`), e a voz dele é a da própria Mandy, mais aguda: ele só pode dizer o que alguém já disse.
- **A torradeira:** com rosto no esmalte, e a torrada com qualquer palavra queimada nela.
- **Um plano só nos dois mundos** (`the-rug/scene.py`): o mesmo tapete, com a noite numa ponta e a manhã na outra.

## O que o puxão do tapete ensinou
O dono, da primeira versão: "além de ficar esquisito a queda o chapéu ficou bugado e atravessando o objeto". O que ficou valendo:
- **Queda tem peso:** um instante parada, e então para trás (`body` no `the-rug/cop.js`), nunca reta para baixo. O que é rápido leva o triplo de amostras (`n` na cena), senão a boca aparece duas vezes.
- **Nada atravessa nada:** atrás da mesa quer dizer atrás da borda dela (z menor que -1,5), com a aba do chapéu inteira também atrás. Antes de filmar, olhar de perto cada coisa que passa por outra.
- **O chapéu não sai do lugar na cabeça:** entortado sozinho, o cabelo fura ele na sombra e deixa uma mancha na fita. Inclina-se a cabeça inteira.
- **Movimento rápido na mesa clara ou no chão** é borrado pela própria câmera do Blender (`move`, no `bl.py`); `bend` faz uma onda correr por uma coisa deitada.
- **O que fica colado num rosto redondo** (sobrancelha) acompanha a curva dele: visto de lado, o que flutua aparece solto no ar.
- **A fita do chapéu não recebe a sombra do cabelo** (`night.js`): a aba tem uma sombra calculada à parte, e a luz de baixo passava por ela e desenhava um dente preto na fita.
