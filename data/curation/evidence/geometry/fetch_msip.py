"""MSIP Krakow: full street axis layer (Adresy_Ulice/1)."""
from common import *
import requests
A = 'https://msip.um.krakow.pl/arcgis/rest/services/Obserwatorium/Adresy_Ulice/MapServer/'
def get(l, **p):
    r = requests.get(A + f'{l}/query', params={'f': 'geojson', 'outFields': '*', 'outSR': 4326, **p}, headers=UA, timeout=120)
    time.sleep(1.1); d = r.json()
    if 'error' in d: raise SystemExit(d['error'])
    return d['features']
if __name__ == '__main__':
    fn = CACHE / 'msip_streets.json'
    if not fn.exists():
        fs, last = [], -1
        while True:
            b = get(1, where=f'objectid>{last}', orderByFields='objectid', resultRecordCount=1000)
            if not b: break
            fs += b; last = max(f['properties']['objectid'] for f in b)
        dump(fn, {'source_url': A + '1/query', 'accessed_at': now(), 'type': 'FeatureCollection', 'features': fs})
    d = load(fn)['features']; print(len(d), len({f['properties']['ulica'] for f in d}))
