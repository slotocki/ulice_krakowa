"""S05: pakiety dowodow (dossier) dla partii encji. Uzycie: build_dossiers.py [rozmiar_partii]"""
import json, re, sys, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
J = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8'))
SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 25
OUT = ROOT / 'data/curation/s05/batches'
pl = lambda v: v.get('pl') if isinstance(v, dict) else v
clean = lambda s: re.sub(r'[ \t]+', ' ', re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s or '')).strip()
flat = lambda s: re.sub(r'\s+', ' ', clean(s))
idx = {x['occurrence_id']: x for x in J('data/curation/patches/S04-C/r03/corrected_source_heading_index.json')}
match = J('data/curation/evidence/monograph_matches.json')
pages = J('data/curation/evidence/wiki/pages.json'); search = J('data/curation/evidence/wiki/search.json')
scoped = J('data/curation/patches/S03-MIGRATION/staged/legacy_map.json')['scoped']
gis = {}
for line in (ROOT / 'data/curation/patches/S06/r02/output/results.jsonl').read_text(encoding='utf-8').splitlines():
    x = json.loads(line); gis[x['entity_key']] = x
dist = {str(f['properties']['id']): f['properties']['roman'] + ' ' + f['properties']['name'] for f in J('data/krakow_districts.geojson')['features']}
# odebrane noty S04-C (partie 001-005) z korektami OCR
notes = {}
for d in ('001/r03', '002/r01', '003/r01', '004/r01', '005/r01'):
    for r in J(f'data/curation/patches/S04-C-SOURCE-BATCH-{d}/row_level_interpretations.json')['rows']:
        notes[r['entry_name_frozen']] = (r.get('source_findings') or '', r.get('ocr_corrections') or '')
bip_file = ROOT / 'data/curation/evidence/bip/naming_acts.json'
acts, prov = {}, {}
if bip_file.exists():
    b = json.loads(bip_file.read_text(encoding='utf-8')); acts = {a['act_id']: a for a in b['acts']}
    for p in b['provisions']:
        if p.get('legacy_ref'): prov.setdefault(p['legacy_ref'], []).append(p)

def opt(n): f = ROOT / 'data/curation/evidence/geometry' / n; return {x['legacy_ref']: x for x in json.loads(f.read_text(encoding='utf-8'))['items']} if f.exists() else {}
frag, disp = opt('fragments.json'), opt('display_names.json')
pf = ROOT / 'data/curation/evidence/landmarks/positions.json'; pos = {x['legacy_ref']: x for x in json.loads(pf.read_text(encoding='utf-8'))['items']} if pf.exists() else {}
ents = []
for c in ('streets', 'landmarks'):
    for f in J(f'data/krakow_{c}.geojson')['features']:
        ents.append((f'{c}:{f["properties"]["id"]}', f['properties']))
def dossier(ref, p):
    ek = scoped[ref]; g = gis.get(ek) or {}; ev = []
    ds = [dist.get(str(d['district_id']), '?') for d in ((g.get('join') or {}).get('districts') or [])]
    if (frag.get(ref) or {}).get('new_districts'): ds = [dist[str(q['district_id'])] for q in frag[ref]['new_districts']]
    if ref in disp: p = {**p, **{k: disp[ref][k] for k in ('name', 'prefix', 'full_name')}}
    warn = None
    if ref in pos:
        q = pos[ref]; dn = {'move': q.get('district_new'), 'keep': q['district_old']}.get(q['decision']); ds = [dist[str(dn)]] if dn else []
        if q['decision'] == 'unresolved': warn = q['reason']
    nm = nx = 0
    for score, oid, kind, title in match.get(ref, []):
        x = idx[oid]
        if kind == 'main':
            nm += 1; body = flat(x['body_ocr_candidate'])
            if oid == 's04c:corrected:0333' or 'Salzs' in body: body = body.replace('Salzs', 'Salis')  # odczyt skanu, recenzja partii 005
            ev.append({'id': f'M{nm}', 'type': 'monograph', 'occurrence': oid, 'score': score, 'title': title, 'district_printed': x['district_or_first_target_ocr'],
                       'page_file': x['page_file_start'], 'page_printed': str(x['page_file_start'] - 2), 'text': body})
            n = notes.get(x['heading_lookup_candidate'])
            if n: ev.append({'id': f'N{nm}', 'type': 'monograph_note', 'occurrence': oid, 'text': flat(n[0] + (' OCR: ' + n[1] if n[1] else ''))})
        else:
            nx += 1
            ev.append({'id': f'X{nx}', 'type': 'monograph_xref', 'occurrence': oid, 'score': score, 'title': title, 'page_file': x['page_file_start'], 'page_printed': str(x['page_file_start'] - 2),
                       'text': flat(x['full_reference_ocr_candidate'] or x['district_or_first_target_ocr'])})
    for i, q in enumerate(prov.get(ref, []), 1):
        a = acts[q['act_id']]
        ev.append({'id': f'B{i}', 'type': 'act', 'act_id': q['act_id'], 'number': a.get('number_in_act_text') or a['number'], 'date_adopted': a['date_adopted'], 'action': q['action'], 'amend_kind': q.get('amend_kind'),
                   'text': flat(f"Uchwała nr {a.get('number_in_act_text') or a['number']} z dnia {a['date_adopted']}, {q.get('paragraph') or ''}: {q.get('context_quote') or ''} {q['quote']}")})
        if a.get('justification_text'):
            t = flat(a['justification_text'])
            if len(t) > 3000:  # akt zbiorczy: okna wokol nazwy
                key = max(re.findall(r'\w{4,}', pl(p['name'])) or [pl(p['name'])], key=len)[:-1].lower(); w = []
                for m in list(re.finditer(re.escape(key), t.lower()))[:4]: w.append(t[max(0, m.start() - 350):m.end() + 650])
                t = ' […] '.join(w)[:3000]
            if t: ev.append({'id': f'J{i}', 'type': 'justification', 'act_id': q['act_id'], 'text': t})
    s = search.get(ref, {}); seen = set(); nw = 0
    for t in s.get('legacy', []) + s.get('direct', []) + s.get('search', []):
        x = pages.get(t)
        if not x or x['title'] in seen or not x['extract'] or nw >= 5: continue
        seen.add(x['title']); nw += 1
        ev.append({'id': f'W{nw}', 'type': 'wiki', 'title': x['title'], 'qid': x['qid'], 'revid': x['revid'], 'accessed': x['accessed'], 'disambiguation': x['disambiguation'], 'text': flat(x['extract'])[:900 if ref.startswith('streets') else 1500]})
    return {'ref': ref, 'entity_key': ek, 'name': pl(p['name']), 'prefix': pl(p['prefix']), 'full_name': pl(p['full_name']), 'group': p.get('landmark_group'),
            'districts': ds, 'warning': warn, 'legacy_hint': flat(pl(p.get('etymology')) or '')[:350], 'evidence': ev}
if __name__ == '__main__':
    D = [dossier(r, p) for r, p in ents]
    strong = lambda d: any(e['type'] in ('monograph', 'act') and e.get('score', 1) >= .75 for e in d['evidence'])
    groups = [('D', [d for d in D if d['ref'].startswith('streets') and strong(d)], 15), ('L', [d for d in D if d['ref'].startswith('landmarks')], 15),
              ('N', [d for d in D if d['ref'].startswith('streets') and not strong(d)], SIZE)]
    for f in OUT.glob('[DLN][0-9]*.*'): f.unlink()
    index = {}
    for tag, ds, size in groups:
        for i in range(0, len(ds), size):
            bid = f'{tag}{i // size + 1:03d}'; chunk = ds[i:i + size]; index[bid] = [d['ref'] for d in chunk]
            (OUT / f'{bid}.json').write_text(json.dumps(chunk, ensure_ascii=False, indent=1), encoding='utf-8')
            L = [f'# Partia {bid}: {len(chunk)} encji\n']
            for d in chunk:
                L.append(f"\n=== {d['ref']} | {d['full_name']} | typ: {d['prefix']}{' / ' + d['group'] if d['group'] else ''} | dzielnica dziś (GIS): {', '.join(d['districts']) or 'brak'}")
                if d['warning']: L.append('UWAGA: nie potwierdzono istnienia obiektu o tej nazwie ani jego położenia; nie pisz, że obiekt istnieje lub gdzie leży. ' + d['warning'])
                for e in d['evidence']:
                    h = {'monograph': f"monografia Supranowicz 1995, hasło „{e.get('title')}” — {e.get('district_printed')} s. {e.get('page_printed')}" + ('' if e.get('score', 1) >= .75 else ' [SŁABE DOPASOWANIE NAZWY]'),
                         'monograph_note': 'odebrana nota do hasła i korekty OCR', 'monograph_xref': f"odsyłacz w monografii: „{e.get('title')}” → cel",
                         'act': 'akt RMK (' + {'names': 'nadanie nazwy', 'renames': 'zmiana nazwy', 'route': 'TYLKO opis przebiegu istniejącej ulicy, to nie nadanie nazwy', 'reword': 'korekta brzmienia wcześniejszej uchwały'}.get(e.get('amend_kind') or e.get('action'), str(e.get('action'))) + ')', 'justification': 'uzasadnienie aktu',
                         'wiki': f"pl.wikipedia: {e.get('title')}" + (' [STRONA UJEDNOZNACZNIAJĄCA]' if e.get('disambiguation') else '')}[e['type']]
                    L.append(f"[{e['id']}] ({h}) {e['text']}")
                L.append(f"(stary opis, NIEPOTWIERDZONY, nie cytować: {d['legacy_hint']})")
            (OUT / f'{bid}.md').write_text('\n'.join(L), encoding='utf-8')
    (OUT / 'index.json').write_text(json.dumps(index, ensure_ascii=False, indent=0), encoding='utf-8')
    print({t: (len(d), -(-len(d) // s)) for t, d, s in groups}, 'razem', sum(len(v) for v in index.values()))
