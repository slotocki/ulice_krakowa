"""Jednolity zapis zakresow w reviews3 i headers.json: koniec/poczatek/polowa dekady -> cala dekada; druga polowa XIX w. -> 1851-1900. --write"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
H = json.loads((S / 'headers.json').read_text(encoding='utf-8')); n = 0
for bid in json.loads((S / 'batches/index.json').read_text()):
    f = S / f'reviews3/{bid}.json'; cur = {i['ref']: i for i in json.loads(f.read_text(encoding='utf-8'))['items']} if f.exists() else {}; ch = False
    for it in merged(bid)[0]:
        new = json.loads(json.dumps(it)); why = []
        for e in new.get('events') or []:
            if e['precision'] != 'range': continue
            o = e['original_label'].lower(); a, b = e['start'], e['end']; A, B = a, b
            if re.search(r'(koniec|końcu|początk\w*|połow\w*) lat ', o) and a // 10 == b // 10: A, B = a // 10 * 10, a // 10 * 10 + 9
            elif re.search(r'(drug\w+|ii) poł', o) and a in (1850, 1950): A = a + 1; B = b + 1 if b % 100 == 99 else b
            if (A, B) != (a, b):
                e.update(start=A, end=B); why.append(f'{a}–{b} → {A}–{B}'); h = H.get(it['ref'])
                if h and h['kind'] == 'period' and (h['start'], h['end']) == (a, b): h.update(start=A, end=B)
        if it['ref'] == 'landmarks:estakada_obroncow_lwowa' and it['etymology']['basis'] == 'document': new['etymology']['basis'] = 'name_only'; new['patronage']['basis'] = 'name_only'; why.append('stopień wiedzy jak w bliźniaczym rekordzie ulicznym')
        if why: n += 1; ch = True; print(it['ref'], why); cur[it['ref']] = {'ref': it['ref'], 'reason': (cur[it['ref']]['reason'] + ' ' if it['ref'] in cur else '') + 'Jednolity zapis: ' + '; '.join(why) + '.', 'fixed': new}
    if ch and '--write' in sys.argv: f.write_text(json.dumps({'batch': bid, 'items': list(cur.values())}, ensure_ascii=False, indent=1), encoding='utf-8')
if '--write' in sys.argv: (S / 'headers.json').write_text(json.dumps(H, ensure_ascii=False, indent=1), encoding='utf-8')
print(n)
