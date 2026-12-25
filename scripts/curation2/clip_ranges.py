"""Zakres zdarzenia nie moze siegac poza pozniejszy pewny rok tego obiektu (nadanie, zmiana, poswiadczenie). --write"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
H = json.loads((S / 'headers.json').read_text(encoding='utf-8')); n = 0; ORDER = {'object_created': 0, 'name_assigned': 1}
for bid in json.loads((S / 'batches/index.json').read_text()):
    f = S / f'reviews3/{bid}.json'; cur = {i['ref']: i for i in json.loads(f.read_text(encoding='utf-8'))['items']} if f.exists() else {}; ch = False
    for it in merged(bid)[0]:
        new = json.loads(json.dumps(it)); why = []; ev = new.get('events') or []
        for e in ev:
            if e['precision'] != 'range' or e['type'] not in ORDER or not re.search(r'lat|poł', e['original_label'].lower()): continue
            # rok, w ktorym obiekt lub ta sama nazwa na pewno juz istnieje
            ys = [int(str(x['start'])[:4]) for x in ev if x is not e and x['precision'] in ('year', 'day') and x['type'] in ('name_attested', 'name_assigned', 'name_changed', 'act_adopted') and (e['type'] == 'object_created' or x['label'] == e['label'] or x['type'] == 'name_changed')]
            ys = [y for y in ys if e['start'] < y < e['end']]
            if ys:
                a, b = e['start'], e['end']; e['end'] = min(ys); why.append(f'{a}–{b} → {a}–{e["end"]}'); h = H.get(it['ref'])
                if h and h['kind'] == 'period' and (h['start'], h['end']) == (a, b): h['end'] = e['end']
        if why: n += 1; ch = True; print(it['ref'], why); cur[it['ref']] = {'ref': it['ref'], 'reason': (cur[it['ref']]['reason'] + ' ' if it['ref'] in cur else '') + 'Zakres przycięty do pewnego roku: ' + '; '.join(why) + '.', 'fixed': new}
    if ch and '--write' in sys.argv: f.write_text(json.dumps({'batch': bid, 'items': list(cur.values())}, ensure_ascii=False, indent=1), encoding='utf-8')
if '--write' in sys.argv:
    h = H['streets:floriana_straszewskiego']; h.update(start=1851, end=1880)
    (S / 'headers.json').write_text(json.dumps(H, ensure_ascii=False, indent=1), encoding='utf-8')
print(n)
