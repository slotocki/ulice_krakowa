"""Shared helpers. Metric work uses the S06 r01/r02 kernel (EPSG:2180, segment-preserving, no union)."""
import sys, json, importlib.util, datetime, time, re, unicodedata
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CUR = ROOT / 'data/curation'
R01, R02 = CUR / 'patches/S06/r01', CUR / 'patches/S06/r02'
CACHE = HERE / 'cache'
SRC = CUR / 'patches/S03-MIGRATION/entry/frozen_inputs/data/krakow_streets.geojson'
sys.path.insert(0, str(R01 / 'vendor')); sys.path.insert(0, str(ROOT / 'scripts'))
_s = importlib.util.spec_from_file_location('r01_kernel', R01 / 'gis_audit.py')
k = importlib.util.module_from_spec(_s); _s.loader.exec_module(k)
import pyproj
from shapely.geometry import shape
from shapely.ops import transform, unary_union
TO2180 = pyproj.Transformer.from_crs(2178, 2180, always_xy=True)
def load(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def dump(p, v): Path(p).write_text(json.dumps(v, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
def streets(): return load(SRC)['features']
def results():
    return {r['record_ref']: r for r in map(json.loads, (R02 / 'output/results.jsonl').read_text(encoding='utf8').splitlines())}
def layers():
    e = R02 / 'source/extracted'
    d = [(int(f['properties']['id_dzielni']), transform(TO2180.transform, shape(f['geometry'])))
         for f in sorted(load(e / 'Dzielnice_MapServer_5.geojson')['features'], key=lambda f: f['properties']['id_dzielni'])]
    c = transform(TO2180.transform, shape(load(e / 'Granice_miasta_MapServer_6.geojson')['features'][0]['geometry']))
    return d, c, (unary_union([g for _, g in d]), unary_union([g.boundary for _, g in d]))
def tr(p, key, l='pl'):
    v = p.get(key); return v.get(l, '') if isinstance(v, dict) else str(v or '')
UA = {'User-Agent': 'street-names-research/1.0'}
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def norm(s):
    s = unicodedata.normalize('NFKD', (s or '').lower().replace('ł', 'l'))
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', ''.join(c for c in s if not unicodedata.combining(c))).split())
