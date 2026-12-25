"""Poprawki 18 ustalen P2 z cyklu 3 (docs/audits/full/cycle_03/findings.json). --write"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
HF = S / 'headers.json'; H = json.loads(HF.read_text(encoding='utf-8'))
TXT = {  # ref: [(stare, nowe)] w calym JSON-ie etykiety; kazda para musi wystapic
 'streets:basztowa': [('prawie całą ulicę wokół nich nazywano Podwale lub Wałowa', 'prawie cała ulica wokół nich nosiła nazwę Podwale lub Wałowa')],
 'streets:filipa_eisenberga': [('początkowo nazwano Grunwaldzka Boczna', 'początkowo nazwano Grunwaldzką Boczną')],
 'streets:boleslawa_chrobrego': [('(967–1025), pierwszego', '(ok. 967–1025), pierwszego'), ('(967–1025), the', '(c. 967–1025), the'), ('(967–1025), den', '(um 967–1025), den')],
 'streets:estakada_obroncow_lwowa': [('Verteidiger von Lwów', 'Verteidiger von Lemberg')],
 'streets:stanislawa_mitery': [('Nazwę nadano w 1937 r.;', 'Ulicę wytyczono w drugiej połowie lat trzydziestych XX w., a nazwę nadano w 1937 r.;'), ('The name was given in 1937;', 'The street was laid out in the second half of the 1930s and the name was given in 1937;'), ('Der Name wurde 1937 vergeben;', 'Die Straße wurde in der zweiten Hälfte der 1930er-Jahre angelegt, der Name wurde 1937 vergeben;')]}
EV = {  # ref: [(typ, etykieta, start, end, zmiany | None = usun)]
 'streets:floriana_straszewskiego': [('name_changed', 1851, 1900, {'end': 1880})],
 'streets:jozefa': [('name_changed', 1851, 1880, None)],
 'streets:kluczborska': [('object_created', 1950, 1959, {'end': 1956}), ('name_attested', 1950, 1959, {'end': 1956})],
 'streets:lubicz': [('name_attested', 1851, 1900, {'end': 1880})],
 'streets:na_groblach': [('name_attested', 1801, 1850, {'precision': 'year', 'start': 1836, 'end': None, 'original_label': 'P 1836'})],
 'streets:pod_kopcem': [('name_assigned', 1920, 1929, {'end': 1923})],
 'streets:semperitowcow': [('name_changed', 1950, 1959, {'end': 1956})],
 'streets:spokojna': [('object_created', 1930, 1939, {'end': 1938}), ('name_assigned', 1930, 1939, {'end': 1938})],
 'streets:zaulek': [('name_assigned', 1951, None, {'type': 'name_changed'})],
 'streets:swietego_sebastiana': [('object_created', 1870, 1879, {'end': 1878})],
 'streets:swietego_lazarza': [('object_created', 1851, 1900, {'end': 1878})]}
HEAD = {'streets:jozefa': {'kind': 'named', 'year': 1881}, 'streets:pod_kopcem': {'end': 1923}, 'streets:semperitowcow': {'end': 1956}, 'streets:spokojna': {'end': 1938}}
done = set()
for bid in json.loads((S / 'batches/index.json').read_text()):
    f = S / f'reviews3/{bid}.json'; cur = {i['ref']: i for i in json.loads(f.read_text(encoding='utf-8'))['items']} if f.exists() else {}; ch = False
    for it in merged(bid)[0]:
        r = it['ref']
        if r not in TXT and r not in EV and r != 'landmarks:park_strzelecki': continue
        s = json.dumps(it, ensure_ascii=False)
        for a, b in TXT.get(r, []): assert a in s, (r, a); s = s.replace(a, b)
        new = json.loads(s)
        for t, a, b, c in EV.get(r, []):
            m = [e for e in new['events'] if (e['type'], e['start'], e.get('end')) == (t, a, b)]; assert len(m) == 1, (r, t, m)
            new['events'].remove(m[0]) if c is None else m[0].update(c)
        if r == 'landmarks:park_strzelecki': new['etymology']['basis'] = 'name_only'
        if r in HEAD:
            if 'kind' in HEAD[r]: [H[r].pop(k, None) for k in ('start', 'end')]
            H[r].update(HEAD[r])
        cur[r] = {'ref': r, 'reason': (cur[r]['reason'] + ' ' if r in cur else '') + 'Poprawka P2 z cyklu 3 audytu.', 'fixed': new}; ch = True; done.add(r)
    if ch and '--write' in sys.argv: f.write_text(json.dumps({'batch': bid, 'items': list(cur.values())}, ensure_ascii=False, indent=1), encoding='utf-8')
assert done == set(TXT) | set(EV) | {'landmarks:park_strzelecki'}
if '--write' in sys.argv: HF.write_text(json.dumps(H, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(done))
