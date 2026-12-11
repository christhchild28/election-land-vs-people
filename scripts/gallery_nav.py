#!/usr/bin/env python3
"""Add the gallery navigation bars to every published page.

Run from the repo root after any page is rebuilt:   python3 scripts/gallery_nav.py

What it adds (idempotent; old blocks are replaced, never stacked):
  * a top bar: "All elections" + previous / next election, and links between the
    country's own pages when it has more than one (languages stay with their language);
  * a bottom bar: large previous / next cards and "All elections".
It also removes the older per-page "All elections" link in <nav class="pgnav">,
because the top bar replaces it.

Edit STOPS to change the order. Labels for en / bg / es live in UI and NAMES;
the bg and es strings are drafts that need a native check.
"""
import re, sys, pathlib, json

ROOT = pathlib.Path(__file__).resolve().parent.parent

# One entry per stop in the gallery, in landing-page order.
# pages: (path, {lang: label}) for the country's own pages; the first path is the stop's link.
STOPS = [
    dict(id='usa', path='usa/', pages=[]),
    dict(id='brazil', path='brazil/', pages=[]),
    dict(id='bulgaria', path='bulgaria/', pages=[]),
    dict(id='tt', path='trinidad-tobago/', pages=[]),
    dict(id='spain', path='spain/', pages=[]),
    dict(id='whatif', path='spain/what-if/', pages=[]),
    dict(id='nz', path='new-zealand/', pages=[]),
    dict(id='israel', path='israel/', pages=[]),
]

NAMES = {
    'usa': dict(en='United States', bg='САЩ', es='Estados Unidos'),
    'brazil': dict(en='Brazil', bg='Бразилия', es='Brasil'),
    'bulgaria': dict(en='Bulgaria', bg='България', es='Bulgaria'),
    'tt': dict(en='Trinidad & Tobago', bg='Тринидад и Тобаго', es='Trinidad y Tobago'),
    'spain': dict(en='Spain', bg='Испания', es='España'),
    'whatif': dict(en='Spain: what if only … had voted?', bg='Испания: ако гласуваха само …', es='España: ¿y si solo hubieran votado …?'),
    'nz': dict(en='New Zealand', bg='Нова Зеландия', es='Nueva Zelanda'),
    'israel': dict(en='Israel', bg='Израел', es='Israel'),
}
UI = {
    'en': dict(all='All elections', prev='Previous', next='Next', aria='Gallery navigation', own='Pages for this country'),
    'bg': dict(all='Всички избори', prev='Предишна', next='Следваща', aria='Навигация в галерията', own='Страници за тази държава'),
    'es': dict(all='Todas las elecciones', prev='Anterior', next='Siguiente', aria='Navegación de la galería', own='Páginas de este país'),
}

# Every published page: file, stop id, language, and the own-page links shown for it.
# own = list of (file, {lang: label}); shown only when there are two or more.
def L(en, bg=None, es=None):
    return dict(en=en, bg=bg or en, es=es or en)

GROUPS = {
    'bulgaria-en': [('bulgaria/index.html', L('Parliamentary, April 2026')), ('bulgaria/runoff.html', L('Presidential runoff'))],
    'bulgaria-bg': [('bulgaria/bg.html', L('', 'Парламентарни, април 2026')), ('bulgaria/runoff-bg.html', L('', 'Президентски балотаж'))],
    'tt': [('trinidad-tobago/index.html', L('By electors')), ('trinidad-tobago/ballots.html', L('By ballots cast'))],
    'spain': [('spain/index.html', L('Seat by seat', es='Escaño a escaño')), ('spain/towns/index.html', L('Town by town', es='Municipio a municipio'))],
    'nz': [('new-zealand/index.html', L('General electorates')), ('new-zealand/maori/index.html', L('Māori electorates'))],
}
PAGES = [
    ('usa/index.html', 'usa', 'en', None),
    ('brazil/index.html', 'brazil', 'en', None),
    ('bulgaria/index.html', 'bulgaria', 'en', 'bulgaria-en'),
    ('bulgaria/runoff.html', 'bulgaria', 'en', 'bulgaria-en'),
    ('bulgaria/bg.html', 'bulgaria', 'bg', 'bulgaria-bg'),
    ('bulgaria/runoff-bg.html', 'bulgaria', 'bg', 'bulgaria-bg'),
    ('trinidad-tobago/index.html', 'tt', 'en', 'tt'),
    ('trinidad-tobago/ballots.html', 'tt', 'en', 'tt'),
    ('spain/index.html', 'spain', 'en', 'spain'),
    ('spain/towns/index.html', 'spain', 'en', 'spain'),
    ('spain/what-if/index.html', 'whatif', 'en', None),
    ('new-zealand/index.html', 'nz', 'en', 'nz'),
    ('new-zealand/maori/index.html', 'nz', 'en', 'nz'),
    ('israel/index.html', 'israel', 'en', None),
]

CSS = """.gnav{box-sizing:border-box;max-width:1100px;margin:0 auto;padding:6px max(16px,env(safe-area-inset-right,0px)) 6px max(16px,env(safe-area-inset-left,0px));font:600 13px/1.25 system-ui,-apple-system,'Segoe UI',sans-serif;color:inherit;letter-spacing:0;text-transform:none}
.gnav *{box-sizing:border-box}
.gnav a{color:inherit;text-decoration:none;-webkit-tap-highlight-color:transparent}
.gnav a:focus-visible{outline:2px solid currentColor;outline-offset:2px;border-radius:8px}
.gnav-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.gnav-all{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 4px 0 0;margin-right:auto}
.gnav-all:hover,.gnav-pg a:hover{text-decoration:underline;text-underline-offset:3px}
.gnav-step{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border:1px solid rgba(128,128,128,.4);border-radius:50%;font-size:20px;line-height:1}
.gnav-step:hover{background:rgba(128,128,128,.14)}
.gnav-pg{display:flex;flex-wrap:wrap;gap:6px;padding:0 0 6px}
.gnav-pg a{display:inline-flex;align-items:center;min-height:36px;padding:0 13px;border:1px solid rgba(128,128,128,.4);border-radius:99px;font-weight:500}
.gnav-pg a[aria-current=page]{border:2px solid currentColor;font-weight:700}
.gnav-bot{padding-top:18px;padding-bottom:max(28px,env(safe-area-inset-bottom,0px));border-top:1px solid rgba(128,128,128,.3);margin-top:24px}
.gnav-cards{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.gnav-card{display:grid;gap:3px;align-content:center;min-height:68px;padding:10px 14px;border:1px solid rgba(128,128,128,.4);border-radius:14px}
.gnav-card:hover{background:rgba(128,128,128,.12)}
.gnav-card small{font-size:11px;font-weight:500;line-height:1.2;opacity:.7;letter-spacing:.06em;text-transform:uppercase}
.gnav-card b{font-weight:700;font-size:14px;overflow-wrap:anywhere}
.gnav-next{text-align:right}
.gnav-botall{display:flex;justify-content:center;padding-top:6px}
.pgnav{justify-content:flex-end}
@media(max-width:420px){.gnav-card b{font-size:13px}}"""

JS = """(function(){var D=%s,U=%s,N=%s;function L(){var l=(document.documentElement.lang||'en').slice(0,2);return D.l[l]?l:'en'}
function set(){var l=L(),u=U[l];document.querySelectorAll('[data-gl]').forEach(function(e){var k=e.getAttribute('data-gl');e.textContent=k.indexOf('n:')===0?N[k.slice(2)][l]:k.indexOf('p:')===0?D.p[k.slice(2)][l]:u[k]});
document.querySelectorAll('.gnav-top,.gnav-bot').forEach(function(n){n.setAttribute('aria-label',u.aria)});
document.querySelectorAll('.gnav-step').forEach(function(a){var n=N[a.dataset.gn][l];a.title=n;a.setAttribute('aria-label',n)})}
set();new MutationObserver(set).observe(document.documentElement,{attributes:true,attributeFilter:['lang']})})();"""


def rel(frm, to):
    """relative URL from a page file to a target path inside the repo"""
    a = pathlib.PurePosixPath(frm).parent.parts
    b = pathlib.PurePosixPath(to).parts
    i = 0
    while i < len(a) and i < len(b) and a[i] == b[i]:
        i += 1
    up = len(a) - i
    rest = '/'.join(b[i:])
    out = '../' * up + rest
    if out == '':
        return './'
    if to.endswith('/') and not out.endswith('/'):
        out += '/'
    return out


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def build(page, stop, lang, group):
    ids = [s['id'] for s in STOPS]
    i = ids.index(stop)
    prv, nxt = STOPS[(i - 1) % len(STOPS)], STOPS[(i + 1) % len(STOPS)]
    u = UI[lang]
    home = rel(page, '')
    if home == '':
        home = './'
    pg = ''
    if group and len(GROUPS[group]) > 1:
        items = ''
        for f, lab in GROUPS[group]:
            t = lab[lang]
            href = rel(page, f.replace('index.html', '')) if f.endswith('index.html') else rel(page, f)
            cur = ' aria-current="page"' if f == page else ''
            items += f'<a href="{href}"{cur}><span data-gl="p:{f}">{esc(t)}</span></a>'
        pg = f'<div class="gnav-pg" role="group" aria-label="{esc(u["own"])}">{items}</div>'
    step = lambda s, sym, key: (f'<a class="gnav-step" data-gn="{s["id"]}" href="{rel(page, s["path"])}" '
                                 f'aria-label="{esc(NAMES[s["id"]][lang])}" title="{esc(NAMES[s["id"]][lang])}">{sym}</a>')
    top = (f'<!--gnav-top--><style>{CSS}</style><nav class="gnav gnav-top" aria-label="{esc(u["aria"])}">'
           f'<div class="gnav-row"><a class="gnav-all" href="{home}">&larr;&nbsp;<span data-gl="all">{esc(u["all"])}</span></a>'
           f'{step(prv, "&lsaquo;", "prev")}{step(nxt, "&rsaquo;", "next")}</div>{pg}</nav><!--/gnav-top-->')
    card = lambda s, cls, key, arrow_l, arrow_r: (
        f'<a class="gnav-card {cls}" href="{rel(page, s["path"])}"><small>{arrow_l}<span data-gl="{key}">{esc(u[key])}</span>{arrow_r}</small>'
        f'<b data-gl="n:{s["id"]}">{esc(NAMES[s["id"]][lang])}</b></a>')
    bot = (f'<!--gnav-bot--><nav class="gnav gnav-bot" aria-label="{esc(u["aria"])}"><div class="gnav-cards">'
           f'{card(prv, "gnav-prev", "prev", "&lsaquo;&nbsp;", "")}{card(nxt, "gnav-next", "next", "", "&nbsp;&rsaquo;")}</div>'
           f'<div class="gnav-botall"><a class="gnav-all" style="margin:0" href="{home}">&larr;&nbsp;<span data-gl="all">{esc(u["all"])}</span></a></div></nav>'
           f'<script>{JS % (json.dumps({"l": {k: 1 for k in UI}, "p": {f: lab for g in GROUPS.values() for f, lab in g}}, ensure_ascii=False), json.dumps(UI, ensure_ascii=False), json.dumps(NAMES, ensure_ascii=False))}</script><!--/gnav-bot-->')
    return top, bot


def patch(page, stop, lang, group):
    p = ROOT / page
    s = p.read_text(encoding='utf-8')
    # 1. drop old blocks
    s = re.sub(r'<!--gnav-top-->.*?<!--/gnav-top-->', '', s, flags=re.S)
    s = re.sub(r'<!--gnav-bot-->.*?<!--/gnav-bot-->', '', s, flags=re.S)
    # 2. the older per-page back link inside <nav class="pgnav"> is replaced by the top bar
    s = re.sub(r'(<nav class="pgnav"[^>]*>)\s*<a class="back" href="(?:\.\./)+">[^<]*</a>', r'\1', s)
    top, bot = build(page, stop, lang, group)
    # 3. top bar: right after <body…>, else right after </head>
    m = re.search(r'<body[^>]*>', s)
    if m:
        s = s[:m.end()] + top + s[m.end():]
    else:
        m = re.search(r'</head>', s) or re.search(r'<div class="wrap">', s)
        assert m, page + ': no </head> and no wrap div'
        at = m.end() if m.group(0) == '</head>' else m.start()
        s = s[:at] + top + s[at:]
    # 4. bottom bar: before </body>, else before the last </html>, else at the end
    i = s.rfind('</body>')
    if i < 0:
        i = s.rfind('</html>')
    if i < 0:
        i = len(s)
    s = s[:i] + bot + s[i:]
    p.write_text(s, encoding='utf-8')
    return top.count('<a'), bot.count('<a')


if __name__ == '__main__':
    for page, stop, lang, group in PAGES:
        a, b = patch(page, stop, lang, group)
        print(f'{page}: top {a} links, bottom {b} links')
