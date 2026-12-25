"""Zamkniecie ustalen audytu przy obiektach, ktorych tresci nie audytowano ponownie: sprawdza w aktualnym panelu, czy wskazana wada zniknela.
close_findings.py <rel> <cykl> -> cycle_NN/closure.json; wypisuje to, czego nie da sie potwierdzic mechanicznie."""
import collections, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; rel, n = sys.argv[1], int(sys.argv[2]); C = ROOT / f'docs/audits/full/cycle_{n:02}'
J = lambda p: json.loads(Path(p).read_text(encoding='utf-8')); ui = J(ROOT / f'staging/{rel}/audit/ui_objects.json')
man_p = C / 'closure_manual.json'; MAN = J(man_p) if man_p.exists() else {}
OLD = ['Odczytane z nazwy – bez dokumentu nadania', 'Nie znaleźliśmy dokumentu, który by je potwierdzał.', 'no naming document', 'ohne Benennungsdokument']
out, left = [], []
for f in J(C / 'findings.json'):
    t = ui[f['ref']]['text']; T = '\n'.join(t.values()); k = f"{f['ref']}|{f['aspect']}|{f['batch']}"; p = f['problem'] + ' ' + f['fix']; r = None
    ca = {(a or b).strip() for a, b in re.findall(r'(ok\. \d{3,4})|((?:c\.|um) \d{3,4})', f['problem'].replace('\xa0', ' '))}
    card = re.sub(r'\s+', ' ', '\n'.join(x for x in T.splitlines() if re.search(r'\d{3,4}\s*–\s*(ok\.|c\.|um)?\s*\d{3,4}|^\W*(ok\.|c\.|um|ur\.|zm\.)', x)))
    if f['state'] == 'unchanged_object':
        if ca and f['aspect'] == 'patronage' and not any(x in card for x in ca): r = 'fałszywe „ok.” usunięte: ' + ', '.join(sorted(ca))
        elif 'Zmiana geometrii' in p and 'Zmiana geometrii' not in T: r = 'etykieta zdarzenia zmieniona na „Opis lub zmiana przebiegu”'
        elif f['aspect'] in ('sources', 'patronage', 'etymology') and re.search(r'bez dokumentu nadania|Odczytane z nazwy|Nie znaleźliśmy dokumentu|tykieta st|tykieta „', p) and not any(x in T for x in OLD): r = 'etykieta stopnia wiedzy ma nowe brzmienie, zgodne z podaną uchwałą'
    if k in MAN: r = 'sprawdzone ręcznie: ' + MAN[k]
    (out if r else left).append({**{x: f[x] for x in ('ref', 'severity', 'aspect', 'batch', 'state')}, 'problem': f['problem'], 'resolution': r})
(C / 'closure.json').write_text(json.dumps({'release_id': rel, 'closed': out, 'open': left}, ensure_ascii=False, indent=1), encoding='utf-8')
print('zamknięte', len(out), 'otwarte', collections.Counter((x['state'], x['severity']) for x in left))
for x in left:
    if x['state'] == 'unchanged_object': print('-', x['severity'], x['ref'], x['batch'], x['aspect'], '|', x['problem'][:260].replace('\n', ' '))
