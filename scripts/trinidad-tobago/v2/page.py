"""Turn the two engine builds into trinidad-tobago/index.html (registered electors) and ballots.html. Every replacement must match."""
import json,re,sys,html,subprocess
U=json.load(open('data/tt.json'));LOG=json.load(open('data/corrections.json'))
R25='https://ebctt.com/wp-content/uploads/Parliamentary_Elections_Report_2025_20260713_secured.pdf'
R20='https://ebctt.com/wp-content/uploads/Report-of-the-Elections-Boundaries-Commission-on-the-Parliamentary-Elections-held-on-Monday-10th-August-2020.pdf'
EL=1153875;BA=622287;VA=620262
byname={u['name']:u for u in U.values()}
sgn=lambda v:'no comparison' if v is None else '%.1f pts to %s'%(abs(v),'UNC' if v>0 else 'PNM')
flips=[u for u in U.values() if u['win']!=u['w20']]
def hexes(layer): return {c['name']:c for c in json.load(open(layer+'/.cache/counties.json'))}
NOSW=', '.join(u['name'] for u in U.values() if u['sw'] is None and u['island']!='Tobago')
def build(layer):
    G=layer=='electors'
    t=open(layer+'/index.html',encoding='utf-8').read()
    unit=json.load(open(layer+'/config.json'))['hex']['unit']
    noun='registered electors' if G else 'ballots cast';short='Electors' if G else 'Ballots'
    def sub(a,b,n=None):
        nonlocal t
        c=t.count(a)
        if c==0 or (n and c!=n): sys.exit('%s: %d match(es) for %r'%(layer,c,a[:90]))
        t=t.replace(a,b)
    def cut(a,b,new):
        nonlocal t
        i=t.index(a);j=t.index(b,i)+len(b);t=t[:i]+new+t[j:]
    # briefing
    stats=''.join('<div class="stat"><b>%s</b><span>%s</span></div>'%x for x in(('26','of 41 seats for the UNC (19 in 2020)'),('54.0%','of valid votes for the UNC'),('53.9%','turnout: ballots cast ÷ electors')))
    tb='<table><tr><th>Party</th><th>Votes</th><th>%</th><th>Seats</th><th>2020</th></tr>'+''.join('<tr><td><i style="background:%s"></i>%s</td><td>%s</td><td>%.1f</td><td>%d</td><td>%s</td></tr>'%(c,p,format(v,','),100*v/VA,s,o) for p,c,v,s,o in(('UNC','var(--p0)',335201,26,'19'),('PNM','var(--p1)',224446,13,'22'),('TPP','var(--p2)',13857,2,'–'),('Other','var(--ink-3)',VA-335201-224446-13857,0,'0')))+'</table>'
    close=sorted(U.values(),key=lambda u:u['margin'])[:3]
    why=('<p>%d of the 41 seats changed hands. The closest were %s.</p>'%(len(flips),', '.join('%s (%s by %d)'%(html.escape(u['name']),u['win'],u['margin']) for u in close))+
         ('<p>Constituencies hold similar numbers of electors but very different amounts of land, so the land map overstates the large rural seats. Switch to Electors to give every elector equal space.</p>' if G else
          '<p>Turnout ran from 35.2% to 65.4%. This view gives every ballot equal space, so low-turnout constituencies shrink compared with the electors view.</p>'))
    intro=('<template id="intro-tpl"><style>:host{display:block;font:400 16px/1.55 var(--f-body);color:var(--ink)}h1{font:800 clamp(28px,7vw,42px)/1.05 var(--f-body);letter-spacing:-.02em;margin:0 0 10px}h2{font:800 22px/1.2 var(--f-body);margin:26px 0 8px}p{max-width:64ch;color:var(--ink-2)}'
      '.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:16px 0}.stat{border:1px solid var(--hair);border-radius:12px;padding:12px 10px;background:var(--raised)}.stat b{display:block;font:800 clamp(24px,7vw,40px)/1 var(--f-body)}.stat span{display:block;font:500 12px/1.3 var(--f-mono);color:var(--ink-3);margin-top:6px}'
      'table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:7px 4px;border-bottom:1px solid var(--hair)}th:first-child,td:first-child{text-align:left}td i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:7px}a{color:var(--ink);display:inline-flex;align-items:center;min-height:44px}.by,.note{font-size:13px;color:var(--ink-3)}</style>'
      '<h1>Trinidad and Tobago votes: April 2025</h1><p>The United National Congress won 26 seats on 28 April 2025. The map shows what that looks like by land, by electors and by ballots.</p><p class="by">By Christian Theodore · Media Intelligence Architect, Fovea</p><a href="#map" id="skip">Skip to the map ↓</a>'
      f'<div class="stats">{stats}</div>{tb}<h2>What changed</h2>{why}<p class="note">Source: <a href="{R25}">Elections and Boundaries Commission report, 2025</a></p></template>')
    cut('<template id="intro-tpl">','</template>',intro)
    cut('  /* candidate rail, party filter */','\n})();\n\n})();','\n})();')
    sw='(function(){document.getElementById("layernav").innerHTML=%s.map(function(a){return \'<a href="\'+a[0]+\'"\'+(a[2]?\' aria-current="page"\':"")+\'>\'+a[1]+"</a>"}).join("")})();'%json.dumps([['index.html?map','By registered electors',G],['ballots.html?map','By ballots cast',not G]])
    i=t.index("(function () { var g = META.layer === 'general';");j=t.index('})();',i)+5;t=t[:i]+sw+t[j:]
    sub('aria-label="Electorate layer"','aria-label="What the hexagons count"')
    sub('<div class="wrap">\n  <header>','<div class="wrap">\n  <header>\n    <nav class="pgnav"><a class="back" href="../">&larr; All elections</a></nav>')
    # colour-by, swing, card
    H=hexes(layer)
    X={u['name']:dict(to=round(100*u['ballots']/u['el'],2),rt=round((u['ballots']/BA)/(u['el']/EL),3),sw=None if u['sw'] is None else round(u['sw'],2),fl=u['win']!=u['w20'],w20=u['w20']) for u in U.values()}
    for u in U.values():
        def row(col,fg,name,party,v,d,inc,win=False,mute=False):
            ch='\u2014' if d is None else '<span class="%s">%s%s</span>'%('up' if d>0 else 'dn' if d<0 else '','+' if d>0 else '\u2212' if d<0 else '',format(abs(d),','))
            pill='<span class="pn-p" style="background:%s;color:%s">%s</span>'%(col,fg,party) if party else ''
            return '<tr%s><td><span class="nm"><i style="background:%s"></i><span%s>%s%s</span></span></td><td>%s</td><td class="num">%s</td><td class="num">%.1f%%</td><td class="num">%s</td></tr>'%(' class="win"' if win else '',col,' class="mute"' if mute else '',html.escape(name),' <small>INC</small>' if inc else '',pill,format(v,','),100*v/u['valid'],ch)
        PC={'UNC':('#e3b13a','#14243b'),'PNM':('#b3404a','#fff'),'TPP':('#1f7a6f','#fff'),'PF':('#7b2bd0','#fff')}
        rs=[row(*PC.get(c[1],('#5f6b78','#fff')),c[0],c[1],c[2],c[3],c[4],i==0) for i,c in enumerate(u['cand'][:4])]
        rest=u['cand'][4:]
        if rest: rs.append(row('#9aa5b1','#fff','%d other%s'%(len(rest),'s' if len(rest)>1 else ''),'',sum(c[2] for c in rest),None,False,mute=True))
        X[u['name']]['tb']='<table class="pn-t cand"><thead><tr><th>Candidate</th><th>Party</th><th class="num">Votes</th><th class="num">Share</th><th class="num">vs 2020</th></tr></thead><tbody>'+''.join(rs)+'</tbody></table><p class="candnote">INC: won this area\u2019s seat in 2020. vs 2020: change in the party\u2019s votes; \u2014 where it did not stand. Boundaries changed in 2024.</p>'
        X[u['name']]['rj']=u['rej']
    opts=[('win','Winner'),('sw','Swing since 2020'),('fl','Seats that changed hands'),('0','UNC share'),('1','PNM share'),('2','TPP share'),('to','Turnout'),('rt','Relative turnout')]
    sub('<p class="hint" id="hint">','<div class="cby"><label for="cby">Colour by</label><select id="cby">%s</select><span id="cbk" aria-live="polite"></span></div>\n  <p class="hint" id="hint">'%''.join('<option value="%s">%s</option>'%o for o in opts),1)
    sub('function pcol(c) { return mix(stops.n, stops.pc[c.pi], .42 + .58 * Math.sqrt(c.m)); }',
     '''var CB = "win", X = %s, PKS = ["UNC","PNM","TPP"];
  function cbv(c, k) { return k === "to" || k === "rt" ? X[c.name][k] : 100 * META.votes[c.name].p[PKS[+k]] / META.votes[c.name].tv; }
  function pcol(c) {
    var x = X[c.name];
    if (CB === "win") return mix(stops.n, stops.pc[c.pi], .42 + .58 * Math.sqrt(c.m));
    if (CB === "fl") return mix(stops.n, stops.pc[c.pi], x.fl ? 1 : .14);
    if (CB === "sw") return x.sw == null ? mix(stops.n, [128,128,128], .65) : mix(stops.n, stops.pc[x.sw > 0 ? 0 : 1], .08 + .92 * Math.min(1, Math.abs(x.sw) / 25));
    var v = C.map(function (d) { return cbv(d, CB); }), lo = Math.min.apply(null, v), hi = Math.max.apply(null, v);
    return mix(stops.n, CB === "to" || CB === "rt" ? [50, 80, 180] : stops.pc[+CB], .08 + .92 * (cbv(c, CB) - lo) / (hi - lo));
  }
  function cbkey() {
    if (CB === "win") return "";
    if (CB === "fl") return Object.keys(X).filter(function (n) { return X[n].fl; }).length + " seats in full colour (new winner); the rest faded";
    if (CB === "sw") return "Two-party swing: UNC colour = toward UNC, full at 25 pts. Grey: no UNC candidate in 2025 (5 seats) or in Tobago";
    var v = C.map(function (d) { return cbv(d, CB); }), f = function (n) { return CB === "rt" ? n.toFixed(2) + "×" : n.toFixed(1) + "%%"; };
    return (CB === "rt" ? "share of ballots ÷ share of electors, " : "") + "pale to strong: " + f(Math.min.apply(null, v)) + " → " + f(Math.max.apply(null, v));
  }
  function extra(c) { var x = X[c.name]; return "<span>Turnout <b>" + x.to.toFixed(1) + "%%</b></span><span>Swing since 2020 <b>" + (x.sw == null ? "no comparison" : Math.abs(x.sw).toFixed(1) + " pts to " + (x.sw > 0 ? "UNC" : "PNM")) + "</b></span><span>2020 winner <b>" + x.w20 + "</b></span><span>Rejected ballots <b>" + x.rj + "</b></span>"; }'''%json.dumps(X,ensure_ascii=False))
    sub('  showCard(null);\n  recolor();','  document.getElementById("cby").addEventListener("change", function () { CB = this.value; document.getElementById("cbk").textContent = cbkey(); recolor(); });\n  showCard(null);\n  recolor();')
    sub("<span>Electoral population <b>","' + extra(c) + '<span>%s <b>"%('Registered electors' if G else 'Ballots cast'))
    sub("pct1(c.popS) + '</b></span></div></div>';","pct1(c.popS) + '</b></span></div>' + X[c.name].tb + '</div>';",1)
    # map labels
    live=open('data/previous-page.html',encoding='utf-8').read()
    geo=json.JSONDecoder().raw_decode(live[live.index('{',live.index('const GEO=')):])[0]
    SX={u['name']:geo['short'][k] for k,u in U.items()}
    sub('<div class="cby"><label for="cby">','<div class="cby"><button type="button" id="labBtn" aria-pressed="true">Map labels</button><label for="cby">',1)
    js="""  (function () {
    var S = %s, $ = function (i) { return document.getElementById(i); };
    /* map labels: short codes; where they would collide, the larger shape keeps its label */
    var gN = mk('g', { 'class': 'seatlabs' }, svg), on = true, due = 0;
    var T3 = C.map(function (c) { var t = mk('text', { 'class': 'slab' }, gN); t.textContent = S[c.name]; return t; });
    function centre(c) {
      var n = (c.p.getAttribute('d') || '').split('Z')[0].match(/-?\\d+(\\.\\d+)?/g), a = 0, x = 0, y = 0;
      for (var k = 0, N = n ? n.length : 0; k < N; k += 2) { var x0 = +n[k], y0 = +n[k + 1], x1 = +n[(k + 2) %% N], y1 = +n[(k + 3) %% N], f = x0 * y1 - x1 * y0; a += f; x += (x0 + x1) * f; y += (y0 + y1) * f; }
      var b = c.p.getBBox(); return a ? [x / (3 * a), y / (3 * a), b.width * b.height] : [b.x + b.width / 2, b.y + b.height / 2, b.width * b.height];
    }
    function place() {
      due = 0; gN.style.display = on ? '' : 'none'; if (!on) return;
      var m = svg.getScreenCTM(); if (!m || !m.a) return; var fs = 9 / m.a, used = [];
      svg.appendChild(gN);
      C.map(function (c) { return [c, centre(c)]; }).sort(function (u, v) { return (v[0].i === selected) - (u[0].i === selected) || v[1][2] - u[1][2]; }).forEach(function (u) {
        var c = u[0], p = u[1], t = T3[c.i]; t.style.display = ''; t.setAttribute('x', p[0].toFixed(3)); t.setAttribute('y', p[1].toFixed(3)); t.setAttribute('font-size', fs.toFixed(4)); t.setAttribute('stroke-width', (fs * .28).toFixed(4));
        var w = t.getComputedTextLength() + fs * .1, h = fs * 1.1, r = [p[0] - w / 2, p[1] - h / 2, p[0] + w / 2, p[1] + h / 2];
        var hit = used.some(function (o) { return r[0] < o[2] && r[2] > o[0] && r[1] < o[3] && r[3] > o[1]; });
        t.style.display = hit ? 'none' : ''; if (hit) return; used.push(r);
      });
    }
    function soon() { if (!due) due = requestAnimationFrame(place); }
    new MutationObserver(function (L) { if (L.some(function (x) { return !gN.contains(x.target); })) soon(); }).observe(svg, { subtree: true, attributes: true, attributeFilter: ['d', 'viewBox'] });
    addEventListener('resize', soon);
    $('labBtn').addEventListener('click', function () { on = !on; this.setAttribute('aria-pressed', on); soon(); });
    soon();
  })();
""" % json.dumps(SX,ensure_ascii=False)
    sub('  showCard(null);\n  recolor();',js+'  showCard(null);\n  recolor();',1)
    labcss='<style>#labBtn{order:1;min-height:44px;border:1px solid var(--hair);border-radius:999px;background:var(--bg);color:var(--ink);font:500 14px var(--f-body);cursor:pointer;padding:0 14px}#labBtn[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}.slab{font-family:var(--f-body);font-weight:700;text-anchor:middle;dominant-baseline:central;pointer-events:none;fill:#0b0b0b;stroke:rgba(255,255,255,.88);paint-order:stroke;stroke-linejoin:round}</style>'
    sub('<div class="cby">',labcss+'<div class="cby">',1)
    # table + checks
    rows=''.join('<tr><th>%s</th><td>%s</td><td>%s</td><td>%.1f%%</td><td>%.2f×</td><td>%s</td><td>%s → %s</td><td>%d</td></tr>'%(html.escape(u['name'])+(' <small>(2020: %s)</small>'%u['old'] if u['old'] else ''),format(u['el'],','),format(u['ballots'],','),100*u['ballots']/u['el'],(u['ballots']/BA)/(u['el']/EL),sgn(u['sw']),u['w20'],u['win'],max(1,round(u['el' if G else 'ballots']/unit))) for u in sorted(U.values(),key=lambda u:u['name']))
    tab='<details class="cf"><summary>Turnout and swing, all 41 constituencies</summary><div class="cfb"><div class="scr" tabindex="0"><table><thead><tr><th>Constituency</th><th>Electors</th><th>Ballots</th><th>Turnout</th><th>Relative turnout</th><th>Swing since 2020</th><th>Winner 2020 → 2025</th><th>Hexagons</th></tr></thead><tbody>'+rows+'</tbody></table></div></div></details>'
    checks=['Candidate votes add to the valid votes in each of the 41 constituencies.','Totals match the Commission: 1,153,875 electors, 620,262 valid votes, 2,025 rejected and 622,287 ballots cast.','Party totals match: UNC 335,201, PNM 224,446, TPP 13,857; seats 26, 13 and 2.','2020 figures add to 656,892 valid and 1,785 rejected ballots.','The map has exactly 218 hexagons.']
    log=('<details class="cf"><summary>Sources and checks</summary><div class="cfb"><ul>'+''.join('<li>%s</li>'%c for c in checks)+'</ul>'
      f'<p>Results: Elections and Boundaries Commission reports for <a href="{R25}">2025</a> and <a href="{R20}">2020</a> (the 2020 report is a scan; its district summary, Appendix VII, was transcribed).</p>'
      '<p>Swing is half the change in the UNC minus PNM gap, as shares of valid votes. It compares constituencies by area name across a 2024 boundary review, so it is indicative where lines moved. Seven seats have none: the UNC had no candidate in '+NOSW+' in 2025, or in Tobago in either election.</p>'
      '<p>Other covers all remaining parties and independents. Boundaries are the outlines used on the earlier version of this page, simplified; very small islets are left out.</p>'
      f'<p><b>{len(LOG)} figures corrected</b> from the earlier version. That version also coloured swing by the change in the winner’s own share, which showed some seats that moved toward the UNC as moving to the PNM.</p><ul>'+''.join('<li>%s</li>'%html.escape(l) for l in LOG)+'</ul></div></details>')
    css='<style>.pn-t.cand{font-variant-numeric:tabular-nums}.pn-t.cand th,.pn-t.cand td{padding-left:3px;padding-right:3px}.pn-t.cand .nm{display:flex;gap:7px;align-items:baseline}.pn-t.cand .nm>span{min-width:0;overflow-wrap:anywhere}.pn-t.cand th{letter-spacing:.02em}.pn-t.cand th,.pn-t.cand td:first-child{white-space:normal}.pn-t.cand .nm i{width:9px;height:9px;border-radius:50%;flex:none}.pn-t.cand small{font:600 10px var(--f-mono);color:var(--ink-3)}.pn-t.cand .pn-p{padding:1px 7px;font-size:11px}.pn-t.cand .mute{color:var(--ink-3)}.pn-t.cand .up{color:#2f7d45}.pn-t.cand .dn{color:#b3362f}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .pn-t.cand .up{color:#6fce8b}:root:not([data-theme="light"]) .pn-t.cand .dn{color:#ff8f86}}:root[data-theme="dark"] .pn-t.cand .up{color:#6fce8b}:root[data-theme="dark"] .pn-t.cand .dn{color:#ff8f86}.candnote{margin:-6px var(--gr) 14px var(--gl);font:500 11px/1.45 var(--f-mono);color:var(--ink-3)}.cby{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;margin:0 0 10px;font:500 14px var(--f-body)}.cby select{min-height:44px;font:inherit;border:1px solid var(--hair);border-radius:999px;background:var(--bg);color:var(--ink);padding:0 12px;max-width:100%}.cby span{font:500 12px var(--f-mono);color:var(--ink-3)}.cfb{padding:6px 0 14px;min-width:0}.pn-hd{flex-wrap:wrap}.pn-hd>div:first-child{flex:1 1 100%}.pn-r{margin-left:0}.layernav{margin-top:12px}.cfb a{display:inline-block;padding:12px 2px;color:var(--ink)}.scr{overflow:auto;max-height:70vh;max-width:100%}.scr table{border-collapse:collapse;font-size:13px;white-space:nowrap}.scr td,.scr th{padding:7px 8px;border-bottom:1px solid var(--hair);text-align:right}.scr th:first-child{text-align:left;position:sticky;left:0;background:var(--bg);white-space:normal;min-width:130px}.scr thead th{position:sticky;top:0;background:var(--bg);z-index:1}.scr thead th:first-child{z-index:2}</style>'
    sub('  <div class="foot">',css+tab+'\n'+log+'\n  <div class="foot">',1)
    sub('<p>SOURCE_PLACEHOLDER</p>','')
    # wording
    sub('<h1>Trinidad and Tobago, by land and by people</h1>','<h1>Trinidad and Tobago, by land and by %s</h1>'%short.lower())
    sub('>People</button>','>%s</button>'%short)
    sub('People rebuilds','%s rebuilds'%short)
    if "People rebuilds" in t: sys.exit('People left')
    sub('<span>Close</span><span></span><span>Safe seat</span>','<span>Close</span><span></span><span>Wide</span>')
    sub('Each electorate takes its winner’s colour.','Each constituency takes its winner’s colour.')
    sub("'Electorates won'","'Constituencies won'");sub("'People in the electorates won'","'%s in constituencies won'"%('Electors' if G else 'Ballots cast'))
    sub("fmt(c.pop) + ' people</span></div>'","fmt(c.pop) + ' %s</span></div>'"%noun)
    sub("barRow('People', c.popS","barRow('%s', c.popS"%short);sub("' by people</div></div>'","' by %s</div></div>'"%short.lower())
    sub("'</b> of the people</span>","'</b> of the %s</span>"%short.lower())
    sub(', because its seats are packed into cities where the people are. ',", holding ' + pct(tot.pop[w2] / totPop) + '%% of %s. "%noun)
    sub(", but its seats hold just ' + pct(tot.pop[w2] / totPop) + '% of the people. ",", but those constituencies hold just ' + pct(tot.pop[w2] / totPop) + '%% of %s. "%noun)
    sub('people per km²','%s per km²'%noun);sub('People per km² · log scale','%s per km² · log scale'%short)
    sub("var note = small ? 'Seven seats are too few for a trend line, so none is drawn. Tap any dot to see which electorate it is.'","var note = small ? ''")
    sub("'Denser electorates give <b>'","'Denser constituencies give <b>'");sub("' of the party vote') +","' of the vote') +")
    sub('weighted by party votes; the line shows the fit). This compares electorates, not individual voters.','weighted by votes; the line shows the fit). This compares constituencies, not individual voters.')
    sub("Each dot is an electorate, coloured by who won it. Pick a party for the vertical axis: its share of the party vote, which decides seats under MMP.","Each dot is a constituency, coloured by who won it. Pick a party for the vertical axis: its share of the valid votes.")
    sub('share of the party vote, by electorate">','share of the vote, by constituency">');sub("' % of party vote</text></svg>'","' % of vote</text></svg>'")
    term='Relative elector density: a constituency’s share of electors divided by its share of the land. ' if G else 'A constituency’s share of ballots cast divided by its share of the land. '
    sub("An electorate’s share of the people divided by its share of the land. Bars right of the line gain size when resized to its people; bars left shrink. ",term+'Bars right of the line grow when resized to %s; bars left shrink. '%short.lower())
    sub("'General electorates are drawn with near-equal populations, so this ranking mostly reflects land area.'","'Constituencies have broadly similar numbers of electors, so this ranking mostly reflects land area.'")
    sub("' when resized to its people\"","' when resized to its %s\""%short.lower())
    sub('Land → people','Land → %s'%short.lower())
    sub('The pale shape is the real state.','The pale shape is the real country.')
    sub("<span>People <b>","<span>%s <b>"%short)
    sub('Lens warps the map by population;','Lens warps the map by %s;'%short.lower())
    sub('Choose People to redraw','Choose %s to redraw'%short)
    sub('big on the map and small in people','big on the map and small in %s'%short.lower())
    i=t.index("document.getElementById('method').textContent = ");j=t.index('\n',i)
    t=t[:i]+"document.getElementById('method').textContent = fmt(D.N) + ' hexagons, one per ' + fmt(D.unit) + ' %s, rounded for each constituency. Every constituency is one connected piece, and Tobago is drawn as a separate island. ' + D.stats.kept + ' of the ' + D.stats.real + ' real shared borders are still shared. Lens stretches the map by %s without overlaps.';"%(noun,noun)+t[j:]
    t=re.sub(r'<title>.*?</title>','<title>Trinidad and Tobago 2025: %s</title>'%('by electors' if G else 'by ballots cast'),t,count=1)
    fn='../../../trinidad-tobago/'+('index.html' if G else 'ballots.html')
    open(fn,'w',encoding='utf-8').write(t)
    subprocess.run([sys.executable,'../../og_inject.py',fn,'trinidad-tobago'],check=True);print(fn,len(t))
for l in('electors','ballots'):
    assert sum(max(1,round(U[k]['el' if l=='electors' else 'ballots']/json.load(open(l+'/config.json'))['hex']['unit'])) for k in U)==218
    assert json.load(open(l+'/warp-layout.json')) is not None
    build(l)
