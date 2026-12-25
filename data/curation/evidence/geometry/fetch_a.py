"""Task A evidence: MSIP address points and OSM ways/addresses/admin boundaries for the split streets."""
from groups import *
import fetch_msip as fm, requests
S = [f for f in streets() if f['geometry']['type'] == 'MultiLineString' and len(groups(f['geometry'])[1]) > 1]
NAMES = {f['properties']['id']: tr(f['properties'], 'name') for f in S}
MSN = {'generala_michala_karaszewicza_tokarzewskiego': 'gen. Michała Karaszewicza-Tokarzewskiego', 'jana_pawla_ii': 'Aleja Jana Pawła II'}
def overpass(q, fn):
    p = CACHE / fn
    if p.exists(): return
    for u in ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'] * 2:
        try:
            r = requests.post(u, data={'data': '[out:json][timeout:170];' + q}, headers=UA, timeout=200)
            if r.ok and r.headers.get('content-type', '').startswith('application/json'):
                d = r.json()
                if d.get('elements'):
                    d['source_url'] = u; d['query'] = q; d['accessed_at'] = now(); dump(p, d); print(fn, len(d['elements'])); return
            print(fn, u, r.status_code, r.text[:200])
        except Exception as e: print(fn, u, e)
        time.sleep(8)
if __name__ == '__main__':
    p = CACHE / 'msip_addresses.json'
    if not p.exists():
        fs = []
        for i, n in NAMES.items():
            n = MSN.get(i, n)
            b = fm.get(0, where="ulica='%s'" % n.replace("'", "''"), resultRecordCount=1000); fs += b
            print(n, len(b))
        dump(p, {'source_url': fm.A + '0/query', 'accessed_at': now(), 'type': 'FeatureCollection', 'features': fs})
    B = '49.90,19.70,50.20,20.30'
    rx = '|'.join(sorted({re.escape(n) for n in NAMES.values()} | {'główna', 'Główna', 'Plac Jana Pawła II', 'Świętego Jana Pawła II'}))
    overpass(f'(way["highway"]["name"~"^((ulica|Ulica|aleja|Aleja|plac|Plac) )?({rx})$"]({B}););out tags geom;', 'osm_ways.json'); time.sleep(5)
    overpass(f'(nwr["addr:street"~"^({rx})$"]({B}););out tags center;', 'osm_addresses.json'); time.sleep(5)
    overpass(f'(rel["boundary"="administrative"]["admin_level"~"^(7|8)$"]["name"](49.965,19.79,50.13,20.22););out geom;', 'osm_admin.json')
