# O BOT DA MANDY NO TELEGRAM: o que vamos fazer (30/12/2026)

> Anotação para o próximo chat. O dono pediu: "coloca um ponto MD do que a gente vai trabalhar hoje, em outro chat".
> O dono fala português, dita por voz e prefere palavras simples. Leia também o `CLAUDE.md`.
> Este arquivo não aparece no site (`.vercelignore`), mas o repositório é público: **nada de senha, código do bot ou número de régua aqui.**
> O vídeo de demonstração está em `out/mandy-series/bot/` (branch `claude/brave-wozniak-lb3za0`). **O bot ainda não existe;** o vídeo mostra como ele vai ser.

## Em uma frase
Um perfil da Mandy no Telegram que manda os sinais que o site acha, acompanha cada um até o fim (dobrou, caiu, o dev vendeu) e escaneia o token que qualquer pessoa mandar, dando o crédito a quem achou.

## O que o dono pediu
1. **Um bot com o perfil da Mandy,** que funciona num grupo e na conversa particular.
2. **Sinal novo:** todo token que o site acha vira uma mensagem, com o valor em que foi achado, e fica registrado.
3. **Acompanhar o sinal:** subiu 2x, 5x: outra mensagem.
4. **Colar um CA:**
   - já está no site: "encontrado pela NEXORA", com o valor em que foi achado, o PnL máximo, o valor de agora e os botões, entre eles o de **comprar com um clique**;
   - não está: o site escaneia sozinho e a pessoa recebe a resposta, aprovado ou reprovado.
5. **Crédito a quem achou:** token aprovado não vira sinal na hora. A Mandy estuda mais, vê se é bom e, se for, dá o sinal com o nome da pessoa: "fulano achou em 10K, a Mandy deu o sinal em 15K".
6. **RED FLAG NA HORA: "o nosso diferencial".** O dev vendeu depois do sinal: uma mensagem bem chamativa, "ATENÇÃO". Red flag grave já vem escrita no próprio sinal.
7. **Três níveis de convicção:** *gambling*; *muito boa*, se tiver dev; *alto risco*, se tiver alguma red flag leve.
8. **Links para o site** em todo sinal: tese, valor de mercado, red flags.
9. **250 mil $NEXORA** para usar, no Telegram e no site.
10. **O desenho** das mensagens: "vai ser desenhado depois, igual o Rick Bot".
11. **Trabalhar antes de mandar o sinal:** "não dar sinal no topo". Se há carteiras ruins no token ou se ele acabou de subir muito, o bot fica de olho e espera a hora.
12. **Transparência sem entregar o método:** dizer *o que* é checado (gente segurando supply demais, snipers, grupos de carteiras, o dev), nunca os números da régua.

## O que o site já tem e serve
| Preciso de | Já existe |
|---|---|
| Quando e com quanto cada token foi achado, o máximo e o valor de agora | `in`, `ip`, `mp`, `ma` nas três listas (`radar/top10.json`, `base.json`, `ink.json`), lidas por `/api/activity`; os antigos em `api/_found.json` |
| Token que saiu e por quê | `rejected`, com `why`, `rk` (de vez, mercado, em observação) e `rj` (a hora) |
| Venda do dev ou de carteira lateral | `scripts/radar/watch.py` (`veto`), a cada ~1 min; e os três robôs |
| Escanear um token novo | a fila (`api/scan.js`, `api/_scan_queue.cjs`): Robinhood, Base e Ink, com o relatório inteiro |
| Tese, dev, quem recomenda, red flags | `data/nexora_theses.json` e o robô das histórias (`/api/activity?st=0x…`) |
| Uma imagem pronta de cada token | a carta, frente e verso (`api/card.js`), com o valor em que foi achado e o topo |
| Página de cada token | `nexorapons.app/t/0x…` |
| Os 250 mil | `api/_premium.cjs` lê o saldo de uma carteira |
| Links de compra com a indicação do dono | `BOTS` em `scripts/trade.py` |

## O que os números dizem (lidos em 30/12/2026, 09:06 UTC: os 121 tokens com o preço de entrada guardado)
- São **uns 15 a 20 sinais por dia** (20 em 29/12, pelo horário de Brasília).
- **14 dos 121 dobraram** em algum momento. 3 passaram de 3x. **Nenhum chegou a 5x** (o maior foi 4,9x, o $STAFFA).
- Hoje, **29 estão acima** do valor em que foram achados. O do meio está 29% abaixo.
- **30 saíram de vez, 23 deles porque o dev, uma carteira ligada a ele ou o próprio launchpad vendeu.** São os alertas que o bot teria mandado.
- **Conclusão:** mandar todos do mesmo jeito enche o grupo e a maioria cai. O valor está em (1) dizer a convicção, (2) avisar rápido quando algo quebra e (3) mostrar o placar inteiro, com os erros.
- **O caso que prova o alerta, $STAFFA (Base):** achado em 25/12, 22:58 UTC, a US$ 21,0 mil; topo de US$ 103,2 mil em 28/12; uma carteira abastecida pelo dev vendeu em 29/12, 00:22:33 UTC; a NEXORA tirou o token às 00:25:46, a US$ 60,9 mil; um dia depois valia US$ 8,7 mil. Transações em `out/mandy-series/bot/facts.json`.
- **Quanto demora o alerta (lido em 30/12, 13:00 UTC):** nos 10 tokens que estavam na lista quando uma carteira do dev vendeu, a NEXORA tirou o token entre 1 min 40 e 9 min 14 depois; o do meio, 5 min ($HOLLOW 100 s, $STAFFA 193, $HOP 225, $VERIQ 281, $SIGHT 284, $BENI 312, $AD 440, $HUSH 442, $CALLS 445, $BEAM 554).
- **Três vendas na Ink só foram percebidas 17 a 32 horas depois** ($INKAT, $LOOP, $DAWN). O `watch.py` lê a Ink, então falta descobrir por quê (talvez a carteira só tenha sido ligada ao dev mais tarde). **Ver isso antes de prometer alerta "na hora": é o nosso diferencial.**
- **O alerta não prevê o preço:** depois do alerta o $HOP ficou igual e o $BEAM subiu quatro vezes por uma hora antes de voltar. A mensagem diz o que aconteceu, nunca o que o preço vai fazer.
- **Convicção pela regra do dono, nos 61 da lista de agora:** só **4 têm dev público** ($KOMP, $SIGIL, $KELD, $TYPTO); 38 têm alguma red flag escrita (2 delas graves). Ou seja: "muito boa" vai ser rara, e quase todo o resto se divide entre alto risco e gambling.

## As mensagens (rascunho; o desenho vem depois)
Em inglês, como o site. Curtas: o que importa na primeira linha. **DM** = conversa particular.

| Mensagem | Quando | O que diz |
|---|---|---|
| NEW SIGNAL | o token passou e chegou a hora | $SYM, rede, achado em, convicção, dev, filtros, a red flag se tiver; botões: Open on NEXORA, Copy CA, Buy |
| 2X, 3X, 5X, 10X | o valor passou do múltiplo, uma vez cada | de quanto para quanto, em quanto tempo; **responde** ao sinal original |
| **ATTENTION** | dev, carteira lateral ou launchpad vendeu; contrato; projeto sumiu; preço despencou | o que aconteceu, a transação, o valor no sinal e agora; vermelho, responde ao sinal, **sem botão de compra** |
| FOUND BY NEXORA | colaram um CA que o site conhece | achado em, melhor desde então, agora, red flags, botões. Se saiu: OUT, e por quê |
| SCANNING → PASSED / REFUSED | CA novo | os nove filtros aparecendo um a um na mesma mensagem (editada); no fim, o resultado com o motivo |
| COMMUNITY SIGNAL | token de alguém, aprovado e estudado | "found by @fulano at $10K · signal by Mandy at $15K" |
| THE KEY | quem não tem 250 mil | quanto falta e onde conectar, sem insistir |

## Como montar (proposta)
- **Entrada:** `api/telegram.js` na Vercel (webhook), conferindo o `secret_token` que o próprio Telegram manda em cada chamada. Nada fica ligado o tempo todo.
- **Saída:** um passo novo nos robôs que já rodam (`top10.py`, `base_live.py`, `ink_live.py`, `watch.py`): cada acontecimento vira um item numa fila de avisos no Redis (`tg:out`), com um nome único (`token:tipo:múltiplo`) para **nunca sair duas vezes**. Um passo só envia, respeitando os limites.
- **O alerta não pode esperar a gravação do robô** (hoje ~4 min): o `watch.py` manda no instante em que vê a venda.
- **Memória de cada sinal:** mensagem original (para responder a ela), valor no sinal, máximo, múltiplos já avisados, quem achou, estado.
- **A hora do sinal ainda não existe:** é a parte que o vídeo promete ("Good token, wrong moment? I wait."). Testar com o passado antes de ligar: os 121 tokens têm a hora e o preço; ver se esperar teria dado entradas melhores do que mandar na hora em que o token passa.
- **Compra em um clique:** botão que abre o BasedBot ou o Altcoinist com a indicação do dono. O `/start` deles hoje leva só o código de indicação; abrir já no token precisa ser conferido com cada um. O bot da Mandy **nunca** guarda chave nem dinheiro de ninguém.

### Regras do Telegram que mandam no desenho (documentação oficial, lida em 30/12/2026)
- Num grupo, no máximo **20 mensagens por minuto**; por conversa, ~1 por segundo; no total, ~30 por segundo.
- Para ver um CA solto num grupo, o bot precisa do **modo de privacidade desligado** (ou ser administrador).
- Botões podem ser **vermelhos, verdes ou azuis** (`style`) e um deles pode **copiar o CA** (`copy_text`).
- Há mensagens que **só a pessoa vê** dentro do grupo (*ephemeral*): ótimo para responder um CA sem encher o grupo.
- O bot pode mandar **vídeo redondo** (`sendVideoNote`): os alertas podem vir com a Mandy falando, como no vídeo.

## O que só o dono pode fazer
1. No Telegram, abrir o **@BotFather** → `/newbot` → escolher o nome e o @ (ter dois ou três nomes de reserva).
2. No mesmo lugar, `/setprivacy` → **Disable**, e pôr a foto da Mandy.
3. O código que ele dá (*token*) **é uma senha: nunca no chat.** Vai na Vercel (Settings → Environment Variables, `TELEGRAM_BOT_TOKEN`) e no GitHub (Settings → Secrets → Actions, com o mesmo nome).
4. Criar um **grupo só de teste** e pôr o bot como administrador.

## Decisões que faltam (perguntar uma de cada vez)
1. **O nome e o @ do bot.** Ele falou em MandyBot e em NexoraBot.
2. **Todos os sinais ou só alguns?** Sugestão: todos num canal; no grupo principal, só os que passarem na hora do sinal.
3. **Como provar os 250 mil no Telegram.** Sem assinatura, qualquer um digita a carteira de outra pessoa. Sugestão: um botão abre o site, a pessoa conecta e assina uma mensagem grátis (sem transação), e o Telegram dela fica ligado àquela carteira. Em 16/12 ele tirou a assinatura do site: só com o OK dele.
4. **O que é grátis?** Sugestão: ler os sinais e os alertas é grátis; colar CA pede os 250 mil. (A chave valia ~US$ 0,89 em 30/12.)
5. **Quantos scans por pessoa por dia,** e se um token recusado aparece com o nome de quem mandou.
6. **Quando a convicção cruza:** dev público **e** red flag leve é "muito boa" ou "alto risco"? Sugestão: a red flag vence.
7. **Placar público:** mostrar todo sinal, inclusive os que caíram? Sugestão: sim, é o que ninguém faz.

## Ordem de trabalho
1. [ ] O dono cria o bot e o grupo de teste; os segredos entram na Vercel e no GitHub.
2. [ ] O bot responde a um CA que o site já conhece (só leitura; nada automático ainda).
3. [ ] CA novo entra na fila do scan e a resposta volta para quem mandou.
4. [ ] Sinais e múltiplos no grupo de teste, sem repetir, **um dia inteiro** só ali.
5. [ ] O alerta ATTENTION. Testar repetindo o caso do $STAFFA com o relógio daquele dia.
6. [ ] A convicção em cada sinal.
7. [ ] A hora do sinal, medida com o passado antes de ligar.
8. [ ] A chave dos 250 mil.
9. [ ] O crédito a quem achou.
10. [ ] O desenho das mensagens (a carta já existe) e a Mandy em vídeo redondo.
11. [ ] Grupo oficial, só com o OK do dono. Um botão de desligar tudo desde o primeiro dia (`TELEGRAM_OFF`).

## Regras que valem aqui
- Nenhuma mensagem promete alta nem diz quanto pode subir. Todo sinal leva "not financial advice".
- Red flag vai junto do sinal, sempre. Token que saiu não tem botão de compra.
- Endereço não é pessoa: a mensagem diz o que a carteira fez, nunca quem é.
- Suspeita comum sobre carteiras não aparece em público; só a forte vira alerta (decisão do dono, 28/12).
- Nenhum número da régua, no bot, no site ou em vídeo.
- Achar carteiras do mapa comprando **não** é sinal bom por si só: medido em 25/12, seguir essas compras perdeu dinheiro.
- Publicar no site só com o OK do dono, uma vez, no fim.
