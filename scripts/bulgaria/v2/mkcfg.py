import json,os
base=dict(state=dict(name="Bulgaria",abbr="BG",fips="",people="Bulgarians"),geometry=dict(file="../data/geometry.geojson"),
 population=dict(format="nz",file="../data/population.csv"),results=dict(file="../data/results.csv"),projection=dict(lon0=25.4,lat0=42.75),
 hex=dict(unit=10000,seed=1,warp_grid=0.008,warp_passes=9),lens=dict(start_county="Sofia 23",spacing=0.9,scale="auto"),template="nz.template.html",kind_label="Electoral district",units_label="districts")
def c(layer,office,date,parties):
    d=dict(base,id='bg-2026-'+layer,layer=layer,race=dict(office=office,date=date),parties=parties,candidates=dict(a=dict(name=parties[0]['name'],ramp='red'),b=dict(name=parties[1]['name'],ramp='blue')),
      text=dict(source="SOURCE_PLACEHOLDER",vocab=dict(unit="district",units="districts",measure="registered voters")))
    os.makedirs(layer,exist_ok=True);json.dump(d,open(layer+'/config.json','w'),ensure_ascii=False,indent=1)
def p(n,k,l,d):return dict(name=n,key=k,light=l,dark=d)
c('general','parliamentary election','April 19, 2026',[p('Progressive Bulgaria','pb','#c8323c','#e0545c'),p('GERB–SDS','gerb','#2f6fb5','#4a8de0'),p('PP–DB','ppdb','#e0a010','#eeb52a'),p('DPS','dps','#7b4fa6','#9b72c9'),p('Vazrazhdane','vaz','#8a6a45','#b08a5f')])
c('runoff','presidential runoff','November 1, 2026',[p('Yotova','yot','#c8323c','#e0545c'),p('Gurov','gur','#2f6fb5','#4a8de0')])
for layer,pk in(('general',[['Progressive Bulgaria','Progressive Bulgaria','PB'],['GERB–SDS','GERB–SDS','GERB'],['PP–DB','PP–DB','PP–DB'],['DPS','DPS','DPS'],['Vazrazhdane','Vazrazhdane','Vazr.'],['Other','Other','Other']]),('runoff',[['Yotova','Yotova','Yotova'],['Gurov','Gurov','Gurov'],['None','None','None of them']])):
    d=json.load(open(layer+'/config.json'));d['charts']=dict(votes='../data/votes-%s.csv'%layer,pickers=pk);json.dump(d,open(layer+'/config.json','w'),ensure_ascii=False,indent=1)
