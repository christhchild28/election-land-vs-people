#!/usr/bin/env python3
"""Israel 2026 prep: roll locality results up to municipal-authority units and write data/ files.
Inputs (RAW dir, env IL_RAW, default /home/claude/il/raw): expc.csv (2026 by locality), r25.json (2022 by locality),
bycode2021.xlsx (CBS localities + coordinates), muni.geojson (municipal polygons, 2016), levant.json (Natural Earth 10m outlines).
Every join fails loudly. Double envelopes (code 9999) are kept out of the map and reported."""
import csv, json, os, re, sys, collections, math
import openpyxl
from pyproj import Transformer
from shapely.geometry import shape, mapping, Point, MultiPoint
from shapely.ops import unary_union, voronoi_diagram
from shapely.strtree import STRtree
RAW = os.environ.get('IL_RAW', '/home/claude/il/raw'); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
def die(m): raise SystemExit('PREP FAILED: ' + m)

# ---- 2026 by locality
rows = list(csv.reader(open(f'{RAW}/expc.csv', encoding='utf-8-sig'))); H = rows[0]; rows = [r for r in rows[1:] if len(r) > 8]
FIRST = H.index('אמת'); LETTERS = [h for h in H[FIRST:] if h]
def rec(r): return dict(code=int(r[2]), name=r[1], reg=int(r[3]), ballots=int(r[4]), invalid=int(r[5]), valid=int(r[6]), v={l: int(r[H.index(l)] or 0) for l in LETTERS})
L26 = [rec(r) for r in rows]
env = [x for x in L26 if x['code'] == 9999]; L26 = [x for x in L26 if x['code'] != 9999]
tot_valid = sum(x['valid'] for x in L26) + sum(x['valid'] for x in env)
if tot_valid != 5691426: die('2026 valid total %d != 5,691,426' % tot_valid)
for x in L26 + env:
    if sum(x['v'].values()) != x['valid']: die('party sum != valid for %s' % x['name'])
# ---- CBS list
ws = openpyxl.load_workbook(f'{RAW}/bycode2021.xlsx', read_only=True).active
CBS = {}
for i, r in enumerate(ws.iter_rows(values_only=True)):
    if i: CBS[int(r[1])] = r
T = Transformer.from_crs(2039, 4326, always_xy=True)
def pt(c):
    n = CBS[c][19]
    if not n: return None
    n = int(n); return Point(*T.transform((n // 100000) * 10, (n % 100000) * 10))
# ---- geometry
LV = json.load(open(f'{RAW}/levant.json'))
ISR = shape(LV['ISR']).buffer(0); PSE = shape(LV['PSE']).buffer(0)
LAND = unary_union([ISR, PSE]).buffer(0.004)
WB = max(PSE.geoms, key=lambda g: g.area) if PSE.geom_type == 'MultiPolygon' else PSE   # largest PSE part = West Bank (Gaza is smaller)
byname = collections.defaultdict(list); eng = {}
for f in json.load(open(f'{RAW}/muni.geojson'))['features']:
    n = f['properties']['MUN_HEB']; byname[n].append(shape(f['geometry']).buffer(0)); eng[n] = f['properties']['MUN_ENG']
POLY = {n: unary_union(g) for n, g in byname.items()}
names = list(POLY); tree = STRtree([POLY[n] for n in names])
def which(p):
    hit = [names[i] for i in tree.query(p, predicate='within')]
    return min(hit, key=lambda n: POLY[n].area) if hit else None
# ---- assign localities to units
RC_EN = {'מטה בנימין': 'Mateh Binyamin', 'ערבות הירדן': 'Arvot HaYarden', 'הר חברון': 'Har Hebron', 'שומרון': 'Shomron', 'גוש עציון': 'Gush Etzion', 'מגילות ים המלח': 'Megilot Dead Sea', 'בקעת הירדן': 'Bik\'at HaYarden'}
def unit_key(code):
    c = CBS.get(code)
    if c is None: return None
    p = pt(code)
    if p is None: return None
    w = which(p)
    if w == 'ללא שיפוט': return ('N', c)
    if w: return ('M', w)
    return ('W', c)
unassigned = []; U = collections.OrderedDict(); loc2unit = {}
for x in L26:
    k = unit_key(x['code'])
    if k is None: unassigned.append(x); continue
    if k[0] == 'M': uk = 'M:' + k[1]
    elif k[0] == 'N': uk = 'N:%d' % x['code']
    else:
        c = k[1]; status = c[9] or ''
        uk = 'W:' + (status if status.startswith('מועצה אזורית') else str(x['code']))
        if c[6] not in ('חברון','ירדן-יריחו','בית לחם','ראמאללה','שכם','טול כרם',"ג'נין"): die('locality %s (%s) outside polygons and not West Bank' % (x['name'], c[6]))
    loc2unit[x['code']] = uk; U.setdefault(uk, []).append(x)
print('localities', len(L26), 'units', len(U), 'unassigned (no coordinates):', [(x['name'], x['valid']) for x in unassigned])
json.dump(dict(unassigned=[dict(name=x['name'], valid=x['valid']) for x in unassigned], env_valid=sum(x['valid'] for x in env)), open(f'{OUT}/unmapped.json', 'w'), ensure_ascii=False)

# ---- party blocs / letters (names from the committee screen of 30 Oct 2026, via the audit repo's parties.csv)
PARTY = collections.OrderedDict([('מחל', ('Likud', 'netanyahu')), ('דרך', ('Yashar!', 'opposition')), ('רק', ('Beyachad', 'opposition')), ('ודם', ('Joint List', 'arab')),
    ('אמת', ('The Democrats', 'opposition')), ('ל', ('Yisrael Beiteinu', 'opposition')), ('עם', ("Ra'am", 'arab')), ('ב', ('Otzma Yehudit', 'netanyahu')),
    ('ג', ('UTJ', 'netanyahu')), ('שס', ('Shas', 'netanyahu')), ('ט', ('Religious Zionism-Zehut', 'netanyahu')), ('די', ('Reservists-HaKalkalit', 'other')), ('ך', ('Amcha Yisrael', 'other'))])
for l in PARTY:
    if l not in LETTERS: die('letter %s missing from file' % l)
nat = collections.Counter()
for x in L26 + env:
    for l, v in x['v'].items(): nat[l] += v
screen = {'מחל': 1167458, 'דרך': 913502, 'רק': 531476, 'ודם': 500147, 'אמת': 366352, 'ל': 337413, 'עם': 337253, 'ב': 326624, 'ג': 312604, 'שס': 299506, 'ט': 290451, 'די': 154995, 'ך': 95663}
print('party totals vs committee screen (30 Oct):')
for l, sv in screen.items(): print('  %-24s file %9d  screen %9d  diff %+d' % (PARTY[l][0], nat[l], sv, nat[l] - sv))
# ---- 2022
r22 = json.load(open(f'{RAW}/r25.json'))['cities']
V22 = collections.defaultdict(lambda: collections.Counter()); R22 = collections.Counter(); unm22 = collections.Counter()
for c in r22:
    code = int(c['cityCode'])
    if code == 9999 or code not in CBS and code not in loc2unit: unm22[(code, c['cityName'])] += c['validVotes']; continue
    uk = loc2unit.get(code)
    if uk is None:
        k = unit_key(code); 
        if k is None: unm22[(code, c['cityName'])] += c['validVotes']; continue
        uk = 'M:' + k[1] if k[0] == 'M' else ('N:%d' % code if k[0] == 'N' else 'W:' + str(code))
        if uk not in U: unm22[(code, c['cityName'])] += c['validVotes']; continue
    for l, v in c['parties'].items(): V22[uk][l] += v
    R22[uk] += c['validVotes']
print('2022 valid total %d; not placed %d (%s)' % (sum(c['validVotes'] for c in r22), sum(unm22.values()), sorted(unm22.items(), key=lambda t: -t[1])[:4]))
B22 = {'netanyahu': ['מחל', 'ט', 'שס', 'ג'], 'arab': ['ום', 'עם', 'ד']}
# ---- unit records
def tc(s): return re.sub(r"'([A-Z])", lambda m: "'" + m.group(1).lower(), s.title())
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def english(uk):
    k, n = uk.split(':', 1)
    if k == 'M': return eng[n]
    if k == 'N': return tc(CBS[U[uk][0]['code']][2] or U[uk][0]['name'])
    x = U[uk][0]; status = CBS[x['code']][9] or ''
    if status.startswith('מועצה אזורית'): return RC_EN.get(status.replace('מועצה אזורית ', '').strip()) or die('no English name for ' + status)
    return tc(CBS[x['code']][2] or x['name'])
UNITS = []
for uk, xs in U.items():
    v = collections.Counter()
    for x in xs:
        for l, n in x['v'].items(): v[l] += n
    ranked = sorted(((v[l], l) for l in PARTY), reverse=True)
    top, second = ranked[0], ranked[1]
    big = sorted(xs, key=lambda x: -x['valid'])[:3]
    UNITS.append(dict(key=uk, west_bank=uk.startswith('W:'), unincorporated=uk.startswith('N:'), name_he=(uk.split(':', 1)[1] if uk[0] == 'M' else xs[0]['name'] if uk[0] == 'N' else (CBS[xs[0]['code']][9] if (CBS[xs[0]['code']][9] or '').startswith('מועצה אזורית') else xs[0]['name'])), name_en=english(uk) + (' (settlements, approx.)' if uk[0] == 'W' else ' (unincorporated, approx.)' if uk[0] == 'N' else ''),
        reg=sum(x['reg'] for x in xs), ballots=sum(x['ballots'] for x in xs), invalid=sum(x['invalid'] for x in xs), valid=sum(x['valid'] for x in xs), n_loc=len(xs),
        votes={l: v[l] for l in v}, winner=top[1], margin=top[0] - second[0], runner=second[1], v22={l: n for l, n in V22[uk].items()}, valid22=R22[uk],
        top_localities=[dict(name=x['name'], valid=x['valid']) for x in big]))
ids = collections.Counter()
for u in UNITS:
    base = slug(u['name_en']) or 'unit'; ids[base] += 1; u['id'] = base if ids[base] == 1 else '%s-%d' % (base, ids[base])
dups = [k for k, c in ids.items() if c > 1]
print('units', len(UNITS), 'duplicate english slugs:', dups)
mapped = sum(u['valid'] for u in UNITS)
print('mapped valid votes %d, unassigned %d, envelopes %d; total %d' % (mapped, sum(x['valid'] for x in unassigned), sum(x['valid'] for x in env), mapped + sum(x['valid'] for x in unassigned) + sum(x['valid'] for x in env)))
print('winners:', collections.Counter(PARTY[u['winner']][0] for u in UNITS))
print('west bank units:', sum(u['west_bank'] for u in UNITS), 'votes', sum(u['valid'] for u in UNITS if u['west_bank']))
json.dump(dict(units=UNITS, party={l: list(p) for l, p in PARTY.items()}, national={l: nat[l] for l in LETTERS}, envelopes=dict(valid=sum(x['valid'] for x in env), v=dict(sum((collections.Counter(x['v']) for x in env), collections.Counter()))), unassigned=[dict(name=x['name'], valid=x['valid'], reg=x['reg']) for x in unassigned]),
          open(f'{OUT}/units.json', 'w'), ensure_ascii=False)

# ---- geometry per unit
def clip(g, fallback=True):
    c = g.intersection(LAND)
    return c if (not c.is_empty and c.area > 0.2 * g.area) or not fallback else g
muni_union = unary_union(list(POLY.values()))
wb_free = WB.difference(muni_union.buffer(0.0005)).buffer(0)
wb_pts = {}
for uk, xs in U.items():
    if uk[0] != 'W': continue
    for x in xs: wb_pts[x['code']] = (pt(x['code']), uk)
mp = MultiPoint([p for p, _ in wb_pts.values()])
vor = voronoi_diagram(mp, envelope=wb_free.envelope.buffer(0.5))
cells = collections.defaultdict(list)
for cell in vor.geoms:
    for code, (p, uk) in wb_pts.items():
        if cell.contains(p): cells[uk].append(cell.intersection(wb_free)); break
nj = POLY['ללא שיפוט'].buffer(0); npts = {x['code']: pt(x['code']) for uk, xs in U.items() if uk[0] == 'N' for x in xs}
nvor = voronoi_diagram(MultiPoint(list(npts.values())), envelope=nj.envelope.buffer(0.5))
ncell = {}
for cell in nvor.geoms:
    for code, p in npts.items():
        if cell.contains(p): ncell['N:%d' % code] = cell.intersection(nj); break
GEOM = {}
for u in UNITS:
    uk = u['key']
    if uk[0] == 'M':
        g = clip(POLY[uk[2:]])
    elif uk[0] == 'N':
        g = clip(ncell[uk])
    else:
        g = unary_union(cells[uk]).buffer(0)
    parts = [x for x in (list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]) if x.geom_type == 'Polygon' and not x.is_empty]
    GEOM[u['id']] = [p.simplify(0.0006, preserve_topology=True) for p in sorted(parts, key=lambda p: -p.area)]
bad = [u['id'] for u in UNITS if not GEOM[u['id']]]
if bad: die('units with no geometry: %s' % bad)
multi = {u['id']: len(GEOM[u['id']]) for u in UNITS if len(GEOM[u['id']]) > 1}
print('multi-part units:', len(multi), sorted(multi.items(), key=lambda t: -t[1])[:8])
feats = []
for u in UNITS:
    gs = GEOM[u['id']]
    feats.append(dict(type='Feature', id=u['id'], properties=dict(name=u['name_en'], group='municipal', parts=len(gs)),
        geometry=dict(type='MultiPolygon', coordinates=[[[[round(x, 4), round(y, 4)] for x, y in p.exterior.coords]] + [[[round(x, 4), round(y, 4)] for x, y in r.coords] for r in p.interiors] for p in gs])))
json.dump(dict(type='FeatureCollection', features=feats), open(f'{OUT}/geometry-units.geojson', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('geometry bytes', os.path.getsize(f'{OUT}/geometry-units.geojson'))
import statistics
areas = {u['id']: sum(p.area for p in GEOM[u['id']]) for u in UNITS}
dens = {u['id']: u['reg'] / areas[u['id']] for u in UNITS}
m = sum(u['reg'] for u in UNITS) / sum(areas.values())
print('density ratio max/mean %.0fx; smallest 5 areas:' % (max(dens.values()) / m), sorted((round(a, 6), i) for i, a in areas.items())[:5], 'densest:', sorted(dens, key=dens.get)[-3:])

# ---- engine inputs (NZ-style csv)
names_en = [u['name_en'] for u in UNITS]
if len(set(names_en)) != len(names_en): die('duplicate unit names: %s' % [n for n, c in collections.Counter(names_en).items() if c > 1])
with open(f'{OUT}/results.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['electorate', 'kind', 'party', 'candidate', 'margin'])
    for u in UNITS: w.writerow([u['name_en'], 'municipal', 'Other' if u['winner'] == 'ך' else PARTY[u['winner']][0], '', u['margin']])
with open(f'{OUT}/population.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['electorate', 'kind', 'population'])
    for u in UNITS: w.writerow([u['name_en'], 'municipal', u['reg']])
print('registered voters mapped', sum(u['reg'] for u in UNITS), 'of', sum(x['reg'] for x in L26))

# ---- chart inputs: party votes per unit (for the density-vs-vote scatter and grow/shrink bars)
CH = [('Likud','מחל'),('Yashar!','דרך'),('Beyachad','רק'),('Joint List','ודם'),('Democrats','אמת'),("Ra'am",'עם'),('Yisrael Beiteinu','ל'),('Otzma Yehudit','ב'),('UTJ','ג'),('Shas','שס'),('Religious Zionism-Zehut','ט')]
with open(f'{OUT}/unit-votes.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['electorate', 'party_votes'] + [n for n, _ in CH])
    for u in UNITS: w.writerow([u['name_en'], u['valid']] + [u['votes'].get(l, 0) for _, l in CH])

# ---- layer inputs: turnout and bloc swing per unit (Netanyahu bloc = Likud, Shas, UTJ, Religious Zionism, plus Otzma in 2026; Otzma ran inside the 2022 Religious Zionism list, so the blocs are comparable)
AR26 = ['ודם', 'עם']; NB26 = ['מחל', 'ב', 'ג', 'שס', 'ט']; NB22 = ['מחל', 'ט', 'שס', 'ג']
LAY = {}
for u in UNITS:
    nb26 = 100 * sum(u['votes'].get(l, 0) for l in NB26) / u['valid']
    nb22 = (100 * sum(u['v22'].get(l, 0) for l in NB22) / u['valid22']) if u['valid22'] >= 50 else None
    ar26 = 100 * sum(u['votes'].get(l, 0) for l in AR26) / u['valid']
    LAY[u['name_en']] = dict(t=round(100 * u['ballots'] / u['reg'], 2), nb26=round(nb26, 2), ar26=round(ar26, 2), nb22=None if nb22 is None else round(nb22, 2), s=None if nb22 is None else round(nb26 - nb22, 2), v22=u['valid22'])
tv26 = sum(x['valid'] for x in L26 + env); tv22 = sum(c['validVotes'] for c in r22)
nat26 = 100 * sum(nat[l] for l in NB26) / tv26; nat22 = 100 * sum(sum(c['parties'].get(l, 0) for c in r22) for l in NB22) / tv22
turn26 = 100 * sum(x['ballots'] for x in L26 + env) / sum(x['reg'] for x in L26 + env)
print('national Netanyahu-bloc share 2026 %.2f%% 2022 %.2f%%; turnout %.2f%%' % (nat26, nat22, turn26))
nos22 = [n for n, v in LAY.items() if v['s'] is None]
print('units without usable 2022 data:', len(nos22))
json.dump(dict(units=LAY, national=dict(ar26=round(100 * sum(nat[l] for l in AR26) / tv26, 2), nb26=round(nat26, 2), nb22=round(nat22, 2), turnout=round(turn26, 2))), open(f'{OUT}/unit-layers.json', 'w', encoding='utf-8'), ensure_ascii=False)
