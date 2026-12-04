"""Data gates for T&T. Official EBC figures replace the old page's figures; every correction is logged."""
import json,re,csv,sys,math
from shapely.geometry import Polygon,MultiPolygon,mapping
old=open('../src.html',encoding='utf-8').read()
live=open('data/previous-page.html',encoding='utf-8').read()
def grab(s,n): return json.JSONDecoder().raw_decode(s[s.index('{',s.index('const %s='%n)):])[0]
R=grab(live,'RES');G=grab(live,'GEO')
norm=lambda x:re.sub(r'[^a-z]','',x.lower())
byn={norm(r['n']):k for k,r in R.items()}
def gate(n,a,b):
    print('GATE',n,a,b,'OK' if a==b else 'FAIL')
    if a!=b: sys.exit(1)
UNCFIRST=set('BSJ CNC CNE CGE CGW CVN CVS CMZ FZB MYO MGT NPA OPE OPW PAP PCT SPA SAG TBQ'.split())
Y20={}
for l in open('data/results2020.txt'):
    k,v,t=l.strip().split('|');v=list(map(int,v.split()));rj,T=map(int,t.split())
    gate('2020 '+k,sum(v)+rj,T)
    pnm,unc=(v[0],v[2]) if k=='LBW' else (v[0],None) if k in('TBE','TBW') else (v[1],v[0]) if k in UNCFIRST else (v[0],v[1])
    Y20[k]=dict(unc=unc,pnm=pnm,valid=sum(v),rej=rj)
gate('2020 valid',sum(y['valid'] for y in Y20.values()),656892);gate('2020 rejected',sum(y['rej'] for y in Y20.values()),1785)
OLDNAME={'ARO':'Arouca/Maloney','DBO':'D’Abadie/O’Meara','LBW':'Lopinot/Bon Air West','PAP':'Pointe-a-Pierre','SJP':'St. Joseph'}
U={};log=[]
for l in open('data/final2025.txt',encoding='utf-8'):
    n,v,t=l.strip().split('|');v=list(map(int,v.split()));valid,rej,el=map(int,t.split());k=byn[norm(n)]
    gate(k+' candidates add to valid',sum(v),valid)
    C=R[k]['c'];rem=list(range(len(v)));m={}
    for c in sorted(C,key=lambda c:-c['v']):
        i=min(rem,key=lambda i:abs(v[i]-c['v']));rem.remove(i);m[i]=c
    cand=sorted(([m[i]['n'],m[i]['p'],v[i]] for i in range(len(v))),key=lambda c:-c[2])
    for i in range(len(v)):
        if v[i]!=m[i]['v']: log.append('%s, %s (%s): %s votes, was %s'%(n,m[i]['n'],m[i]['p'],format(v[i],','),format(m[i]['v'],',')))
    if rej!=R[k]['rj']: log.append('%s rejected ballots: %d, was %d'%(n,rej,R[k]['rj']))
    P={p:sum(c[2] for c in cand if c[1]==p) for p in('UNC','PNM','TPP')};P['Other']=valid-sum(P.values())
    y=Y20[k];sw=None
    if y['unc'] is not None and P['UNC'] and P['PNM']:
        sw=((P['UNC']-P['PNM'])/valid-(y['unc']-y['pnm'])/y['valid'])*50
        for p,key in(('UNC','unc'),('PNM','pnm')):
            c=[c for c in R[k]['c'] if c['p']==p][0]
            if c['d'] is not None and c['v']-c['d']!=y[key]: log.append('%s 2020 %s votes: %s, was %s'%(n,p,format(y[key],','),format(c['v']-c['d'],',')))
    w20='PNM' if y['unc'] is None or y['pnm']>y['unc'] else 'UNC'
    if k=='TBE': w20='PNM'
    U[k]=dict(name=n,el=el,valid=valid,rej=rej,ballots=valid+rej,P=P,cand=cand,win=cand[0][1],margin=cand[0][2]-cand[1][2],w20=w20,sw=sw,old=OLDNAME.get(k),island=G['island'][k],y=y)
# candidate table: change in each party's votes against the same area name in 2020 (Appendix VII party labels), and who held the seat
M={l.split('|')[0]:[x.split() for x in l.strip().split('|')[1].split(',') if x] for l in open('data/minor2020.txt')}
WIN={x.split(' ',1)[0]:x.split(' ',1)[1] for x in open('data/winners2020.txt').read().strip().split(',')}
gate('2020 labels cover',sorted(M),sorted(U));gate('2020 winners cover',sorted(WIN),sorted(U))
for k,u in U.items():
    y=u['y'];P20={p:int(v) for p,v in M[k] if p!='IND'}
    gate('2020 labelled votes '+k,sorted([int(v) for p,v in M[k]]+[y[x] for x in('unc','pnm') if y[x] is not None]),sorted(map(int,next(l for l in open('data/results2020.txt') if l.startswith(k+'|')).split('|')[1].split())))
    for p,x in(('UNC','unc'),('PNM','pnm')):
        if y[x] is not None: P20[p]=y[x]
    old={(c['p'],c['n']):c for c in R[k]['c']}
    for c in u['cand']:
        n,p,v=c[:3];d=v-P20[p] if p in P20 else None;o=old[(p,n)]
        if p not in('UNC','PNM') and o['d'] is not None and o['v']-o['d']!=P20.get(p): log.append('%s 2020 %s votes: %s, was %s'%(u['name'],p,P20.get(p),o['v']-o['d']))
        c+=[d,norm(WIN[k]) in norm(n)]
        if c[-1]!=bool(o['i']): log.append('%s, %s (%s): %s as the 2020 winner, was %s' % (u['name'],n,p,'marked' if c[-1] else 'not marked','unmarked' if c[-1] else 'marked'))
S=lambda f:sum(f(u) for u in U.values())
gate('units',len(U),41);gate('electors',S(lambda u:u['el']),1153875);gate('valid',S(lambda u:u['valid']),620262)
gate('rejected',S(lambda u:u['rej']),2025);gate('ballots',S(lambda u:u['ballots']),622287)
gate('UNC',S(lambda u:u['P']['UNC']),335201);gate('PNM',S(lambda u:u['P']['PNM']),224446);gate('TPP',S(lambda u:u['P']['TPP']),13857)
import collections
gate('seats',dict(collections.Counter(u['win'] for u in U.values())),{'UNC':26,'PNM':13,'TPP':2})
gate('2020 seats',dict(collections.Counter(u['w20'] for u in U.values())),{'PNM':22,'UNC':19})
# geometry: previous page's outlines (planar, about 1 unit per km) mapped to pseudo lon/lat
def rings(d):
    for sub in re.findall(r'M[^MZ]*Z?',d):
        p=[tuple(map(float,q.split(','))) for q in re.findall(r'-?[\d.]+,-?[\d.]+',sub)]
        if len(p)>2: yield p
polys={}
for k in U:
    ps=[Polygon(r).buffer(0) for r in rings(G['outlines'][k])]
    ps=[g for p in ps for g in getattr(p,'geoms',[p]) if g.area>0.05]
    polys[k]=ps
unit_km=math.sqrt(sum(G['area'].values())/sum(p.area for ps in polys.values() for p in ps))
print('km per drawing unit %.4f'%unit_km)
ll=lambda x,y:(-62.0+x*unit_km/(111.32*math.cos(math.radians(10.7))),11.4-y*unit_km/110.57)
from shapely.ops import transform
feats=[{"type":"Feature","id":k,"properties":{"name":U[k]['name']},"geometry":mapping(MultiPolygon([transform(lambda x,y,z=None:ll(x,y) if not hasattr(x,'__len__') else tuple(zip(*[ll(a,b) for a,b in zip(x,y)])),p) for p in polys[k]]))} for k in U]
json.dump({"type":"FeatureCollection","features":feats},open('data/geometry.geojson','w'),ensure_ascii=False)
def w(fn,head,rows):
    c=csv.writer(open('data/'+fn,'w',newline='',encoding='utf-8'));c.writerow(head);c.writerows(rows)
w('population.csv',['electorate','kind','population'],[[u['name'],k,u[f]] for k,f in(('electors','el'),('ballots','ballots')) for u in U.values()])
w('results.csv',['electorate','kind','party','candidate','margin'],[[u['name'],k,u['win'],u['cand'][0][0],u['margin']] for k in('electors','ballots') for u in U.values()])
w('votes.csv',['electorate','party_votes','UNC','PNM','TPP','Other'],[[u['name'],u['valid']]+[u['P'][p] for p in('UNC','PNM','TPP','Other')] for u in U.values()])
json.dump(U,open('data/tt.json','w'),ensure_ascii=False,indent=0);json.dump(log,open('data/corrections.json','w'),ensure_ascii=False,indent=1)
print(len(log),'corrections');print('\n'.join(log))
def unit(f,N=218):
    v=[u[f] for u in U.values()];t=sum(v)
    ok=[n for n in range(int(t/N*.9),int(t/N*1.1)) if sum(max(1,round(x/n)) for x in v)==N]
    if not ok: sys.exit('no integer unit gives %d hexes for %s'%(N,f))
    return ok[len(ok)//2]
import os
for layer,f,measure,source in(('electors','el','registered electors','x'),('ballots','ballots','ballots cast','x')):
    cfg=dict(id='tt-2025-'+layer,layer=layer,state=dict(name="Trinidad and Tobago",abbr="TT",fips="",people="electors"),
      geometry=dict(file="../data/geometry.geojson"),population=dict(format="nz",file="../data/population.csv"),results=dict(file="../data/results.csv"),
      projection=dict(lon0=-61.2,lat0=10.7),hex=dict(unit=unit(f),seed=1,warp_grid=0.01,warp_passes=9),
      lens=dict(start_county="Port of Spain South",spacing=0.9,scale="auto",landmasses=True,state_buffer=0.003),
      template="nz.template.html",kind_label="Constituency",units_label="constituencies",race=dict(office="general election",date="April 28, 2025"),
      parties=[dict(name=n,key=n.lower(),light=l,dark=d) for n,l,d in(('UNC','#e3b13a','#e8b94a'),('PNM','#c4454f','#d4575f'),('TPP','#2a9d8f','#35b0a1'))],
      candidates=dict(a=dict(name='UNC',ramp='blue'),b=dict(name='PNM',ramp='red')),
      text=dict(source="SOURCE_PLACEHOLDER",vocab=dict(unit="constituency",units="constituencies",measure=measure)),
      charts=dict(votes='../data/votes.csv',pickers=[[p,p,p] for p in('UNC','PNM','TPP','Other')]))
    os.makedirs(layer,exist_ok=True);json.dump(cfg,open(layer+'/config.json','w'),ensure_ascii=False,indent=1);print(layer,'unit',cfg['hex']['unit'])
