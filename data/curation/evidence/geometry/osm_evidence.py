"""Per group: OSM ways with the same name touching the group, whole connected street, its admin units and addresses."""
from compare import *
from shapely.geometry import LineString, Point
from shapely.ops import polygonize
D, CITY, CTX = layers()
W = [(e['id'], e['tags'], k.metric(LineString([(p['lon'], p['lat']) for p in e['geometry']]))) for e in load(CACHE / 'osm_ways.json')['elements'] if len(e.get('geometry', [])) > 1]
def bnd():
    out = []
    for e in load(CACHE / 'osm_admin.json')['elements']:
        ls = [LineString([(p['lon'], p['lat']) for p in m['geometry'] if p]) for m in e.get('members', []) if m['type'] == 'way' and len([p for p in m.get('geometry') or [] if p]) > 1]
        if ls: out.append((e['id'], e['tags']['admin_level'], e['tags']['name'], unary_union([k.metric(p) for p in polygonize(unary_union(ls))])))
    return out
BND = bnd()
ADR = []
for e in load(CACHE / 'osm_addresses.json')['elements']:
    c = e.get('center', e)
    if 'lon' in c: ADR.append((e['tags'].get('addr:street'), e['tags'].get('addr:city'), e['tags'].get('addr:housenumber'), k.metric(Point(c['lon'], c['lat']))))
MADR = [(f['properties']['ulica'], f['properties']['adr_nr'], k.metric(shape(f['geometry']))) for f in load(CACHE / 'msip_addresses.json')['features'] if f['geometry']]
def street(u, name):
    """same-named OSM ways within 3 m of the group, extended by connected same-named ways"""
    n = norm(name); c = [w for w in W if norm(re.sub(r'(?i)^(ulica|aleja|plac) ', '', w[1]['name'])) == n]
    got = [w for w in c if w[2].distance(u) < 3]; seen = {w[0] for w in got}; q = list(got)
    while q:
        x = q.pop()
        for w in c:
            if w[0] not in seen and w[2].distance(x[2]) < 30: seen.add(w[0]); got.append(w); q.append(w)
    return got
def info(u, name):
    g = street(u, name)
    if not g: return None
    s = unary_union([w[2] for w in g]); near = [w for w in g if w[2].distance(u) < 3]
    adm = {(l, n, i): round(s.intersection(p).length) for i, l, n, p in BND if s.intersects(p) and s.intersection(p).length > .5}
    nn = norm(name)
    ad = collections.Counter(c for a, c, h, p in ADR if norm(a) == nn and p.distance(s) < 80)
    mad = sum(1 for a, h, p in MADR if norm(re.sub('^Aleja ', '', a)) == nn and p.distance(u) < 80)
    return {'names': sorted({w[1]['name'] for w in near}), 'near': [w[0] for w in near], 'hw': sorted({w[1]['highway'] for w in near}), 'len': round(s.length), 'in_city': round(s.intersection(CITY).length), 'admin': adm, 'addr': dict(ad), 'msip_addr': mad}
if __name__ == '__main__':
    for f in streets():
        if f['geometry']['type'] != 'MultiLineString' or len(groups(f['geometry'])[1]) < 2: continue
        print(f['properties']['id'])
        for a in analyse(f): print('  ', round(a['length']), round(a['dist']), [s[1:] for s in a['same']], info(a['u'], tr(f['properties'], 'name')))
