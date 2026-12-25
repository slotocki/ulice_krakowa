"""Zapis dekad w EN („the twenties of the 20th century” -> „the 1920s”) jako poprawka jezykowa w reviews3. --write zapisuje."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
W = {'twenties': 2, 'thirties': 3, 'forties': 4, 'fifties': 5, 'sixties': 6, 'seventies': 7, 'eighties': 8, 'nineties': 9}; D = '|'.join(W)
O = {'third': 2, 'fourth': 3, 'fifth': 4, 'sixth': 5, 'seventh': 6, 'eighth': 7, 'ninth': 8}
def conv_de(t): return re.sub(r'(?<!\d)(\d0er-Jahren?)(?: des 20\. Jahrhunderts)?', r'19\1', t)  # wszystkie wystapienia sprawdzone: XX w.
def conv(t):
    t = re.sub(r'’(\d0s)(?: of the (?:20th|last) century)?', r'19\1', t)
    t = re.sub(r'\b(' + '|'.join(O) + r') decade of the (\d\d)th century', lambda m: f'{int(m[2]) - 1}{O[m[1]]}0s', t)
    def one(m, c=None): return f"{c}{W[m.lower()]}0s"
    def f(m):
        c = {'twentieth': 19, 'nineteenth': 18}.get(m['c'].lower()) or int(m['c'][:2]) - 1; a = one(m['a'], c); return a + (f" {m['j']} {'the ' if m['th'] else ''}{one(m['b'], c)}" if m['b'] else '')
    t = re.sub(rf"\b(?P<a>{D})(?:\s+(?P<j>and|or|to)\s+(?P<th>the\s+)?(?P<b>{D}))?\s+of\s+the\s+(?P<c>\d\dth|twentieth|nineteenth)\s+century", f, t, flags=re.I)
    t = re.sub(rf"\b(nineteen|eighteen)[- ]({D})\b", lambda m: f"{19 if m[1].lower() == 'nineteen' else 18}{W[m[2].lower()]}0s", t, flags=re.I)
    def near(m):  # dekada bez wieku: wiek najblizszego roku w tekscie
        y = min(re.finditer(r'\b(1[5-9])\d\d', t), key=lambda q: abs(q.start() - m.start())); return f"{y[1]}{W[m[1].lower()]}0s"
    if re.search(r'\b1[5-9]\d\d', t): t = re.sub(rf'\b({D})\b', near, t, flags=re.I)
    return t
if __name__ == '__main__':
    n = 0; rest = []
    for bid in json.loads((S / 'batches/index.json').read_text()):
        f = S / f'reviews3/{bid}.json'; cur = {i['ref']: i for i in json.loads(f.read_text(encoding='utf-8'))['items']} if f.exists() else {}; ch = False
        for it in merged(bid)[0]:
            t = (it['etymology'].get('text') or {}).get('en') or ''; u = conv(t); g = (it['etymology'].get('text') or {}).get('de') or ''; h = conv_de(g)
            if re.search(rf'\b({D})\b', u, re.I): rest.append((bid, it['ref'], u))
            if u != t or h != g:
                n += 1; ch = True; it = json.loads(json.dumps(it)); it['etymology']['text'].update(en=u, de=h)
                cur[it['ref']] = {'ref': it['ref'], 'reason': (cur[it['ref']]['reason'] + ' ' if it['ref'] in cur else '') + 'Naturalny zapis dekad w wersji EN/DE.', 'fixed': it}
                if '--show' in sys.argv: print(re.findall(r'.{0,30}\d\d\d0s.{0,15}', u))
        if ch and '--write' in sys.argv: f.parent.mkdir(exist_ok=True); f.write_text(json.dumps({'batch': bid, 'items': list(cur.values())}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(n, 'zmian; nadal słownie:', len(rest)); [print(r) for r in rest[:15]]
