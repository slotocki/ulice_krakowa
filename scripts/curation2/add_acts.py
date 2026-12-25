"""Dopisuje do teczek przepisy uchwal uznane w R36 za dotyczace obiektu (ACT-R36.json, verdict same) i buduje paczke R37 do ponownego opisania. Idempotentne."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
R = Path(__file__).resolve().parents[2]; J = lambda p: json.loads((R / p).read_text(encoding='utf-8')); flat = lambda s: re.sub(r'\s+', ' ', s or '').strip()
P = {p['ref']: p for p in J('data/curation/s05/repairs/packs/R36.json')}; a = J('data/curation/evidence/bip/naming_acts.json'); A = {x['act_id']: x for x in a['acts']}; out = []; H = J('data/curation/s05/headers.json')
for x in J('data/curation/s05/repairs/out/ACT-R36.json')['items']:
    V = [v for v in x['provisions'] if v['verdict'] == 'same']
    if not V: continue
    ref, b = x['ref'], P[x['ref']]['batch']; f = S / f'batches/{b}.json'; B = json.loads(f.read_text(encoding='utf-8')); d = next(q for q in B if q['ref'] == ref); new = []
    for v in V:
        q = next(q for q in a['provisions'] if q['act_id'] == v['act_id'] and flat(q['quote']).startswith(flat(v['quote_start'])[:40])); act = A[q['act_id']]; num = act.get('number_in_act_text') or act['number']
        t = f"Uchwała nr {num} z dnia {act['date_adopted']}, {q['paragraph']}: {flat((q.get('context_quote') or '') + ' ' + q['quote'])}"; old = next((e for e in d['evidence'] if e['text'] == t), None)
        if not old:
            n = max([int(e['id'][1:]) for e in d['evidence'] if e['id'][0] == 'B'] or [0]) + 1
            old = {'id': f'B{n}', 'type': 'act', 'act_id': q['act_id'], 'number': num, 'date_adopted': act['date_adopted'], 'action': q['action'], 'amend_kind': q.get('amend_kind'), 'text': t, 'added': 'recenzja raportów S08'}; d['evidence'].append(old)
        new.append({'id': old['id'], 'reason': v['reason'], 'effect': v['effect']})
    f.write_text(json.dumps(B, ensure_ascii=False, indent=1), encoding='utf-8')
    L = next(i for i in merged(b)[0] if i['ref'] == ref)
    out.append({'batch': b, 'ref': ref, 'full_name': d['full_name'], 'districts': d['districts'], 'questions': ['header'], 'header_now': H.get(ref), 'evidence': d['evidence'], 'label': L, 'new_evidence': new, 'findings': P[ref]['findings'][:-1] + [{'severity': 'P1', 'aspect': 'events', 'problem': 'Dopisano uchwałę, której wcześniej nie przypisano (new_evidence). Etykieta jej nie uwzględnia.', 'evidence': ', '.join(n['id'] for n in new), 'fix': 'Uwzględnij ją w tekście, zdarzeniach i nagłówku.'}]})
ref = 'streets:zaulek'
for b in json.loads((S / 'batches/index.json').read_text()):
    for d in json.loads((S / f'batches/{b}.json').read_text(encoding='utf-8')):
        if d['ref'] == ref: out.append({'batch': b, 'ref': ref, 'full_name': d['full_name'], 'districts': d['districts'], 'questions': ['header'], 'header_now': H.get(ref), 'evidence': d['evidence'], 'label': next(i for i in merged(b)[0] if i['ref'] == ref), 'findings': [f for o in J('docs/audits/full/cycle_04/batches/S08-AUDIT-C4-001/results.json')['objects'] if o['ref'] == ref for f in o['findings']]})
(S / 'repairs/packs/R37.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(out), [(o['ref'], [n['id'] + ' ' + n['effect'] for n in o.get('new_evidence', [])]) for o in out])
