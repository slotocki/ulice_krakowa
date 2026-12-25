"""Pakiety do wyszukania w internecie: homonimy (PAT-n) i miejsca bez potwierdzonego polozenia (LOC-n) -> data/curation/evidence/web/packs"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
R = Path(__file__).resolve().parents[2]; J = lambda p: json.loads((R / p).read_text(encoding='utf-8')); O = R / 'data/curation/evidence/web'; (O / 'packs').mkdir(parents=True, exist_ok=True); (O / 'out').mkdir(exist_ok=True)
feats = {f"{c}:{f['properties']['id']}": f for c in ('streets', 'landmarks') for f in J(f'data/krakow_{c}.geojson')['features']}
H = [r for r, f in feats.items() if 'homonym_risk' in (f['properties'].get('flags') or [])]
P = [r for r, f in feats.items() if 'position_unverified' in (f['properties'].get('flags') or [])] + ['streets:turzymy_marii', 'streets:krakowiakow']
D, L = {}, {}
for b in json.loads((S / 'batches/index.json').read_text()):
    for d in json.loads((S / f'batches/{b}.json').read_text(encoding='utf-8')): D[d['ref']] = (b, d)
    for i in merged(b)[0]: L[i['ref']] = i
pos = {x['legacy_ref']: x for x in J('data/curation/evidence/landmarks/positions.json')['items']}
old = {f"{c}:{f['properties']['id']}": f['properties'] for c in ('streets', 'landmarks') for f in J(f'data/curation/backups/release-2026-12-24/data/krakow_{c}.geojson')['features']}
def item(r):
    p = feats[r]['properties']; c = feats[r]['geometry']['coordinates']
    while isinstance(c[0], list): c = c[0]
    return {'ref': r, 'batch': D[r][0], 'full_name': p['full_name'], 'districts': p.get('districts'), 'point': c, 'label': L[r], 'evidence': D[r][1]['evidence'], 'position': pos.get(r), 'old_unverified_text': json.dumps(old.get(r), ensure_ascii=False)[:1800]}
hard = [r for r in H if any(x.get('birth') is None and x.get('death') is None for x in L[r]['patronage'].get('people') or [{}])]; easy = [r for r in H if r not in hard]
packs = {f'PAT-{k + 1}': hard[k::4] + easy[k::4] for k in range(4)} | {'LOC-1': P[:5], 'LOC-2': P[5:]}
for k, v in packs.items(): (O / f'packs/{k}.json').write_text(json.dumps([item(r) for r in v], ensure_ascii=False, indent=1), encoding='utf-8'); print(k, len(v))
