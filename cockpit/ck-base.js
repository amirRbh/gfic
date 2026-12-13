window.ck = window.ck || {};
var ck = window.ck;
ck.state = { tab: 'vue', cls: '', metric: 'adoption', fam: '', v: 'public_debt', scen: 'B' };
ck.SC = ['A', 'B', 'C', 'ensemble'];
ck.col = { B: dash.colors[0], A: dash.colors[1], C: dash.colors[2], ensemble: dash.colors[3] };
ck.lab = { A: 'A — Optimiste', B: 'B — Central', C: 'C — Pessimiste', ensemble: 'Ensemble (transitions)' };
var fr = d3.formatLocale({ decimal: ',', thousands: ' ', grouping: [3], currency: ['', ' €'] });
ck.f0 = fr.format(',.0f'); ck.f1 = fr.format(',.1f'); ck.f2 = fr.format(',.2f');
ck.fmt = function (v, f) {
  if (v === null || v === undefined || v === '' || Number.isNaN(+v)) return '—';
  var n = +v;
  if (f === 'n0') return ck.f0(n);
  if (f === 'n1') return ck.f1(n);
  if (f === 'n2') return ck.f2(n);
  if (f === 'pct') return ck.f1(n) + ' %';
  if (f === 'pct0') return ck.f0(n) + ' %';
  if (f === 'prob') return ck.f0(n * 100) + ' %';
  return String(v);
};
ck.row = function (rows, where) {
  var parts = where.split('&');
  return rows.find(function (r) {
    return parts.every(function (p) { var i = p.indexOf('='); return String(r[p.slice(0, i)]) === decodeURIComponent(p.slice(i + 1)); });
  });
};
ck.enc = function (v) { return String(v).replace(/%/g, '%25').replace(/&/g, '%26').replace(/=/g, '%3D'); };
ck.ok = function (ids) { return ids.every(function (id) { return dash.data(id).status === 'ok'; }); };
ck.wait = function (el, ids) {
  el.replaceChildren();
  var loading = ids.some(function (id) { return dash.data(id).status === 'loading'; });
  var err = ids.some(function (id) { return dash.data(id).status === 'error'; });
  el.classList.toggle('dash-skeleton', loading);
  el.textContent = err ? 'Données indisponibles pour ce graphique.' : '—';
};
ck.tip = function (host) { var t = document.createElement('div'); t.className = 'ck-tip'; t.hidden = true; host.appendChild(t); return t; };
ck.showTip = function (t, host, x, y, lines) {
  t.replaceChildren.apply(t, lines.map(function (l, i) { var d = document.createElement('div'); if (i === 0) d.className = 'ck-tip-h'; d.textContent = l; return d; }));
  t.hidden = false;
  var w = t.offsetWidth, h = t.offsetHeight, left = x + 14;
  if (left + w > host.clientWidth) left = x - w - 14;
  t.style.left = Math.max(0, left) + 'px';
  t.style.top = Math.max(0, Math.min(y - h / 2, host.clientHeight - h)) + 'px';
};
ck.axis = function (g) { g.selectAll('.domain').remove(); g.selectAll('.tick line').attr('stroke', 'var(--cds-chart-grid)'); };

/* Graphique en lignes générique : rows triés par x, series = [{key,label,color,dash}] */
ck.lines = function (el, o) {
  el.classList.remove('dash-skeleton'); el.replaceChildren();
  var W = el.clientWidth, H = o.height || Math.max(240, Math.min(340, Math.round(W * 0.5)));
  var m = { t: 14, r: 14, b: 26, l: 46 };
  var xs = o.rows.map(function (r) { return +r[o.x]; });
  var x = d3.scaleLinear(d3.extent(xs), [m.l, W - m.r]);
  var vals = [];
  o.rows.forEach(function (r) { o.series.forEach(function (s) { if (r[s.key] != null) vals.push(+r[s.key]); }); });
  if (o.ref) vals.push(o.ref.y);
  var dom = o.domain || d3.extent(vals);
  var y = d3.scaleLinear(dom, [H - m.b, m.t]).nice();
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', o.label || 'graphique');
  svg.append('g').attr('transform', 'translate(' + m.l + ',0)').call(d3.axisLeft(y).ticks(5).tickFormat(o.yFmt || ck.f0).tickSize(-(W - m.l - m.r))).call(ck.axis);
  svg.append('g').attr('transform', 'translate(0,' + (H - m.b) + ')').call(d3.axisBottom(x).ticks(W < 480 ? 4 : 7).tickFormat(d3.format('d')).tickSize(0).tickPadding(8)).call(function (g) { g.select('.domain').remove(); });
  if (o.ref) {
    svg.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(o.ref.y)).attr('y2', y(o.ref.y)).style('stroke', 'var(--cds-chart-reference)').style('stroke-dasharray', '4 3');
    svg.append('text').attr('class', 'ck-lbl').attr('x', m.l + 4).attr('y', y(o.ref.y) - 4).text(o.ref.label);
  }
  o.series.forEach(function (s) {
    var pts = o.rows.filter(function (r) { return r[s.key] != null; });
    svg.append('path').datum(pts).attr('d', d3.line().x(function (r) { return x(+r[o.x]); }).y(function (r) { return y(+r[s.key]); }))
      .style('fill', 'none').style('stroke', s.color).style('stroke-width', 2).style('stroke-dasharray', s.dash ? '5 4' : null);
  });
  var guide = svg.append('line').attr('y1', m.t).attr('y2', H - m.b).style('stroke', 'var(--cds-chart-reference)').style('opacity', 0);
  var tip = ck.tip(el);
  svg.append('rect').attr('x', m.l).attr('y', m.t).attr('width', W - m.l - m.r).attr('height', H - m.t - m.b).style('fill', 'transparent')
    .on('pointermove', function (ev) {
      var p = d3.pointer(ev), xv = Math.round(x.invert(p[0]));
      var r = o.rows.find(function (q) { return +q[o.x] === xv; });
      if (!r) return;
      guide.attr('x1', x(xv)).attr('x2', x(xv)).style('opacity', 1);
      ck.showTip(tip, el, p[0], p[1], [String(xv)].concat(o.series.map(function (s) { return s.label + ' : ' + (r[s.key] == null ? '—' : (o.tipFmt || ck.f1)(+r[s.key])); })));
    })
    .on('pointerleave', function () { tip.hidden = true; guide.style('opacity', 0); });
};

/* Éventail P10-P90 + médiane */
ck.fan = function (el, rows, color, o) {
  o = o || {};
  el.classList.remove('dash-skeleton'); el.replaceChildren();
  var W = el.clientWidth, H = Math.max(240, Math.min(320, Math.round(W * 0.5))), m = { t: 14, r: 14, b: 26, l: 46 };
  var x = d3.scaleLinear(d3.extent(rows, function (r) { return r.annee; }), [m.l, W - m.r]);
  var lo = d3.min(rows, function (r) { return r.p10; }), hi = d3.max(rows, function (r) { return r.p90; });
  if (o.ref) { lo = Math.min(lo, o.ref.y); hi = Math.max(hi, o.ref.y); }
  var y = d3.scaleLinear([Math.min(0, lo), hi], [H - m.b, m.t]).nice();
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', o.label || 'éventail de projection');
  svg.append('g').attr('transform', 'translate(' + m.l + ',0)').call(d3.axisLeft(y).ticks(5).tickFormat(o.yFmt || ck.f0).tickSize(-(W - m.l - m.r))).call(ck.axis);
  svg.append('g').attr('transform', 'translate(0,' + (H - m.b) + ')').call(d3.axisBottom(x).ticks(W < 480 ? 4 : 7).tickFormat(d3.format('d')).tickSize(0).tickPadding(8)).call(function (g) { g.select('.domain').remove(); });
  if (o.ref) {
    svg.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(o.ref.y)).attr('y2', y(o.ref.y)).style('stroke', 'var(--cds-chart-reference)').style('stroke-dasharray', '4 3');
    svg.append('text').attr('class', 'ck-lbl').attr('x', m.l + 4).attr('y', y(o.ref.y) - 4).text(o.ref.label);
  }
  svg.append('path').datum(rows).attr('d', d3.area().x(function (r) { return x(r.annee); }).y0(function (r) { return y(r.p10); }).y1(function (r) { return y(r.p90); }))
    .style('fill', color).style('opacity', 0.18);
  svg.append('path').datum(rows).attr('d', d3.line().x(function (r) { return x(r.annee); }).y(function (r) { return y(r.p50); }))
    .style('fill', 'none').style('stroke', color).style('stroke-width', 2);
  var tip = ck.tip(el);
  svg.append('rect').attr('x', m.l).attr('y', m.t).attr('width', W - m.l - m.r).attr('height', H - m.t - m.b).style('fill', 'transparent')
    .on('pointermove', function (ev) {
      var p = d3.pointer(ev), xv = Math.round(x.invert(p[0])), r = rows.find(function (q) { return q.annee === xv; });
      if (r) ck.showTip(tip, el, p[0], p[1], [String(xv), 'Médiane : ' + ck.f1(r.p50), 'P10 – P90 : ' + ck.f1(r.p10) + ' – ' + ck.f1(r.p90)]);
    })
    .on('pointerleave', function () { tip.hidden = true; });
};

/* Remplit un tbody : cols = [{key, fmt, cls}] ; key = colonnes séparées par des virgules pour data-key */
ck.tbody = function (tb, rows, cols, keyCols) {
  tb.replaceChildren();
  rows.forEach(function (r) {
    var tr = document.createElement('tr');
    tr.dataset.key = keyCols.map(function (k) { return ck.enc(r[k]); }).join(',');
    cols.forEach(function (c) {
      var td = document.createElement('td');
      if (c.cls) td.className = c.cls;
      td.textContent = c.fmt ? ck.fmt(r[c.key], c.fmt) : (r[c.key] == null ? '—' : String(r[c.key]));
      tr.appendChild(td);
    });
    tb.appendChild(tr);
  });
};

/* Médianes de plusieurs scénarios, une ligne par année */
ck.medians = function (rows, v, stat) {
  var by = {};
  rows.forEach(function (r) { (by[r.annee] = by[r.annee] || { annee: r.annee })[r.scenario] = r[v + '_' + stat]; });
  return Object.values(by).sort(function (a, b) { return a.annee - b.annee; });
};

dash.calc('nb_crises', {
  title: 'Nombre d\'épisodes de l\'atlas', description: 'Nombre de lignes de l\'atlas des crises.', inputs: ['crises'],
  fn: function (crises) { return crises.length; },
});
dash.calc('nb_systemiques', {
  title: 'Nombre de crises systémiques', description: 'Épisodes classés « Crise systémique ».', inputs: ['crises'],
  fn: function (crises) { return crises.filter(function (c) { return c.classification === 'Crise systémique'; }).length; },
});

/* Onglets et contrôles (hors dessins : écouteurs, hidden, aria, classes) */
ck.openTab = function (id) {
  ck.state.tab = id;
  document.querySelectorAll('[data-tab]').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.tab === id ? 'true' : 'false'); });
  document.querySelectorAll('[data-section]').forEach(function (s) { s.hidden = s.dataset.section !== id; });
  dash.setLink(id);
};
document.querySelectorAll('[data-tab]').forEach(function (b) { b.addEventListener('click', function () { ck.openTab(b.dataset.tab); }); });
var h = (location.hash || '').slice(1);
if (h && document.querySelector('[data-section="' + h + '"]')) ck.openTab(h);
[['ck-cls', 'cls', ['atlas', 'atlasBody']], ['ck-metric', 'metric', ['tech']], ['ck-fam', 'fam', ['catBody']], ['ck-var', 'v', ['s2056', 's2056fan']], ['ck-scen', 'scen', ['s2056fan']]]
  .forEach(function (c) {
    document.querySelectorAll('#' + c[0]).forEach(function (s) {
      s.addEventListener('change', function () { ck.state[c[1]] = s.value; c[2].forEach(function (d) { dash.draw(d); }); });
    });
  });
document.querySelectorAll('[data-sw]').forEach(function (s) { s.style.background = ck.col[s.dataset.sw]; });
window.addEventListener('beforeprint', function () { document.querySelectorAll('[data-section]').forEach(function (s) { s.hidden = false; }); });
window.addEventListener('afterprint', function () { ck.openTab(ck.state.tab); });
