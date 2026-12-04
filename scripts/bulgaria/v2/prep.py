import json,csv,sys,numpy as np
from shapely.geometry import shape,mapping,MultiPoint,Point,MultiPolygon
from shapely.ops import voronoi_diagram,unary_union
ne=json.load(open('data/ne_admin1.geojson'))['features']
P={f['properties']['iso_3166_2']:shape(f['geometry']).buffer(0) for f in ne if f['properties']['adm0_a3']=='BGR'}
iso=dict(zip(['%02d'%i for i in range(1,16)],range(1,16)));iso.update({'18':17,'19':18,'20':19,'21':20,'22':21,'26':23,'27':24,'28':25,'29':26,'30':27,'31':28})
geo={k:P['BG-%02d'%v] for k,v in iso.items()}
pts={}
for l in open('data/station-points.txt'):
    d,s=l.split(':');pts[d]=[(23+int(a)/1000,42+int(b)/1000) for a,b in (p.split(',') for p in s.split())]
def split(poly,ids):
    allp=[(p,i) for i in ids for p in pts[i]];u={}
    for p,i in allp:u.setdefault(p,i)
    vor=voronoi_diagram(MultiPoint(list(u)),envelope=poly.buffer(1))
    parts={i:[] for i in ids}
    for c in vor.geoms:
        for p,i in u.items():
            if c.contains(Point(p)):parts[i].append(c);break
    out={i:unary_union(parts[i]).intersection(poly).buffer(0) for i in ids}
    # one connected part per district; give stray fragments to the neighbour they touch most
    for _ in range(3):
        for i in ids:
            g=out[i]
            if g.geom_type!='Polygon':
                gs=sorted(g.geoms,key=lambda p:-p.area);out[i]=gs[0]
                for fr in gs[1:]:
                    j=max((j for j in ids if j!=i),key=lambda j:fr.buffer(1e-4).intersection(out[j]).area)
                    out[j]=unary_union([out[j].buffer(1e-6),fr.buffer(1e-6)]).buffer(-1e-6)
    return out
geo.update(split(P['BG-16'],['16','17']));geo.update(split(P['BG-22'],['23','24','25']))
EN="Blagoevgrad,Burgas,Varna,Veliko Tarnovo,Vidin,Vratsa,Gabrovo,Dobrich,Kardzhali,Kyustendil,Lovech,Montana,Pazardzhik,Pernik,Pleven,Plovdiv City,Plovdiv Region,Razgrad,Ruse,Silistra,Sliven,Smolyan,Sofia 23,Sofia 24,Sofia 25,Sofia Region,Stara Zagora,Targovishte,Haskovo,Shumen,Yambol".split(',')
BG="Благоевград,Бургас,Варна,Велико Търново,Видин,Враца,Габрово,Добрич,Кърджали,Кюстендил,Ловеч,Монтана,Пазарджик,Перник,Плевен,Пловдив град,Пловдив област,Разград,Русе,Силистра,Сливен,Смолян,София 23,София 24,София 25,Софийска област,Стара Загора,Търговище,Хасково,Шумен,Ямбол".split(',')
ids=['%02d'%i for i in range(1,32)]
old={m['id']:m for m in json.load(open('../D.json'))['mirs']}
run=json.load(open('data/runoff.json'))
# --- data gates ---
K=['PB','GERB','PPDB','DPS','VAZ','OTH']
tot=lambda k:sum(old[i][k] for i in list(old))
def gate(n,a,b):
    print('GATE',n,a,b,'OK' if a==b else 'FAIL'); a==b or sys.exit(1)
INDEP=2093   # independent list 22/25, missing from OTH in the old file
for k,v in dict(PB=1444920,GERB=433755,PPDB=408846,DPS=230693,VAZ=137940,NOTA=50733,VOTED=3360330).items(): gate('April '+k,tot(k),v)
gate('April valid party votes (with independent)',sum(tot(k) for k in K)+INDEP,3240156)
gate('April registered',sum(old[i]['REG'] for i in ids),6575151)
for n,j,v in(('Gurov',0,750251),('Yotova',1,1093852),('None',2,56080)): gate('Runoff '+n,sum(r[j] for r in run.values()),v)
gate('districts',sorted(geo),ids)
a=sum(g.area for g in geo.values());gate('area vs provinces',round(a,2),round(sum(P.values(),start=next(iter(P.values()))).area if False else unary_union(list(P.values())).area,2))
feats=[{"type":"Feature","id":'b%s'%i,"properties":{"name":EN[n],"bg":BG[n],"mir":i},"geometry":mapping(MultiPolygon([geo[i]]))} for n,i in enumerate(ids)]
json.dump({"type":"FeatureCollection","features":feats},open('data/geometry.geojson','w'),ensure_ascii=False)
def w(fn,head,rows):
    c=csv.writer(open('data/'+fn,'w',newline=''));c.writerow(head);c.writerows(rows)
w('population.csv',['electorate','kind','population'],[[EN[n],k,old[i]['REG']] for k in('general','runoff') for n,i in enumerate(ids)])
PK=['Progressive Bulgaria','GERB–SDS','PP–DB','DPS','Vazrazhdane'];res=[]
for n,i in enumerate(ids):
    v=[old[i][k] for k in K[:5]];s=sorted(v,reverse=True);res.append([EN[n],'general',PK[v.index(s[0])],'',s[0]-s[1]])
for n,i in enumerate(ids):
    g,y,_=run[i][:3];res.append([EN[n],'runoff','Yotova' if y>g else 'Gurov','',abs(y-g)])
w('results.csv',['electorate','kind','party','candidate','margin'],res)
for i in ids: print(i,EN[int(i)-1],round(geo[i].area*9100),'km2',geo[i].geom_type,end='; ')
