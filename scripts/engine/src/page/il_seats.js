  /* ---------- seats hemicycle: one dot per Knesset seat, grouped by bloc ---------- */
  (function () {
    var S = META.seats, host = document.getElementById('seats'); if (!S || !host) return;
    var NS = 'http://www.w3.org/2000/svg', total = S.reduce(function (a, s) { return a + s.seats; }, 0), PN = META.parties.map(function (p) { return p.name; });
    var col = function (s) { var i = PN.indexOf(s.party); return s.party && i >= 0 ? 'var(--p' + i + ')' : (s.color || 'var(--ink-3)'); };
    var R = 7, r0 = 62, r1 = 168, rows = [], sumR = 0, i, j;
    for (i = 0; i < R; i++) { rows.push(r0 + i * (r1 - r0) / (R - 1)); sumR += rows[i]; }
    var cnt = rows.map(function (r) { return Math.round(total * r / sumR); }), diff = total - cnt.reduce(function (a, b) { return a + b; }, 0); i = R - 1;
    while (diff !== 0) { cnt[i] += diff > 0 ? 1 : -1; diff += diff > 0 ? -1 : 1; i = (i + R - 1) % R; }
    var pts = [];
    rows.forEach(function (r, k) { for (j = 0; j < cnt[k]; j++) pts.push({ a: Math.PI - j * Math.PI / (cnt[k] - 1), r: r }); });
    pts.sort(function (p, q) { return (q.a - p.a) || (p.r - q.r); });
    var cx = 180, cy = 178, svg = document.createElementNS(NS, 'svg'); svg.setAttribute('viewBox', '0 0 360 212'); svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', 'Knesset seats: ' + S.map(function (s) { return s.name + ' ' + s.seats; }).join(', '));
    var k = 0, dots = [], chips = [], cur = null;
    S.forEach(function (s) { for (j = 0; j < s.seats; j++, k++) { var p = pts[k], c = document.createElementNS(NS, 'circle'); c.setAttribute('cx', (cx + p.r * Math.cos(p.a)).toFixed(1)); c.setAttribute('cy', (cy - p.r * Math.sin(p.a)).toFixed(1)); c.setAttribute('r', 5.3); c.setAttribute('fill', col(s)); c.setAttribute('data-p', s.name); c.style.cursor = 'pointer'; c.setAttribute('stroke', 'transparent'); c.setAttribute('stroke-width', 3); dots.push(c); var t = document.createElementNS(NS, 'title'); t.textContent = s.name + ' (' + s.seats + ' seats)'; c.appendChild(t); svg.appendChild(c); } });
    var big = document.createElementNS(NS, 'text'); big.setAttribute('x', cx); big.setAttribute('y', cy - 14); big.setAttribute('text-anchor', 'middle'); big.setAttribute('class', 'big'); big.textContent = total; svg.appendChild(big);
    var sb = document.createElementNS(NS, 'text'); sb.setAttribute('x', cx); sb.setAttribute('y', cy + 26); sb.setAttribute('text-anchor', 'middle'); sb.setAttribute('class', 'sub'); sb.textContent = '61 needed for a majority'; svg.appendChild(sb);
    host.appendChild(svg);
    var det = document.createElement('p'); det.className = 'seatdet'; det.setAttribute('aria-live', 'polite'); host.appendChild(det);
    var blocs = [], idx = {}; S.forEach(function (s) { if (!(s.bloc in idx)) { idx[s.bloc] = blocs.length; blocs.push({ name: s.bloc, items: [], n: 0 }); } var b = blocs[idx[s.bloc]]; b.items.push(s); b.n += s.seats; });
    var wrap = document.createElement('div'); wrap.className = 'seatblocs';
    blocs.forEach(function (b) { var d = document.createElement('div'); d.className = 'seatbloc'; var h = document.createElement('h3'); h.textContent = b.name + ' · ' + b.n; d.appendChild(h); var ul = document.createElement('ul');
      b.items.slice().sort(function (x, y) { return y.seats - x.seats; }).forEach(function (s) { var li = document.createElement('li'), btn = document.createElement('button'), dot = document.createElement('i'); btn.type = 'button'; btn.setAttribute('data-p', s.name); btn.setAttribute('aria-pressed', 'false'); chips.push(btn); dot.style.background = col(s); var bn = document.createElement('b'); bn.textContent = s.seats; btn.appendChild(dot); btn.appendChild(document.createTextNode(s.name + ' ')); btn.appendChild(bn); li.appendChild(btn); ul.appendChild(li); });
      d.appendChild(ul); wrap.appendChild(d); });
    host.appendChild(wrap); host.hidden = false;
    var fmtN = function (n) { return n.toLocaleString('en-US'); };
    function select(name) {
      cur = (cur === name) ? null : name;
      dots.forEach(function (d) { d.style.opacity = !cur || d.getAttribute('data-p') === cur ? 1 : .16; });
      chips.forEach(function (b) { var on = b.getAttribute('data-p') === cur; b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      if (!cur) { det.innerHTML = 'Tap a party to highlight its seats.'; return; }
      var s = S.filter(function (x) { return x.name === cur; })[0], pi = PN.indexOf(s.party), won = pi >= 0 ? tot.cnt[pi] : 0;
      det.innerHTML = '<b>' + s.name + '</b> · ' + s.seats + ' seat' + (s.seats === 1 ? '' : 's') + ' · ' + (s.votes ? fmtN(s.votes) + ' votes (' + s.pct.toFixed(2) + '%)' : '') + ' · won the most votes in <b>' + won + '</b> of ' + C.length + ' municipalities';
      if (s.pick) { var bs = document.querySelectorAll('#cSc button'); for (var q = 0; q < bs.length; q++) if (bs[q].textContent.replace(/\s+/g, ' ').trim().indexOf(s.pick) === 0 || bs[q].textContent.indexOf(s.pick) >= 0) { if (bs[q].getAttribute('aria-pressed') !== 'true') bs[q].click(); break; } }
    }
    dots.concat(chips).forEach(function (el) { el.addEventListener('click', function () { select(el.getAttribute('data-p')); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && cur) select(cur); });
    select(null); cur = null; det.innerHTML = 'Tap a party to highlight its seats.';
  })();
