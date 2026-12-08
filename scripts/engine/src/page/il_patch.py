"""Derive il.template.html (multi-party winner colouring) from warp.template.html. Every edit must match exactly once, so a drifting
base template fails loudly instead of silently producing a two-candidate page."""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(H, 'warp.template.html'), encoding='utf-8').read()
def sub(old, new, count=1):
    global t
    if t.count(old) != count: sys.exit('nz_patch: expected %d match(es), found %d for: %r' % (count, t.count(old), old[:90]))
    t = t.replace(old, new)
def between(a, b, new):          # replace from the start of a through the end of b (first b after a)
    global t
    i = t.find(a); j = t.find(b, i)
    if i < 0 or j < 0: sys.exit('nz_patch: markers not found: %r .. %r' % (a[:60], b[:60]))
    t = t[:i] + new + t[j + len(b):]

# --- party colour variables (filled by the builder) ---
sub('</style>', '/*PARTYCSS*/\n</style>')

# --- side panel: party key + stacked bars + margin legend ---
between('<h2>Share of {{STATE}} that {{A}} won</h2>', '<div class="keyline"><span><i id="k-b"></i>{{A}}</span><span><i id="k-r"></i>{{B}}</span></div>',
        '<h2>Who won what</h2>\n      <p class="sub">The same election, counted three ways.</p>\n      <div class="keyline" id="keyline"></div>')
between('<h2>County margin</h2>', '<span>{{A}} +60</span></div>',
        '<h2>Margin of victory</h2>\n        <div class="ramp" id="ramp"></div>\n        <div class="ticks"><span>Close</span><span></span><span>Safe seat</span></div>\n        <p class="sw-note">Each electorate takes its winner’s colour. Paler means a closer contest, shown by the winning margin in votes.</p>')
sub('<th>Residents</th><th>{{A}}</th><th>{{B}}</th><th>Margin</th>', '<th>Residents</th><th>Party</th><th>Candidate</th><th>Margin (votes)</th>')

# --- data prep ---
between('var totPop = 0, totLand = 0, tot = {', "if (c.dem) { tot.popD += c.pop; tot.landD += c.landS; tot.cD++; }",
'''var PARTIES = META.parties, NP = PARTIES.length;
  var totPop = 0, totLand = 0, tot = { cnt: PARTIES.map(function () { return 0; }), pop: PARTIES.map(function () { return 0; }), land: PARTIES.map(function () { return 0; }) };
  C.forEach(function (c) { totPop += c.pop; totLand += c.landArea; });
  var mgs = C.map(function (c) { return c.d; }).sort(function (a, b) { return a - b; }), MCAP = Math.max(1, mgs[Math.floor(.9 * (mgs.length - 1))]);   // 90th-percentile margin = full tint
  C.forEach(function (c, i) {
    c.i = i; c.pi = c.r; c.mv = c.d; c.m = Math.min(1, c.mv / MCAP); c.dem = true;
    c.popS = c.pop / totPop; c.landS = c.landArea / totLand; c.f = c.popS / c.landS;
    c.R = dz(c.real); c.H = dz(c.hex); c.H2 = dz(c.hex2); c.W = dz(c.warp); c.K = c.R.length / 2;
    tot.cnt[c.pi]++; tot.pop[c.pi] += c.pop; tot.land[c.pi] += c.landS;''')
sub('var shares = { land: tot.landD, tile: tot.cD / C.length, pop: tot.popD / totPop, votes: tot.d / (tot.d + tot.r) };\n', '')

# --- colour ---
sub("rm: h2r(cv('--r-mid')), rd: h2r(cv('--r-deep')) }; }", "rm: h2r(cv('--r-mid')), rd: h2r(cv('--r-deep')), pc: PARTIES.map(function (p, k) { return h2r(cv('--p' + k)); }) }; }\n  function pcol(c) { return mix(stops.n, stops.pc[c.pi], .42 + .58 * Math.sqrt(c.m)); }")
sub("return (PR && colorMode === 1) ? colorT(c.sw / SWCAP) : colorAt(c.m); }", "return pcol(c); }")
sub("'\"><i style=\"background:' + css(colorAt(c.m)) + '\"></i>'", "'\"><i style=\"background:' + css(pcol(c)) + '\"></i>'")
between("var st = [], k; for (k = -1;", "document.getElementById('k-r').style.background = css(stops.rm);",
'''document.getElementById('ramp').style.background = 'linear-gradient(90deg,' + css(mix(stops.n, stops.pc[0], .42)) + ',' + css(stops.pc[0]) + ')';
    document.getElementById('keyline').innerHTML = PARTIES.map(function (p, k) { return tot.cnt[k] ? '<span><i style="background:' + css(stops.pc[k]) + '"></i>' + esc(p.name) + ' <b>' + tot.cnt[k] + '</b></span>' : ''; }).join('');''')

# --- bars: stacked by party ---
between("var bl = { land:", "    uiMode();\n  }\n\n  /* ---------- county card",
'''var bl = { land: 'Land area won', tile: 'Electorates won', pop: 'People in the electorates won' };
  function drawBars() {
    var box = document.getElementById('bars'); box.textContent = '';
    ['land', 'tile', 'pop'].forEach(function (k) {
      var sh = PARTIES.map(function (p, j) { return k === 'land' ? tot.land[j] : k === 'tile' ? tot.cnt[j] / C.length : tot.pop[j] / totPop; });
      var top = sh.indexOf(Math.max.apply(null, sh)), row = document.createElement('div'); row.className = 'brow'; row.dataset.k = k;
      var l = document.createElement('div'); l.className = 'l'; l.textContent = bl[k];
      var sm = document.createElement('small'); sm.textContent = PARTIES.map(function (p, j) { return sh[j] > 0 ? p.name + ' ' + (sh[j] * 100).toFixed(sh[j] < .1 ? 1 : 0) + '%' : ''; }).filter(Boolean).join(' · ');
      l.appendChild(sm);
      var v = document.createElement('div'); v.className = 'v'; v.textContent = pct(sh[top]) + '%'; v.title = PARTIES[top].name;
      var tr = document.createElement('div'); tr.className = 'track'; tr.setAttribute('role', 'img'); tr.setAttribute('aria-label', bl[k] + ': ' + sm.textContent);
      PARTIES.forEach(function (p, j) { if (!(sh[j] > 0)) return; var s = document.createElement('i'); s.style.flex = sh[j] + ' 1 0'; s.style.background = css(stops.pc[j]); s.title = p.name + ' ' + (sh[j] * 100).toFixed(1) + '%'; tr.appendChild(s); });
      row.appendChild(l); row.appendChild(v); row.appendChild(tr); box.appendChild(row);
    });
    uiMode();
  }

  /* ---------- county card''')

# --- card ---
between("function cardHTML(c) {", "'</tbody></table></div>';\n  }",
'''function cardHTML(c) {
    var P = PARTIES[c.pi], cw = pcol(c), dk = lum(cw) < .3, col = css(cw), mx = Math.max(c.landS, c.popS), lead = P.name + ' +' + fmt(c.mv), cand = (META.cand || {})[c.name] || '';
    return '<div class="pn-bar" style="background:' + col + '"></div>' + chipsHTML(c.i) +
      '<div class="pn-hd"><div style="min-width:0"><span class="pn-n">' + esc(c.name) + '</span><span class="pn-c">' + esc(META.kindLabel) + ' · ' + fmt(c.pop) + ' people</span></div>' +
      '<div class="pn-r"><span class="pn-p" style="background:' + col + ';color:' + (dk ? '#fff' : '#0b0b0b') + '">' + esc(lead) + '</span>' +
      '<button type="button" class="pn-b pn-tgl" aria-expanded="' + full + '">' + (full ? 'Less' : 'More') + '</button>' +
      '<button type="button" class="pn-b pn-x" aria-label="Close">✕</button></div></div>' +
      '<div class="pn-key">' + barRow('Land', c.landS, mx, 'var(--ink-3)') + barRow('People', c.popS, mx, col) + '<div class="pn-rel"><b>' + fx(c).replace(' ', '</b> ') + ' by people</div></div>' +
      '<div class="pn-more"><div class="pn-st"><span>Winner <b>' + esc(cand ? cand + ' (' + P.name + ')' : P.name) + '</b></span><span>Margin <b>' + fmt(c.mv) + ' votes</b></span><span>Electoral population <b>' + fmt(c.pop) + '</b></span><span>Hexagons <b>' + c.n + '</b></span><span>Land <b>' + pct1(c.landS) + '</b></span><span>People <b>' + pct1(c.popS) + '</b></span></div></div>';
  }''')

# --- copy ---
between("var aW = tot.d > tot.r,", "dek.appendChild(document.createTextNode(p[1])); });",
'''var ord = PARTIES.map(function (p, k) { return k; }).sort(function (a, b) { return tot.cnt[b] - tot.cnt[a]; }), w1 = ord[0], w2 = ord[1], ppl = META.people || (META.state + ' residents');
  var dek = document.getElementById('dek'), parts = [
    ['b', PARTIES[w1].name + ' won ' + tot.cnt[w1] + ' of ' + C.length + ' ' + META.unitsLabel], ['t', ', covering ' + pct(tot.land[w1]) + '% of the land. '],
    ['b', PARTIES[w2].name + ' won ' + tot.cnt[w2]], ['t', (tot.land[w2] < tot.pop[w2] / totPop ? ' on ' + pct(tot.land[w2]) + '% of the land, because its municipalities are packed into cities where the people are. ' : ' on ' + pct(tot.land[w2]) + '% of the land, but its municipalities hold just ' + pct(tot.pop[w2] / totPop) + '% of the people. ') + (META.dekNote || '')]];
  parts.forEach(function (p) { if (p[0] === 'b') { var b = document.createElement('b'); b.textContent = p[1]; dek.appendChild(b); } else dek.appendChild(document.createTextNode(p[1]));''' + ' });')
between("document.getElementById('method').textContent = '", "cannot touch all of their neighbors. In Lens view", "document.getElementById('method').textContent = 'The cartogram uses hexpack: ' + fmt(D.N) + ' hexagons (one per ' + fmt(D.unit) + ' registered voters, at least one per municipality) are laid out along the voter-warped municipality shapes so that every municipality is one connected piece. Tiles are municipalities (cities, local and regional councils); villages inside a regional council are rolled up into it. ' + D.stats.kept + ' of the ' + D.stats.real + ' borders on the real map are still shared borders here (' + pct(D.stats.kept / D.stats.real) + '%). In Lens view")
sub("[c.name, fmt(c.pop), fmt(c.d), fmt(c.r), (c.dem ? META.a + ' +' : META.b + ' +') + Math.round(Math.abs(c.m) * 100), pct1(c.landS) + ' → ' + pct1(c.popS)]", "[c.name, fmt(c.pop), PARTIES[c.pi].name, (META.cand || {})[c.name] || '', fmt(c.mv), pct1(c.landS) + ' → ' + pct1(c.popS)]")

# --- layer switch between the general and Māori electorate pages ---
sub('<p class="dek" id="dek"></p>', '<p class="dek" id="dek"></p>\n    <div class="layernav" id="layernav" role="group" aria-label="Electorate layer"></div>')
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.layernav { display: flex; gap: 8px; flex-wrap: wrap; margin: 0 0 14px; }\n.layernav a { font: 500 14px/1 var(--f-body); min-height: 44px; display: inline-flex; align-items: center; padding: 0 16px; border: 1px solid var(--hair); border-radius: 999px; color: var(--ink-2); text-decoration: none; }\n.layernav a[aria-current="page"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }')
sub("showCard(null);\n  recolor();", "showCard(null);\n  recolor();")

# --- charts dropdown above the electorate table ---
sub('  <details>\n    <summary>All {{NCOUNTIES}}', """  <details id="chartsd" class="chartsd">
    <summary>Charts: density vs the vote, and who grows or shrinks</summary>
    <div class="chartbody"><section class="chart" id="cSc" aria-live="polite"></section><section class="chart" id="cRk"></section></div>
  </details>

  <details>
    <summary>All {{NCOUNTIES}}""")
sub('/*PARTYCSS*/\n.layernav', '/*PARTYCSS*/\n/*CHARTCSS*/\n.layernav')
sub("    hlI = i; syncHL();", "    hlI = i; syncHL(); if (window.__chartSel) window.__chartSel(i);")
sub("  showCard(null);\n  recolor();", "/*CHARTJS*/\n  showCard(null);\n  recolor();")
t = t.replace('/*CHARTCSS*/', open(os.path.join(H, 'nz_charts.css'), encoding='utf-8').read()).replace('/*CHARTJS*/', open(os.path.join(H, 'nz_charts.js'), encoding='utf-8').read())
sub('<p>{{SOURCE}}</p>', '<p>{{SOURCE}}</p>\n    <p class="byline">By Christian Theodore &middot; Media Intelligence Architect, Fovea</p>')
sub('<title>{{STATE}} Population Lens</title>', '<title>{{STATE}} 2026: {{OFFICE}}, land vs people</title>')

# --- IL-COPY: chart copy written for NZ, made true for Israel (exact-match, fails loudly) ---
def rep(a, b):
    global t
    if t.count(a) < 1: raise SystemExit('il_patch: expected text not found: %r' % a[:70])
    t = t.replace(a, b)
rep('which decides seats under MMP.', 'which is what decides seats under Israel\u2019s single national list.')
rep('Each electorate takes its winner\u2019s colour.', 'Each municipality takes its winner\u2019s colour.')
rep("tile: 'Electorates won', pop: 'People in the electorates won'", "tile: 'Municipalities won', pop: 'People in the municipalities won'")
rep('Tap any dot to see which electorate it is.', 'Tap any dot to see which municipality it is.')
rep('Each dot is an electorate, coloured', 'Each dot is a municipality, coloured')
rep("Denser electorates give <b>", "Denser municipalities give <b>")
rep('This compares electorates, not individual voters.', 'This compares municipalities, not individual voters.')
rep('An electorate\u2019s share of the people divided by its share of the land.', 'A municipality\u2019s share of the voters divided by its share of the land.')
rep("'General electorates are drawn with near-equal populations, so this ranking mostly reflects land area.'", "'Here the spread is wide: dense cities grow most and sparse desert councils shrink most.'")
rep('by electorate">', 'by municipality">')
rep("[[.001, '0.001\u00d7'], [.01, '0.01\u00d7'], [.1, '0.1\u00d7'], [1, '1\u00d7'], [10, '10\u00d7'], [100, '100\u00d7']]", "[[.001, '0.001\u00d7'], [.1, '0.1\u00d7'], [1, '1\u00d7'], [10, '10\u00d7'], [100, '100\u00d7']]")

# --- seats hemicycle under the headline (config 'seats') ---
sub('<div class="layernav" id="layernav" role="group" aria-label="Electorate layer"></div>', '<section class="seats" id="seats" aria-label="Seats won by party" hidden></section>')
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.seats { margin: 4px 0 20px; }\n.seats svg { display: block; width: 100%; height: auto; }\n.seats .big { font: 800 34px/1 var(--f-body); fill: var(--ink); }\n.seats .sub { font: 400 11px var(--f-mono); fill: var(--ink-3); }\n.seatblocs { display: grid; gap: 10px; margin-top: 6px; }\n.seatbloc h3 { font: 600 12px/1.3 var(--f-mono); letter-spacing: .04em; text-transform: uppercase; color: var(--ink-3); margin: 0 0 6px; }\n.seatbloc ul { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 6px; }\n.seatbloc li { display: inline-flex; align-items: center; gap: 7px; min-height: 36px; padding: 0 12px; border: 1px solid var(--hair); border-radius: 999px; font: 500 14px var(--f-body); color: var(--ink); }\n.seatdet { min-height: 3.2em; margin: 2px 0 10px; font: 400 14px/1.45 var(--f-body); color: var(--ink-2); text-align: center; }\n.seatbloc li button { all: unset; box-sizing: border-box; display: inline-flex; align-items: center; gap: 7px; min-height: 36px; padding: 0 12px; border: 1px solid var(--hair); border-radius: 999px; font: 500 14px var(--f-body); color: var(--ink); cursor: pointer; }\n.seatbloc li button[aria-pressed="true"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }\n.seatbloc li button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }\n.seatbloc li { border: 0; padding: 0; min-height: 0; }\n.seatbloc li i { width: 10px; height: 10px; border-radius: 50%; flex: none; }\n.seatbloc li b { font-weight: 700; }')
sub("  showCard(null);\n  recolor();", """/*SEATSJS*/
  showCard(null);
  recolor();""")
t = t.replace('/*SEATSJS*/', open(os.path.join(H, 'il_seats.js'), encoding='utf-8').read())

# --- colour-by layers (config 'layers'): turnout and swing ---   ILLAYERS
sub('function cfill(c) { return pcol(c); }', "function cfill(c) { return (ilMode && ilMode !== 'winner') ? ilFill(c) : pcol(c); }")
sub('<!--SWING_CTL-->', '<div class="colorby" id="colorby" role="group" aria-label="Colour the map by" hidden><button type="button" data-cm="winner" aria-pressed="true">Winner</button><button type="button" data-cm="turnout" aria-pressed="false">Turnout</button><button type="button" data-cm="swing" aria-pressed="false">Swing vs 2022</button><button type="button" data-cm="blocs" aria-pressed="false">Blocs</button></div>')
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.colorby { display: flex; gap: 8px; flex-wrap: wrap; margin: 0 0 12px; }\n.colorby button { all: unset; box-sizing: border-box; min-height: 44px; display: inline-flex; align-items: center; padding: 0 16px; border: 1px solid var(--hair); border-radius: 999px; font: 500 14px var(--f-body); color: var(--ink-2); cursor: pointer; }\n.colorby button[aria-pressed="true"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }\n.colorby button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }')
sub("<span>Margin <b>' + fmt(c.mv) + ' votes</b></span>", "<span>Margin <b>' + fmt(c.mv) + ' votes</b></span>' + ilCardExtra(c) + '")
sub("  showCard(null);\n  recolor();", "/*LAYERSJS*/\n  showCard(null);\n  recolor();")
t = t.replace('/*LAYERSJS*/', open(os.path.join(H, 'il_layers.js'), encoding='utf-8').read())
# --- English briefing above the seats graphic ---   ILBRIEF
sub('<section class="seats" id="seats"', '<section class="brief" id="brief" aria-label="Briefing"><h2>The short version</h2><ul><li><b>Who won seats.</b> Likud 27, Yashar! 21, Be\'Yahad 12, Joint List 11, Democrats 8, Ra\'am 8, Yisrael Beiteinu 7, Otzma Yehudit 7, UTJ 7, Shas 6, Religious Zionism-Zehut 6. The Netanyahu bloc has 53 of 120 seats, the Yashar-led opposition 48 and the Arab parties 19. A majority needs 61, so no bloc has one.</li><li><b>Land vs people.</b> Israel votes on one national list, so there are no districts to map. Each tile here is a municipality. The Land view uses real area. The People view gives every hexagon about 20,000 registered voters, so the crowded coast grows and the Negev shrinks.</li><li><b>What the winners look like.</b> Likud and Yashar! each top the poll in 75 of 269 municipalities, the Joint List in 49 and Ra\'am in 33. Among the five largest municipalities, Tel Aviv-Yafo and Haifa went to Yashar!, Jerusalem to UTJ, and Rishon LeZion and Petah Tikva to Likud.</li><li><b>Turnout and swing.</b> Use the Winner, Turnout, Swing and Blocs buttons under the map. National turnout was 78.0%. The Netanyahu bloc\'s share of valid votes fell from 48.4% in 2022 to 42.1%, with Otzma Yehudit counted in the bloc both years.</li><li><b>Caveats.</b> About 450,000 double-envelope votes (soldiers, diplomats, prisoners, hospital and similar ballots) have no home municipality and are excluded. West Bank settlement councils and unincorporated Negev localities are approximate tiles. Fit to the target areas is imperfect, so treat tile size as a guide, not a measurement.</li></ul></section>\n    <section class="seats" id="seats"')
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.brief { margin: 18px 0 22px; padding: 16px 18px; border: 1px solid var(--hair); border-radius: 14px; }\n.brief h2 { margin: 0 0 10px; font: 600 18px var(--f-head, var(--f-body)); }\n.brief ul { margin: 0; padding: 0; list-style: none; display: grid; gap: 12px; }\n.brief li { font: 400 15px/1.5 var(--f-body); color: var(--ink-2); }\n.brief li b { color: var(--ink); }')

# --- readability pass ---   ILREAD
sub("if (c.n >= 60) { c.lb = mk('text', { 'class': 'lab', x: c.hx.toFixed(3), y: c.hy.toFixed(3), 'font-size': LABFS }, gLab); c.lb.textContent = c.name;",
    "var ANCH = {'Tel Aviv - Yafo': 'Tel Aviv', 'Yerushalayim (Jerusalem)': 'Jerusalem', 'Haifa': 'Haifa', \"Be'er Sheva\": \"Be'er Sheva\", 'Natsrat (Nazareth)': 'Nazareth', 'Bnei Brak': 'Bnei Brak', 'Rahat': 'Rahat', 'Ashdod': 'Ashdod', 'Netanya': 'Netanya', 'Eilat': 'Eilat', 'Rishon Letsiyon': 'Rishon'};\n    if (c.n >= 60 || ANCH[c.name]) { c.lb = mk('text', { 'class': 'lab', x: c.hx.toFixed(3), y: c.hy.toFixed(3), 'font-size': LABFS }, gLab); c.lb.textContent = ANCH[c.name] || c.name;")
sub('.cp { stroke: #fff; stroke-width: 1.2px;', '.cp { stroke: #fff; stroke-width: .6px;')
sub('<li><b>What the winners look like.</b>', '<li class="more"><b>What the winners look like.</b>')
sub('<li><b>Turnout and swing.</b>', '<li class="more"><b>Turnout and swing.</b>')
sub('<li><b>Caveats.</b>', '<li class="more"><b>Caveats.</b>')
sub('</ul></section>\n    <section class="seats"', '</ul><button type="button" class="brief-more" id="briefMore" aria-expanded="false">Show more</button></section>\n    <section class="seats"')
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.brief:not(.open) li.more { display: none; }\n.brief-more { all: unset; box-sizing: border-box; margin-top: 12px; min-height: 44px; display: inline-flex; align-items: center; font: 600 14px var(--f-body); color: var(--ink); text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }\n.brief-more:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }')

# --- readability pass 2 ---   ILREAD2
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.colorby { position: sticky; top: 0; z-index: 20; background: var(--bg); padding: 8px 0; margin: 0 0 4px; }\n.zoomctl { position: absolute; top: 8px; right: 8px; display: flex; flex-direction: column; gap: 6px; z-index: 5; }\n.zoomctl[hidden] { display: none; }\n.zoomctl button { all: unset; box-sizing: border-box; width: 44px; height: 44px; display: grid; place-items: center; border: 1px solid var(--hair); border-radius: 12px; background: var(--bg); color: var(--ink); font: 600 20px var(--f-body); cursor: pointer; opacity: .92; }\n.zoomctl button:disabled { opacity: .35; cursor: default; }\n.zoomctl button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }\nsvg.map.zoomed { touch-action: none; cursor: grab; }\n.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin: 4px 0 8px; }\n.steps span { display: flex; flex-direction: column; gap: 5px; font: 500 12px/1.2 var(--f-mono); color: var(--ink-2); }\n.steps i { display: block; height: 14px; border-radius: 3px; border: 1px solid var(--hair); }\n.seatblocs { grid-template-columns: minmax(0, 1fr); }\n.seatbloc { min-width: 0; }\n.seatbloc ul { flex-wrap: nowrap !important; overflow-x: auto; scroll-snap-type: x proximity; padding-bottom: 4px; -webkit-mask-image: linear-gradient(90deg, #000 88%, transparent); mask-image: linear-gradient(90deg, #000 88%, transparent); scrollbar-width: none; }\n.seatbloc ul::-webkit-scrollbar { display: none; }\n.seatbloc li { flex: 0 0 auto; scroll-snap-align: start; }\n.seatbloc ul:hover, .seatbloc ul:focus-within { -webkit-mask-image: none; mask-image: none; }')

# --- fit the whole map in the viewport ---   ILFIT
sub('svg.map { display: block; width: 100%; height: auto;', 'svg.map { display: block; width: auto; max-width: 100%; height: auto; max-height: calc(100svh - 130px); margin: 0 auto;')

# --- blocs legend css ---   ILBLOCS
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.tri { position: relative; width: 210px; height: 178px; margin: 18px auto 14px; }\n.tri canvas { position: absolute; left: 30px; top: 8px; width: 150px; height: 130px; }\n.tri .tl { position: absolute; font: 500 11px/1.2 var(--f-mono); color: var(--ink-2); }\n.tri .nbl { top: -14px; left: 50%; transform: translateX(-50%); white-space: nowrap; }\n.tri .opl { top: 146px; left: 0; max-width: 100px; }\n.tri .arl { top: 146px; right: 0; max-width: 80px; text-align: right; }')

# --- legend above the map, under the colour-by buttons ---   ILLEGTOP
sub('/*PARTYCSS*/', '/*PARTYCSS*/\n.layinset { position: absolute; left: 0; top: 6px; width: 124px; z-index: 4; padding: 8px 8px 6px; border-radius: 10px; background: color-mix(in srgb, var(--bg) 88%, transparent); pointer-events: none; }\n.layinset[hidden], .laynote[hidden] { display: none; }\n.layinset h2 { margin: 0 0 6px; font: 600 13px var(--f-body); color: var(--ink); }\n.layinset canvas { display: block; width: 96px; height: 83px; margin: 0 0 6px; }\n.layinset .ramp { height: 12px; border-radius: 3px; }\n.layinset .ticks { display: flex; justify-content: space-between; gap: 6px; margin-top: 3px; font: 500 10px/1.2 var(--f-mono); color: var(--ink-2); }\n.layinset .steps { grid-template-columns: 1fr 1fr; gap: 6px 8px; margin: 0; }\n.layinset .steps span { font-size: 10px; }\n.layinset .steps i { height: 10px; }\n.trikey { list-style: none; margin: 0 0 6px; padding: 0; display: grid; gap: 3px; font: 500 11px/1.2 var(--f-body); color: var(--ink); }\n.trikey i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; }\n.trinat { font: 500 10px/1.3 var(--f-mono); color: var(--ink-2); }\n.laynote { margin: 4px 0 12px; }\n.laynote h2 { margin: 0 0 4px; font: 600 14px var(--f-body); }')

open(os.path.join(H, 'il.template.html'), 'w', encoding='utf-8').write(t)
print('wrote il.template.html', len(t))
