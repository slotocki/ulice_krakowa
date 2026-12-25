"""MSIP address points for streets whose proper name is a type word; test of the evidence link form."""
from common import *
import fetch_msip as fm, requests, urllib.parse
def link(n): return fm.A + '1/query?' + urllib.parse.urlencode({'where': f"ulica='{n}'", 'outFields': 'ulica,ul_id', 'returnGeometry': 'false', 'f': 'pjson'})
if __name__ == '__main__':
    p = CACHE / 'msip_addr_typewords.json'
    if not p.exists():
        fs = sum((fm.get(0, where=f"ulica='{n}'") for n in ('Osiedle', 'Zaułek', 'Szlak', 'Pasternik')), [])
        dump(p, {'source_url': fm.A + '0/query', 'accessed_at': now(), 'features': fs})
    seen = {}
    for f in load(p)['features']: seen.setdefault(f['properties']['ulica'], []).append((f['properties']['adr_nr'], f['properties']['adres']))
    for n, v in seen.items(): print(n, len(v), v[:5])
    print(link('Most Dębnicki'), requests.get(link('Most Dębnicki'), headers=UA, timeout=60).text[-200:])
