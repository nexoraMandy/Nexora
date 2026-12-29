// The robots of the project and how their GitHub Actions runs are read: the same file on the server (api/_painel.cjs) and on the
// page (/painel, test site only). No drawing here, only what is true about each robot at a given moment.
(function (root, make) {
  if (typeof module === 'object' && module.exports) module.exports = make(); else root.NXP = make();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const MIN = 60e3, HOUR = 3600e3;
  // kind: 'continuo' = each run starts the next one; 'horario' = only GitHub's schedule or a push; 'mao' = only when somebody starts it.
  // file = what it writes on the state branch, unit = what is counted there, max = minutes after which the data is late.
  const ROBOS = [
    {w: 'radar-top10.yml', nome: 'Top 10', faz: 'Lista da Robinhood: relê o top 10 e analisa quem quer entrar', kind: 'continuo', file: 'top10.json', unit: 'tokens', max: 45},
    {w: 'radar-wallets.yml', nome: 'Carteiras', faz: 'Vigia as carteiras do mapa e os devs dos tokens da lista', kind: 'continuo', file: 'activity.json', unit: 'carteiras', max: 30},
    {w: 'radar-base.yml', nome: 'Base', faz: 'Lista da Base: relê os tokens e procura novos', kind: 'continuo', file: 'base.json', unit: 'tokens', max: 90},
    {w: 'radar-ink.yml', nome: 'Ink', faz: 'Lista da Ink: relê os tokens e procura novos', kind: 'continuo', file: 'ink.json', unit: 'tokens', max: 90},
    {w: 'radar-stories.yml', nome: 'Histórias', faz: 'Site, dev e recomendações de cada token', kind: 'continuo', file: 'stories.json', unit: 'tokens', max: 60},
    {w: 'radar-quotes.yml', nome: 'Cotações', faz: 'Preços do lote antigo do radar', kind: 'horario', file: 'quotes.json', unit: 'cotações', max: 0},
    {w: 'radar-review.yml', nome: 'Revisão', faz: 'Revisão do lote antigo do radar', kind: 'horario', file: 'state.json', unit: 'tokens', max: 0},
    {w: 'scan-tick.yml', nome: 'Fila do scan', faz: 'Empurra a fila quando não há ninguém no site', kind: 'horario', file: null, max: 0},
    {w: 'tv-round.yml', nome: 'Rodada das TVs', faz: 'Olha as TVs do site por 12 horas para a fila andar', kind: 'mao', file: null, max: 0}
  ];
  const BAD = new Set(['failure', 'timed_out', 'startup_failure']);
  const ms = v => { const t = typeof v === 'number' ? v : Date.parse(v); return Number.isFinite(t) ? t : null; };
  const fileOf = path => String(path || '').split('@')[0].split('/').pop();

  // GitHub's answer has ~6 KB for each run: only this goes on
  function enxuga(answer) {
    return (answer && Array.isArray(answer.workflow_runs) ? answer.workflow_runs : []).map(r => ({
      id: Number(r.id), w: fileOf(r.path), b: String(r.head_branch || ''), ev: String(r.event || ''), st: String(r.status || ''),
      fim: r.conclusion ? String(r.conclusion) : null, c: ms(r.run_attempt > 1 ? r.run_started_at : r.created_at), u: ms(r.updated_at)
    })).filter(r => Number.isSafeInteger(r.id) && r.c && r.u && /^[\w.-]+\.ya?ml$/.test(r.w));
  }
  function enxugaWf(answer) {
    const out = {};
    for (const w of answer && Array.isArray(answer.workflows) ? answer.workflows : []) if (/\.ya?ml$/.test(fileOf(w.path))) out[fileOf(w.path)] = String(w.state || '');
    return out;
  }

  // one robot's runs on one branch, oldest first. A run that arrives while another works waits in line; if a newer one arrives it is
  // replaced: GitHub calls that "cancelled", but it never began (checked on 29/12/2026: 19 of 19 had no job). It is not a failure.
  function corridas(runs, now) {
    const all = runs.slice().sort((a, b) => a.c - b.c || a.id - b.id), out = [];
    let trocadas = 0, livre = 0;
    for (const r of all) {
      const vivo = r.st !== 'completed', end = vivo ? now : r.u;
      if (r.fim === 'cancelled' && all.some(o => o !== r && o.c <= r.c + 5e3 && o.id !== r.id && (o.st !== 'completed' || o.u >= r.u - 30e3) && !(o.fim === 'cancelled' && o.c > r.c))) { trocadas++; continue; }
      const de = Math.min(end, Math.max(r.c, livre));
      const s = vivo ? (r.st === 'in_progress' ? 'rodando' : 'fila') : BAD.has(r.fim) ? 'falhou' : r.fim === 'cancelled' ? 'cancelada' : 'ok';
      out.push({id: r.id, w: r.w, b: r.b, ev: r.ev, s, de, ate: end});
      if (!vivo) livre = Math.max(livre, r.u);
    }
    return {lista: out, trocadas};
  }

  function robo(def, d, now) {
    const {lista, trocadas} = corridas((d.runs || []).filter(r => r.w === def.w && r.b === 'main'), now);
    const wf = (d.wf || {})[def.w], dado = def.file ? (d.dados || {})[def.file] || null : null;
    const viva = lista.find(r => r.s === 'rodando'), fila = lista.find(r => r.s === 'fila');
    const feitas = lista.filter(r => r.s !== 'rodando' && r.s !== 'fila'), ultima = feitas[feitas.length - 1] || null;
    let estado, desde = null;
    if (wf && wf !== 'active') estado = 'pausado';
    else if (!d.runs) estado = 'desconhecido';
    else if (viva) { estado = 'rodando'; desde = viva.de; }
    else if (fila) { estado = 'fila'; desde = fila.de; }
    else {
      desde = ultima ? ultima.ate : null;
      estado = def.kind !== 'continuo' ? (def.kind === 'mao' ? 'mao' : 'horario') : ultima && now - ultima.ate < 10 * MIN ? 'recomecando' : 'parado';
    }
    const at = dado && ms(dado.at) || null, idade = at ? Math.max(0, now - at) : null;
    return {...def, estado, desde, corridas: lista, trocadas, ultima, at, idade, n: dado && Number.isFinite(dado.n) ? dado.n : null,
      atrasado: !!(def.max && idade !== null && idade > def.max * MIN)};
  }

  function tempo(t, curto) {
    if (t === null || !Number.isFinite(t)) return '–';
    const s = Math.max(0, Math.round(t / 1e3));
    if (s < 60) return s + ' s';
    const m = Math.floor(s / 60);
    if (m < 60) return m + ' min';
    const h = Math.floor(m / 60), r = m % 60;
    if (h < 48) return curto ? h + 'h' + String(r).padStart(2, '0') : h + ' h' + (r ? ' ' + r + ' min' : '');
    return Math.floor(h / 24) + ' dias';
  }

  function alertas(robos, d, now) {
    const out = [], add = (nivel, w, texto, porque) => out.push({nivel, w, texto, porque});
    if (!d.runs) add('grave', null, 'O GitHub não respondeu', 'Sem ele não dá para saber o que está rodando. A página tenta de novo sozinha.');
    for (const r of robos) {
      if (r.estado === 'pausado') { if (r.kind !== 'mao') add('aviso', r.w, 'O robô ' + r.nome + ' está pausado', r.kind === 'continuo' ? 'O que ele grava não se atualiza no site até você ligar de novo.' : 'Ele não roda no horário até você ligar de novo.'); continue; }
      if (r.estado === 'parado') add('grave', r.w, 'O robô ' + r.nome + (r.desde ? ' parou há ' + tempo(now - r.desde) : ' não rodou nas últimas horas'), 'Ele devia começar a próxima execução sozinho. Aperte Iniciar.');
      if (r.ultima && r.ultima.s === 'falhou') add(r.kind === 'continuo' ? 'grave' : 'aviso', r.w, 'A última execução do robô ' + r.nome + ' falhou', r.estado === 'rodando' ? 'Ele já está rodando de novo. Se falhar outra vez, abra o registro no GitHub.' : 'Abra o registro no GitHub para ver onde parou.');
      if (r.atrasado && r.estado !== 'parado') add('grave', r.w, 'Os dados do robô ' + r.nome + ' estão parados há ' + tempo(r.idade), 'Ele aparece rodando, mas não grava. Aperte Reiniciar.');
    }
    return out.sort((a, b) => (a.nivel === 'grave' ? 0 : 1) - (b.nivel === 'grave' ? 0 : 1));
  }

  function montar(d, now, janela) {
    const robos = ROBOS.map(def => robo(def, d, now)), desde = now - (janela || 12 * HOUR);
    const continuos = robos.filter(r => r.kind === 'continuo');
    const testes = (d.runs || []).filter(r => r.b !== 'main' && r.st !== 'completed').sort((a, b) => b.c - a.c)
      .map(r => ({id: r.id, w: r.w, b: r.b, de: r.c, nome: (ROBOS.find(x => x.w === r.w) || {nome: r.w}).nome, s: r.st === 'in_progress' ? 'rodando' : 'fila'}));
    const na = robos.flatMap(r => r.corridas).filter(r => r.ate >= desde);
    return {robos, continuos, testes, alertas: alertas(robos, d, now), desde,
      noAr: continuos.filter(r => r.estado === 'rodando' || r.estado === 'recomecando' || r.estado === 'fila').length,
      execucoes: na.length, falhas: na.filter(r => r.s === 'falhou').length, trocadas: robos.reduce((s, r) => s + r.trocadas, 0)};
  }
  return {ROBOS, enxuga, enxugaWf, corridas, montar, tempo, HOUR, MIN};
});
