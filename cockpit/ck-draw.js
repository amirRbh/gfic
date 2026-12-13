var ck = window.ck;

dash.draw('v', function (el) {
  var d = dash.data(el.dataset.source), f = el.dataset.field;
  el.classList.toggle('dash-skeleton', d.status === 'loading');
  if (d.status !== 'ok') { el.textContent = '—'; return; }
  var val = d.data;
  if (f) { var r = ck.row(d.data || [], el.dataset.where); val = r ? r[f] : null; }
  el.textContent = ck.fmt(val, el.dataset.fmt || '');
});

/* 01 — Vue d'ensemble */
var KPIS = ['global_debt_usd', 'global_gov_debt_gdp', 'imf_global_private_debt_gdp_2024', 'world_gdp_growth_2026', 'world_inflation_2026',
  'us_fed_funds_upper', 'global_wealth_share_top10', 'global_wealth_share_bottom50'];
dash.draw('kpis', function (el) {
  if (!ck.ok(['observations'])) { ck.wait(el, ['observations']); return; }
  el.classList.remove('dash-skeleton'); el.replaceChildren();
  var rows = dash.data('observations').data;
  KPIS.forEach(function (id) {
    var r = rows.find(function (x) { return x.id === id; });
    if (!r) return;
    var card = document.createElement('div'); card.className = 'ck-kpi';
    var v = document.createElement('div'); v.className = 'ck-kpi-v';
    v.dataset.source = 'observations'; v.dataset.field = 'value'; v.dataset.where = 'id=' + ck.enc(id);
    v.textContent = ck.fmt(r.value, +r.value % 1 ? 'n1' : 'n0');
    var u = document.createElement('div'); u.className = 'ck-muted'; u.textContent = r.unit;
    var s = document.createElement('div'); s.className = 'ck-src'; s.textContent = r.observation_period + ' · ' + r.source;
    card.append(v, u, s); el.appendChild(card);
  });
});
dash.draw('validBody', function (tb) {
  if (!ck.ok(['validation'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('validation').data, [{ key: 'controle' }, { key: 'modele', fmt: 'n2', cls: 'n' }, { key: 'reference', fmt: 'n1', cls: 'n' }, { key: 'ecart', fmt: 'n2', cls: 'n' }], ['controle']);
});
dash.draw('etatBody', function (tb) {
  if (!ck.ok(['etat_donnees'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('etat_donnees').data, [{ key: 'source' }, { key: 'statut' }, { key: 'appels', fmt: 'n0', cls: 'n' }], ['source', 'statut']);
});
dash.draw('cumul', function (el) {
  if (!ck.ok(['trajectoires'])) { ck.wait(el, ['trajectoires']); return; }
  ck.lines(el, { rows: ck.medians(dash.data('trajectoires').data, 'crisis_cum', 'mean'), x: 'annee', domain: [0, 1], yFmt: function (v) { return ck.f0(v * 100) + ' %'; },
    tipFmt: function (v) { return ck.f0(v * 100) + ' %'; }, label: 'Probabilité cumulée d\'une crise systémique mondiale par scénario',
    series: ck.SC.map(function (s) { return { key: s, label: ck.lab[s], color: ck.col[s], dash: s === 'ensemble' }; }) });
});
dash.draw('debtMed', function (el) {
  if (!ck.ok(['trajectoires'])) { ck.wait(el, ['trajectoires']); return; }
  ck.lines(el, { rows: ck.medians(dash.data('trajectoires').data, 'public_debt', 'p50'), x: 'annee', ref: { y: 100, label: '100 % du PIB' },
    label: 'Dette publique mondiale médiane par scénario', series: ck.SC.map(function (s) { return { key: s, label: ck.lab[s], color: ck.col[s], dash: s === 'ensemble' }; }) });
});

/* 02 — Atlas */
var CLSCOL = { 'Crise systémique': 'var(--cds-chart-status-critical)', 'Crise non systémique': dash.colors[0], 'Stress de marché': 'var(--cds-chart-muted)' };
ck.crisesFiltered = function () { return dash.data('crises').data.filter(function (c) { return !ck.state.cls || c.classification === ck.state.cls; }); };
dash.draw('atlas', function (el) {
  if (!ck.ok(['crises'])) { ck.wait(el, ['crises']); return; }
  el.classList.remove('dash-skeleton'); el.replaceChildren();
  var rows = ck.crisesFiltered(), W = el.clientWidth, H = Math.max(260, Math.min(360, Math.round(W * 0.5))), m = { t: 12, r: 14, b: 26, l: 34 };
  var x = d3.scaleLinear([1979, 2027], [m.l, W - m.r]), y = d3.scaleLinear([0, 7], [H - m.b, m.t]);
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', 'Chronologie des crises 1980-2026 par sévérité');
  svg.append('g').attr('transform', 'translate(' + m.l + ',0)').call(d3.axisLeft(y).ticks(7).tickSize(-(W - m.l - m.r))).call(ck.axis);
  svg.append('g').attr('transform', 'translate(0,' + (H - m.b) + ')').call(d3.axisBottom(x).ticks(W < 480 ? 4 : 8).tickFormat(d3.format('d')).tickSize(0).tickPadding(8)).call(function (g) { g.select('.domain').remove(); });
  var tip = ck.tip(el);
  svg.append('g').selectAll('circle').data(rows).join('circle')
    .attr('cx', function (c) { return x(c.debut); }).attr('cy', function (c) { return y(c.severite); })
    .attr('r', function (c) { return 4 + Math.min(c.pays.split(',').length, 8); })
    .style('fill', function (c) { return CLSCOL[c.classification]; }).style('opacity', 0.85).style('stroke', 'var(--color-bg)')
    .on('pointermove', function (ev, c) { var p = d3.pointer(ev, el); ck.showTip(tip, el, p[0], p[1], [c.nom + ' (' + c.debut + ')', c.classification + ' · sévérité ' + ck.f1(c.severite) + ' (couverture ' + ck.f0(c.couverture * 100) + ' %)', 'Déclencheur : ' + c.declencheur]); })
    .on('pointerleave', function () { tip.hidden = true; });
});
dash.draw('atlasBody', function (tb) {
  if (!ck.ok(['crises'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, ck.crisesFiltered(), [{ key: 'debut', cls: 'n' }, { key: 'fin', cls: 'n' }, { key: 'nom' }, { key: 'classification' }, { key: 'region' },
    { key: 'severite', fmt: 'n1', cls: 'n' }, { key: 'perte_pib', fmt: 'pct0', cls: 'n' }, { key: 'cout_budgetaire', fmt: 'pct', cls: 'n' },
    { key: 'krach_actions', fmt: 'pct0', cls: 'n' }, { key: 'declencheur' }, { key: 'lecons' }], ['id']);
});

/* 03 — Dette */
dash.draw('stress', function (el) {
  if (!ck.ok(['stress_dette'])) { ck.wait(el, ['stress_dette']); return; }
  var rows = dash.data('stress_dette').data, tests = [], by = {};
  rows.forEach(function (r) { if (tests.indexOf(r.test) < 0) tests.push(r.test); (by[r.annee] = by[r.annee] || { annee: r.annee })[r.test] = r.dette_pib; });
  var pal = ['var(--color-fg)'].concat(dash.colors);
  ck.lines(el, { rows: Object.values(by), x: 'annee', height: 340, ref: { y: 100, label: '100 % du PIB' }, label: 'Dette publique mondiale sous stress',
    series: tests.map(function (t, i) { return { key: t, label: t, color: pal[i % pal.length], dash: t === 'base' }; }) });
});
dash.draw('stressBody', function (tb) {
  if (!ck.ok(['stress_dette'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('stress_dette').data.filter(function (r) { return r.annee === 2036 || r.annee === 2056; }),
    [{ key: 'test' }, { key: 'annee', cls: 'n' }, { key: 'dette_pib', fmt: 'n1', cls: 'n' }, { key: 'interets_pib', fmt: 'n1', cls: 'n' }, { key: 'besoin_financement_brut', fmt: 'n1', cls: 'n' }, { key: 'libelle' }], ['test', 'annee']);
});

/* 04 — Richesse */
dash.draw('top1', function (el) {
  if (!ck.ok(['trajectoires'])) { ck.wait(el, ['trajectoires']); return; }
  ck.lines(el, { rows: ck.medians(dash.data('trajectoires').data, 'wealth_top1', 'p50'), x: 'annee', ref: { y: 37, label: '2025 : 37 % (WIR 2026)' }, label: 'Part du top 1 %',
    series: ['A', 'B', 'C'].map(function (s) { return { key: s, label: ck.lab[s], color: ck.col[s] }; }) });
});
dash.draw('b50', function (el) {
  if (!ck.ok(['trajectoires'])) { ck.wait(el, ['trajectoires']); return; }
  ck.lines(el, { rows: ck.medians(dash.data('trajectoires').data, 'wealth_bottom50', 'p50'), x: 'annee', ref: { y: 2, label: '2025 : 2 %' }, label: 'Part des 50 % du bas',
    yFmt: ck.f1, series: ['A', 'B', 'C'].map(function (s) { return { key: s, label: ck.lab[s], color: ck.col[s] }; }) });
});
dash.draw('sensRichBody', function (tb) {
  if (!ck.ok(['sens_richesse'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('sens_richesse').data, [{ key: 'parameter' }, { key: 'delta', fmt: 'n1', cls: 'n' }, { key: 'low', fmt: 'n1', cls: 'n' }, { key: 'base', fmt: 'n1', cls: 'n' }, { key: 'high', fmt: 'n1', cls: 'n' }], ['parameter']);
});

/* 05 — Technologie */
dash.draw('tech', function (el) {
  if (!ck.ok(['technologie'])) { ck.wait(el, ['technologie']); return; }
  var rows = dash.data('technologie').data, m = ck.state.metric, by = {}, lab = {};
  rows.forEach(function (r) { lab[r.voie] = r.libelle; (by[r.annee] = by[r.annee] || { annee: r.annee })[r.voie] = r[m]; });
  var small = m !== 'fiscal_revenue_index' && m !== 'tech_unemployment_pp';
  ck.lines(el, { rows: Object.values(by), x: 'annee', label: 'Trajectoires technologiques', yFmt: small ? ck.f2 : ck.f1, tipFmt: small ? ck.f2 : ck.f1,
    series: ['A', 'B', 'C'].map(function (v) { return { key: v, label: lab[v], color: ck.col[v] }; }) });
});
dash.draw('techBody', function (tb) {
  if (!ck.ok(['technologie'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('technologie').data.filter(function (r) { return r.annee === 2056; }),
    [{ key: 'libelle' }, { key: 'adoption', fmt: 'n2', cls: 'n' }, { key: 'tfp_growth', fmt: 'n2', cls: 'n' }, { key: 'labor_share', fmt: 'n2', cls: 'n' }, { key: 'tech_unemployment_pp', fmt: 'n2', cls: 'n' }, { key: 'fiscal_revenue_index', fmt: 'n0', cls: 'n' }], ['voie', 'annee']);
});

/* 06 — Géopolitique */
dash.draw('shares', function (el) {
  if (!ck.ok(['trajectoires'])) { ck.wait(el, ['trajectoires']); return; }
  var rows = dash.data('trajectoires').data.filter(function (r) { return r.scenario === 'B'; })
    .map(function (r) { return { annee: r.annee, CHN: r.share_CHN_p50, USA: r.share_USA_p50, EU: r.share_EU_p50, IND: r.share_IND_p50 }; });
  var L = { CHN: 'Chine', USA: 'États-Unis', EU: 'UE', IND: 'Inde' };
  ck.lines(el, { rows: rows, x: 'annee', yFmt: ck.f0, label: 'Parts du PIB mondial en PPA, scénario central',
    series: ['CHN', 'USA', 'EU', 'IND'].map(function (k, i) { return { key: k, label: L[k], color: dash.colors[i] }; }) });
});
dash.draw('eventsBody', function (tb) {
  if (!ck.ok(['evenements'])) { tb.replaceChildren(); return; }
  var rows = dash.data('evenements').data.filter(function (r) { return r.scenario !== 'ensemble'; });
  ck.tbody(tb, rows, [{ key: 'evenement' }, { key: 'scenario' }, { key: 'proba_30a', fmt: 'prob', cls: 'n' }, { key: 'frequence_moyenne', fmt: 'n2', cls: 'n' }], ['scenario', 'evenement']);
});

/* 07 — Pays et catalogue */
dash.draw('catBody', function (tb) {
  if (!ck.ok(['catalogue'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('catalogue').data.filter(function (r) { return !ck.state.fam || String(r.famille) === ck.state.fam; }),
    [{ key: 'famille', cls: 'n' }, { key: 'indicateur' }, { key: 'unite' }, { key: 'frequence' }, { key: 'source' }, { key: 'acces' }, { key: 'priorite', fmt: 'n2', cls: 'n' }, { key: 'ingere' }], ['id']);
});

/* 09 — Alerte précoce */
dash.draw('btBody', function (tb) {
  if (!ck.ok(['backtest'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('backtest').data, [{ key: 'statut' }, { key: 'probleme' }], ['probleme']);
});

/* 10 — Laboratoire de stress */
dash.draw('sensDetteBody', function (tb) {
  if (!ck.ok(['sens_dette'])) { tb.replaceChildren(); return; }
  ck.tbody(tb, dash.data('sens_dette').data, [{ key: 'parameter' }, { key: 'base_value', fmt: 'n2', cls: 'n' }, { key: 'delta', fmt: 'n1', cls: 'n' }, { key: 'low', fmt: 'n1', cls: 'n' }, { key: 'base', fmt: 'n1', cls: 'n' }, { key: 'high', fmt: 'n1', cls: 'n' }], ['parameter']);
});

/* 11 — Moteur 2056 */
ck.isProb = function (v) { return v === 'crisis_cum' || v === 'systemic_crisis'; };
dash.draw('s2056', function (el) {
  if (!ck.ok(['trajectoires'])) { ck.wait(el, ['trajectoires']); return; }
  var v = ck.state.v, p = ck.isProb(v);
  ck.lines(el, { rows: ck.medians(dash.data('trajectoires').data, v, p ? 'mean' : 'p50'), x: 'annee', label: 'Médianes par scénario',
    yFmt: p ? function (x) { return ck.f0(x * 100) + ' %'; } : ck.f1, tipFmt: p ? function (x) { return ck.f0(x * 100) + ' %'; } : ck.f1,
    series: ck.SC.map(function (s) { return { key: s, label: ck.lab[s], color: ck.col[s], dash: s === 'ensemble' }; }) });
});
dash.draw('s2056fan', function (el) {
  if (!ck.ok(['trajectoires'])) { ck.wait(el, ['trajectoires']); return; }
  var v = ck.state.v, s = ck.state.scen;
  if (ck.isProb(v)) { el.classList.remove('dash-skeleton'); el.replaceChildren(); el.textContent = 'Variable de probabilité : voir les moyennes à gauche.'; return; }
  var rows = dash.data('trajectoires').data.filter(function (r) { return r.scenario === s; })
    .map(function (r) { return { annee: r.annee, p10: r[v + '_p10'], p50: r[v + '_p50'], p90: r[v + '_p90'] }; });
  ck.fan(el, rows, ck.col[s], { yFmt: ck.f1, label: 'Éventail P10-P90' });
});
var CP = [2030, 2035, 2040, 2045, 2050, 2056];
dash.draw('cpBody', function (tb) {
  if (!ck.ok(['trajectoires'])) { tb.replaceChildren(); return; }
  var rows = dash.data('trajectoires').data.filter(function (r) { return CP.indexOf(r.annee) >= 0 && r.scenario !== 'ensemble'; });
  ck.tbody(tb, rows, [{ key: 'scenario' }, { key: 'annee', cls: 'n' }, { key: 'growth_p50', fmt: 'n1', cls: 'n' }, { key: 'gdp_pc_index_p50', fmt: 'n0', cls: 'n' },
    { key: 'inflation_p50', fmt: 'n1', cls: 'n' }, { key: 'real_rate_p50', fmt: 'n1', cls: 'n' }, { key: 'public_debt_p50', fmt: 'n0', cls: 'n' }, { key: 'private_debt_p50', fmt: 'n0', cls: 'n' },
    { key: 'wealth_top1_p50', fmt: 'n1', cls: 'n' }, { key: 'ai_adoption_p50', fmt: 'n2', cls: 'n' }, { key: 'energy_price_p50', fmt: 'n0', cls: 'n' },
    { key: 'share_CHN_p50', fmt: 'n1', cls: 'n' }, { key: 'share_IND_p50', fmt: 'n1', cls: 'n' }, { key: 'crisis_cum_mean', fmt: 'prob', cls: 'n' }], ['scenario', 'annee']);
});
dash.draw('occ', function (el) {
  if (!ck.ok(['transitions'])) { ck.wait(el, ['transitions']); return; }
  ck.lines(el, { rows: dash.data('transitions').data, x: 'annee', domain: [0, 0.6], yFmt: function (v) { return ck.f0(v * 100) + ' %'; }, tipFmt: function (v) { return ck.f0(v * 100) + ' %'; },
    label: 'Part des trajectoires dans chaque régime', series: ['A', 'B', 'C'].map(function (s) { return { key: s, label: ck.lab[s], color: ck.col[s] }; }) });
});

/* 12 — Investissement */
dash.draw('theses', function (el) {
  if (!ck.ok(['theses'])) { ck.wait(el, ['theses']); return; }
  el.classList.remove('dash-skeleton'); el.replaceChildren();
  dash.data('theses').data.forEach(function (t) {
    var c = document.createElement('article'); c.className = 'ck-card ck-thesis'; c.id = 'these-' + t.id;
    var h = document.createElement('h3'); h.textContent = t.classe;
    var p = document.createElement('div'); p.className = 'ck-rel';
    var b = document.createElement('b'); b.dataset.source = 'theses'; b.dataset.field = 'pertinence'; b.dataset.where = 'id=' + ck.enc(t.id);
    b.textContent = ck.f2(t.pertinence); b.className = t.pertinence >= 0 ? 'ck-pos' : 'ck-neg';
    var dep = document.createElement('span'); dep.className = 'ck-muted'; dep.textContent = '  ·  A ' + t.dep_A + ' · B ' + t.dep_B + ' · C ' + t.dep_C + ' · confiance ' + t.confiance;
    p.append('Pertinence conditionnelle : ', b, dep);
    var dl = document.createElement('dl');
    [['Mécanisme', t.mecanisme], ['Données', t.indicateurs], ['Valorisation', t.valorisation], ['Risques', t.risques], ['Contre-arguments', t.contre_arguments]].forEach(function (kv) {
      var dt = document.createElement('dt'); dt.textContent = kv[0]; var dd = document.createElement('dd'); dd.textContent = kv[1]; dl.append(dt, dd);
    });
    c.append(h, p, dl); el.appendChild(c);
  });
});
