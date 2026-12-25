"""Paczki po recenzji raportow audytu: R35 (uwagi recenzentow) i R36 (nieprzypisane przepisy uchwal o nazwie istniejacego obiektu, z sasiedztwem na mapie)."""
import json, re, sys
from pathlib import Path
from shapely.geometry import shape
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
R = Path(__file__).resolve().parents[2]; J = lambda p: json.loads((R / p).read_text(encoding='utf-8'))
D, L = {}, {}
for b in json.loads((S / 'batches/index.json').read_text()):
    for d in J(f'data/curation/s05/batches/{b}.json'): D[d['ref']] = (b, d)
    for i in merged(b)[0]: L[i['ref']] = i
H = J('data/curation/s05/headers.json')
feats = {f"{c}:{f['properties']['id']}": f for c in ('streets', 'landmarks') for f in J(f'data/krakow_{c}.geojson')['features']}; G = {r: shape(f['geometry']) for r, f in feats.items()}
def base(r): b, d = D[r]; return {'batch': b, 'ref': r, 'full_name': d['full_name'], 'districts': d['districts'], 'questions': ['header'] if L[r].get('events') else [], 'header_now': H.get(r), 'evidence': d['evidence'], 'label': L[r]}
W = lambda n, q: ((S / f'repairs/packs/{n}.json').write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding='utf-8'), print(n, len(q)))
F = {}
for m in J('docs/audits/full/reviews/summary.json')['remarks']:
    if m['verdict'] != 'missed' or re.search(r'bez dokumentu nadania|Unknown author|„nn”', m['problem']): continue
    F.setdefault(m['ref'], []).append({k: m[k] for k in ('severity', 'problem', 'evidence', 'fix')} | {'aspect': 'recenzja raportu'})
n = lambda s: re.sub(r'^(ul\.|ulic[aęy]|pl\.|plac|al\.|aleja|rondo|skwer|most|park|osiedle|bulwar)\s+', '', (s or '').lower().strip()); by = {}
for r, f in feats.items(): by.setdefault(n(f['properties']['full_name']['pl']), []).append(r)
a = J('data/curation/evidence/bip/naming_acts.json'); A = {x['act_id']: x for x in a['acts']}; P = {}
for p in a['provisions']:
    if p.get('legacy_ref'): continue
    for w in ('new_name', 'old_name'):
        for r in by.get(n(p.get(w)), []):
            if r.startswith('streets') or 'Park' in p['quote']: P.setdefault(r, []).append({'act_id': p['act_id'], 'number': A[p['act_id']]['number'], 'date_adopted': A[p['act_id']]['date_adopted'], 'action': p['action'], 'quote': p['quote'], 'note': p.get('note')})
def near(r):
    d = sorted((G[r].distance(g), q) for q, g in G.items() if q != r and q.startswith('streets') and G[r].distance(g) < 0.004)[:14]; return [f"{feats[q]['properties']['full_name']['pl']} ({round(x * 90000)} m)" for x, q in d]
W('R35', [base(r) | {'findings': f} for r, f in F.items() if r not in P])
W('R36', [base(r) | {'length_m': feats[r]['properties'].get('length_meters'), 'nearest_streets': near(r), 'unassigned_provisions': p, 'findings': F.get(r, []) + [{'severity': 'P1', 'aspect': 'events', 'problem': 'Uchwała wymienia nazwę tego obiektu, ale nie przypisano jej. Rozstrzygnij po położeniu (nearest_streets, dzielnica, opis w quote), czy dotyczy tego obiektu.', 'evidence': 'unassigned_provisions', 'fix': 'Gdy dotyczy: needs_evidence z act_id oraz poprawiony opis; gdy nie: rejected z uzasadnieniem.'}]} for r, p in P.items()])
x = [r for r, i in L.items() if i['etymology']['basis'] == 'name_only' and not i['etymology'].get('ev') and any(e['type'] == 'wiki' for e in D[r][1]['evidence'])]; print('name_only bez źródła przy dostępnym W', len(x))
for r in x[:200:8]: print(r, '|', L[r]['etymology']['text']['pl'][:200])
# panele z objasnieniem, bez pokazanego zrodla, choc teczka ma haslo Wikipedii: osobne male paczki do wskazania cytatu
w = [r for r, i in L.items() if i['etymology']['basis'] != 'none' and not feats[r]['properties'].get('sources') and any(e['type'] == 'wiki' and not e.get('disambiguation') for e in D[r][1]['evidence'])]
w.sort(); m = -(-len(w) // 5)
for k in range(5): W(f'SW-{k + 1}', [{'batch': D[r][0], 'ref': r, 'full_name': D[r][1]['full_name'], 'text': L[r]['etymology']['text'], 'evidence': [e for e in D[r][1]['evidence'] if e['type'] == 'wiki']} for r in w[k * m:(k + 1) * m]])
