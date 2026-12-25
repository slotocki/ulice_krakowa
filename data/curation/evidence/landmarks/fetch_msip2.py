from fetch_msip import *
A=R+'Adresy_Ulice/MapServer/'
def names(l):
    s=set()
    for c in ['Osiedle','os.','Bulwar','Most','Park','Planty','Skwer','Estakada','Kładka','Wiadukt','Błonia','Las','Uroczysko','Skałki','Zaułek','Rondo','Plac','Zalew','Ogród','Kładki']:
        d=get(A+f'{l}/query',{'f':'json','where':f"ulica LIKE '{c}%'",'outFields':'ulica','returnDistinctValues':'true','returnGeometry':'false'})
        s|={f['attributes']['ulica'] for f in d.get('features',[])}
    return sorted(s)
def byname(l,fn):
    if os.path.exists(fn): return
    ns=names(l); fs=[]
    for i in range(0,len(ns),1):
        n=ns[i].replace("'","''")
        d=get(A+f'{l}/query',{'f':'geojson','where':f"ulica='{n}'",'outFields':'*','returnGeometry':'true','outSR':'4326'})
        b=d.get('features',[])
        if len(b)>=1000: print('TRUNC',n)
        fs+=b
    json.dump({'type':'FeatureCollection','source_url':A+f'{l}/query','features':fs},open(fn,'w',encoding='utf8'),ensure_ascii=False); print(fn,len(ns),len(fs)); print([n for n in ns if not n.startswith(('Skwer','Plac','Rondo'))])
byname(1,'cache/msip_streets_named.json')
fn='cache/msip_zzm_green.json'
if not os.path.exists(fn):
    u=R+'ZZM_MIASTO_W_ZIELENI_2017_2030/MapServer/6/query'; fs=[];o=0
    while True:
        b=get(u,{'f':'geojson','where':f'FID>={o} AND FID<{o+500}','outFields':'*','returnGeometry':'true','outSR':'4326'}).get('features',[])
        if not b: break
        fs+=b;o+=500
    json.dump({'type':'FeatureCollection','source_url':u,'features':fs},open(fn,'w',encoding='utf8'),ensure_ascii=False); print(fn,len(fs))
byname(0,'cache/msip_addr_estates.json')
