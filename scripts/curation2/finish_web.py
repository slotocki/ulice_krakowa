"""Domkniecie tury internetowej: jednolity stopien wiedzy, akt Bulwaru Lotnikow Alianckich, ul. Krakowiakow (Kryspinow). Idempotentne."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
L = lambda p: json.loads(p.read_text(encoding='utf-8')); W = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
where = {}; D = {}
for b in L(S / 'batches/index.json'):
    for d in L(S / f'batches/{b}.json'): where[d['ref']] = b; D[d['ref']] = d
def evidence(ref, e):
    b = where[ref]; B = L(S / f'batches/{b}.json'); d = next(x for x in B if x['ref'] == ref); old = next((x for x in d['evidence'] if x['text'] == e['text']), None)
    if old: return old['id']
    n = max([int(x['id'][1:]) for x in d['evidence'] if x['id'][0] == e['id']] or [0]) + 1; e = {**e, 'id': e['id'] + str(n)}; d['evidence'].append(e); W(S / f'batches/{b}.json', B); return e['id']
def put(ref, lab, reason):
    f = S / f'reviews3/{where[ref]}.json'; old = L(f)['items'] if f.exists() else []; W(f, {'batch': where[ref], 'items': [x for x in old if x['ref'] != ref] + [{'ref': ref, 'reason': reason, 'fixed': lab}]})
get = lambda ref: next(x for x in merged(where[ref])[0] if x['ref'] == ref); H = L(S / 'headers.json')
# uchwala podaje pelne imie i nazwisko, a homonimie rozstrzyga encyklopedia: tak samo jak w reszcie zbioru „document”; tekst mowi, kto to twierdzi
for r in ('jerzego_szablowskiego', 'ksiedza_stanislawa_truszkowskiego', 'marszalka_mikolaja_wolskiego', 'stanislawa_wojciechowskiego', 'tomasza_janiszewskiego', 'inzyniera_adama_bielanskiego', 'michala_korpala'):
    r = 'streets:' + r; x = get(r); assert 'homonym_risk' not in x['flags'] and any(e['id'][0] == 'B' for e in x['patronage']['ev']), r
    x['patronage']['basis'] = x['etymology']['basis'] = 'document'; put(r, x, 'Uchwała podaje pełne imię i nazwisko, a źródło z internetu wskazuje, o którą osobę chodzi; tekst podaje, kto to twierdzi.')
r = 'landmarks:bulwar_lotnikow_wislanych'; q = 'Uchwała nr CXII/1742/14 z dnia 2014-07-09, § 1: Nadaje się nazwę Bulwar Lotników Alianckich'
P = next(p for p in L(S.parent / 'evidence/bip/naming_acts.json')['provisions'] if p.get('new_name') == 'Bulwar Lotników Alianckich')
i = evidence(r, {'id': 'B', 'type': 'act', 'act_id': P['act_id'], 'number': 'CXII/1742/14', 'date_adopted': '2014-07-09', 'action': 'names', 'amend_kind': None, 'text': 'Uchwała nr CXII/1742/14 z dnia 2014-07-09, § 1: ' + re.sub(r'\s+', ' ', P['quote']), 'added': 'badanie w internecie 2026-12-25'})
x = get(r); t = x['etymology']['text']
t['pl'] = t['pl'].replace('Nadała ją Rada Miasta Krakowa bulwarowi', 'Uchwałą z 9 lipca 2014 r. Rada Miasta Krakowa nadała ją bulwarowi'); t['en'] = t['en'].replace('The Kraków City Council gave it to', 'By a resolution of 9 July 2014 the Kraków City Council gave it to'); t['de'] = t['de'].replace('Der Krakauer Stadtrat gab ihn dem', 'Mit Beschluss vom 9. Juli 2014 gab der Krakauer Stadtrat ihn dem')
assert all('2014' in v for v in t.values()); E = {'id': i, 'quote': q}
x['etymology']['ev'] = [e for e in x['etymology']['ev'] if e['id'] != i] + [E]; x['events'] = [{'type': 'act_adopted', 'label': 'Bulwar Lotników Alianckich', 'precision': 'day', 'start': '2014-07-09', 'end': None, 'original_label': 'z dnia 2014-07-09', 'ev': E}]; x['note'] = 'Rekord poprawiony z nazwy nieznanej źródłom; tożsamość wywnioskowana z opisu.'
put(r, x, 'Dopisano uchwałę nadającą nazwę i jej datę.'); H[r] = {'kind': 'named', 'year': 2014, 'reason': 'Uchwała nadająca nazwę.'}
r = 'streets:krakowiakow'; u = 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=Kryspin%C3%B3w%2C+Krakowiak%C3%B3w'
i = evidence(r, {'id': 'S', 'type': 'web', 'url': u, 'title': 'Usługa lokalizacji adresów, ulica Krakowiaków w Kryspinowie', 'publisher': 'Główny Urząd Geodezji i Kartografii', 'accessed': '2026-12-25T12:00:00Z', 'text': '"street":"Krakowiaków" "city":"Kryspinów" | Ustalenie ze strony: ulica Krakowiaków należy do Kryspinowa w gminie Liszki; jej oś kończy się przed granicą Krakowa.', 'added': 'badanie w internecie 2026-12-25'})
x = get(r); t = x['etymology']['text']
if 'Kryspin' not in t['pl']:
    t['pl'] += ' Według rejestru państwowego jest to ulica w Kryspinowie; mapa pokazuje jej krótki odcinek przy granicy Krakowa.'; t['en'] += ' According to the national register it is a street in Kryspinów; the map shows a short section of it at the Kraków city limits.'; t['de'] += ' Laut dem staatlichen Register ist es eine Straße in Kryspinów; die Karte zeigt ein kurzes Stück davon an der Krakauer Stadtgrenze.'
    x['etymology']['ev'].append({'id': i, 'quote': 'ulica Krakowiaków należy do Kryspinowa w gminie Liszki'})
put(r, x, 'Dopisano, że to ulica w Kryspinowie (rejestr GUGiK).')
for r in where:  # brzmienie daty ze streszczenia badacza nie jest brzmieniem zrodla
    x = get(r) if any(e['id'][0] == 'S' for e in D[r]['evidence']) else None
    if not x: continue
    ch = False
    for e in x['events']:
        s = next((v for v in D[r]['evidence'] if v['id'] == e['ev']['id']), None)
        if e['ev']['id'][0] == 'S' and s and e.get('original_label') and e['original_label'] not in s['text'].split(' | ')[0] and e['original_label'] != str(e['start'])[:4]: print(r, e['type'], e['original_label'], '->', e['start']); e['original_label'] = str(e['start'])[:4]; ch = True
    if ch: put(r, x, 'Ujednolicono zapis daty na osi.')
W(S / 'headers.json', H); print('gotowe')
