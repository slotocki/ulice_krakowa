"""Portrety patronow z Wikimedia Commons: tylko pliki istniejace na Commons, z autorem i wolna licencja.
Wymaga zakonczonych etykiet i recenzji. Wynik: data/curation/evidence/images.json {tytul artykulu: {...}|null}; wznawialny."""
import html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'scripts/curation2'))
from validate_labels import merged, S
OUT = ROOT / 'data/curation/evidence/images.json'; UA = 'street-names-research/1.0'
FREE = re.compile(r'^(public domain|pd|cc0|cc[- ]by(-sa)?( |-|$)|attribution|fal|gfdl|no restrictions)', re.I)
def api(**kw):
    kw.update(format='json', formatversion='2', maxlag='5')
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(kw)
    for i in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r: d = json.load(r)
            if 'query' in d: time.sleep(1.5); return d['query']
            time.sleep(5)
        except urllib.error.HTTPError as e: time.sleep(min(int(e.headers.get('Retry-After') or 30) + 10 * i, 300))
        except Exception: time.sleep(10 * (i + 1))
    raise RuntimeError(url)
txt = lambda v: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', v or ''))).strip()
pages = json.loads((ROOT / 'data/curation/evidence/wiki/pages.json').read_text(encoding='utf-8')); img = {p['title']: p['image'] for p in pages.values() if p and p.get('image')}
out = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}; want = {}
for bid in json.loads((S / 'batches/index.json').read_text()):
    D = {d['ref']: {e['id']: e for e in d['evidence']} for d in json.loads((S / f'batches/{bid}.json').read_text(encoding='utf-8'))}
    for it in merged(bid)[0]:
        if it['patronage']['kind'] not in ('person', 'multiple_people'): continue
        for p in it['patronage'].get('people') or []:
            w = D[it['ref']].get(p.get('wiki') or '')
            if w and w['title'] in img and w['title'] not in out: want[w['title']] = img[w['title']]
todo = sorted(want); print('do pobrania', len(todo), flush=True)
for i in range(0, len(todo), 40):
    ch = todo[i:i + 40]; q = api(action='query', prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=330, iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl', titles='|'.join('File:' + want[t] for t in ch))
    norm = {x['from']: x['to'] for x in q.get('normalized', [])}; by = {x['title']: x for x in q['pages']}
    for t in ch:
        f = 'File:' + want[t]; x = by.get(norm.get(f, f)); out[t] = None
        if not x or not x.get('imageinfo'): continue
        ii = x['imageinfo'][0]; m = ii.get('extmetadata', {}); lic = txt(m.get('LicenseShortName', {}).get('value')); au = txt(m.get('Artist', {}).get('value'))
        if not FREE.match(lic): continue
        lu = m.get('LicenseUrl', {}).get('value')
        out[t] = {'url': ii.get('thumburl') or ii['url'], 'file_page_url': ii['descriptionurl'], 'author': au[:160] or 'autor nieznany', 'license': lic, 'license_url': re.sub('^http:', 'https:', lu) if lu else None}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True), encoding='utf-8'); print(i + len(ch), len(todo), flush=True)
UNK = re.compile(r'(?i)^(\W|unknown|anonymous|anonim\w*|author|autor|nieznany|photographer|brak|artist|unidentified)+$')
for v in out.values():  # porzadkowanie: bez parametrow sledzacych, jednolity zapis nieznanego autora
    if not v: continue
    v['url'] = v['url'].split('?')[0].replace('https://thumb.wikimedia.org/', 'https://upload.wikimedia.org/'); v['author'] = 'Unknown author' if UNK.match(v['author']) else re.sub(r'^(.{4,}) \1$', r'\1', v['author'])
for v in out.values():  # AUTH: resztki szablonow Commons w polu autora
    if v: v['author'] = re.sub(r'^No machine-readable author provided\. (.+?) assumed.*$', r'\1', v['author'])
    if v: v['author'] = re.sub(r'\s*\((?:authorship|talk).*$|\s*\( talk \).*$|,? https?://\S+|\s*[;,]$|^\S+\.jpg : ', '', v['author']).strip(" '") or 'Unknown author'
# herb, podpis, nagrobek, tablica czy budynek to nie portret patrona
NOT = re.compile(r'_COA_|Signature|grave|gr%C3%B3b|grob|nagrob|cemetery|cmentarz|tablica|G%C5%82%C5%82az|Synagogi|KLASZTOR', re.I)
out = {k: None if v and NOT.search(json.dumps(v, ensure_ascii=False)) else v for k, v in out.items()}  # None: nie pobieraj ponownie
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True), encoding='utf-8')
print('gotowe', len(out), sum(1 for v in out.values() if v))
