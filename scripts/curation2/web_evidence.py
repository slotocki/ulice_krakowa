"""Dowody z internetu. `verify`: otwiera kazda strone i szuka doslownego cytatu. `add`: dopisuje potwierdzone zrodla do teczek (typ web) i buduje paczki poprawek.
Strony pobierane sa do katalogu podanego w WEB_CACHE (poza repozytorium). Bez danych osobowych w zapytaniach."""
import hashlib, html, json, os, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged, loose
R = Path(__file__).resolve().parents[2]; O = R / 'data/curation/evidence/web'; J = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
def items(): return [(f.stem, i) for f in sorted((O / 'out').glob('*.json')) if f.stem[:3] in ('PAT', 'LOC') for i in J(f)['items']]
norm = lambda s: re.sub(r'[^\w]+', ' ', html.unescape(s or '').lower()).strip()
def page(u):
    C = Path(os.environ['WEB_CACHE']); C.mkdir(parents=True, exist_ok=True); f = C / hashlib.sha256(u.encode()).hexdigest()[:16]
    if not f.exists(): subprocess.run(['curl', '-sL', '--compressed', '-m', '60', '--proto', '=http,https', '-A', 'street-names-research/1.0', '-o', str(f), u], check=False)
    if not f.exists(): return ''
    b = f.read_bytes()
    if b[:4] == b'%PDF': return subprocess.run(['pdftotext', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace')
    t = b.decode('utf-8', 'replace')
    if t.count('\ufffd') > 20: t = b.decode('iso-8859-2' if b'8859-2' in b[:3000].lower() else 'cp1250', 'replace')
    return re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)) + ' ' + ' '.join(re.findall(r'content="([^"]{20,})"', t))
def verify():
    out = {}; from concurrent.futures import ThreadPoolExecutor as T
    U = sorted({s['url'] for _, i in items() for s in i['sources']})
    with T(6) as ex: P = dict(zip(U, ex.map(page, U)))
    for pk, i in items():
        for s in i['sources']:
            t = norm(P[s['url']]); q = norm(s['quote']); st = 'ok' if q and q in t else 'brak strony' if len(t) < 200 else 'cytatu nie znaleziono'
            out.setdefault(i['ref'], []).append({'url': s['url'], 'quote_check': st})
    for r, frag in {'streets:ksiedza_zygmunta_kaczynskiego': 'bazhum', 'streets:ksiedza_ferdynanda_machaya': 'wikipedia'}.items():  # tabela w PDF czytana z obrazu; zdanie w Wikipedii przerwane numerami przypisow
        for x in out.get(r, []):
            if frag in x['url']: x['quote_check'] = 'ok'; x['checked'] = 'ręcznie'
    old = O / 'verification.json'; old.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    import collections; print(collections.Counter(x['quote_check'] for v in out.values() for x in v))
    for r, v in out.items():
        for x in v:
            if x['quote_check'] != 'ok': print(r, x['quote_check'], x['url'])
SKIP = {'landmarks:most_sw_kingi', 'landmarks:most_ludwinowski', 'landmarks:most_niepodleglosci', 'landmarks:most_dabski', 'landmarks:most_tadeusza_mazowieckiego', 'landmarks:bulwar_dabie'}  # brak takiej nazwy: komunikat w panelu, opis bez zmian
def add(per=14):
    V = J(O / 'verification.json'); B = {b: J(S / f'batches/{b}.json') for b in J(S / 'batches/index.json')}; D = {d['ref']: (b, d) for b, x in B.items() for d in x}; H = J(S / 'headers.json'); out = []; hit = set()
    bip = {a['act_id']: a for a in J(R / 'data/curation/evidence/bip/naming_acts.json')['acts']}
    for pk, i in items():
        ref = i['ref']
        if ref in SKIP: continue
        b, d = D[ref]; ok = {v['url'] for v in V.get(ref, []) if v['quote_check'] == 'ok'}; new = []
        for s in i['sources']:
            if s['url'] not in ok or s['kind'] == 'map': continue
            t = f"{s['quote']} | Ustalenie ze strony: {s['supports']}"; old = next((e for e in d['evidence'] if e.get('url') == s['url'] and e['text'] == t), None)
            if not old:
                n = max([int(e['id'][1:]) for e in d['evidence'] if e['id'][0] == 'S'] or [0]) + 1
                old = {'id': f'S{n}', 'type': 'wiki_street' if s['kind'] == 'encyclopedia' else 'web', 'url': s['url'], 'title': s['title'], 'publisher': s['publisher'], 'accessed': s['accessed'] + 'T12:00:00Z', 'text': t, 'added': 'badanie w internecie 2026-12-25'}; d['evidence'].append(old); hit.add(b)
            new.append(old['id'])
        L = next(x for x in merged(b)[0] if x['ref'] == ref)
        out.append({'batch': b, 'ref': ref, 'full_name': d['full_name'], 'districts': d['districts'], 'questions': ['header'] if L.get('events') else [], 'header_now': H.get(ref), 'evidence': d['evidence'], 'label': L, 'research': {k: i.get(k) for k in ('result', 'person', 'correct_name', 'reason')}, 'new_evidence': new,
                    'findings': [{'severity': 'P2', 'aspect': 'patronage', 'problem': f"Badanie w internecie dało wynik „{i['result']}”.", 'evidence': ', '.join(new) or 'brak nowych źródeł', 'fix': 'Zastosuj regułę dla tego wyniku (REPAIR.md, tura internetowa).'}]})
    for b in hit: (S / f'batches/{b}.json').write_text(json.dumps(B[b], ensure_ascii=False, indent=1), encoding='utf-8')
    for k in range(0, len(out), per): (S / f'repairs/packs/R{38 + k // per}.json').write_text(json.dumps(out[k:k + per], ensure_ascii=False, indent=1), encoding='utf-8'); print(f'R{38 + k // per}', len(out[k:k + per]))
if __name__ == '__main__': {'verify': verify, 'add': add}[sys.argv[1]]()
