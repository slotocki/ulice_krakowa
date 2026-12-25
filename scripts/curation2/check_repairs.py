"""Bramka poprawek po audycie. check_repairs.py Rnn ... | all ; `apply` przenosi przyjete poprawki do reviews3/ i headers.json."""
import json, re, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import validate_labels as V
R = V.S / 'repairs'; L = lambda p: json.loads(p.read_text(encoding='utf-8')); KIND = {'named', 'restored', 'period', 'circa', 'attested', 'none'}
DEC = re.compile(r'\b(twenties|thirties|forties|fifties|sixties|seventies|eighties|nineties)\b', re.I)
def check(rid):
    pack = L(R / f'packs/{rid}.json'); f = R / f'out/{rid}.json'; errs = []
    if not f.exists(): return ['brak pliku'], []
    try: items = L(f)['items']
    except Exception as e: return [f'JSON: {e}'], []
    if [i.get('ref') for i in items] != [p['ref'] for p in pack]: return ['lista obiektów inna niż w paczce'], []
    orig = V.merged; cache = {}
    for p, i in zip(pack, items):
        e = lambda m: errs.append(f"{p['ref']}: {m}")
        if i.get('decision') not in ('fixed', 'kept') or not i.get('reason'): e('decision/reason')
        fs = i.get('findings') or []
        if sorted(x.get('i') for x in fs) != list(range(len(p['findings']))): e('findings: potrzebny wpis dla każdego ustalenia')
        if any(x.get('result') not in ('fixed', 'code', 'rejected', 'needs_evidence') or not x.get('note') for x in fs): e('findings: result/note')
        fx = i.get('fixed')
        if (i.get('decision') == 'fixed') != bool(fx): e('fixed tylko przy decyzji fixed'); continue
        lab = fx or p['label']; txt = ' '.join(x['text'] + ' ' + str(x.get('date_adopted')) for x in p['evidence'])
        if fx:
            if fx.get('ref') != p['ref']: e('fixed.ref'); continue
            b = p['batch']; cache.setdefault(b, orig(b)); its, rev = cache[b]
            V.merged = lambda _b, its=its, rev=rev: ([fx if x['ref'] == p['ref'] else x for x in its], rev)
            errs += [x for x in V.check(b, True) if x.startswith(p['ref'] + ':')]
            P = fx.get('patronage') or {}
            if P.get('kind') in ('person', 'multiple_people') and P.get('basis') != fx['etymology']['basis']: e('patronage.basis różne od etymology.basis')
            if DEC.search((fx['etymology'].get('text') or {}).get('en') or ''): e('EN: dekady słownie; użyj “the 1920s”')
        h = i.get('header')
        if not h:
            if 'header' in p['questions'] or (fx and fx.get('events')): e('brak header')
        else:
            if h.get('kind') not in KIND or not h.get('reason'): e('header.kind/reason'); continue
            ys = [h.get(k) for k in ('year', 'start', 'end') if h.get(k) is not None]
            need = {'named': ['year'], 'restored': ['year'], 'circa': ['year'], 'attested': ['year'], 'period': ['start', 'end'], 'none': []}[h['kind']]
            if any(not isinstance(h.get(k), int) for k in need) or any(not isinstance(y, int) for y in ys): e('header: rok musi być liczbą')
            elif h['kind'] in ('named', 'restored', 'circa', 'attested') and str(h['year']) not in txt and not any(isinstance(x['start'], int) and x['start'] == h['year'] for x in lab.get('events') or []): e(f"header: rok {h['year']} spoza dowodów")
            elif h['kind'] == 'none' and ys: e('header none bez roku')
    V.merged = orig
    return errs, items
if __name__ == '__main__':
    a = sys.argv[1:]; ids = (a[1:] or list(L(R / 'index.json'))) if a[0] in ('all', 'apply') else a; bad = 0; C = collections.Counter(); H = collections.Counter(); need = []; new = {}; head = L(V.S / 'headers.json') if a[0] == 'apply' and a[1:] else L(R / 'headers_auto.json')
    where = {}
    for r in ids:
        for p in L(R / f'packs/{r}.json'): where[p['ref']] = p['batch']
        errs, items = check(r); bad += len(errs)
        print(r, 'PASS' if not errs else f'{len(errs)} błędów\n  ' + '\n  '.join(errs[:40]))
        for i in items:
            C[i.get('decision')] += 1
            for x in i.get('findings') or []: C['ust.' + str(x.get('result'))] += 1
            if i.get('header'): H[i['header'].get('kind')] += 1; head[i['ref']] = i['header']
            need += [(i['ref'], q) for q in i.get('needs_evidence') or []]
            if i.get('fixed'): new.setdefault(where[i['ref']], []).append({'ref': i['ref'], 'reason': i['reason'], 'fixed': i['fixed']})
    print(dict(C), dict(H), 'błędy:', bad)
    for n in need: print('BRAK DOWODU', n)
    if a[0] == 'apply':
        assert not bad; d = V.S / 'reviews3'; d.mkdir(exist_ok=True)
        if a[1:]:  # kolejna tura: dopisz do istniejacej warstwy
            for b, it in new.items():
                f = d / f'{b}.json'; old = L(f)['items'] if f.exists() else []; k = {x['ref'] for x in it}; new[b] = [x for x in old if x['ref'] not in k] + it
        for b, it in new.items(): (d / f'{b}.json').write_text(json.dumps({'batch': b, 'items': it}, ensure_ascii=False, indent=1), encoding='utf-8')
        (V.S / 'headers.json').write_text(json.dumps(head, ensure_ascii=False, indent=1), encoding='utf-8'); print('zapisano', len(new), 'partii,', len(head), 'nagłówków')
    sys.exit(1 if bad else 0)
