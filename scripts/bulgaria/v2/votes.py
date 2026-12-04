import json,csv
EN=[f['properties']['name'] for f in json.load(open('data/geometry.geojson'))['features']]
old={m['id']:m for m in json.load(open('../D.json'))['mirs']};run=json.load(open('data/runoff.json'))
G=['Progressive Bulgaria','GERB–SDS','PP–DB','DPS','Vazrazhdane','Other'];K=['PB','GERB','PPDB','DPS','VAZ','OTH']
def w(fn,cols,rows):
    c=csv.writer(open('data/'+fn,'w',newline=''));c.writerow(['electorate','party_votes']+cols);c.writerows(rows)
rows=[]
for n,i in enumerate(['%02d'%x for x in range(1,32)]):
    v=[old[i][k] for k in K];v[5]+=2093 if i=='22' else 0;rows.append([EN[n],sum(v)]+v)
assert sum(r[1] for r in rows)+sum(old['32'][k] for k in K)==3240156
w('votes-general.csv',G,rows)
rows=[]
for n,i in enumerate(['%02d'%x for x in range(1,32)]):
    g,y,no=run[i][:3];rows.append([EN[n],g+y+no,y,g,no])
w('votes-runoff.csv',['Yotova','Gurov','None'],rows)
print('votes ok')
