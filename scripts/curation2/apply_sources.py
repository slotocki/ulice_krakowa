"""Dopisuje wskazane hasla Wikipedii jako zrodlo objasnienia. apply_sources.py check SW-n | apply. Cytat musi wystapic doslownie w teczce."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged, loose
R = S / 'repairs'; L = lambda p: json.loads(p.read_text(encoding='utf-8'))
def check(n):
    P = L(R / f'packs/{n}.json'); I = L(R / f'out/{n}.json')['items']; e = []
    if [p['ref'] for p in P] != [i['ref'] for i in I]: return ['inna lista obiektów'], P, I
    for p, i in zip(P, I):
        v = i.get('ev'); src = v and next((x for x in p['evidence'] if x['id'] == v.get('id')), None)
        if not i.get('why'): e.append(p['ref'] + ': brak why')
        if v and (not src or len(v.get('quote') or '') < 8 or loose(v['quote']) not in loose(src['text'])): e.append(p['ref'] + ': cytat nie występuje dosłownie')
    return e, P, I
if __name__ == '__main__':
    if sys.argv[1] == 'check': e, _, I = check(sys.argv[2]); print('PASS' if not e else '\n'.join(e), sum(bool(i.get('ev')) for i in I), 'TAK z', len(I)); sys.exit(bool(e))
    n = 0
    for k in range(1, 6):
        e, P, I = check(f'SW-{k}'); assert not e, e
        for p, i in zip(P, I):
            if not i['ev']: continue
            lab = next(x for x in merged(p['batch'])[0] if x['ref'] == p['ref'])
            if lab['etymology'].get('ev'): continue
            lab['etymology']['ev'] = [i['ev']]; f = S / f"reviews3/{p['batch']}.json"; old = L(f)['items'] if f.exists() else []
            f.write_text(json.dumps({'batch': p['batch'], 'items': [x for x in old if x['ref'] != p['ref']] + [{'ref': p['ref'], 'reason': 'Dodano źródło faktu podanego w objaśnieniu (recenzja raportów audytu).', 'fixed': lab}]}, ensure_ascii=False, indent=1), encoding='utf-8'); n += 1
    print('dopisano źródła:', n)
