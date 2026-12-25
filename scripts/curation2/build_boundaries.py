"""Warstwa dzielnic i granicy miasta z urzedowych danych MSIP (EPSG:2178 -> WGS84). Wynik: data/curation/evidence/geometry/release/*.geojson"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
from shapely.geometry import shape, mapping
from shapely import set_precision, transform, make_valid
import math, numpy as np
def inv2000(E, N):
    a, f = 6378137.0, 1 / 298.257222101; n = f / (2 - f); A = a / (1 + n) * (1 + n**2 / 4 + n**4 / 64); k0, E0, l0 = .999923, 7500000.0, math.radians(21)
    b = [n / 2 - 2 * n**2 / 3 + 37 * n**3 / 96, n**2 / 48 + n**3 / 15, 17 * n**3 / 480]; d = [2 * n - 2 * n**2 / 3 - 2 * n**3, 7 * n**2 / 3 - 8 * n**3 / 5, 56 * n**3 / 15]
    x, y = N / (k0 * A), (E - E0) / (k0 * A)
    xi = x - sum(b[j] * math.sin(2 * (j + 1) * x) * math.cosh(2 * (j + 1) * y) for j in range(3)); eta = y - sum(b[j] * math.cos(2 * (j + 1) * x) * math.sinh(2 * (j + 1) * y) for j in range(3))
    chi = math.asin(math.sin(xi) / math.cosh(eta)); phi = chi + sum(d[j] * math.sin(2 * (j + 1) * chi) for j in range(3)); return math.degrees(l0 + math.atan2(math.sinh(eta), math.cos(xi))), math.degrees(phi)
def conv(g): return transform(shape(g).simplify(1.0), lambda c: np.array([inv2000(*p) for p in c]))
def rnd(o): return [rnd(x) for x in o] if isinstance(o, (list, tuple)) else round(o, 6)
SRC = ROOT / 'data/curation/patches/S06/r02/source/extracted'; OUT = ROOT / 'data/curation/evidence/geometry/release'; OUT.mkdir(parents=True, exist_ok=True)
J = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
if __name__ == '__main__':
    D = J(SRC / 'Dzielnice_MapServer_5.geojson')['features']; old = J(ROOT / 'data/krakow_districts.geojson'); print(D[0]['properties'])
    if '--list' in sys.argv: print(old['features'][0]['properties'], J(ROOT / 'data/krakow_border.geojson').get('type')); sys.exit()
    k = sys.argv[1]; by = {str(f['properties'][k]): conv(f['geometry']) for f in D}; print(sorted(by))
    for f in old['features']:
        g = by[str(f['properties'][sys.argv[2]])]; iou = shape(f['geometry']).buffer(0).intersection(g.buffer(0)).area / shape(f['geometry']).buffer(0).union(g.buffer(0)).area
        print(f['properties'].get('roman'), 'IoU', round(iou, 3)); f['geometry'] = {'type': g.geom_type, 'coordinates': rnd(mapping(g)['coordinates'])}
    (OUT / 'krakow_districts.geojson').write_text(json.dumps(old, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    b = J(ROOT / 'data/krakow_border.geojson'); c = conv(J(SRC / 'Granice_miasta_MapServer_6.geojson')['features'][0]['geometry']); tgt = b['features'][0] if b['type'] == 'FeatureCollection' else b
    print('granica przed', tgt['geometry']['type'] if 'geometry' in tgt else tgt['type'], '->', c.geom_type)
    geo = {'type': c.geom_type, 'coordinates': rnd(mapping(c)['coordinates'])}
    if 'geometry' in tgt: tgt['geometry'] = geo
    else: tgt.update(geo)
    (OUT / 'krakow_border.geojson').write_text(json.dumps(b, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for p in OUT.glob('*.geojson'): print(p.name, p.stat().st_size, 'poprzednio', (ROOT / 'data' / p.name).stat().st_size)
