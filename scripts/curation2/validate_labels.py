"""Mechaniczna bramka etykiet S05/S07. Uzycie: validate_labels.py <BID>|all . Kod wyjscia 1 = bledy."""
import json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = Path(os.environ.get('S05_DIR') or ROOT / 'data/curation/s05')
KINDS = {'person', 'multiple_people', 'family', 'fictional', 'collective', 'indirect', 'none', 'unknown'}
BASIS = {'document', 'name_only', 'none'}
CATS = {'person', 'event_date', 'local_place', 'remote_place', 'craft_trade', 'nature', 'quality', 'military', 'institution', 'building', 'religious', 'fiction_culture', 'transport_technology', 'people_group', 'other'}
ETYPES = {'object_created', 'name_attested', 'name_assigned', 'name_changed', 'act_adopted', 'geometry_changed'}
PREC = {'day', 'year', 'range', 'circa', 'century'}
DOC = ('monograph', 'act', 'justification', 'monograph_xref', 'web')  # web: strona urzedu, instytucji lub prasy; hasla Wikipedii maja typ wiki_street i nie sa dokumentem
sq = lambda s: re.sub(r'[\s\u00a0]+', ' ', s or '').strip()
loose = lambda s: re.sub(r'[„”"“‘’\']', '"', sq(s)).replace('–', '-').replace('—', '-').lower()
ROMAN = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI'.split(), 1)}
def nums(t): return set(re.findall(r'(?<!\d)(\d{3,4})(?!\d|s\b|er\b|er-)', t or ''))  # bez dekad (1920s, 1920er-Jahre)
def ev_ok(e, D, err, where, minlen=8):
    if not isinstance(e, dict) or not e.get('id') or not e.get('quote'): err(f'{where}: dowód musi mieć id i quote'); return ''
    src = D.get(e['id'])
    if not src: err(f"{where}: nieznane id dowodu {e['id']}"); return ''
    if len(sq(e['quote'])) < minlen: err(f"{where}: cytat za krótki"); return ''
    if loose(e['quote']) not in loose(src['text']): err(f"{where}: cytat z {e['id']} nie występuje dosłownie: „{e['quote'][:90]}”"); return ''
    return e['quote']
def merged(bid):
    """Etykiety po recenzji: (items, decyzje). rejected -> encja nierozstrzygnieta."""
    lab = json.loads((S / f'labels/{bid}.json').read_text(encoding='utf-8'))['items']
    rev = {r['ref']: r for r in json.loads((S / f'reviews/{bid}.json').read_text(encoding='utf-8'))['items']}
    out = []
    for it in lab:
        r = rev.get(it['ref'])
        if r and r['decision'] == 'corrected': it = r['fixed']
        elif r and r['decision'] == 'rejected':
            it = {'ref': it['ref'], 'category': 'other', 'patronage': {'kind': 'unknown', 'basis': 'none', 'people': [], 'ev': []},
                  'etymology': {'basis': 'none', 'text': {}, 'ev': []}, 'literal': None, 'events': [], 'flags': ['review_rejected'], 'note': r['reason']}
        out.append(it)
    for layer in ('reviews2', 'reviews3'):  # 2: drugi przeglad, 3: poprawki po audycie S08; tylko poprawki, pelna etykieta encji
        f2 = S / f'{layer}/{bid}.json'
        if not f2.exists(): continue
        r2 = {r['ref']: r for r in json.loads(f2.read_text(encoding='utf-8'))['items']}
        assert set(r2) <= {i['ref'] for i in out}, f'{layer}/{bid}: obca encja'
        for r in r2.values(): assert r.get('reason') and r['fixed']['ref'] == r['ref'], f"{layer}/{bid}: {r['ref']}"
        out = [r2[i['ref']]['fixed'] if i['ref'] in r2 else i for i in out]
        rev = {k: dict(v, reason=r2[k]['reason'], second_review=True) if k in r2 else v for k, v in rev.items()}
    return out, rev
def check(bid, review=False):
    batch = json.loads((S / f'batches/{bid}.json').read_text(encoding='utf-8')); f = S / f'labels/{bid}.json'; errs = []
    if not f.exists(): return [f'{bid}: brak pliku etykiet']
    try: data = json.loads(f.read_text(encoding='utf-8'))
    except Exception as e: return [f'{bid}: niepoprawny JSON: {e}']
    if review:
        try: its, rev = merged(bid); data = {'items': its}
        except Exception as e: return [f'{bid}: recenzja niepoprawna: {type(e).__name__} {e}']
        for d in batch:
            r = rev.get(d['ref'])
            if not r or r.get('decision') not in ('accepted', 'corrected', 'rejected') or not r.get('reason'): errs.append(f"{d['ref']}: brak pełnej decyzji recenzenta")
            elif r['decision'] == 'corrected' and (r.get('fixed') or {}).get('ref') != d['ref']: errs.append(f"{d['ref']}: fixed z błędnym ref")
        for x in set(rev) - {d['ref'] for d in batch}: errs.append(f'{bid}: recenzja obcej encji {x}')
    items = {}
    for it in data.get('items', []):
        if it.get('ref') in items: errs.append(f"{bid}: powtórzony {it.get('ref')}")
        items[it.get('ref')] = it
    for x in set(items) - {d['ref'] for d in batch}: errs.append(f'{bid}: obca encja {x}')
    for d in batch:
        ref = d['ref']; it = items.get(ref); err = lambda m: errs.append(f'{ref}: {m}')
        if not it: err('brak etykiety'); continue
        D = {e['id']: e for e in d['evidence']}; pat = it.get('patronage') or {}; ety = it.get('etymology') or {}
        kind, basis = pat.get('kind'), pat.get('basis')
        if it.get('category') not in CATS: err(f"category spoza listy: {it.get('category')}")
        if kind not in KINDS: err(f'patronage.kind: {kind}')
        if basis not in BASIS: err(f'patronage.basis: {basis}')
        if ety.get('basis') not in BASIS: err(f"etymology.basis: {ety.get('basis')}")
        people = pat.get('people') or []
        if kind == 'person' and len(people) != 1: err('person wymaga dokładnie 1 osoby')
        if kind == 'multiple_people' and len(people) < 2: err('multiple_people wymaga >=2 osób')
        if kind in ('none', 'unknown', 'family', 'collective') and people: err(f'{kind} nie może mieć listy people')
        if kind in ('person', 'multiple_people') and basis == 'none': err('osoba wymaga basis document albo name_only')
        doc = [e['id'] for e in pat.get('ev') or [] if isinstance(e, dict) and e.get('id') in D and D[e['id']]['type'] in DOC]
        if basis == 'document' and kind not in ('none', 'unknown') and not doc: err('basis=document wymaga cytatu z M/X/B/J/S w patronage.ev')
        for e in pat.get('ev') or []: ev_ok(e, D, err, 'patronage.ev')
        for p in people:
            if not p.get('name'): err('osoba bez name')
            txt = ''.join(' ' + ev_ok(e, D, err, f"osoba {p.get('name')}") for e in p.get('ev') or [])
            for k in ('birth', 'death'):
                v = p.get(k)
                if v is None: continue
                if not isinstance(v, int): err(f'{k} musi być liczbą całkowitą lub null'); continue
                if str(v) not in nums(txt): err(f"{k}={v} osoby {p.get('name')} nie występuje w jej cytatach")
            w = p.get('wiki')
            if w and (w not in D or D[w]['type'] != 'wiki' or D[w].get('disambiguation')): err(f'osoba: wiki={w} nie jest właściwym id W')
            r = p.get('role') or {}
            if p.get('ev') and not all(r.get(l) for l in ('pl', 'en', 'de')): err(f"osoba {p.get('name')}: role wymaga pl/en/de")
        text = ety.get('text') or {}
        if ety.get('basis') != 'none':
            if not all(sq(text.get(l)) for l in ('pl', 'en', 'de')): err('etymology.text wymaga pl/en/de')
            if len(text.get('pl') or '') > 750: err('etymology.text.pl > 750 znaków')
        elif any(text.get(l) for l in ('pl', 'en', 'de')): err('basis none => text puste')
        if ety.get('basis') == 'document' and not any(isinstance(e, dict) and D.get(e.get('id'), {}).get('type') in DOC for e in ety.get('ev') or []) and not (d['ref'].startswith('landmarks') and ety.get('ev')): err('etymology.basis=document wymaga cytatu z M/X/B/J/S')
        for e in ety.get('ev') or []: ev_ok(e, D, err, 'etymology.ev')
        allowed = nums(' '.join(e['text'] for e in d['evidence'])) | nums(d['full_name']) | nums(' '.join(str(e.get('date_adopted')) for e in d['evidence']))
        for l in ('pl', 'en', 'de'):
            bad = nums(text.get(l)) - allowed
            if bad: err(f'etymology.text.{l}: liczby spoza dowodów {sorted(bad)}')
        if nums(text.get('pl')) != nums(text.get('en')) or nums(text.get('pl')) != nums(text.get('de')): err('liczby/lata w PL, EN i DE różnią się')
        lit = it.get('literal')
        if lit is not None and not (isinstance(lit, dict) and lit.get('en') and lit.get('de')): err('literal: null albo {en,de}')
        for i, e in enumerate(it.get('events') or []):
            w = f'events[{i}]'
            if e.get('type') not in ETYPES: err(f"{w}: type {e.get('type')}"); continue
            if e.get('precision') not in PREC: err(f"{w}: precision {e.get('precision')}"); continue
            if not e.get('label'): err(f'{w}: brak label')
            q = ev_ok(e.get('ev') or {}, D, err, w)
            src = D.get((e.get('ev') or {}).get('id'), {})
            if src.get('type') in ('wiki', 'monograph_note') and ref.startswith('streets') and e['type'] != 'object_created' and src.get('type') == 'wiki': err(f'{w}: wiki nie dowodzi zdarzenia nazewniczego ulicy')
            if not q: continue
            a, b, ol = e.get('start'), e.get('end'), e.get('original_label')
            if not ol or loose(ol) not in loose(q): err(f'{w}: original_label musi być dosłownym fragmentem cytatu')
            if e['precision'] == 'day':
                if not re.fullmatch(r'\d{4}-\d\d-\d\d', str(a)) or b is not None: err(f'{w}: day wymaga ISO start, end null')
                elif str(a)[:4] not in q: err(f'{w}: rok spoza cytatu')
            elif not isinstance(a, int): err(f'{w}: start musi być int')
            elif e['precision'] in ('year', 'circa'):
                if b is not None: err(f'{w}: end musi być null')
                if str(a) not in q: err(f'{w}: rok {a} spoza cytatu')
            elif not isinstance(b, int) or a > b: err(f'{w}: zakres wymaga start<=end')
            elif e['precision'] == 'century' and b - a != 99: err(f'{w}: century = pełne 100 lat, np. 1301–1400')
            elif e['precision'] == 'range' and str(a) not in q and str(a)[:2] not in q and not re.search(r'[XVI]{2,}|lat', q): err(f'{w}: zakres bez podstawy w cytacie')
    return errs
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--review']; review = '--review' in sys.argv
    ids = list(json.loads((S / 'batches/index.json').read_text())) if args == ['all'] else args
    total = 0
    for b in ids:
        e = check(b, review); total += len(e)
        if e: print(f'{b}: {len(e)} błędów\n  ' + '\n  '.join(e[:60]))
        elif len(ids) < 10: print(f'{b}: PASS')
    print('RAZEM błędów:', total); sys.exit(1 if total else 0)
