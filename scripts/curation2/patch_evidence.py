"""Uzupelnienie dowodow po audycie S08: hasla sklejone w OCR, cel odsylacza (Lewkowa), wspolne akty par ulica/miejsce.
Dopisuje dowody do data/curation/s05/batches/*.json (idempotentnie) i drukuje liste encji do ponownego opisania."""
import json, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, ROOT
J = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8')); flat = lambda s: re.sub(r'\s+', ' ', re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s or '')).strip()
idx = {x['occurrence_id']: x for x in J('data/curation/patches/S04-C/r03/corrected_source_heading_index.json')}
def cut(oid, a, b=None):
    t = idx[oid]['body_ocr_candidate']; i = re.search(a, t).end(); j = re.search(b, t[i:]).start() + i if b else len(t); return t[i:j]
R = 's04c:corrected:0736'
glued = {'streets:debnicki': ('Rynek Dębnicki', R, r'Rynek D\S*bnicki\s+-\s+D\S+', r'Rynek Główny\s+-', '143', 'Dębniki'), 'streets:glowny': ('Rynek Główny', R, r'Rynek Główny\s+-\s+Śródmieście\.', r'Rynek Kleparski\s+-', '143', 'Śródmieście'),
         'streets:kleparski': ('Rynek Kleparski', R, r'Rynek Kleparski\s+-\s+Kleparz\.', r'Rynek Podgórski\s+-', '144', 'Kleparz'), 'streets:podgorski': ('Rynek Podgórski', R, r'Rynek Podgórski\s+-\s+Podgórze\.', None, '145', 'Podgórze'),
         'streets:generala_jana_skrzyneckiego': ('Skrzyneckiego Jana gen., aleja', 's04c:corrected:0785', r'Skrzyneckiego Jana[^\n]*', None, None, 'Podgórze')}
add = {}
for ref, (title, oid, a, b, pf, dist) in glued.items():
    x = idx[oid]; pg = int(pf or x['page_file_end']); add.setdefault(ref, []).append({'type': 'monograph', 'occurrence': oid, 'score': 1.0, 'title': title, 'district_printed': dist, 'page_file': pg, 'page_printed': str(pg - 2), 'text': flat(cut(oid, a, b))})
c = next(x for x in idx.values() if x['kind'] == 'main' and x['heading_ocr'].startswith('Ciemna'))
add['streets:lewkowa'] = [{'type': 'monograph', 'occurrence': c['occurrence_id'], 'score': 1.0, 'title': 'Ciemna, ulica (cel odsyłacza „Lewkowa”)', 'district_printed': c['district_or_first_target_ocr'], 'page_file': c['page_file_start'], 'page_printed': str(c['page_file_start'] - 2), 'text': flat(c['body_ocr_candidate'])}]
# druga tura: hasla z uszkodzonym naglowkiem OCR, ktorych nie dopasowano, i dowody wskazane przez recenzentow poprawek
OCRH = {'streets:bronowicka': ('0069', 'Bronowicka, ulica'), 'streets:jaxy_gryfity': ('0253', 'Jaksy Gryfity, ulica'), 'streets:ksiecia_jozefa': ('0374', 'Księcia Józefa, ulica'), 'streets:juliana_konstantego_ordona': ('0560', 'Ordona Juliusza, ulica'),
        'streets:fryderyka_chopina': ('0862', 'Szopena Fryderyka, ulica'), 'streets:urzednicza': ('0957', 'Urzędnicza, ulica'), 'streets:wadowicka': ('0963', 'Wadowicka, ulica'), 'streets:zajecza': ('1045', 'Zajęcza, ulica'), 'streets:zamknieta': ('1049', 'Zamknięta, ulica'),
        'streets:zbozowa': ('1059', 'Zbożowa, ulica'), 'streets:sereno_fenna': ('0170', 'Fenna Sereno, ulica'), 'streets:wszystkich_swietych': ('1028', 'Wszystkich Świętych, plac')}
for ref, (oid, t) in OCRH.items():
    x = idx['s04c:corrected:' + oid]; add.setdefault(ref, []).append({'type': 'monograph', 'occurrence': x['occurrence_id'], 'score': 1.0, 'title': t, 'district_printed': x['district_or_first_target_ocr'], 'page_file': x['page_file_start'], 'page_printed': str(x['page_file_start'] - 2), 'text': flat(x['body_ocr_candidate'])})
_ev = lambda bid, ref, i: {k: v for k, v in next(e for d in J(f'data/curation/s05/batches/{bid}.json') if d['ref'] == ref for e in d['evidence'] if e['id'] == i).items() if k not in ('id', 'added')}
def part(e, a, b=None, **kw):
    t = e['text']; i = re.search(a, t).start(); j = re.search(b, t[i:]).start() + i if b else len(t); return {**e, 'text': t[i:j].strip(), **kw}
add.setdefault('streets:maly_rynek', []).append(part(_ev('D047', 'streets:mala', 'X1'), r'Mały Rynek\s*-', r'Mały Rynek\s+zob', type='monograph', score=1.0, title='Mały Rynek', page_printed='98', page_file=100))
add.setdefault('streets:swietego_ducha', []).append(part(_ev('D088', 'streets:swietej_bronislawy', 'M1'), r'Św\. Ducha, plac', title='Św. Ducha, plac', score=1.0))
for ref, src in {'streets:bartosza_glowackiego': ('D004', 'streets:bartosza', 'W1'), 'streets:legionow_jozefa_pilsudskiego': ('D041', 'streets:legionow', 'M1'), 'streets:most_marszalka_jozefa_pilsudskiego': ('L001', 'landmarks:most_pilsudskiego', 'B1'), 'streets:krowoderskich_zuchow': ('D021', 'streets:gzymsikow', 'M1'),
                 'streets:lewkowa': ('D011', 'streets:ciemna', 'N1'), 'streets:piotra_kluzeka': ('D055', 'streets:piekarza_ochwata', 'J1'), 'streets:szymborskiej': ('L010', 'landmarks:park_szymborskiej_karmelicka', 'W1')}.items(): add.setdefault(ref, []).append(_ev(*src))
_a = J('data/curation/evidence/bip/naming_acts.json'); _p = next(p for p in _a['provisions'] if p['act_id'] == 'bip:uchwala:27176'); _c = next(a for a in _a['acts'] if a['act_id'] == _p['act_id'])
add.setdefault('streets:szymborskiej', []).append({'type': 'act', 'act_id': _p['act_id'], 'number': _c['number'], 'date_adopted': _c['date_adopted'], 'action': _p['action'], 'amend_kind': _p['amend_kind'], 'text': f"Uchwała nr {_c['number']} z dnia {_c['date_adopted']}, {_p['paragraph']}: {_p['quote']}"})
def key(n):
    s = ''.join(q for q in unicodedata.normalize('NFKD', n.lower().replace('ł', 'l')) if not unicodedata.combining(q)); T = re.findall(r'[a-z0-9]+', s)
    typ = next((t for t in ('estakada', 'most', 'kladka', 'bulwar', 'park', 'osiedle', 'planty', 'skwer', 'rondo', 'plac', 'wezel') if t in T), None)
    return typ, frozenset(t for t in T if t not in ('ulica', 'im', 'imienia', 'gen', 'generala', 'pilota', 'ks', 'ksiedza', 'sw', 'swietego', 'aleja', typ))
B = {bid: json.loads((S / f'batches/{bid}.json').read_text(encoding='utf-8')) for bid in json.loads((S / 'batches/index.json').read_text())}
D = {d['ref']: d for b in B.values() for d in b}; K = {}
for r, d in D.items(): K.setdefault(key(d['full_name']), []).append(r)
for k, rs in K.items():
    if not k[0] or len(rs) < 2 or len({r.split(':')[0] for r in rs}) < 2: continue
    for r in rs:
        for o in rs:
            if o == r: continue
            for e in D[o]['evidence']:
                if e['type'] in ('act', 'justification', 'monograph') and e.get('score', 1) >= .9: add.setdefault(r, []).append({q: v for q, v in e.items() if q != 'id'})
PRE = {'monograph': 'M', 'act': 'B', 'justification': 'J', 'wiki': 'W', 'monograph_note': 'N'}; changed = {}
for bid, b in B.items():
    hit = False
    for d in b:
        for e in add.get(d['ref'], []):
            if any(x['text'] == e['text'] for x in d['evidence']): continue
            p = PRE[e['type']]; n = max([int(x['id'][1:]) for x in d['evidence'] if x['id'][0] == p] or [0]) + 1
            d['evidence'].append({'id': f'{p}{n}', **e, 'added': 'audyt S08'}); hit = True; changed.setdefault(d['ref'], [bid, []])[1].append(f'{p}{n}')
    if hit: (S / f'batches/{bid}.json').write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(changed)); print(json.dumps(changed, ensure_ascii=False))
if changed: (S / 'evidence_added.json').write_text(json.dumps(changed, ensure_ascii=False, indent=1), encoding='utf-8')
for r in glued: print(r, [e['text'][:160] + ' … ' + e['text'][-80:] for e in D[r]['evidence'] if e.get('added')])
