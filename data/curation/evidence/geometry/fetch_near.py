"""MSIP axes and address points around groups lacking a same-named MSIP axis; OSM enclosing areas for alleys/squares."""
from osm_evidence import *
import fetch_msip as fm
from fetch_a import overpass
if __name__ == '__main__':
    p = CACHE / 'msip_near_groups.json'
    if not p.exists():
        out = []
        for f in streets():
            if f['geometry']['type'] != 'MultiLineString' or len(groups(f['geometry'])[1]) < 2: continue
            for a in analyse(f):
                if any(s[1] <= 15 for s in a['same']) or 'karaszewicza' in f['properties']['id']: continue
                b = shape(k.geographic(a['u'].buffer(100))).bounds
                q = dict(geometry='%f,%f,%f,%f' % b, geometryType='esriGeometryEnvelope', inSR=4326, spatialRel='esriSpatialRelIntersects')
                ad = fm.get(0, **q); ax = fm.get(1, **q)
                near = sorted((round(k.metric(shape(x['geometry'])).distance(a['u'])), x['properties']['ulica'], x['properties']['adr_nr'], x['properties']['msc_nazwa']) for x in ad)
                axes = sorted((round(k.metric(shape(x['geometry'])).distance(a['u'])), x['properties']['ulica']) for x in ax if x['geometry'])
                out.append({'legacy_id': f['properties']['id'], 'length_m': round(a['length'], 1), 'bbox': b, 'accessed_at': now(), 'addresses': near, 'axes': axes})
        dump(p, {'source_url': fm.A, 'items': out})
    for x in load(p)['items']: print(x['legacy_id'], x['length_m'], 'ADR', x['addresses'][:8], 'AX', x['axes'][:8])
    overpass('(' + ''.join(f'way(around:60,{y},{x})["highway"]["name"];way(around:400,{y},{x})[~"^(landuse|leisure|amenity)$"~"cemetery|park|university|place_of_worship|grave_yard"]["name"];rel(around:400,{y},{x})[~"^(landuse|leisure|amenity)$"~"cemetery|park|university|place_of_worship"]["name"];' for x, y in [(19.96223,50.03727),(19.95593,50.07333),(19.92844,50.09845),(19.93608,50.01414),(19.90464,50.02762)]) + ');out geom;', 'osm_enclosing.json')
