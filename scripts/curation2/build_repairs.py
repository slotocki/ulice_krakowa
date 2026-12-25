"""Paczki poprawek po audycie S08 cykl 1: ustalenia audytu + pytanie o rok w naglowku + nowe dowody.
Wynik: data/curation/s05/repairs/packs/Rnn.json; decyzje automatyczne o roku: headers_auto.json."""
import json, re, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, ROOT, merged
from release_projection import same
J = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8'))
OUT = S / 'repairs'; (OUT / 'packs').mkdir(parents=True, exist_ok=True)
F = collections.defaultdict(list); skipped = collections.Counter()
for f in J('docs/audits/full/cycle_01/findings.json'):
    p = f['problem']
    if (re.search(r'\bok\. ?1|\bok\. ?2|„ok\.”|circa', p) and f['aspect'] in ('patronage', 'events') and re.search(r'marca|czerwca|lipca|fałszyw|doda|dokładn|pewn|ok\.', p) and f['severity'] == 'P2'): skipped['ok.'] += 1; continue
    F[f['ref']].append({k: f[k] for k in ('severity', 'aspect', 'problem', 'evidence', 'fix')})
added = json.loads((S / 'evidence_added.json').read_text(encoding='utf-8')); packs, auto, why = [], {}, collections.Counter()
for bid in json.loads((S / 'batches/index.json').read_text()):
    lab = {i['ref']: i for i in merged(bid)[0]}
    for d in json.loads((S / f'batches/{bid}.json').read_text(encoding='utf-8')):
        ref, it = d['ref'], lab[d['ref']]; E, P = it['etymology'], it['patronage']; ty = {e['id']: e for e in d['evidence']}; q = []
        evs = it.get('events') or []; acts = [e for e in d['evidence'] if e['type'] == 'act']; nm = d['name'] if isinstance(d['name'], str) else d['name']['pl']
        if evs:
            if len(evs) == 1 and evs[0]['type'] in ('name_assigned', 'act_adopted') and evs[0]['precision'] in ('year', 'day') and same(evs[0]['label'], nm) and len(acts) <= 1 and (not acts or acts[0]['action'] == 'names') and not any(e['type'] == 'monograph' and not re.search(str(evs[0]['start'])[:4], e['text']) for e in d['evidence']):
                auto[ref] = {'kind': 'named', 'year': int(str(evs[0]['start'])[:4]), 'reason': 'Jedyne zdarzenie w dowodach: nadanie nazwy (reguła).'}
            else: q.append('header')
        kinds = {ty[e['id']]['type'] for e in E.get('ev') or [] if e['id'] in ty}
        if E['basis'] == 'document' and P['kind'] in ('none', 'unknown', 'collective', 'indirect', 'family') and kinds <= {'act', 'wiki'}: q.append('level')
        if P['kind'] in ('person', 'multiple_people') and P['basis'] != E['basis']: q.append('level')
        if ref in added: q.append('new_evidence:' + ','.join(added[ref][1]))
        if ref in F or q:
            for k in q: why[k.split(':')[0]] += 1
            packs.append({'batch': bid, 'ref': ref, 'full_name': d['full_name'], 'districts': d.get('districts'), 'questions': q, 'findings': F.get(ref, []), 'evidence': d['evidence'], 'label': it})
json.dump(auto, open(OUT / 'headers_auto.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('pominięte systemowe', skipped, '| ustalenia do poprawy', sum(map(len, F.values())), 'obiektów', len(F), '| pytania', why, '| auto rok', len(auto), '| obiektów w paczkach', len(packs))
tot = sum(len(json.dumps(p, ensure_ascii=False)) for p in packs); print('znaków', tot)
if '--write' in sys.argv:
    for f in (OUT / 'packs').glob('*.json'): f.unlink()
    lim, cur, size, n, idx = int(sys.argv[sys.argv.index('--write') + 1]), [], 0, 0, {}
    def flush():
        global cur, size, n
        if cur: n += 1; (OUT / f'packs/R{n:02d}.json').write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding='utf-8'); idx[f'R{n:02d}'] = [p['ref'] for p in cur]; cur, size = [], 0
    for p in packs:
        s = len(json.dumps(p, ensure_ascii=False))
        if size + s > lim and cur: flush()
        cur.append(p); size += s
    flush(); (OUT / 'index.json').write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(idx), [len(v) for v in idx.values()])
