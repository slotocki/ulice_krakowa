"""Fetch OSM objects (full geometry) for Krakow used as evidence for landmark points."""
import requests, time, json, os, sys
B='49.96,19.78,50.14,20.23'
Q={
'green':f'''(nwr["name"]["leisure"~"^(park|garden|nature_reserve|common|recreation_ground)$"]({B});nwr["name"]["landuse"~"^(forest|grass|meadow|recreation_ground|village_green)$"]({B});nwr["name"]["natural"]({B});nwr["name"]["boundary"="protected_area"]({B});nwr["name"]["place"~"square|locality"]({B});nwr["name"~"Bulwar|Planty|Skwer|Park |Las ",i]({B}););''',
'places':f'''(nwr["name"]["place"]({B});nwr["name"]["landuse"~"residential|commercial|retail"]({B});rel["name"]["boundary"="administrative"]["admin_level"~"9|10|11"]({B}););''',
'bridges':f'''(nwr["man_made"="bridge"]({B});nwr["bridge:name"]({B});way["bridge"]["name"]({B});way["bridge"]["railway"]({B});nwr["name"~"Most |Kładka|Kładki|Estakada|Wiadukt",i]({B}););''',
'addr':f'''(nwr["addr:place"]({B}););''',
}
H={'User-Agent':'street-names-research/1.0'}
for k,q in Q.items():
    fn=f'cache/osm_{k}.json'
    if os.path.exists(fn): continue
    for url in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']*2:
        out='out center tags;' if k=='addr' else 'out geom;'
        try:
            r=requests.post(url,data={'data':'[out:json][timeout:170];'+q+out},headers=H,timeout=200)
            if r.ok and r.headers.get('content-type','').startswith('application/json'):
                d=r.json()
                if d.get('elements'):
                    open(fn,'w',encoding='utf8').write(json.dumps(d,ensure_ascii=False)); print(k,len(d['elements']),url); break
            print(k,url,r.status_code,r.text[:200])
        except Exception as e: print(k,url,e)
        time.sleep(8)
    time.sleep(5)
