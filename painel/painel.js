// The page of /painel: asks /api/radar?painel=1, draws what leitura.js found, and sends the buttons. Everything from outside enters as text.
(function () {
  'use strict';
  const $ = id => document.getElementById(id), L = window.NXP, JANELA = 12 * L.HOUR, GUARDA = 'nx_painel';
  const NS = 'http://www.w3.org/2000/svg', API = '/api/radar?painel=1';
  const hora = new Intl.DateTimeFormat('pt-BR', {hour: '2-digit', minute: '2-digit', timeZone: 'America/Sao_Paulo'});
  const dia = new Intl.DateTimeFormat('pt-BR', {day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', timeZone: 'America/Sao_Paulo'});
  const horaCheia = new Intl.DateTimeFormat('en-GB', {hour: 'numeric', hour12: false, timeZone: 'America/Sao_Paulo'});
  const ICONE = {
    rodando: '<circle class="pulso" cx="8" cy="8" r="5" fill="currentColor"/><circle cx="8" cy="8" r="4.5" fill="currentColor"/>',
    fila: '<circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="3 2.6"/>',
    pausado: '<path d="M4 2.5h3v11H4zM9.500 2.500h3v11h-3z" fill="currentColor"/>',
    parado: '<path d="M3 3h10v10H3z" fill="currentColor"/>',
    horario: '<circle cx="8" cy="8" r="6.200" fill="none" stroke="currentColor" stroke-width="1.600"/><path d="M8 4.500V8l2.500 1.600" fill="none" stroke="currentColor" stroke-width="1.600"/>',
    alerta: '<path d="M8 1.500 15 14H1z" fill="none" stroke="currentColor" stroke-width="1.600" stroke-linejoin="round"/><path d="M8 6v4M8 11.300v1.200" stroke="currentColor" stroke-width="1.600"/>',
    ok: '<path d="m2.500 8.500 3.500 3.500 7.500-8" fill="none" stroke="currentColor" stroke-width="2.200"/>', falhou: '<path d="m3 3 10 10M13 3 3 13" stroke="currentColor" stroke-width="2.200"/>', cancelada: '<path d="M3 8h10" stroke="currentColor" stroke-width="2.200"/>'};
  Object.assign(ICONE, {recomecando: ICONE.fila, mao: ICONE.cancelada, desconhecido: ICONE.alerta});
  const ESTADO = {rodando: 'Rodando', fila: 'Na fila', recomecando: 'Recomeçando', parado: 'Parado', pausado: 'Pausado', horario: 'No horário', mao: 'À mão', desconhecido: 'Sem resposta'};
  const FIM = {ok: 'Terminou', rodando: 'Rodando agora', falhou: 'Falhou', cancelada: 'Cancelada', fila: 'Na fila'};
  const VEIO = {schedule: 'Horário do GitHub', push: 'Publicação no main', workflow_dispatch: 'Outro robô ou à mão'};
  const SEM = {   // what stops on the site while each one is paused
    'radar-top10.yml': 'Depois de 45 minutos sem ele, o site volta para a lista da última publicação.',
    'radar-wallets.yml': 'Sem ele, a venda de um dev deixa de tirar o token da lista na hora, e a atividade das carteiras para de ser gravada.',
    'radar-base.yml': 'Depois de 90 minutos sem ele, a lista da Base volta para a da última publicação.',
    'radar-ink.yml': 'Depois de 90 minutos sem ele, a lista da Ink volta para a da última publicação.',
    'radar-stories.yml': 'As cartas de cada token ficam com a última leitura.',
    'scan-tick.yml': 'A fila do scan só anda enquanto alguém está com o site aberto.'};
  const ERRO = {senha: 'Senha errada.', muitas_tentativas: 'Muitas tentativas erradas. Espere 10 minutos.', ja_rodando: 'ele já está rodando', pausado: 'ele está pausado: ligue primeiro',
    chave_recusada: 'o GitHub recusou a chave: ela venceu ou foi apagada', chave_sem_permissao: 'a chave não pode mexer nos Actions: ela precisa de Actions, Read and write', github: 'o GitHub não respondeu: tente de novo em um minuto',
    rede: 'Sem resposta do servidor. Confira a internet e tente de novo.'};
  let D = null, V = null, busy = false, last = 0, mais = 15, filtro = '', timer = 0;
  const own = {p1: null, t1: 0, p2: [], t2: 0, wf: null, tw: 0};

  function el(tag, props, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(props || {})) if (v !== null && v !== undefined && v !== false) k === 'class' ? e.className = v : k === 'on' ? e.addEventListener('click', v) : k === 'style' ? Object.assign(e.style, v) : e.setAttribute(k, v === true ? '' : v);
    e.append(...kids.flat().filter(k => k !== null && k !== undefined && k !== false));
    return e;
  }
  function icon(name) { const s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', '0 0 16 16'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = ICONE[name] || ''; return s; }   // our own drawings only
  const plural = (n, um, muitos) => n + ' ' + (n === 1 ? um : muitos);
  const agora = () => Date.now() + (D ? D.salto : 0);                                   // the server's clock: a phone with the wrong hour still counts right
  const segredo = {ler: () => { try { return sessionStorage.getItem(GUARDA) || localStorage.getItem(GUARDA) || ''; } catch (e) { return segredo.m || ''; } },
    por: (s, sempre) => { segredo.m = s; try { sessionStorage.setItem(GUARDA, s); sempre ? localStorage.setItem(GUARDA, s) : localStorage.removeItem(GUARDA); } catch (e) {} },
    tirar: () => { segredo.m = ''; try { sessionStorage.removeItem(GUARDA); localStorage.removeItem(GUARDA); } catch (e) {} }};

  // ---- reading
  async function direto(repo) {      // the server had no answer from GitHub (no key yet): the page asks by itself, slowly, 60 an hour is the limit
    const get = async p => { const r = await fetch('https://api.github.com/repos/' + repo + p, {headers: {Accept: 'application/vnd.github+json'}, signal: AbortSignal.timeout(12000)}); if (!r.ok) throw Error(r.status); return r.json(); };
    const t = Date.now(), jobs = [];
    if (t - own.t1 > 150e3) jobs.push(get('/actions/runs?per_page=100&page=1').then(x => { own.p1 = L.enxuga(x); own.t1 = t; }));
    if (t - own.t2 > 1800e3) jobs.push(get('/actions/runs?per_page=100&page=2').then(x => { own.p2 = L.enxuga(x); own.t2 = t; }));
    if (t - own.tw > 600e3) jobs.push(get('/actions/workflows?per_page=100').then(x => { own.wf = L.enxugaWf(x); own.tw = t; }));
    await Promise.allSettled(jobs);
    const seen = new Set();
    return {runs: own.p1 && [...own.p1, ...own.p2].filter(r => !seen.has(r.id) && seen.add(r.id)), wf: own.wf, lido: own.t1 || null};
  }
  // the protection of Vercel answers 403 to a request it doubts; only the page itself can pass its check: load it again, once every 10 min
  function conferir() {
    try { if (Date.now() - Number(sessionStorage.getItem('nx_painel_c') || 0) < 600e3 || $('caixa').open) return false; sessionStorage.setItem('nx_painel_c', Date.now()); } catch (e) { return false; }
    location.reload(); return true;
  }
  async function ler(fresco) {
    if (busy) return;
    busy = true; clearTimeout(timer); $('ler').disabled = true;
    try {
      const s = segredo.ler(), r = await fetch(API + (fresco && s ? '&fresco=1' : ''), {headers: fresco && s ? {'x-painel-senha': s} : {}, cache: 'no-store', signal: AbortSignal.timeout(25000)});
      if (r.status === 403 && conferir()) return;
      if (!r.ok) throw Error(r.status);
      const d = await r.json();
      d.salto = d.agora - Date.now();
      if (!d.runs) { const o = await direto(d.repo); d.runs = o.runs; d.wf = d.wf || o.wf; d.lido = o.lido && o.lido + d.salto; }
      if (!d.runs && D && D.runs) { d.runs = D.runs; d.wf = d.wf || D.wf; d.lido = D.lido; }
      D = d; last = Date.now(); pintar();
    } catch (e) { if (!D) { $('frase').textContent = 'O painel não respondeu'; $('sub').textContent = 'Confira a internet. A página tenta de novo sozinha.'; } }
    finally { busy = false; $('ler').disabled = false; clearTimeout(timer); if (!document.hidden) timer = setTimeout(ler, D && D.rapido ? 15e3 : 30e3); relogio(); }
  }

  // ---- drawing
  function pintar() {
    const t = agora(); V = L.montar(D, t, JANELA);
    const foco = document.activeElement && document.activeElement.getAttribute('data-k');
    const n = V.continuos.length, pausados = V.continuos.filter(r => r.estado === 'pausado').length, graves = V.alertas.filter(a => a.nivel === 'grave').length;
    $('frase').textContent = !D.runs ? 'Sem resposta do GitHub' : V.noAr === n ? (graves ? 'Todos no ar, com alerta' : 'Os ' + n + ' robôs estão no ar') : V.noAr ? V.noAr + ' de ' + n + ' robôs no ar' : 'Nenhum robô no ar';
    $('sub').textContent = !D.runs ? 'A página tenta de novo sozinha.' : plural(V.execucoes, 'execução', 'execuções') + ' nas últimas 12 horas, ' + (V.falhas ? plural(V.falhas, 'falha', 'falhas') : 'nenhuma falha') + '.' + (pausados ? ' ' + plural(pausados, 'robô pausado', 'robôs pausados') + '.' : '');
    document.title = (graves ? '(' + graves + ') ' : '') + 'Painel dos robôs · NEXORA';
    $('alertas').replaceChildren(...V.alertas.map(a => {
      const r = V.robos.find(x => x.w === a.w), todo = r && (r.estado === 'pausado' ? 'ligar' : r.estado === 'parado' ? 'iniciar' : r.atrasado ? 'reiniciar' : null);
      return el('li', {class: a.nivel === 'grave' ? 'grave' : 'leve'}, icon('alerta'), el('div', {}, el('b', {}, a.texto), el('span', {}, a.porque)), todo ? botao(todo, r, 'a') : null);
    }));
    comando(); robos(t); testes(t); historico();
    if (foco) { const e = document.querySelector('[data-k="' + foco + '"]'); if (e) e.focus({preventScroll: true}); }
    relogio();
  }
  const VERBO = {iniciar: 'Iniciar', reiniciar: 'Reiniciar', pausar: 'Pausar', ligar: 'Ligar'};
  function botao(todo, r, onde) {
    return el('button', {type: 'button', class: 'bt' + (todo === 'ligar' || todo === 'iniciar' && r.estado === 'parado' ? ' cheio' : ''), 'data-k': onde + todo + r.w, 'aria-label': VERBO[todo] + ' ' + r.nome, on: () => pedir(todo, r)}, todo === 'iniciar' && r.kind === 'horario' ? 'Rodar agora' : VERBO[todo]);
  }
  function comando() {
    const pronto = D.chave === 'ok' && D.senha === 'ok', dentro = !!segredo.ler(), dias = D.expira ? Math.floor((D.expira - agora()) / 864e5) : null;
    const texto = !pronto ? 'Os botões ainda estão desligados: ' + (D.chave !== 'ok' && D.senha !== 'ok' ? 'faltam a chave do GitHub e a senha.' : D.chave === 'recusada' ? 'o GitHub recusou a chave.' : D.chave !== 'ok' ? 'falta a chave do GitHub.' : D.senha === 'curta' ? 'a senha tem menos de 12 letras.' : 'falta a senha.')
      : (dentro ? 'Botões liberados neste aparelho.' : 'Os botões pedem a sua senha na primeira vez.') + (dias !== null && dias < 15 ? ' A chave do GitHub vence em ' + plural(Math.max(0, dias), 'dia', 'dias') + '.' : '');
    const some = V.robos.some(r => r.estado === 'pausado'), all = V.robos.every(r => r.estado === 'pausado');
    $('comando').replaceChildren(...[el('p', {}, texto), !pronto ? el('button', {type: 'button', class: 'bt cheio', 'data-k': 'como', on: comoLigar}, 'Como ligar') : null,
      pronto && dentro ? el('button', {type: 'button', class: 'bt', 'data-k': 'sair', on: () => { segredo.tirar(); pintar(); }}, 'Esquecer a senha') : null,
      some && pronto ? el('button', {type: 'button', class: 'bt', 'data-k': 'ligar_todos', on: () => pedir('ligar_todos')}, 'Ligar todos') : null, all || !pronto ? null : el('button', {type: 'button', class: 'bt duro', 'data-k': 'pausar_todos', on: () => pedir('pausar_todos')}, 'Pausar todos')].filter(Boolean));
  }
  const pos = (t, a, b) => (100 * (t - a) / (b - a));
  function marcas(a, b) { const out = []; for (let t = Math.ceil(a / L.HOUR) * L.HOUR; t < b; t += L.HOUR) if (Number(horaCheia.format(t)) % 3 === 0) out.push(t); return out; }
  function regua(a, b) { return el('div', {class: 'regua', 'aria-hidden': 'true'}, marcas(a, b).filter(t => pos(t, a, b) < 90 && pos(t, a, b) > 3).map(t => el('i', {style: {left: pos(t, a, b) + '%'}}, hora.format(t))), el('i', {class: 'fim', style: {left: '100%'}}, 'agora')); }
  function faixa(r, a, b) {
    const vis = r.corridas.filter(c => c.ate >= a), bad = vis.filter(c => c.s === 'falhou').length;
    const f = el('div', {class: 'faixa', role: 'img', 'aria-label': vis.length ? plural(vis.length, 'execução', 'execuções') + ' em 12 horas, ' + (bad ? plural(bad, 'falha', 'falhas') : 'nenhuma falha') : 'Nenhuma execução em 12 horas'}, marcas(a, b).map(t => el('span', {class: 'hora', style: {left: pos(t, a, b) + '%'}})));
    const bars = vis.map(c => {
      const x = Math.max(0, pos(c.de, a, b)), e = el('a', {class: c.s, href: link(c.id), target: '_blank', rel: 'noopener', tabindex: '-1', style: {left: x + '%', width: 'calc(' + Math.max(0, pos(c.ate, a, b) - x) + '% - 2px)'}});
      f.append(e); return {c, e, x, y: pos(c.ate, a, b)};
    });
    f.addEventListener('pointermove', ev => {
      const q = f.getBoundingClientRect(), p = 100 * (ev.clientX - q.left) / q.width;
      let hit = null, far = 100 * 14 / q.width;
      for (const o of bars) { const d = p < o.x ? o.x - p : p > o.y ? p - o.y : 0; if (d < far) { far = d; hit = o; } o.e.classList.remove('on'); }
      if (!hit) return void ($('dica').hidden = true);
      hit.e.classList.add('on'); dica(ev, hit.c);
    });
    f.addEventListener('pointerleave', () => { bars.forEach(o => o.e.classList.remove('on')); $('dica').hidden = true; });
    return f;
  }
  const link = id => 'https://github.com/' + D.repo + '/actions/runs/' + id;
  function dica(ev, c) {
    const d = $('dica'); d.replaceChildren(FIM[c.s] + (c.s === 'fila' ? '' : ' · ' + L.tempo(c.ate - c.de)), el('small', {}, hora.format(c.de) + (c.s === 'rodando' || c.s === 'fila' ? '' : ' às ' + hora.format(c.ate))));
    d.hidden = false; const w = d.offsetWidth; d.style.left = Math.min(innerWidth - w - 8, Math.max(8, ev.clientX - w / 2)) + 'px'; d.style.top = Math.max(8, ev.clientY - d.offsetHeight - 16) + 'px';
  }
  function linha(r, a, b) {
    const acoes = r.estado === 'pausado' ? ['ligar'] : r.kind !== 'continuo' ? (r.estado === 'rodando' ? ['pausar'] : ['iniciar', r.kind === 'mao' ? null : 'pausar']) : r.estado === 'parado' ? ['iniciar', 'pausar'] : ['reiniciar', 'pausar'];
    const quando = r.estado === 'pausado' ? null : r.desde === null ? 'nenhuma recente' : null;
    return el('article', {class: 'robo' + (r.estado === 'pausado' ? ' off' : '')},
      el('div', {}, el('h3', {}, r.nome), el('p', {class: 'faz'}, r.faz)),
      el('div', {class: 'estado e-' + r.estado}, icon(r.estado), el('div', {}, ESTADO[r.estado], quando ? el('small', {}, quando) : r.estado === 'pausado' ? null : el('small', {'data-t': r.desde, 'data-p': r.estado === 'rodando' || r.estado === 'fila' ? 'há ' : 'última há '}))),
      el('div', {}, faixa(r, a, b), regua(a, b)),
      el('div', {class: 'dado' + (r.atrasado ? ' tarde' : '')}, !r.file ? 'Não grava dados' : r.at ? [r.n !== null ? r.n + ' ' + r.unit : 'Dados', el('small', {'data-t': r.at, 'data-p': 'gravou há '})] : ['Dados não lidos']),
      el('div', {class: 'acoes'}, acoes.filter(Boolean).map(x => botao(x, r, 'r'))));
  }
  function robos(t) {
    const a = t - JANELA, grupo = (titulo, faz, list) => el('section', {class: 'grupo'}, el('div', {class: 'cab'}, el('div', {}, el('h2', {}, titulo), el('p', {class: 'faz'}, faz)), regua(a, t)), list.map(r => linha(r, a, t)));
    $('robos').replaceChildren(grupo('Sempre ligados', 'Cada um começa a próxima execução sozinho', V.continuos), grupo('De vez em quando', 'Rodam no horário do GitHub, numa publicação ou à mão', V.robos.filter(r => r.kind !== 'continuo')),
      el('p', {class: 'legenda'}, el('span', {style: {'--c': 'x'}, class: 'l1'}, 'Terminou'), el('span', {class: 'l2'}, 'Rodando agora'), el('span', {class: 'l3'}, 'Falhou'), el('span', {class: 'l4'}, 'Cancelada')));
    [['l1', 'var(--feita)'], ['l2', 'var(--viva)'], ['l3', 'var(--ruim)'], ['l4', 'transparent']].forEach(([c, v]) => { const e = document.querySelector('.legenda .' + c); e.style.setProperty('--c', v); if (c === 'l4') e.style.setProperty('--b', 'var(--fraca)'); });
  }
  function testes(t) {
    const s = $('testes'); s.hidden = !V.testes.length;
    s.replaceChildren(el('h2', {}, 'Testes em outros branches'), el('p', {}, 'Execuções de outra conversa. Os botões daqui não mexem nelas.'),
      el('ul', {}, V.testes.map(x => el('li', {}, el('a', {href: link(x.id), target: '_blank', rel: 'noopener'}, x.nome), el('code', {}, x.b), el('code', {}, (x.s === 'rodando' ? 'rodando há ' : 'na fila há ') + L.tempo(t - x.de))))));
  }
  function historico() {
    const s = $('historico'), all = V.robos.flatMap(r => r.corridas.map(c => ({...c, nome: r.nome}))).sort((a, b) => b.de - a.de), list = all.filter(c => !filtro || c.w === filtro);
    s.hidden = !all.length;
    const sel = el('select', {'aria-label': 'Escolher o robô', 'data-k': 'filtro'}, el('option', {value: ''}, 'Todos os robôs'), V.robos.map(r => el('option', {value: r.w, selected: r.w === filtro}, r.nome)));
    sel.addEventListener('change', () => { filtro = sel.value; mais = 15; historico(); document.querySelector('[data-k="filtro"]').focus(); });
    s.replaceChildren(el('div', {class: 'cab'}, el('h2', {}, 'Últimas execuções'), sel),
      el('div', {class: 'rola'}, el('table', {}, el('thead', {}, el('tr', {}, ['Robô', 'Resultado', 'Começou', 'Durou', 'Quem começou', ''].map(h => el('th', {scope: 'col'}, h)))),
        el('tbody', {}, list.length ? list.slice(0, mais).map(c => el('tr', {}, el('td', {}, c.nome), el('td', {class: 'r-' + c.s}, icon(c.s), FIM[c.s]), el('td', {class: 'n'}, dia.format(c.de)), el('td', {class: 'n'}, L.tempo(c.ate - c.de)), el('td', {}, VEIO[c.ev] || c.ev), el('td', {}, el('a', {href: link(c.id), target: '_blank', rel: 'noopener', 'aria-label': 'Registro de ' + c.nome + ' no GitHub'}, 'Registro'))))
          : el('tr', {}, el('td', {colspan: '6'}, 'Nenhuma execução deste robô nas últimas horas.'))))),
      ...(list.length > mais ? [el('button', {type: 'button', class: 'bt', 'data-k': 'mais', on: () => { mais += 30; historico(); }}, 'Mostrar mais')] : []));
  }
  function relogio() {
    const t = agora();
    document.querySelectorAll('[data-t]').forEach(e => { const s = e.getAttribute('data-p') + L.tempo(t - Number(e.getAttribute('data-t')), true); if (e.textContent !== s) e.textContent = s; });
    if (D) $('lido').textContent = (D.lido ? 'GitHub lido há ' + L.tempo(t - D.lido) : 'GitHub não lido') + ' · horário de Brasília';
  }

  // ---- buttons
  function caixa(titulo, corpo, pe) {
    const c = $('caixa'); c.replaceChildren(el('h2', {id: 'ct'}, titulo), ...corpo, el('div', {class: 'pe'}, pe)); c.setAttribute('aria-labelledby', 'ct');
    if (!c.open) c.showModal();
  }
  const fechar = () => $('caixa').close();
  const sair = () => el('button', {type: 'button', class: 'bt', on: fechar}, 'Voltar');
  let sumir = 0;
  function avisar(texto, ruim) { const a = $('aviso'); a.textContent = texto; a.className = 'aviso' + (ruim ? ' ruim' : ''); a.hidden = false; clearTimeout(sumir); sumir = setTimeout(() => { a.hidden = true; }, ruim ? 9000 : 5000); }
  function comoLigar() {
    const url = 'https://github.com/settings/personal-access-tokens/new?name=nexora-painel&description=Painel+dos+robos&target_name=' + encodeURIComponent(D.repo.split('/')[0]) + '&expires_in=90&actions=write';
    caixa('Ligar os botões', [el('p', {}, 'Olhar já funciona. Para iniciar e pausar, o painel precisa de uma chave do GitHub e de uma senha sua. As duas ficam só na Vercel: não mande nenhuma pelo chat.'),
      el('ol', {}, el('li', {}, el('a', {href: url, target: '_blank', rel: 'noopener'}, 'Crie a chave no GitHub'), '. Em Repository access, marque Only select repositories e escolha só o Nexora. Em Permissions, deixe apenas Actions com Read and write. Copie a chave.'),
        el('li', {}, 'Na Vercel, abra o projeto nexora, Settings, Environment Variables. Crie ', el('code', {}, 'PAINEL_GITHUB'), ' com a chave e ', el('code', {}, 'PAINEL_SENHA'), ' com uma senha de 12 letras ou mais.'),
        el('li', {}, 'Nas duas, marque só Preview e escolha o branch ', el('code', {}, D.branch || 'deste endereço'), '. Assim o site oficial e os outros testes não recebem a chave.'),
        el('li', {}, 'Em Deployments, abra o último deste branch e aperte Redeploy. Depois recarregue esta página.'))], [sair()]);
  }
  const PERGUNTA = {
    iniciar: r => ['Iniciar ' + r.nome + '?', r.kind === 'mao' ? 'Ele fica 12 horas olhando as TVs do site.' : 'Uma execução começa agora, no main.'],
    reiniciar: r => ['Reiniciar ' + r.nome + '?', 'A execução de agora é cancelada e outra começa. O que ele já gravou fica; a volta que estava no meio se perde.'],
    pausar: r => ['Pausar ' + r.nome + '?', (r.estado === 'rodando' ? 'A execução de agora é cancelada, e ele' : 'Ele') + ' só volta quando você apertar Ligar.' + (SEM[r.w] ? ' ' + SEM[r.w] : '')],
    ligar: r => ['Ligar ' + r.nome + '?', r.kind === 'continuo' ? 'Ele volta agora e segue sozinho.' : 'Ele volta a rodar no horário.'],
    pausar_todos: () => ['Pausar todos os robôs?', 'As execuções de agora são canceladas e nada volta sozinho. O site continua no ar, mas depois de 45 a 90 minutos as listas voltam para as da última publicação, e a venda de um dev deixa de tirar o token na hora.'],
    ligar_todos: () => ['Ligar todos os robôs?', 'Os cinco que ficam sempre ligados começam agora. Os outros voltam a rodar no horário.']};
  function pedir(todo, r) {
    if (D.chave !== 'ok' || D.senha !== 'ok') return comoLigar();
    const [titulo, texto] = PERGUNTA[todo](r), tem = segredo.ler(), duro = /^pausar/.test(todo);
    const campo = el('input', {type: 'password', autocomplete: 'current-password', id: 'senha'}), lembrar = el('input', {type: 'checkbox'}), erro = el('p', {class: 'erro', role: 'alert', hidden: true});
    const vai = el('button', {type: 'button', class: 'bt ' + (duro ? 'duro' : 'cheio')}, {iniciar: 'Iniciar', reiniciar: 'Reiniciar', pausar: 'Pausar', ligar: 'Ligar', pausar_todos: 'Pausar todos', ligar_todos: 'Ligar todos'}[todo]);
    const fala = m => { erro.textContent = m; erro.hidden = !m; };
    async function mandar() {
      const s = tem || campo.value;
      if (!s) { fala('Escreva a senha.'); return campo.focus(); }
      vai.disabled = true; fala('');
      let r2 = null, j = null;
      try { r2 = await fetch(API, {method: 'POST', headers: {'Content-Type': 'application/json', 'x-painel-senha': s}, body: JSON.stringify({fazer: todo, w: r && r.w}), signal: AbortSignal.timeout(55000)}); j = await r2.json(); } catch (e) {}
      vai.disabled = false;
      if (!j) return fala(ERRO.rede);
      if (j.erro === 'senha' && tem) { segredo.tirar(); pintar(); fechar(); return pedir(todo, r); }
      if (j.erro) { fala(ERRO[j.erro] || 'O painel não aceitou o pedido.'); return campo.select && campo.select(); }
      if (!tem) segredo.por(s, lembrar.checked);
      fechar();
      const bad = (j.feito || []).filter(x => !x.ok), nome = w => (V.robos.find(x => x.w === w) || {}).nome || w;
      const FEITO = {iniciar: 'começou', reiniciar: 'está reiniciando', pausar: 'foi pausado', ligar: 'foi ligado'};
      avisar(bad.length ? 'Não deu certo com ' + bad.map(x => nome(x.w)).join(', ') + ': ' + (ERRO[bad[0].erro] || bad[0].erro) + '.' : r ? 'O robô ' + r.nome + ' ' + FEITO[todo] + '.' : todo === 'pausar_todos' ? 'Todos foram pausados.' : 'Todos foram ligados.', bad.length > 0);
      pintar(); [500, 5000, 12000].forEach(t => setTimeout(() => ler(true), t));
    }
    vai.addEventListener('click', mandar);
    campo.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); mandar(); } });
    caixa(titulo, [el('p', {}, texto), tem ? null : el('label', {for: 'senha'}, 'Senha do painel', campo), tem ? null : el('label', {class: 'junto'}, lembrar, 'Lembrar neste aparelho'), erro].filter(Boolean), [sair(), vai]);
    (tem ? vai : campo).focus();
  }

  $('caixa').addEventListener('click', e => { if (e.target === $('caixa')) { const q = e.target.getBoundingClientRect(); if (e.clientX < q.left || e.clientX > q.right || e.clientY < q.top || e.clientY > q.bottom) fechar(); } });
  $('ler').addEventListener('click', () => ler(true));
  document.addEventListener('visibilitychange', () => { if (document.hidden) clearTimeout(timer); else if (Date.now() - last > 5000) ler(); });
  setInterval(() => { if (!document.hidden) relogio(); }, 1000);
  ler();
})();
