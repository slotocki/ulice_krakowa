"""Pobiera kandydatow biograficznych/toponimicznych z pl.wikipedia (API) dla kazdej encji.
Wynik jest materialem dowodowym tylko dla biogramu lub obiektu, nigdy dla nadania nazwy ulicy."""
import json, re, time, urllib.error, urllib.parse, urllib.request, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/curation/evidence/wiki'
UA = 'street-names-research/1.0'
API = 'https://pl.wikipedia.org/w/api.php?'
SEARCH, PAGES = OUT / 'search.json', OUT / 'pages.json'
load = lambda p: json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
save = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=0, sort_keys=True), encoding='utf-8')

def api(**kw):
    kw.update(format='json', formatversion='2', maxlag='5')
    url = API + urllib.parse.urlencode(kw)
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r:
                d = json.load(r)
            if 'error' in d and d['error'].get('code') == 'maxlag':
                time.sleep(5); continue
            if 'query' not in d: raise ValueError('no query: ' + str(d.get('error', list(d)))[:200])
            time.sleep(1.5)
            return d
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get('Retry-After') or 30) + 10 * i
            print('retry', i, e.code, 'wait', wait, flush=True); time.sleep(min(wait, 300))
        except Exception as e:
            print('retry', i, type(e).__name__, e, flush=True); time.sleep(10 * (i + 1))
    raise RuntimeError(url)

pl = lambda v: v.get('pl') if isinstance(v, dict) else v
def titles_from(p):
    out = []
    s = p.get('source'); pa = p.get('patron') or {}
    urls = [s.get('url') if isinstance(s, dict) else None, pa.get('wiki_url'), pa.get('wikipedia_url')]
    for u in urls:
        m = re.match(r'https?://pl\.wikipedia\.org/wiki/([^?#]+)', u or '')
        if m: out.append(urllib.parse.unquote(m.group(1)).replace('_', ' '))
    if pa.get('name'): out.append(pa['name'])
    return [t for t in dict.fromkeys(out) if t and '|' not in t and len(t) < 200]

ents = []
for c in ('streets', 'landmarks'):
    for f in json.loads((ROOT / f'data/krakow_{c}.geojson').read_text(encoding='utf-8'))['features']:
        ents.append((f'{c}:{f["properties"]["id"]}', f['properties']))
search = load(SEARCH)
pages = load(PAGES)
def get_pages(want):
    want = sorted(set(want) - set(pages))
    # tania kontrola istnienia (50 tytulow, bez tresci)
    live = []
    for i in range(0, len(want), 50):
        chunk = want[i:i + 50]
        q = api(action='query', prop='info', redirects=1, titles='|'.join(chunk))['query']
        norm = {x['from']: x['to'] for x in q.get('normalized', [])}; red = {x['from']: x['to'] for x in q.get('redirects', [])}
        ok = {x['title'] for x in q['pages'] if not x.get('missing') and not x.get('invalid')}
        for t in chunk:
            f = norm.get(t, t); f = red.get(f, f)
            if f in ok: live.append(t)
            else: pages[t] = None
        if i % 500 == 0: save(PAGES, pages); print('exist', i, len(want), len(live), flush=True)
    want = live
    for i in range(0, len(want), 20):
        chunk = want[i:i + 20]
        d = api(action='query', prop='extracts|pageprops|info', exintro=1, explaintext=1, exlimit=20, redirects=1,
                lllimit=500, titles='|'.join(chunk), ppprop='page_image_free|wikibase_item|disambiguation')
        # langlinks sa stronicowane; bierzemy tylko en/de w kolejnym przebiegu
        q = d['query']; norm = {x['from']: x['to'] for x in q.get('normalized', [])}; red = {x['from']: x['to'] for x in q.get('redirects', [])}
        by = {x['title']: x for x in q['pages']}
        for t in chunk:
            final = norm.get(t, t); seen = set()
            while final in red and final not in seen: seen.add(final); final = red[final]
            x = by.get(final)
            if not x or x.get('missing') or x.get('invalid'): pages[t] = None; continue
            pp = x.get('pageprops', {})
            pages[t] = {'title': x['title'], 'extract': (x.get('extract') or '')[:1500], 'qid': pp.get('wikibase_item'),
                        'image': pp.get('page_image_free'), 'disambiguation': 'disambiguation' in pp,
                        'revid': x.get('lastrevid'), 'accessed': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        pass
        if i % 400 == 0: save(PAGES, pages); print('pages', i, len(want), flush=True)
    save(PAGES, pages)

# 1. tytuly odziedziczone + strony ujednoznaczniajace + artykuly o samym obiekcie (paczki po 20)
for ref, p in ents:
    if ref in search and 'direct' in search[ref]: continue
    leg = titles_from(p); name, full = pl(p['name']), pl(p['full_name'])
    direct = [f'{leg_n} (ujednoznacznienie)' for leg_n in leg if '(' not in leg_n][:2]
    if ref.startswith('streets'): direct += [full[0].upper() + full[1:] + ' w Krakowie']
    else: direct += [name, name + ' (Kraków)', name + ' w Krakowie']
    search[ref] = {'legacy': leg, 'direct': direct}
save(SEARCH, search)
get_pages([t for v in search.values() for t in v['legacy'] + v['direct'] if t])
print('stage1 done', flush=True)
# 2. wyszukiwanie tylko gdy brak strony, a nazwa jest wielowyrazowa albo to landmark
n = 0
for ref, p in ents:
    v = search[ref]
    if 'search' in v: continue
    ok = [t for t in v['legacy'] if pages.get(t) and not pages[t]['disambiguation']]
    name = pl(p['name'])
    if ok or (' ' not in name and ref.startswith('streets')): v['search'] = []; continue
    q = name if ref.startswith('streets') else name + ' Kraków'
    v['search'] = [x['title'] for x in api(action='query', list='search', srsearch=q, srlimit=4, srprop='')['query']['search']]
    n += 1
    if n % 50 == 0: save(SEARCH, search); print('search', n, flush=True)
save(SEARCH, search)
get_pages([t for v in search.values() for t in v['search']])
print('done', len(search), sum(1 for x in pages.values() if x), len(pages), flush=True)
