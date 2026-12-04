"""Turn the two engine builds into four Bulgaria pages (April / runoff x English / Bulgarian). Every replacement must match, or the build fails."""
import json,re,sys,html
geo=json.load(open('data/geometry.geojson'))['features']
NAMES={f['properties']['name']:f['properties']['bg'] for f in geo}
old={m['id']:m for m in json.load(open('../D.json'))['mirs']};run=json.load(open('data/runoff.json'))
OSW='https://www.osw.waw.pl/en/publikacje/analyses/2026-11-02/bulgarias-presidential-election-ruling-camp-consolidates-power'
FILES={('general','en'):'index.html',('runoff','en'):'runoff.html',('general','bg'):'bg.html',('runoff','bg'):'runoff-bg.html'}
def navfix(t,lang):
    """Tabs land on the map (?map); the language link sits in the top bar, not among the election tabs. Clear leftover English on Bulgarian pages."""
    def sub(a,b):
        nonlocal t
        if a not in t: sys.exit('navfix %s: no match for %r'%(lang,a[:90]))
        t=t.replace(a,b)
    m=re.search(r'getElementById\("layernav"\)\.innerHTML=(\[\[.*?\]\])\.map',t)
    tabs=json.loads(m.group(1));other=tabs.pop()
    for x in tabs: x[0]+='?map'
    t=t[:m.start(1)]+json.dumps(tabs,ensure_ascii=False)+t[m.end(1):]
    code='bg' if lang=='en' else 'en'
    sub('&larr; %s</a>'%('All elections' if lang=='en' else 'Всички избори'),'&larr; %s</a><a class="lang" href="%s" lang="%s" hreflang="%s">%s</a>'%('All elections' if lang=='en' else 'Всички избори',other[0],code,code,other[1]))
    sub('</head>' if '</head>' in t else '<div class="wrap">','<style>.pgnav{display:flex;justify-content:space-between;align-items:center;gap:12px}.pgnav .lang{display:inline-flex;align-items:center;min-height:44px;padding:0 4px;font:500 14px var(--f-body);color:var(--ink);text-underline-offset:3px}</style>'+('</head>' if '</head>' in t else '<div class="wrap">'))
    if lang=='bg':
        for a,b in [('"s": "PB"','"s": "ПБ"'),('"s": "GERB"','"s": "ГЕРБ"'),
            ('By Christian Theodore &middot;','Кристиан Теодор &middot;'),('>OSW, 2 Nov 2026</a>','>OSW, 2.11.2026</a>'),
            ('aria-label="Close"','aria-label="Затвори"'),('aria-label="District details"','aria-label="Данни за района"'),('aria-label="Elections"','aria-label="Избори"'),
            ('aria-label="Electorate layer"','aria-label="Избор"'),('aria-label="Lens mode"','aria-label="Режим на лещата"'),('aria-label="Map view"','aria-label="Изглед на картата"'),
            ('aria-label="Open districts"','aria-label="Отворени райони"'),('aria-label="Party on the vertical axis"','aria-label="Партия по вертикалата"'),
            ('aria-label="Scatter of people per square kilometre against \' + esc(sel) + \' share of the vote, by district"','aria-label="Избиратели на km² спрямо дела на \' + esc(sel) + \', по райони"')]:
            if a in t: t=t.replace(a,b)
        t=re.sub(r'aria-label="Bulgaria district map of the 2026 [^"]*"','aria-label="Карта на районите в България. „Избиратели“ преоразмерява всеки район по избиратели. Следва таблица на всички райони."',t)
    return t
def build(layer,lang):
    t=open(layer+'/index.html',encoding='utf-8').read()
    T=lambda en,bg:en if lang=='en' else bg
    def sub(a,b,n=None):
        nonlocal t
        c=t.count(a)
        if c==0 or (n and c!=n): sys.exit('%s/%s: %d match(es) for %r'%(layer,lang,c,a[:90]))
        t=t.replace(a,b)
    def cut(a,b,new):
        nonlocal t
        i=t.index(a);j=t.index(b,i)+len(b);t=t[:i]+new+t[j:]
    G=layer=='general'
    # ---------- briefing ----------
    def stats(l): return '<div class="stats">'+''.join('<div class="stat"><b>%s</b><span>%s</span></div>'%x for x in l)+'</div>'
    if G:
        title=T('Bulgaria votes: April 2026','България гласува: април 2026')
        lede=T('Progressive Bulgaria won an outright majority on 19 April. The map shows how much of the country that is, by land and by voters.','Прогресивна България спечели пълно мнозинство на 19 април. Картата показва какво означава това като територия и като избиратели.')
        st=stats([('131',T('of 240 seats for Progressive Bulgaria','от 240 мандата за Прогресивна България')),('44.6%',T('of valid party votes','от действителните гласове за листи')),('51.1%',T('turnout','избирателна активност'))])
        rows=[('Progressive Bulgaria','Прогресивна България',1444920,131),('GERB–SDS','ГЕРБ-СДС',433755,39),('PP–DB','ПП-ДБ',408846,37),('DPS','ДПС',230693,21),('Vazrazhdane','Възраждане',137940,12)]
        tb='<table><tr><th>%s</th><th>%s</th><th>%%</th><th>%s</th></tr>'%(T('Party','Партия'),T('Votes','Гласове'),T('Seats','Мандати'))+''.join('<tr><td><i style="background:var(--p%d)"></i>%s</td><td>%s</td><td>%.1f</td><td>%d</td></tr>'%(k,T(a,b),format(v,','),v/3240156*100,s) for k,(a,b,v,s) in enumerate(rows))+'</table>'
        why=T('<p>Progressive Bulgaria is the party of Rumen Radev, who resigned the presidency in January 2026 to enter party politics and is now prime minister. It led in 30 of the 31 districts at home. The exception is Kardzhali, which DPS carried.</p>','<p>Прогресивна България е партията на Румен Радев, който напусна президентския пост през януари 2026 г., за да влезе в партийната политика, и сега е министър-председател. Тя е първа в 30 от 31-те района в страната. Изключението е Кърджали, спечелен от ДПС.</p>')
    else:
        title=T('Bulgaria picks a president','България избира президент')
        lede=T('Iliana Yotova won the 1 November runoff. Andrey Gurov carried Sofia’s south and centre, Kardzhali and the vote abroad.','Илияна Йотова спечели балотажа на 1 ноември. Андрей Гюров взе южната и централната част на София, Кърджали и вота в чужбина.')
        st=stats([('57.6%',T('Yotova','Йотова')),('39.5%',T('Gurov','Гюров')),('28.7%',T('turnout','избирателна активност'))])
        tb='<table><tr><th>%s</th><th>%s</th><th>%%</th></tr>'%(T('Candidate pair','Кандидатска двойка'),T('Votes','Гласове'))+''.join('<tr><td><i style="background:var(%s)"></i>%s</td><td>%s</td><td>%s</td></tr>'%r for r in[('--p0',T('Yotova / Valchev','Йотова / Вълчев'),'1,093,852','57.6'),('--p1',T('Gurov / Kandev','Гюров / Кандев'),'750,251','39.5'),('--ink-3',T('I support no one','Не подкрепям никого'),'56,080','3.0')])+'</table>'
        why=T('<p>Yotova, vice-president under Radev, became president in January 2026 when he resigned. Prime Minister Radev’s Progressive Bulgaria backed her. Gurov was backed by We Continue the Change and Democratic Bulgaria. GERB and DPS fielded no candidate.</p><p>The presidency is largely ceremonial, but it holds a veto that parliament can override and appoints caretaker prime ministers.</p>','<p>Йотова, вицепрезидент при Радев, стана президент през януари 2026 г. след оставката му. Подкрепи я Прогресивна България на премиера Радев. Гюров беше подкрепен от Продължаваме промяната и Демократична България. ГЕРБ и ДПС нямаха кандидат.</p><p>Постът е предимно представителен, но дава право на вето, което парламентът може да преодолее, и на назначаване на служебен премиер.</p>')
    intro=('<template id="intro-tpl"><style>:host{display:block;font:400 16px/1.55 var(--f-body);color:var(--ink)}h1{font:800 clamp(28px,7vw,42px)/1.05 var(--f-body);letter-spacing:-.02em;margin:0 0 10px}h2{font:800 22px/1.2 var(--f-body);margin:26px 0 8px}p{max-width:64ch;color:var(--ink-2)}'
      '.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:16px 0}.stat{border:1px solid var(--hair);border-radius:12px;padding:12px 10px;background:var(--raised)}.stat b{display:block;font:800 clamp(24px,7vw,40px)/1 var(--f-body)}.stat span{display:block;font:500 12px/1.3 var(--f-mono);color:var(--ink-3);margin-top:6px}'
      'table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:7px 4px;border-bottom:1px solid var(--hair)}th:first-child,td:first-child{text-align:left}td i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:7px}a{color:var(--ink);display:inline-flex;align-items:center;min-height:44px}.by,.note{font-size:13px;color:var(--ink-3)}</style>'
      f'<h1>{title}</h1><p>{lede}</p><p class="by">{T("By Christian Theodore · Media Intelligence Architect, Fovea","Кристиан Теодор · Media Intelligence Architect, Fovea")}</p><a href="#map" id="skip">{T("Skip to the map ↓","Към картата ↓")}</a>{st}{tb}<h2>{T("Why it matters","Защо е важно")}</h2>{why}'
      f'<p class="note">{T("Figures: Central Election Commission of Bulgaria. Background:","Данни: Централна избирателна комисия. Контекст:")} <a href="{OSW}">OSW, 2 Nov 2026</a></p></template>')
    cut('<template id="intro-tpl">','</template>',intro)
    cut('  /* candidate rail, party filter */','\n})();\n\n})();','\n})();')
    # ---------- page switch ----------
    sw='(function(){document.getElementById("layernav").innerHTML=%s.map(function(a){return \'<a href="\'+a[0]+\'"\'+(a[2]?\' aria-current="page"\':"")+\'>\'+a[1]+"</a>"}).join("")})();'%json.dumps(
        [[FILES[('general',lang)],T('April parliament','Парламент, април'),G],[FILES[('runoff',lang)],T('Presidential runoff','Президентски балотаж'),not G],[FILES[(layer,'bg' if lang=='en' else 'en')],T('Български','English'),False]],ensure_ascii=False)
    i=t.index("(function () { var g = META.layer === 'general';");j=t.index('})();',i)+5;t=t[:i]+sw+t[j:]
    if 'class="back"' not in t: sub('<div class="wrap">\n  <header>','<div class="wrap">\n  <header>\n    <nav class="pgnav"><a class="back" href="../../">&larr; All elections</a></nav>')
    sub('class="back" href="../../"','class="back" href="../"',1)
    # ---------- colour-by ----------
    if G: opts=[('win',T('Winner','Победител'))]+[(str(k),T(n+' share','Дял: '+b)) for k,(n,b) in enumerate([('Progressive Bulgaria','Прогресивна България'),('GERB–SDS','ГЕРБ-СДС'),('PP–DB','ПП-ДБ'),('DPS','ДПС'),('Vazrazhdane','Възраждане')])]+[('to',T('Turnout','Активност'))]
    else: opts=[('win',T('Winner','Победител')),('0',T('Yotova share','Дял: Йотова')),('1',T('Gurov share','Дял: Гюров')),('to',T('Turnout','Активност'))]
    pk=['Progressive Bulgaria','GERB–SDS','PP–DB','DPS','Vazrazhdane'] if G else ['Yotova','Gurov']
    to={}
    for n,(en,bg) in enumerate(NAMES.items()):
        i='%02d'%(n+1);to[T(en,bg)]=round(100*(old[i]['VOTED']/old[i]['REG'] if G else run[i][4]/run[i][3]),2)
    sub('<!--SWING_CTL-->' if '<!--SWING_CTL-->' in t else '<p class="hint" id="hint">','<div class="cby"><label for="cby">%s</label><select id="cby">%s</select><span id="cbk" aria-live="polite"></span></div>\n  <p class="hint" id="hint">'%(T('Colour by','Оцветяване'),''.join('<option value="%s">%s</option>'%o for o in opts)),1)
    sub('function pcol(c) { return mix(stops.n, stops.pc[c.pi], .42 + .58 * Math.sqrt(c.m)); }',
     'var CB = "win", TO = %s, PKS = %s;\n  function cbv(c, k) { return k === "to" ? TO[c.name] : 100 * META.votes[c.name].p[PKS[+k]] / META.votes[c.name].tv; }\n  function pcol(c) { if (CB === "win") return mix(stops.n, stops.pc[c.pi], .42 + .58 * Math.sqrt(c.m)); var v = C.map(function (d) { return cbv(d, CB); }), lo = Math.min.apply(null, v), hi = Math.max.apply(null, v); return mix(stops.n, CB === "to" ? [30, 110, 100] : stops.pc[+CB], .08 + .92 * (cbv(c, CB) - lo) / (hi - lo)); }'%(json.dumps(to,ensure_ascii=False),json.dumps(pk,ensure_ascii=False)))
    sub('  showCard(null);\n  recolor();','  document.getElementById("cby").addEventListener("change", function () { CB = this.value; var v = C.map(function (d) { return CB === "win" ? 0 : cbv(d, CB); }); document.getElementById("cbk").textContent = CB === "win" ? "" : %s + " " + Math.min.apply(null, v).toFixed(1) + "%% → " + Math.max.apply(null, v).toFixed(1) + "%%"; recolor(); });\n  showCard(null);\n  recolor();'%json.dumps(T('pale to strong:','от бледо към наситено:'),ensure_ascii=False))
    # ---------- counterfactual + checks ----------
    if G:
        cf=f'''<details class="cf"><summary>{T("What if the entry threshold were different?","Ами ако прагът беше различен?")}</summary><div class="cfb"><label>{T("Threshold","Праг")} <b id="thv"></b><input type="range" id="th" min="1" max="8" step="0.1" value="4"></label><div id="cfo" aria-live="polite"></div><p>{T("National seats by the largest-remainder (Hare) method on the April votes. At 4% it reproduces the official 131, 39, 37, 21 and 12. It assumes nobody votes differently under another rule, and does not place seats in districts.","Национално разпределение по метода Хеър–Ниймайер върху гласовете от април. При 4% възпроизвежда официалните 131, 39, 37, 21 и 12. Приема, че никой не гласува различно при друг праг, и не разпределя мандатите по райони.")}</p></div></details>
<script>(function(){{var P={json.dumps([[T("Progressive Bulgaria","Прогресивна България"),1444920],[T("GERB–SDS","ГЕРБ-СДС"),433755],[T("PP–DB","ПП-ДБ"),408846],[T("DPS","ДПС"),230693],[T("Vazrazhdane","Възраждане"),137940],[T("MECH","МЕЧ"),104506],[T("Velichie","Величие"),100572],[T("BSP – United Left","БСП – Обединена левица"),97753],[T("Siyanie","Сияние"),93559],[T("APS","АПС"),50759],[T("There Is Such a People","Има такъв народ"),23861],[T("Anti-corruption Bloc","Антикорупционен блок"),18999],[T("Blue Bulgaria","Синя България"),18640],[T("Bulgaria Can","България може"),17263]],ensure_ascii=False)},V=3240156;
function seats(th){{var q=P.filter(function(p){{return p[1]/V*100>=th}}),s=q.reduce(function(a,p){{return a+p[1]}},0),r=q.map(function(p){{var x=p[1]*240/s;return {{n:p[0],s:Math.floor(x),r:x%1}}}}),left=240-r.reduce(function(a,p){{return a+p.s}},0);r.slice().sort(function(a,b){{return b.r-a.r}}).slice(0,left).forEach(function(p){{p.s++}});return r}}
var el=document.getElementById("th");function draw(){{var th=+el.value,r=seats(th);document.getElementById("thv").textContent=th.toFixed(1)+"%";document.getElementById("cfo").innerHTML="<p><b>"+(r[0].s>=121?{json.dumps(T("Progressive Bulgaria keeps its majority","Прогресивна България запазва мнозинството"),ensure_ascii=False)}:{json.dumps(T("Progressive Bulgaria loses its majority","Прогресивна България губи мнозинството"),ensure_ascii=False)})+"</b> ("+r[0].s+" / 121)</p>"+r.map(function(p){{return '<div class="cfr"><span>'+p.n+'</span><b>'+p.s+"</b></div>"}}).join("")}}el.addEventListener("input",draw);draw();window.__seats=seats}})();</script>'''
    else:
        R=[[T(en,bg)]+run['%02d'%(n+1)][:2] for n,(en,bg) in enumerate(NAMES.items())]
        cf=f'''<details class="cf"><summary>{T("What if voters had moved from Yotova to Gurov?","Ами ако гласове бяха преминали от Йотова към Гюров?")}</summary><div class="cfb"><label>{T("Share of the two-candidate vote moved","Преместен дял от гласовете за двамата")} <b id="thv"></b><input type="range" id="th" min="0" max="20" step="0.1" value="0"></label><div id="cfo" aria-live="polite"></div><p>{T("The same shift is applied in every district and abroad. This is arithmetic on the result, not a forecast.","Една и съща промяна във всеки район и в чужбина. Това е аритметика върху резултата, а не прогноза.")}</p></div></details>
<script>(function(){{var R={json.dumps(R,ensure_ascii=False)},A=[60413,44413];
function calc(x){{var g=A[0],y=A[1],w=[],d=x/100;R.concat([[null,A[0],A[1]]]).forEach(function(r){{var m=Math.min(r[2],d*(r[1]+r[2]));if(r[0]){{g+=r[1]+m;y+=r[2]-m;if(r[1]+m>r[2]-m)w.push(r[0])}}else{{g+=m;y-=m}}}});return {{g:g,y:y,w:w}}}}
var el=document.getElementById("th");function draw(){{var o=calc(+el.value);document.getElementById("thv").textContent=(+el.value).toFixed(1)+{json.dumps(T(" points"," пункта"),ensure_ascii=False)};document.getElementById("cfo").innerHTML="<p><b>"+(o.g>o.y?{json.dumps(T("Gurov wins","Печели Гюров"),ensure_ascii=False)}:{json.dumps(T("Yotova wins","Печели Йотова"),ensure_ascii=False)})+"</b> · "+(100*o.g/(o.g+o.y)).toFixed(1)+"% / "+(100*o.y/(o.g+o.y)).toFixed(1)+"%</p><p>"+{json.dumps(T("Districts Gurov carries: ","Райони за Гюров: "),ensure_ascii=False)}+o.w.length+" / 31"+(o.w.length?" ("+o.w.join(", ")+")":"")+"</p>"}}el.addEventListener("input",draw);draw();window.__calc=calc}})();</script>'''
    base='https://results.cik.bg/pe202604' if G else 'https://results.cik.bg/pvr202610/tur2'
    checks=[T(*x) for x in ([('Party votes in the 31 districts plus abroad add to the official 3,240,156.','Гласовете по райони и в чужбина дават официалните 3 240 156.'),('Registered voters in the 31 districts add to the official 6,575,151.','Избирателите по райони дават официалните 6 575 151.'),('Official turnout, 51.11%, counts votes from abroad against the domestic roll; at home alone it is 48.1%.','Официалната активност 51,11% включва гласовете в чужбина; само в страната тя е 48,1%.')] if G else [('Votes for each pair and for “no one”, 31 districts plus abroad, add exactly to the national totals.','Гласовете по двойки и „не подкрепям никого“ по райони и в чужбина съвпадат точно с националните.'),('Turnout colours use signatures against the voter lists in each district.','Цветовете за активност са по подписи спрямо списъците в района.')])]
    log=f'''<details class="cf"><summary>{T("Sources and checks","Източници и проверки")}</summary><div class="cfb"><ul>{"".join("<li>"+c+"</li>" for c in checks)}</ul><p>{T("Results and turnout","Резултати и активност")}: <a href="{base}/rezultati/index.html">{T("results","резултати")}</a>, <a href="{base}/aktivnost/index.html">{T("turnout","активност")}</a> ({T("Central Election Commission, one page per district, read 4 Dec 2026","ЦИК, по една страница за район, прочетени на 4.12.2026")}).</p><p>{T("Boundaries: Natural Earth provinces (public domain). Sofia’s three districts and Plovdiv city are separated using polling-station locations from the Commission’s runoff map, so those inner lines are approximate. Votes from abroad are not on the map.","Граници: области по Natural Earth (обществено достояние). Трите софийски района и Пловдив град са разделени по местата на секциите от картата на ЦИК, затова тези вътрешни граници са приблизителни. Вотът в чужбина не е на картата.")}</p></div></details>'''
    css='<style>.cby{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;margin:0 0 10px;font:500 14px var(--f-body)}.cby select{min-height:44px;font:inherit;border:1px solid var(--hair);border-radius:999px;background:var(--bg);color:var(--ink);padding:0 12px;max-width:100%}.cby span{font:500 12px var(--f-mono);color:var(--ink-3)}.cfb{padding:6px 0 14px}.pn-hd{flex-wrap:wrap}.pn-hd>div:first-child{flex:1 1 100%}.pn-r{margin-left:0}.layernav{margin-top:12px}.cfb input{display:block;width:100%;height:44px}.cfr{display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--hair);padding:5px 0}.cfb a{display:inline-block;padding:12px 2px;color:var(--ink)}</style>'
    sub('  <div class="foot">',css+cf+'\n'+log+'\n  <div class="foot">',1)
    sub('<p>SOURCE_PLACEHOLDER</p>','')
    # ---------- Bulgaria wording ----------
    sub('<h2>Margin of victory</h2>','<h2>%s</h2>'%T('Margin of victory','Преднина на победителя'))
    sub('<span>Close</span><span></span><span>Safe seat</span>','<span>%s</span><span></span><span>%s</span>'%(T('Close','Малка'),T('Wide','Голяма')))
    sub('Each electorate takes its winner’s colour. Paler means a closer contest, shown by the winning margin in votes.',T('Each district takes its winner’s colour. Paler means a smaller winning margin in votes.','Всеки район е в цвета на победителя. По-бледо означава по-малка преднина в гласове.'))
    sub("'Electorates won'","'%s'"%T('Districts won','Спечелени райони'));sub("'People in the electorates won'","'%s'"%T('Voters in districts won','Избиратели в спечелените райони'))
    sub('at least one per electorate','at least one per district');sub('every electorate is one connected piece. North and South Islands are drawn as separate landmasses, with Cook Strait left open. ','every district is one connected piece. ')
    sub('one per \' + fmt(D.unit) + \' people','one per \' + fmt(D.unit) + \' registered voters')
    sub("' people</span></span></div></div>'","' people</span></span></div></div>'") if False else None
    sub("fmt(c.pop) + ' people</span></div>'","fmt(c.pop) + ' registered voters</span></div>'")
    sub('Electoral population <b>','Registered voters <b>')
    sub("barRow('People', c.popS","barRow('Voters', c.popS");sub("' by people</div></div>'","' by voters</div></div>'")
    sub('% of the people</span>','% of registered voters</span>') if False else sub("'</b> of the people</span>","'</b> of the voters</span>")
    sub(', because its seats are packed into cities where the people are. ',", holding ' + pct(tot.pop[w2] / totPop) + '% of registered voters. ")
    sub(", but its seats hold just ' + pct(tot.pop[w2] / totPop) + '% of the people. ",", but those districts hold just ' + pct(tot.pop[w2] / totPop) + '% of registered voters. ")
    sub('people per km²','registered voters per km²');sub('People per km² · log scale','Voters per km² · log scale')
    sub('Charts: density vs the vote','Charts: density vs the vote')
    sub("var note = small ? 'Seven seats are too few for a trend line, so none is drawn. Tap any dot to see which electorate it is.'","var note = small ? ''")
    sub("'Denser electorates give <b>'","'Denser districts give <b>'");sub("' of the party vote') +","' of the vote') +");sub('weighted by party votes; the line shows the fit). This compares electorates, not individual voters.','weighted by votes; the line shows the fit). This compares districts, not individual voters.')
    sub("Each dot is an electorate, coloured by who won it. Pick a party for the vertical axis: its share of the party vote, which decides seats under MMP.","Each dot is a district, coloured by who won it. Pick what goes on the vertical axis.")
    sub('share of the party vote, by electorate">','share of the vote, by district">');sub("' % of party vote</text></svg>'","' % of vote</text></svg>'")
    sub("An electorate’s share of the people divided by its share of the land. Bars right of the line gain size when resized to its people; bars left shrink. ","A district’s share of registered voters divided by its share of the land. Bars right of the line grow when resized to voters; bars left shrink. ")
    sub("'General electorates are drawn with near-equal populations, so this ranking mostly reflects land area.'","''")
    sub("' when resized to its people\"","' when resized to its voters\"")
    sub('<th>Candidate</th><th>Margin (votes)</th>','<th></th><th>Margin (votes)</th>')
    sub('The pale shape is the real state.','The pale shape is the real country.')
    sub('{"unit"','{"unit"') if False else None
    if lang=='bg':
        B=[('<html lang="en">','<html lang="bg">'),('>Land</button>','>Територия</button>'),('>Lens</button>','>Леща</button>'),('>People</button>','>Избиратели</button>'),('> Land outlines</label>','> Контури</label>'),
        ('Bulgaria · parliamentary election · April 19, 2026' if G else 'Bulgaria · presidential runoff · November 1, 2026','България · парламентарни избори · 19 април 2026' if G else 'България · президентски балотаж · 1 ноември 2026'),
        ('<h1>Bulgaria, by land and by people</h1>','<h1>България: територия и избиратели</h1>'),('&larr; All elections','&larr; Всички избори'),
        ('<h2>Who won what</h2>','<h2>Кой какво спечели</h2>'),('The same election, counted three ways.','Едни и същи избори, преброени по три начина.'),
        ("'Land area won'","'Спечелена територия'"),('Charts: density vs the vote, and who grows or shrinks','Графики: гъстота и вот; кой расте и кой се свива'),
        ('All 31 districts, largest first','Всички 31 района, от най-големия'),('<th>District</th><th>Registered voters</th><th>Party</th><th></th><th>Margin (votes)</th><th>Land → people</th>','<th>Район</th><th>Избиратели</th><th>Победител</th><th></th><th>Преднина (гласове)</th><th>Територия → избиратели</th>'),
        ("'Every district sized by its registered voters. The pale shape is the real country.'","'Всеки район е оразмерен по избиратели. Бледата фигура е реалната страна.'"),
        ("'One hexagon is about ' + fmt(D.unit) + ' registered voters. Tap a district for its numbers.'","'Един шестоъгълник е около ' + fmt(D.unit) + ' избиратели. Докоснете район за данните.'"),
        ("'Resized districts grow or shrink in place. Tap another, or use the buttons to flip them all.'","'Преоразмерените райони растат или се свиват на място. Докоснете друг или използвайте бутоните.'"),
        ("'Tap any district to grow or shrink it in place. Lens warps the map by population; People rebuilds it with one hexagon per ' + fmt(D.unit) + ' registered voters.'","'Докоснете район, за да го преоразмерите. „Леща“ изкривява картата според избирателите; „Избиратели“ я сглобява с по един шестоъгълник на ' + fmt(D.unit) + '.'"),
        ('Tap any district to grow or shrink it in place. Lens warps the map by population; People rebuilds it with one hexagon per 10,000 registered voters.','Докоснете район, за да го преоразмерите. „Леща“ изкривява картата; „Избиратели“ я сглобява с по един шестоъгълник на 10 000 избиратели.'),
        ("' districts hold <b>'","' района имат <b>'"),("'</b> of the land and <b>'","'</b> от територията и <b>'"),("'</b> of the voters</span>","'</b> от избирателите</span>"),('>Revert all</button>','>Върни всички</button>'),
        ("fmt(c.pop) + ' registered voters</span></div>'","fmt(c.pop) + ' избиратели</span></div>'"),("(full ? 'Less' : 'More')","(full ? 'По-малко' : 'Още')"),
        ("barRow('Land', c.landS","barRow('Земя', c.landS"),("barRow('Voters', c.popS","barRow('Вот', c.popS"),("' by voters</div></div>'","' по избиратели</div></div>'"),
        ('<span>Winner <b>','<span>Победител <b>'),('<span>Margin <b>','<span>Преднина <b>'),("' votes</b></span><span>Registered voters <b>","' гласа</b></span><span>Избиратели <b>"),('<span>Hexagons <b>','<span>Шестоъгълници <b>'),('<span>Land <b>','<span>Територия <b>'),('<span>People <b>','<span>Избиратели <b>'),
        ("'Every district, sized by its people'","'Всеки район според избирателите'"),("'Tap a district'","'Докоснете район'"),
        ("'Each district is drawn in proportion to its registered voters. Hover or tap one to see how much it grew or shrank from its land area.'","'Всеки район е пропорционален на избирателите си. Докоснете, за да видите колко е пораснал или се е свил.'"),
        ("'Some districts are big on the map and small in people, others the reverse. Tap one here, on the map, or from the lists below to see how far it moves when registered voters decide its size.'","'Някои райони са големи на картата и малки по избиратели, други обратно. Изберете район тук, на картата или в списъците.'"),
        ("'Biggest gains'","'Растат най-много'"),("'Biggest shrinks'","'Свиват се най-много'"),
        ("PARTIES[w1].name + ' won ' + tot.cnt[w1] + ' of ' + C.length + ' ' + META.unitsLabel","PARTIES[w1].name + ': първо място в ' + tot.cnt[w1] + ' от ' + C.length + ' района'"+""),
        ("', covering ' + pct(tot.land[w1]) + '% of the land. '","', или ' + pct(tot.land[w1]) + '% от територията. '"),
        ("PARTIES[w2].name + ' won ' + tot.cnt[w2]","PARTIES[w2].name + ': ' + tot.cnt[w2]"),
        ("' on ' + pct(tot.land[w2]) + '% of the land, holding ' + pct(tot.pop[w2] / totPop) + '% of registered voters. '","' района на ' + pct(tot.land[w2]) + '% от територията, с ' + pct(tot.pop[w2] / totPop) + '% от избирателите. '"),
        ("' on ' + pct(tot.land[w2]) + '% of the land, but those districts hold just ' + pct(tot.pop[w2] / totPop) + '% of registered voters. '","' района на ' + pct(tot.land[w2]) + '% от територията, с ' + pct(tot.pop[w2] / totPop) + '% от избирателите. '"),
        ('<h3>Density vs the vote</h3>','<h3>Гъстота и вот</h3>'),('Each dot is a district, coloured by who won it. Pick what goes on the vertical axis.','Всяка точка е район в цвета на победителя. Изберете какво да е по вертикалата.'),
        ("'Density says little about ' + esc(sel) + ' support'","'Гъстотата казва малко за подкрепата за ' + esc(sel)"),("'Denser districts give <b>'","'По-гъстите райони дават на <b>'"),("(fit.r > 0 ? 'more' : 'less') + ' of the vote')","(fit.r > 0 ? 'повече' : 'по-малко') + ' гласове')"),
        ('weighted by votes; the line shows the fit). This compares districts, not individual voters.','претеглено по гласове; линията е трендът). Сравняват се райони, не отделни избиратели.'),
        ('Voters per km² · log scale','Избиратели на km² · лог. скала'),("' % of vote</text></svg>'","' % от вота</text></svg>'"),('registered voters per km²','избиратели на km²'),
        ("'<h3>All ' + C.length + ' ' + esc(META.unitsLabel) + ', ranked</h3>","'<h3>Всички ' + C.length + ' района, подредени</h3>"),
        ('A district’s share of registered voters divided by its share of the land. Bars right of the line grow when resized to voters; bars left shrink. ','Делът от избирателите, разделен на дела от територията. Вдясно районът расте, вляво се свива. '),
        ('◀ shrinks','◀ свива се'),('grows ▶','расте ▶'),("'grows ' +","'расте ' +"),("'shrinks ' +","'свива се ' +"),("' when resized to its voters\"","' при оразмеряване по избиратели\"")]
        B+=[("'Expands ' +","'Расте ' +"),("'Shrinks ' +","'Свива се ' +"),("'Read the briefing'","'Към обзора'")]
        for a,b in B: sub(a,b)
        sub("' района на ' + pct(tot.land[w2])","(tot.cnt[w2] === 1 ? ' район на ' : ' района на ') + pct(tot.land[w2])")
        i=t.index("document.getElementById('method').textContent = ");j=t.index('\n',i)
        t=t[:i]+"document.getElementById('method').textContent = fmt(D.N) + ' шестоъгълника, по един на ' + fmt(D.unit) + ' избиратели. Запазени са ' + D.stats.kept + ' от ' + D.stats.real + ' общи граници.';"+t[j:]
        # names last: unit and party names are quoted JSON strings in the data
        PN={'Progressive Bulgaria':'Прогресивна България','GERB–SDS':'ГЕРБ-СДС','PP–DB':'ПП-ДБ','DPS':'ДПС','Vazrazhdane':'Възраждане','Vazr.':'Възр.','Yotova':'Йотова','Gurov':'Гюров','None':'Никого','None of them':'Никого','Other':'Други','Electoral district':'Избирателен район','districts':'района','Bulgaria':'България'}
        for en,bg in list(NAMES.items())+list(PN.items()):
            for q in {json.dumps(en),json.dumps(en,ensure_ascii=False)}:
                t=t.replace(q,json.dumps(bg,ensure_ascii=False))
    t=re.sub(r'<title>.*?</title>','<title>%s</title>'%title,t,count=1)
    t=navfix(t,lang)
    open('../../../bulgaria/'+FILES[(layer,lang)],'w',encoding='utf-8').write(t);print(FILES[(layer,lang)],len(t))
for l in('general','runoff'):
    for g in('en','bg'): build(l,g)
import subprocess
for f in FILES.values(): subprocess.run([sys.executable,'../../og_inject.py','../../../bulgaria/'+f,'bulgaria'],check=True)
